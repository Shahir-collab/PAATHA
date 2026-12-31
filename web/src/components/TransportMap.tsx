import React, { useEffect, useRef } from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import 'leaflet.markercluster';
import 'leaflet.markercluster/dist/MarkerCluster.css';
import 'leaflet.markercluster/dist/MarkerCluster.Default.css';
import { TransportFacility } from '../services/api';
import { CATEGORY_STYLE } from './ModeIcon';

interface TransportMapProps {
  facilities: TransportFacility[];
  districtsGeojson?: any;
  selectedDistrict?: string;
  selectedFacilityId?: string | null;
  originPin?: { lat: number; lon: number; label: string } | null;
  destPin?: { lat: number; lon: number; label: string } | null;
  pinMode?: 'origin' | 'dest' | null;
  focusCoords?: { lat: number; lon: number; zoom?: number } | null;
  theme: 'dark' | 'light';
  onViewportChange: (bbox: string) => void;
  onSelectFacility: (facility: TransportFacility) => void;
  onMapPinClick?: (lat: number, lon: number) => void;
}

function makeFacilityIcon(category: string, isSelected: boolean): L.DivIcon {
  const style = CATEGORY_STYLE[category] || CATEGORY_STYLE.bus;
  const ring = isSelected ? 'box-shadow: 0 0 0 4px #A3E635; transform: scale(1.16);' : '';
  return L.divIcon({
    className: 'paatha-marker-wrapper',
    html: `<div style="
      width:30px;height:30px;border-radius:50%;
      background:${style.bg};color:${style.color};
      border:2px solid ${style.color};
      display:flex;align-items:center;justify-content:center;
      font-weight:800;font-size:13px;font-family:Inter,sans-serif;
      box-shadow:0 3px 10px rgba(0,0,0,0.4);${ring}
    ">${style.markerGlyph}</div>`,
    iconSize: [30, 30],
    iconAnchor: [15, 15],
  });
}

