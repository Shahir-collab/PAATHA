"""
Overpass API HTTP Client & Configurable OSM Data Source Abstraction.
Follows Overpass API documentation and usage policy:
- Custom User-Agent & Accept headers
- Rate-limit spacing & optional /api/status pre-check
- Disk/memory response caching with TTL
- Exponential backoff retries on 429, 502, 503, 504, timeouts, and Overpass runtime remarks
- Configurable data-source backend (public Overpass, self-hosted mirror, or local OSM JSON/GeoJSON extract)
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import random
import time
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, Optional

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


class OverpassClientError(Exception):
    """Base error for Overpass API / OSM data source failures."""


class OverpassRateLimitError(OverpassClientError):
    """Raised when Overpass API rate limits (HTTP 429) persist after retries."""


class OverpassTimeoutError(OverpassClientError):
    """Raised when Overpass API times out (HTTP 504 or runtime remark timeout)."""


class BaseOsmDataSource(ABC):
    """Abstract OSM data-source interface enabling seamless migration to self-hosted Overpass or regional extracts."""

    @abstractmethod
    async def fetch_elements(self, query: str, *, cache_key_hint: Optional[str] = None) -> Dict[str, Any]:
        """Execute query or load extract and return Overpass-compatible JSON payload."""


class OverpassApiClient(BaseOsmDataSource):
    """Production async Overpass API client with caching, rate limiting, and backoff retries."""

    def __init__(
        self,
        *,
        endpoint_url: Optional[str] = None,
        status_url: Optional[str] = None,
        user_agent: Optional[str] = None,
        timeout_seconds: Optional[int] = None,
        max_retries: Optional[int] = None,
        backoff_base: Optional[float] = None,
        min_request_interval: Optional[float] = None,
        cache_dir: Optional[str] = None,
        cache_ttl_seconds: Optional[int] = None,
        transport: Optional[httpx.AsyncBaseTransport] = None,
    ):
        self.endpoint_url = endpoint_url or settings.OVERPASS_URL
        self.status_url = status_url or settings.OVERPASS_STATUS_URL
        self.user_agent = user_agent or settings.OVERPASS_USER_AGENT
        self.timeout_seconds = timeout_seconds or settings.OVERPASS_TIMEOUT_SECONDS
        self.max_retries = max_retries if max_retries is not None else settings.OVERPASS_MAX_RETRIES
        self.backoff_base = backoff_base if backoff_base is not None else settings.OVERPASS_BACKOFF_BASE
        self.min_request_interval = (
            min_request_interval if min_request_interval is not None else settings.OVERPASS_MIN_REQUEST_INTERVAL
        )
        self.cache_ttl_seconds = (
            cache_ttl_seconds if cache_ttl_seconds is not None else settings.OVERPASS_CACHE_TTL_SECONDS
        )
        self.cache_dir = Path(cache_dir or settings.OVERPASS_CACHE_DIR)
        self._transport = transport
        self._last_request_ts = 0.0
        self._memory_cache: Dict[str, tuple[float, Dict[str, Any]]] = {}

    def _compute_cache_key(self, query: str) -> str:
        digest = hashlib.sha256(f"{self.endpoint_url}::{query}".encode("utf-8")).hexdigest()
        return digest

    def _read_cache(self, key: str) -> Optional[Dict[str, Any]]:
        if self.cache_ttl_seconds <= 0:
            return None
        now = time.time()
        if key in self._memory_cache:
            ts, data = self._memory_cache[key]
            if now - ts <= self.cache_ttl_seconds:
                return data
            del self._memory_cache[key]

        cache_file = self.cache_dir / f"{key}.json"
        if cache_file.exists():
            try:
                age = now - cache_file.stat().st_mtime
                if age <= self.cache_ttl_seconds:
                    with open(cache_file, "r", encoding="utf-8") as fh:
                        data = json.load(fh)
                    self._memory_cache[key] = (cache_file.stat().st_mtime, data)
                    return data
            except Exception as exc:
                logger.debug("Cache read skipped for %s: %s", cache_file, exc)
        return None

    def _write_cache(self, key: str, payload: Dict[str, Any]) -> None:
        if self.cache_ttl_seconds <= 0:
            return
        now = time.time()
        self._memory_cache[key] = (now, payload)
        try:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            cache_file = self.cache_dir / f"{key}.json"
            with open(cache_file, "w", encoding="utf-8") as fh:
                json.dump(payload, fh, ensure_ascii=False)
        except Exception as exc:
            logger.debug("Cache write skipped for %s: %s", key, exc)

    async def _respect_rate_limit(self) -> None:
        if self.min_request_interval <= 0:
            return
        elapsed = time.monotonic() - self._last_request_ts
        if elapsed < self.min_request_interval:
            await asyncio.sleep(self.min_request_interval - elapsed)
        self._last_request_ts = time.monotonic()

    def _build_headers(self) -> Dict[str, str]:
        return {
            "User-Agent": self.user_agent,
            "Accept": "application/json",
            "Content-Type": "application/x-www-form-urlencoded; charset=utf-8",
        }

    async def check_status(self) -> Dict[str, Any]:
        """Query Overpass /api/status for slot availability (non-fatal diagnostic helper)."""
        try:
            async with httpx.AsyncClient(
                timeout=10.0,
                transport=self._transport,
                headers={"User-Agent": self.user_agent, "Accept": "text/plain"},
            ) as client:
                resp = await client.get(self.status_url)
                return {"status_code": resp.status_code, "raw": resp.text.strip()}
        except Exception as exc:
            return {"status_code": None, "error": str(exc)}

    async def fetch_elements(
        self,
        query: str,
        *,
        cache_key_hint: Optional[str] = None,
        bypass_cache: bool = False,
    ) -> Dict[str, Any]:
        cache_key = self._compute_cache_key(query)
        if not bypass_cache:
            cached = self._read_cache(cache_key)
            if cached is not None:
                logger.info("Overpass cache hit (%s)", cache_key_hint or cache_key[:12])
                return cached

        attempt = 0
        last_error: Optional[Exception] = None

        while attempt <= self.max_retries:
            await self._respect_rate_limit()
            try:
                async with httpx.AsyncClient(
                    timeout=float(self.timeout_seconds) + 10.0,
                    transport=self._transport,
                ) as client:
                    response = await client.post(
                        self.endpoint_url,
                        data={"data": query},
                        headers=self._build_headers(),
                    )

                if response.status_code == 200:
                    payload = response.json()
                    remark = payload.get("remark", "")
                    if remark and ("timed out" in remark.lower() or "runtime error" in remark.lower()):
                        raise OverpassTimeoutError(f"Overpass runtime error: {remark}")
                    if "elements" not in payload or not isinstance(payload["elements"], list):
                        raise OverpassClientError("Malformed Overpass JSON response: missing 'elements' list")
                    self._write_cache(cache_key, payload)
                    return payload

                if response.status_code == 429:
                    retry_after = response.headers.get("Retry-After")
                    delay = float(retry_after) if retry_after and retry_after.isdigit() else self._backoff_delay(attempt)
                    last_error = OverpassRateLimitError(
                        f"Overpass rate limit (429): {response.text[:200]}"
                    )
                    if attempt < self.max_retries:
                        logger.warning("Overpass 429 rate limited; retrying in %.2fs", delay)
                        await asyncio.sleep(delay)
                        attempt += 1
                        continue
                    raise last_error

                if response.status_code in (502, 503, 504):
                    err_cls = OverpassTimeoutError if response.status_code == 504 else OverpassClientError
                    last_error = err_cls(
                        f"Overpass server error HTTP {response.status_code}: {response.text[:200]}"
                    )
                    if attempt < self.max_retries:
                        delay = self._backoff_delay(attempt)
                        logger.warning(
                            "Overpass HTTP %s; retrying in %.2fs (attempt %s/%s)",
                            response.status_code,
                            delay,
                            attempt + 1,
                            self.max_retries,
                        )
                        await asyncio.sleep(delay)
                        attempt += 1
                        continue
                    raise last_error

                raise OverpassClientError(
                    f"Overpass request failed with HTTP {response.status_code}: {response.text[:300]}"
                )

            except httpx.TimeoutException as exc:
                last_error = OverpassTimeoutError(f"Overpass HTTP timeout after {self.timeout_seconds}s: {exc}")
                if attempt < self.max_retries:
                    delay = self._backoff_delay(attempt)
                    logger.warning("Overpass timeout; retrying in %.2fs", delay)
                    await asyncio.sleep(delay)
                    attempt += 1
                    continue
                raise last_error from exc

            except httpx.RequestError as exc:
                last_error = OverpassClientError(f"Overpass network error: {exc}")
                if attempt < self.max_retries:
                    delay = self._backoff_delay(attempt)
                    logger.warning("Overpass network error; retrying in %.2fs", delay)
                    await asyncio.sleep(delay)
                    attempt += 1
                    continue
                raise last_error from exc

            except (OverpassTimeoutError, OverpassRateLimitError):
                raise

            except ValueError as exc:
                raise OverpassClientError(f"Invalid JSON returned by Overpass API: {exc}") from exc

        raise last_error or OverpassClientError("Overpass request failed unexpectedly")

    def _backoff_delay(self, attempt: int) -> float:
        base = float(self.backoff_base) * (2 ** attempt)
        jitter = random.uniform(0.0, 0.35 * base)
        return round(base + jitter, 2)


class LocalExtractDataSource(BaseOsmDataSource):
    """
    Loads pre-downloaded Overpass JSON or GeoJSON extracts from disk.
    Allows PAATHA to migrate cleanly from public Overpass API to regional Geofabrik/OSM extracts.
    """

    def __init__(self, extract_path: Optional[str] = None):
        self.extract_path = Path(extract_path or settings.LOCAL_OSM_EXTRACT_PATH)

    async def fetch_elements(self, query: str, *, cache_key_hint: Optional[str] = None) -> Dict[str, Any]:
        if not self.extract_path.exists():
            raise OverpassClientError(f"Local OSM extract file not found: {self.extract_path}")
        with open(self.extract_path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if "elements" in data:
            return data
        if data.get("type") == "FeatureCollection":
            elements = []
            for idx, feat in enumerate(data.get("features", []), start=1):
                props = feat.get("properties", {})
                coords = feat.get("geometry", {}).get("coordinates", [])
                if len(coords) >= 2:
                    elements.append(
                        {
                            "type": props.get("osm_type", "node"),
                            "id": int(props.get("osm_id", idx)),
                            "lon": coords[0],
                            "lat": coords[1],
                            "tags": props.get("osm_tags", props),
                        }
                    )
            return {"version": 0.6, "elements": elements}
        raise OverpassClientError(f"Unrecognized local OSM extract format in {self.extract_path}")


def build_osm_data_source() -> BaseOsmDataSource:
    """Factory resolving configured OSM data source (overpass | mirror | local_extract)."""
    mode = (settings.OSM_DATA_SOURCE_MODE or "overpass").lower()
    if mode == "local_extract" and settings.LOCAL_OSM_EXTRACT_PATH:
        return LocalExtractDataSource(settings.LOCAL_OSM_EXTRACT_PATH)
    return OverpassApiClient(endpoint_url=settings.OVERPASS_URL)