export const TransportMap: React.FC<TransportMapProps> = ({
  facilities,
  districtsGeojson,
  selectedDistrict,
  selectedFacilityId,
  originPin,
  destPin,
  pinMode,
  focusCoords,
  theme,
  onViewportChange,
  onSelectFacility,
  onMapPinClick,
}) => {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<L.Map | null>(null);
  const tileLayerRef = useRef<L.TileLayer | null>(null);
  const clusterLayerRef = useRef<L.MarkerClusterGroup | null>(null);
  const boundaryLayerRef = useRef<L.GeoJSON | null>(null);
  const pinsLayerRef = useRef<L.LayerGroup | null>(null);
  const onViewportRef = useRef(onViewportChange);
  const onPinClickRef = useRef(onMapPinClick);
  const pinModeRef = useRef(pinMode);

  onViewportRef.current = onViewportChange;
  onPinClickRef.current = onMapPinClick;
  pinModeRef.current = pinMode;

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    const map = L.map(containerRef.current, {
      center: [9.9816, 76.2999], // Ernakulam / Kochi hub initial center
      zoom: 12,
      minZoom: 7,
      maxZoom: 19,
      zoomControl: false,
      attributionControl: true,
    });
    map.attributionControl.setPrefix('');
    L.control.zoom({ position: 'bottomleft' }).addTo(map);

    const clusterGroup = (L as any).markerClusterGroup({
      chunkedLoading: true,
      maxClusterRadius: 48,
      spiderfyOnMaxZoom: true,
      showCoverageOnHover: false,
    });
    clusterGroup.addTo(map);

    const pinsLayer = L.layerGroup().addTo(map);

    const emitBbox = () => {
      const b = map.getBounds();
      const bboxStr = `${b.getSouth().toFixed(5)},${b.getWest().toFixed(5)},${b.getNorth().toFixed(5)},${b.getEast().toFixed(5)}`;
      onViewportRef.current(bboxStr);
    };

    map.on('moveend', emitBbox);
    map.on('click', (e: L.LeafletMouseEvent) => {
      if (pinModeRef.current && onPinClickRef.current) {
        onPinClickRef.current(e.latlng.lat, e.latlng.lng);
      }
    });

    mapRef.current = map;
    clusterLayerRef.current = clusterGroup;
    pinsLayerRef.current = pinsLayer;

    // Trigger initial viewport fetch
    setTimeout(emitBbox, 80);

    return () => {
      map.remove();
      mapRef.current = null;
    };
  }, []);

  // Tile layer theme sync with explicit OSM attribution
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;
    if (tileLayerRef.current) {
      map.removeLayer(tileLayerRef.current);
    }
    const tile = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19,
      className: theme === 'dark' ? 'paatha-osm-dark-tiles' : '',
      attribution:
        '&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">OpenStreetMap</a> contributors (ODbL)',
    });
    tile.addTo(map);
    tileLayerRef.current = tile;
  }, [theme]);

  // Verified Kerala district boundary overlay
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !districtsGeojson) return;
    if (boundaryLayerRef.current) {
      map.removeLayer(boundaryLayerRef.current);
    }
    const layer = L.geoJSON(districtsGeojson, {
      style: (feature: any) => {
        const isSel = selectedDistrict && feature?.properties?.name === selectedDistrict;
        return {
          color: isSel ? '#A3E635' : '#064E3B',
          weight: isSel ? 2.5 : 1.2,
          opacity: isSel ? 0.9 : 0.45,
          fillColor: isSel ? '#A3E635' : '#064E3B',
          fillOpacity: isSel ? 0.08 : 0.02,
        };
      },
      interactive: false,
    });
    layer.addTo(map);
    boundaryLayerRef.current = layer;

    if (selectedDistrict) {
      const match = (districtsGeojson.features || []).find(
        (f: any) => f?.properties?.name === selectedDistrict
      );
      if (match?.properties?.bbox) {
        const [s, w, n, e] = match.properties.bbox;
        map.fitBounds([
          [s, w],
          [n, e],
        ]);
      }
    }
  }, [districtsGeojson, selectedDistrict]);

  // Focus map when user picks a search result or clicks GPS
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !focusCoords) return;
    map.setView([focusCoords.lat, focusCoords.lon], focusCoords.zoom ?? 15, { animate: true });
  }, [focusCoords]);

  // Update clustered facility markers
  useEffect(() => {
    const cluster = clusterLayerRef.current;
    if (!cluster) return;
    cluster.clearLayers();

    const markers: L.Marker[] = [];
    for (const fac of facilities) {
      const marker = L.marker([fac.latitude, fac.longitude], {
        icon: makeFacilityIcon(fac.transport_category, fac.id === selectedFacilityId),
        title: fac.name || fac.local_name || fac.facility_type,
      });
      marker.on('click', () => onSelectFacility(fac));
      markers.push(marker);
    }
    cluster.addLayers(markers);
  }, [facilities, selectedFacilityId, onSelectFacility]);

  // Origin & Destination Pins
  useEffect(() => {
    const layer = pinsLayerRef.current;
    if (!layer) return;
    layer.clearLayers();

    if (originPin) {
      L.circleMarker([originPin.lat, originPin.lon], {
        radius: 9,
        color: '#071713',
        fillColor: '#A3E635',
        fillOpacity: 1,
        weight: 3,
      })
        .bindTooltip(`Origin: ${originPin.label}`, { permanent: false })
        .addTo(layer);
    }
    if (destPin) {
      L.circleMarker([destPin.lat, destPin.lon], {
        radius: 9,
        color: '#FFFFFF',
        fillColor: '#F59E0B',
        fillOpacity: 1,
        weight: 3,
      })
        .bindTooltip(`Destination: ${destPin.label}`, { permanent: false })
        .addTo(layer);
    }
  }, [originPin, destPin]);

  return (
    <div
      ref={containerRef}
      style={{
        width: '100%',
        height: '100%',
        cursor: pinMode ? 'crosshair' : 'grab',
      }}
    />
  );
};
