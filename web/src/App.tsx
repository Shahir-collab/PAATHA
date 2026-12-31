import React, { useCallback, useEffect, useState } from 'react';
import {
  AlertTriangle,
  Compass,
  Crosshair,
  Database,
  Eye,
  HelpCircle,
  Languages,
  Layers,
  MapPin,
  Moon,
  Navigation,
  Search,
  Shield,
  Sun,
  Truck,
  UserCheck,
  X,
} from 'lucide-react';
import { DistrictInfo, paathaApi, TransportFacility } from './services/api';
import { Lang, TRANSLATIONS } from './i18n/translations';
import { PaatuMascot } from './components/PaatuMascot';
import { CATEGORY_STYLE, ModeIcon } from './components/ModeIcon';
import { TransportMap } from './components/TransportMap';
import { AdminDashboard } from './components/AdminDashboard';
import { OperatorPortal } from './components/OperatorPortal';
import { SafetyAndExtrasModal } from './components/SafetyAndExtrasDrawer';

type MainTab = 'planner' | 'admin' | 'fleet';

const CATEGORIES = ['all', 'bus', 'railway', 'metro', 'ferry', 'airport', 'taxi', 'parking_interchange'];

export function App() {
  const [theme, setTheme] = useState<'dark' | 'light'>('dark');
  const [lang, setLang] = useState<Lang>('en');
  const [simpleMode, setSimpleMode] = useState(false);
  const [activeTab, setActiveTab] = useState<MainTab>('planner');

  // Auth state
  const [token, setToken] = useState<string | null>(() => localStorage.getItem('paatha_token'));
  const [user, setUser] = useState<any>(() => {
    const raw = localStorage.getItem('paatha_user');
    return raw ? JSON.parse(raw) : null;
  });
  const [showAuthModal, setShowAuthModal] = useState(false);
  const [authMode, setAuthMode] = useState<'login' | 'register'>('login');
  const [authEmail, setAuthEmail] = useState('admin@paatha.org');
  const [authPassword, setAuthPassword] = useState('ChangeMeAdmin123!');
  const [authName, setAuthName] = useState('');
  const [authError, setAuthError] = useState<string | null>(null);

  // Map & Infrastructure Discovery state
  const [districts, setDistricts] = useState<DistrictInfo[]>([]);
  const [districtsGeojson, setDistrictsGeojson] = useState<any>(null);
  const [selectedDistrict, setSelectedDistrict] = useState<string>('');
  const [selectedCategory, setSelectedCategory] = useState<string>('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [currentBbox, setCurrentBbox] = useState<string>('9.85,76.15,10.12,76.45');
  const [facilities, setFacilities] = useState<TransportFacility[]>([]);
  const [totalInBounds, setTotalInBounds] = useState(0);
  const [mapLoading, setMapLoading] = useState(true);
  const [mapError, setMapError] = useState<string | null>(null);
  const [selectedFacility, setSelectedFacility] = useState<TransportFacility | null>(null);
  const [nearbyList, setNearbyList] = useState<any[]>([]);
  const [focusCoords, setFocusCoords] = useState<{ lat: number; lon: number; zoom?: number } | null>(null);

  // Journey Planner state
  const [originQuery, setOriginQuery] = useState('Aluva');
  const [destQuery, setDestQuery] = useState('Vyttila');
  const [originPin, setOriginPin] = useState<{ lat: number; lon: number; label: string } | null>(null);
  const [destPin, setDestPin] = useState<{ lat: number; lon: number; label: string } | null>(null);
  const [pinMode, setPinMode] = useState<'origin' | 'dest' | null>(null);
  const [sortBy, setSortBy] = useState('recommended');
  const [monsoonMode, setMonsoonMode] = useState(false);
  const [nightMode, setNightMode] = useState(false);
  const [accessibleOnly, setAccessibleOnly] = useState(false);
  const [planLoading, setPlanLoading] = useState(false);
  const [planResult, setPlanResult] = useState<any>(null);
  const [disruptions, setDisruptions] = useState<any[]>([]);

  // Facility correction / report inline state
  const [correctionName, setCorrectionName] = useState('');
  const [correctionMsg, setCorrectionMsg] = useState<string | null>(null);

  // Modals
  const [showOnboarding, setShowOnboarding] = useState<boolean>(
    () => !localStorage.getItem('paatha_seen_onboarding')
  );
  const [showSafetyModal, setShowSafetyModal] = useState(false);

  const t = TRANSLATIONS[lang];

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
  }, [theme]);

  useEffect(() => {
    paathaApi
      .getDistricts(true)
      .then((res) => {
        setDistricts(res.districts || []);
        if (res.geojson) setDistrictsGeojson(res.geojson);
      })
      .catch(() => {});
    paathaApi
      .getDisruptions()
      .then((res) => setDisruptions(res.items || []))
      .catch(() => {});
  }, []);

  const fetchMapFacilities = useCallback(async () => {
    setMapLoading(true);
    setMapError(null);
    try {
      if (searchQuery.trim().length >= 2) {
        const res = await paathaApi.searchFacilities(
          searchQuery.trim(),
          selectedCategory === 'all' ? undefined : selectedCategory,
          selectedDistrict || undefined
        );
        setFacilities(res.items || []);
        setTotalInBounds(res.count || 0);
        if (res.items?.length) {
          setFocusCoords({ lat: res.items[0].latitude, lon: res.items[0].longitude, zoom: 14 });
        }
      } else {
        const res = await paathaApi.listFacilities({
          bbox: selectedDistrict ? undefined : currentBbox,
          district: selectedDistrict || undefined,
          category: selectedCategory === 'all' ? undefined : selectedCategory,
          page: 1,
          page_size: 400,
        });
        setFacilities(res.items || []);
        setTotalInBounds(res.total || 0);
      }
    } catch (err: any) {
      setMapError(err.message || 'Unable to reach PAATHA API');
    } finally {
      setMapLoading(false);
    }
  }, [currentBbox, selectedCategory, selectedDistrict, searchQuery]);

  useEffect(() => {
    const timer = setTimeout(fetchMapFacilities, 180);
    return () => clearTimeout(timer);
  }, [fetchMapFacilities]);

  const handleSelectFacility = useCallback(async (fac: TransportFacility) => {
    setSelectedFacility(fac);
    setCorrectionMsg(null);
    setCorrectionName(fac.name || '');
    try {
      const [detail, nearby] = await Promise.all([
        paathaApi.getFacility(fac.id),
        paathaApi.nearbyFacilities(fac.latitude, fac.longitude, 1.5),
      ]);
      setSelectedFacility(detail);
      setNearbyList((nearby.items || []).filter((n) => n.id !== fac.id).slice(0, 5));
    } catch {
      setNearbyList([]);
    }
  }, []);

  const handlePlanJourney = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    setPlanLoading(true);
    try {
      const res = await paathaApi.planJourney({
        origin_lat: originPin?.lat,
        origin_lon: originPin?.lon,
        origin_query: originQuery,
        dest_lat: destPin?.lat,
        dest_lon: destPin?.lon,
        dest_query: destQuery,
        sort_by: sortBy,
        monsoon_mode: monsoonMode,
        night_mode: nightMode,
        accessible_only: accessibleOnly,
      });
      setPlanResult(res);
      if (res.origin?.lat && res.origin?.lon) {
        setOriginPin({ lat: res.origin.lat, lon: res.origin.lon, label: res.origin.label });
      }
      if (res.destination?.lat && res.destination?.lon) {
        setDestPin({ lat: res.destination.lat, lon: res.destination.lon, label: res.destination.label });
      }
    } catch (err: any) {
      setPlanResult({ found: false, message: err.message, options: [] });
    } finally {
      setPlanLoading(false);
    }
  };

  const handleUseGpsOrigin = () => {
    if (!navigator.geolocation) {
      setOriginQuery('Ernakulam Junction');
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        const { latitude, longitude } = pos.coords;
        setOriginPin({ lat: latitude, lon: longitude, label: 'My GPS Location' });
        setOriginQuery(`${latitude.toFixed(4)}, ${longitude.toFixed(4)}`);
        setFocusCoords({ lat: latitude, lon: longitude, zoom: 14 });
      },
      () => {
        // FR-010: transparent manual fallback if permission denied
        setOriginQuery('Aluva');
      }
    );
  };

  const handleMapPinClick = (lat: number, lon: number) => {
    if (pinMode === 'origin') {
      setOriginPin({ lat, lon, label: `${lat.toFixed(4)}, ${lon.toFixed(4)}` });
      setOriginQuery(`${lat.toFixed(4)}, ${lon.toFixed(4)}`);
    } else if (pinMode === 'dest') {
      setDestPin({ lat, lon, label: `${lat.toFixed(4)}, ${lon.toFixed(4)}` });
      setDestQuery(`${lat.toFixed(4)}, ${lon.toFixed(4)}`);
    }
    setPinMode(null);
  };

  const handleAuthSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthError(null);
    try {
      const res =
        authMode === 'login'
          ? await paathaApi.login(authEmail, authPassword)
          : await paathaApi.register(authName, authEmail, authPassword);
      setToken(res.access_token);
      setUser(res.user);
      localStorage.setItem('paatha_token', res.access_token);
      localStorage.setItem('paatha_user', JSON.stringify(res.user));
      setShowAuthModal(false);
    } catch (err: any) {
      setAuthError(err.message);
    }
  };

  const handleLogout = () => {
    setToken(null);
    setUser(null);
    localStorage.removeItem('paatha_token');
    localStorage.removeItem('paatha_user');
  };

  const handleSuggestCorrection = async () => {
    if (!selectedFacility || !correctionName.trim()) return;
    try {
      await paathaApi.suggestCorrection(
        selectedFacility.id,
        { name: correctionName.trim() },
        'Community correction submitted via PAATHA map',
        token
      );
      setCorrectionMsg('Suggestion saved as pending review (never auto-labelled verified).');
    } catch (err: any) {
      setCorrectionMsg(err.message);
    }
  };

  const handleAdminVerify = async (status: 'admin_verified' | 'operator_verified') => {
    if (!selectedFacility || !token) return;
    try {
      await paathaApi.verifyFacility(selectedFacility.id, status, token);
      setCorrectionMsg(`Marked ${status}.`);
      handleSelectFacility(selectedFacility);
    } catch (err: any) {
      setCorrectionMsg(err.message);
    }
  };

  const isAdminOrOp = user?.role === 'admin' || user?.role === 'operator_admin';

  return (
    <div className={`paatha-shell ${simpleMode ? 'simple-mode' : ''}`}>
      {/* Header Bar */}
      <header className="paatha-topbar">
        <div className="brand-lockup">
          <div className="brand-badge" aria-hidden="true">
            <Navigation size={20} />
          </div>
          <div>
            <div className="brand-title">
              <span>{t.brandName}</span>
              <span className="brand-ml">{t.brandMl}</span>
            </div>
            <div className="brand-tagline">{t.tagline}</div>
          </div>
        </div>

        <nav className="nav-tabs" aria-label="Primary workspaces">
          <button
            className={`nav-tab ${activeTab === 'planner' ? 'active' : ''}`}
            onClick={() => setActiveTab('planner')}
          >
            <Compass size={15} /> {t.tabPlanner}
          </button>
          <button
            className={`nav-tab ${activeTab === 'admin' ? 'active' : ''}`}
            onClick={() => setActiveTab('admin')}
          >
            <Database size={15} /> {t.tabAdmin}
          </button>
          <button
            className={`nav-tab ${activeTab === 'fleet' ? 'active' : ''}`}
            onClick={() => setActiveTab('fleet')}
          >
            <Truck size={15} /> {t.tabFleet}
          </button>
        </nav>

        <div className="topbar-actions">
          <button className="icon-pill" onClick={() => setShowSafetyModal(true)}>
            <Shield size={14} color="var(--accent)" /> {t.safetyTools}
          </button>
          <button className="icon-pill" onClick={() => setLang((l) => (l === 'en' ? 'ml' : 'en'))}>
            <Languages size={14} /> {lang === 'en' ? 'മലയാളം' : 'EN'}
          </button>
          <button
            className="icon-pill"
            onClick={() => setSimpleMode((s) => !s)}
            title="High contrast & larger controls (FR-123)"
          >
            <Eye size={14} /> {t.simpleMode}
          </button>
          <button
            className="icon-pill"
            onClick={() => setTheme((th) => (th === 'dark' ? 'light' : 'dark'))}
            aria-label="Toggle Light/Dark theme"
          >
            {theme === 'dark' ? <Sun size={14} /> : <Moon size={14} />}
          </button>
          <button className="icon-pill" onClick={() => setShowOnboarding(true)} title="Meet PAATU">
            <HelpCircle size={14} />
          </button>
          {user ? (
            <button className="icon-pill" onClick={handleLogout} title="Click to sign out">
              <UserCheck size={14} color="var(--accent)" /> {user.name} ({user.role})
            </button>
          ) : (
            <button className="btn-accent" style={{ padding: '7px 14px' }} onClick={() => setShowAuthModal(true)}>
              Sign In
            </button>
          )}
        </div>
      </header>

      {/* Main Content */}
      <main className="main-workspace">
        {activeTab === 'planner' && (
          <div className="map-first-layout">
            {/* Left Sidebar: Destination-First Multimodal Journey Planner */}
            <aside className="planner-sidebar">
              <form className="card" onSubmit={handlePlanJourney} style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <strong style={{ fontSize: 15 }}>{t.planJourney}</strong>
                  <PaatuMascot mood={planLoading ? 'searching' : 'guide'} size={36} />
                </div>

                <div>
                  <div style={{ display: 'flex', gap: 6 }}>
                    <input
                      className="input-field"
                      value={originQuery}
                      onChange={(e) => {
                        setOriginQuery(e.target.value);
                        setOriginPin(null);
                      }}
                      placeholder={t.originPlaceholder}
                    />
                    <button type="button" className="icon-pill" onClick={handleUseGpsOrigin} title="Use current GPS">
                      <Crosshair size={14} />
                    </button>
                    <button
                      type="button"
                      className="icon-pill"
                      style={pinMode === 'origin' ? { borderColor: 'var(--accent)' } : undefined}
                      onClick={() => setPinMode(pinMode === 'origin' ? null : 'origin')}
                      title="Click map to pin origin"
                    >
                      <MapPin size={14} />
                    </button>
                  </div>
                </div>

                <div>
                  <div style={{ display: 'flex', gap: 6 }}>
                    <input
                      className="input-field"
                      value={destQuery}
                      onChange={(e) => {
                        setDestQuery(e.target.value);
                        setDestPin(null);
                      }}
                      placeholder={t.destPlaceholder}
                    />
                    <button
                      type="button"
                      className="icon-pill"
                      style={pinMode === 'dest' ? { borderColor: 'var(--accent)' } : undefined}
                      onClick={() => setPinMode(pinMode === 'dest' ? null : 'dest')}
                      title="Click map to pin destination"
                    >
                      <MapPin size={14} />
                    </button>
                  </div>
                </div>

                {pinMode && (
                  <div style={{ fontSize: 12, color: 'var(--accent)', fontWeight: 600 }}>
                    Click anywhere on the Kerala map to set {pinMode} pin.
                  </div>
                )}

                <select className="select-field" value={sortBy} onChange={(e) => setSortBy(e.target.value)}>
                  <option value="recommended">{t.sortRecommended}</option>
                  <option value="fastest">{t.sortFastest}</option>
                  <option value="cheapest">{t.sortCheapest}</option>
                  <option value="fewest_transfers">{t.sortFewestTransfers}</option>
                  <option value="accessible">{t.sortAccessible}</option>
                </select>

                <div className="chip-row">
                  <button
                    type="button"
                    className={`filter-chip ${monsoonMode ? 'active' : ''}`}
                    onClick={() => setMonsoonMode((m) => !m)}
                  >
                    {t.monsoonMode}
                  </button>
                  <button
                    type="button"
                    className={`filter-chip ${nightMode ? 'active' : ''}`}
                    onClick={() => setNightMode((n) => !n)}
                  >
                    {t.nightMode}
                  </button>
                  <button
                    type="button"
                    className={`filter-chip ${accessibleOnly ? 'active' : ''}`}
                    onClick={() => setAccessibleOnly((a) => !a)}
                  >
                    {t.accessibleOnly}
                  </button>
                </div>

                <button type="submit" className="btn-accent" disabled={planLoading}>
                  <Navigation size={15} /> {planLoading ? 'Planning...' : t.planJourney}
                </button>
              </form>

              {/* Active Kerala Disruptions */}
              {disruptions.length > 0 && (
                <div className="card" style={{ borderColor: 'var(--warning)' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 6, color: 'var(--warning)', fontWeight: 700, fontSize: 12, marginBottom: 6 }}>
                    <AlertTriangle size={14} /> Active Verified Disruptions ({disruptions.length})
                  </div>
                  {disruptions.slice(0, 2).map((d) => (
                    <div key={d.id} style={{ fontSize: 12, marginBottom: 4 }}>
                      <strong>{d.title}</strong> ({d.affected_district || 'Kerala'}) — Source: {d.source}
                    </div>
                  ))}
                </div>
              )}

              {/* Planner Results */}
              {planResult && (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                  {!planResult.found ? (
                    <div className="card" style={{ textAlign: 'center' }}>
                      <PaatuMascot mood="thinking" size={56} label={planResult.message} />
                      {(planResult.alternatives || []).map((alt: any) => (
                        <div
                          key={alt.mode}
                          style={{
                            marginTop: 8,
                            padding: 8,
                            borderRadius: 10,
                            background: 'var(--bg-deep)',
                            fontSize: 12,
                            display: 'flex',
                            justifyContent: 'space-between',
                          }}
                        >
                          <span>{alt.label} ({alt.distance_km} km)</span>
                          <strong>~₹{alt.estimated_fare_inr} ({alt.fare_status})</strong>
                        </div>
                      ))}
                    </div>
                  ) : (
                    (planResult.options || []).map((opt: any) => (
                      <div key={opt.id} className="card" style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
                          <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                            {(opt.modes || []).map((m: string) => (
                              <ModeIcon key={m} mode={m} size={16} />
                            ))}
                            <strong style={{ fontSize: 13 }}>{opt.summary}</strong>
                          </div>
                          <span className="status-badge status-osm">{opt.data_confidence}</span>
                        </div>

                        <div style={{ display: 'flex', gap: 12, fontSize: 12, color: 'var(--text-secondary)' }}>
                          <span>{opt.total_duration_minutes} min</span>
                          <span>Walk {opt.total_walking_meters} m</span>
                          <span>{opt.transfers} transfer(s)</span>
                          <strong>
                            {opt.estimated_fare_inr != null
                              ? `~₹${opt.estimated_fare_inr} (${opt.fare_status})`
                              : 'Fare unavailable'}
                          </strong>
                        </div>

                        {opt.disruption_warning && (
                          <div style={{ fontSize: 11, color: 'var(--warning)' }}>⚠ {opt.disruption_warning}</div>
                        )}
                        {opt.last_service_warning && (
                          <div style={{ fontSize: 11, color: 'var(--warning)' }}>⏰ {opt.last_service_warning}</div>
                        )}

                        <div style={{ borderTop: '1px solid var(--border)', paddingTop: 6, display: 'flex', flexDirection: 'column', gap: 4 }}>
                          {(opt.legs || []).map((leg: any) => (
                            <div key={leg.step} style={{ fontSize: 12, display: 'flex', gap: 6, alignItems: 'flex-start' }}>
                              <ModeIcon mode={leg.mode} size={14} />
                              <span>{leg.instruction}</span>
                            </div>
                          ))}
                        </div>
                        <div style={{ fontSize: 10, color: 'var(--text-secondary)' }}>{opt.fare_disclaimer}</div>
                      </div>
                    ))
                  )}
                </div>
              )}

              {/* Honest Data Caveat */}
              <div style={{ fontSize: 11, color: 'var(--text-secondary)', padding: '4px 2px' }}>
                {t.osmDisclaimer}
              </div>
            </aside>

            {/* Right Interactive Leaflet Map Stage */}
            <section className="map-stage" aria-label="Kerala Transport Map">
              {/* Floating Search & Filters */}
              <div className="map-floating-bar">
                <div
                  className="card"
                  style={{
                    padding: '6px 10px',
                    display: 'flex',
                    alignItems: 'center',
                    gap: 8,
                    borderRadius: 999,
                    minWidth: 250,
                  }}
                >
                  <Search size={15} color="var(--accent)" />
                  <input
                    style={{
                      background: 'transparent',
                      border: 'none',
                      outline: 'none',
                      color: 'var(--text-main)',
                      fontSize: 13,
                      width: '100%',
                    }}
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    placeholder={t.searchFacilities}
                  />
                  {searchQuery && (
                    <button className="icon-pill" style={{ padding: '2px 6px' }} onClick={() => setSearchQuery('')}>
                      <X size={12} />
                    </button>
                  )}
                </div>

                <select
                  className="select-field"
                  style={{ width: 'auto', borderRadius: 999, background: 'var(--surface)' }}
                  value={selectedDistrict}
                  onChange={(e) => setSelectedDistrict(e.target.value)}
                  aria-label="Filter by Kerala district"
                >
                  <option value="">{t.allDistricts}</option>
                  {districts.map((d) => (
                    <option key={d.code} value={d.name}>
                      {d.name} ({d.facility_count})
                    </option>
                  ))}
                </select>

                <div className="chip-row">
                  {CATEGORIES.map((cat) => (
                    <button
                      key={cat}
                      className={`filter-chip ${selectedCategory === cat ? 'active' : ''}`}
                      onClick={() => setSelectedCategory(cat)}
                    >
                      {cat !== 'all' && <ModeIcon mode={cat} size={13} />}
                      {cat === 'all'
                        ? `All (${totalInBounds})`
                        : lang === 'ml'
                        ? CATEGORY_STYLE[cat]?.labelMl
                        : CATEGORY_STYLE[cat]?.label}
                    </button>
                  ))}
                </div>
              </div>

              <TransportMap
                facilities={facilities}
                districtsGeojson={districtsGeojson}
                selectedDistrict={selectedDistrict}
                selectedFacilityId={selectedFacility?.id}
                originPin={originPin}
                destPin={destPin}
                pinMode={pinMode}
                focusCoords={focusCoords}
                theme={theme}
                onViewportChange={setCurrentBbox}
                onSelectFacility={handleSelectFacility}
                onMapPinClick={handleMapPinClick}
              />

              {/* Loading / Error / Empty States featuring PAATU */}
              {mapLoading && (
                <div
                  className="card"
                  style={{
                    position: 'absolute',
                    left: 14,
                    bottom: 24,
                    zIndex: 460,
                    display: 'flex',
                    alignItems: 'center',
                    gap: 10,
                    padding: '8px 14px',
                  }}
                >
                  <PaatuMascot mood="searching" size={34} />
                  <span style={{ fontSize: 12, fontWeight: 600 }}>{t.loadingMap}</span>
                </div>
              )}

              {!mapLoading && mapError && (
                <div
                  className="card"
                  style={{
                    position: 'absolute',
                    left: 14,
                    bottom: 24,
                    zIndex: 460,
                    borderColor: 'var(--danger)',
                    display: 'flex',
                    alignItems: 'center',
                    gap: 10,
                  }}
                >
                  <PaatuMascot mood="alert" size={40} />
                  <div>
                    <div style={{ fontSize: 13, fontWeight: 700, color: 'var(--danger)' }}>{mapError}</div>
                    <button className="icon-pill" style={{ marginTop: 4 }} onClick={fetchMapFacilities}>
                      Retry
                    </button>
                  </div>
                </div>
              )}

              {!mapLoading && !mapError && facilities.length === 0 && (
                <div
                  className="card"
                  style={{
                    position: 'absolute',
                    left: '50%',
                    top: '50%',
                    transform: 'translate(-50%, -50%)',
                    zIndex: 460,
                    textAlign: 'center',
                    maxWidth: 320,
                  }}
                >
                  <PaatuMascot mood="thinking" size={62} />
                  <h4 style={{ margin: '8px 0 4px' }}>{t.emptySearchTitle}</h4>
                  <p style={{ margin: 0, fontSize: 12, color: 'var(--text-secondary)' }}>{t.emptySearchDesc}</p>
                </div>
              )}

              {/* Selected Facility Detail Drawer */}
              {selectedFacility && (
                <div className="facility-drawer">
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 10 }}>
                    <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
                      <div
                        style={{
                          width: 38,
                          height: 38,
                          borderRadius: 12,
                          background: CATEGORY_STYLE[selectedFacility.transport_category]?.bg || 'var(--primary)',
                          display: 'grid',
                          placeItems: 'center',
                        }}
                      >
                        <ModeIcon mode={selectedFacility.transport_category} size={20} />
                      </div>
                      <div>
                        <h3 style={{ margin: 0, fontSize: 16 }}>
                          {selectedFacility.name || 'Unnamed Transport Facility'}
                        </h3>
                        {selectedFacility.local_name && (
                          <div style={{ fontSize: 14, color: 'var(--accent)', fontWeight: 600 }}>
                            {selectedFacility.local_name}
                          </div>
                        )}
                      </div>
                    </div>
                    <button className="icon-pill" onClick={() => setSelectedFacility(null)}>
                      <X size={14} />
                    </button>
                  </div>

                  <div className="chip-row" style={{ marginTop: 10, marginBottom: 10 }}>
                    <span
                      className={`status-badge ${
                        selectedFacility.verification_status.includes('verified')
                          ? 'status-verified'
                          : 'status-osm'
                      }`}
                    >
                      {selectedFacility.verification_status === 'osm_imported'
                        ? 'OSM Imported (Not Official)'
                        : selectedFacility.verification_status.replace('_', ' ')}
                    </span>
                    <span className="status-badge status-warn">
                      Quality: {selectedFacility.data_quality_status} ({Math.round(selectedFacility.data_quality_score * 100)}%)
                    </span>
                  </div>

                  <div style={{ fontSize: 12, display: 'grid', gap: 4, color: 'var(--text-secondary)' }}>
                    <div>
                      <strong>Category / Type:</strong> {selectedFacility.transport_category} · {selectedFacility.facility_type}
                    </div>
                    <div>
                      <strong>District / City:</strong> {selectedFacility.district || 'Unknown'}
                      {selectedFacility.city ? `, ${selectedFacility.city}` : ''}
                    </div>
                    <div>
                      <strong>Operator / Network:</strong> {selectedFacility.operator || selectedFacility.network || 'Not specified in OSM'}
                    </div>
                    <div>
                      <strong>Wheelchair / Shelter:</strong>{' '}
                      {selectedFacility.accessibility_info?.wheelchair || 'unknown'} /{' '}
                      {selectedFacility.accessibility_info?.shelter || 'unknown'}
                    </div>
                    <div>
                      <strong>OSM Source ID:</strong> {selectedFacility.osm_type}/{selectedFacility.osm_id}
                    </div>
                    <div>
                      <strong>Attribution:</strong> {selectedFacility.source_attribution}
                    </div>
                  </div>

                  {/* Quick Set as Origin / Destination */}
                  <div style={{ display: 'flex', gap: 8, marginTop: 10 }}>
                    <button
                      className="btn-secondary"
                      style={{ flex: 1, fontSize: 12 }}
                      onClick={() => {
                        setOriginPin({
                          lat: selectedFacility.latitude,
                          lon: selectedFacility.longitude,
                          label: selectedFacility.name || selectedFacility.facility_type,
                        });
                        setOriginQuery(selectedFacility.name || `${selectedFacility.latitude.toFixed(4)}, ${selectedFacility.longitude.toFixed(4)}`);
                      }}
                    >
                      Set Origin
                    </button>
                    <button
                      className="btn-accent"
                      style={{ flex: 1, fontSize: 12, padding: '8px 12px' }}
                      onClick={() => {
                        setDestPin({
                          lat: selectedFacility.latitude,
                          lon: selectedFacility.longitude,
                          label: selectedFacility.name || selectedFacility.facility_type,
                        });
                        setDestQuery(selectedFacility.name || `${selectedFacility.latitude.toFixed(4)}, ${selectedFacility.longitude.toFixed(4)}`);
                      }}
                    >
                      Set Destination
                    </button>
                  </div>

                  {/* Nearby Facilities */}
                  {nearbyList.length > 0 && (
                    <div style={{ marginTop: 12, borderTop: '1px solid var(--border)', paddingTop: 10 }}>
                      <strong style={{ fontSize: 12 }}>Nearby Transfer Facilities (≤1.5 km)</strong>
                      <div style={{ display: 'flex', flexDirection: 'column', gap: 4, marginTop: 6 }}>
                        {nearbyList.map((n) => (
                          <button
                            key={n.id}
                            className="btn-secondary"
                            style={{ justifyContent: 'space-between', padding: '6px 10px', fontSize: 12 }}
                            onClick={() => handleSelectFacility(n)}
                          >
                            <span style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                              <ModeIcon mode={n.transport_category} size={13} />
                              {n.name || n.facility_type}
                            </span>
                            <span>{Math.round(n.distance_meters)} m</span>
                          </button>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Suggest Correction / Admin Verify */}
                  <div style={{ marginTop: 12, borderTop: '1px solid var(--border)', paddingTop: 10 }}>
                    <strong style={{ fontSize: 12 }}>Suggest Name Correction (BR-010)</strong>
                    <div style={{ display: 'flex', gap: 6, marginTop: 6 }}>
                      <input
                        className="input-field"
                        value={correctionName}
                        onChange={(e) => setCorrectionName(e.target.value)}
                        placeholder="Corrected stop name"
                      />
                      <button className="btn-secondary" onClick={handleSuggestCorrection}>
                        Suggest
                      </button>
                    </div>
                    {isAdminOrOp && (
                      <div style={{ display: 'flex', gap: 6, marginTop: 8 }}>
                        <button
                          className="btn-accent"
                          style={{ padding: '6px 10px', fontSize: 11 }}
                          onClick={() => handleAdminVerify('admin_verified')}
                        >
                          Mark Admin Verified
                        </button>
                        <button
                          className="btn-secondary"
                          style={{ padding: '6px 10px', fontSize: 11 }}
                          onClick={() => handleAdminVerify('operator_verified')}
                        >
                          Operator Verified
                        </button>
                      </div>
                    )}
                    {correctionMsg && (
                      <div style={{ fontSize: 11, color: 'var(--accent)', marginTop: 6 }}>{correctionMsg}</div>
                    )}
                  </div>
                </div>
              )}
            </section>
          </div>
        )}

        {activeTab === 'admin' && (
          <AdminDashboard
            token={token}
            userRole={user?.role || null}
            districts={districts}
            onOpenAuth={() => setShowAuthModal(true)}
            onDataChanged={fetchMapFacilities}
          />
        )}

        {activeTab === 'fleet' && (
          <OperatorPortal
            token={token}
            userRole={user?.role || null}
            onOpenAuth={() => setShowAuthModal(true)}
          />
        )}
      </main>

      {/* Onboarding / Help Modal with PAATU */}
      {showOnboarding && (
        <div className="modal-backdrop" onClick={() => {
          localStorage.setItem('paatha_seen_onboarding', '1');
          setShowOnboarding(false);
        }}>
          <div className="modal-panel" style={{ textAlign: 'center' }} onClick={(e) => e.stopPropagation()}>
            <PaatuMascot mood="happy" size={110} />
            <h2 style={{ marginTop: 10, marginBottom: 8 }}>{t.onboardingTitle}</h2>
            <p style={{ color: 'var(--text-secondary)', fontSize: 14, lineHeight: 1.55 }}>{t.onboardingDesc}</p>
            <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginBottom: 16 }}>
              Data provenance is always transparent: OpenStreetMap infrastructure is labelled <em>OSM Imported</em> until verified by operators/admins, and fares without partner feeds are shown as estimates.
            </div>
            <button
              className="btn-accent"
              onClick={() => {
                localStorage.setItem('paatha_seen_onboarding', '1');
                setShowOnboarding(false);
              }}
            >
              {t.getStarted}
            </button>
          </div>
        </div>
      )}

      {/* Auth Sign-In / Registration Modal */}
      {showAuthModal && (
        <div className="modal-backdrop" onClick={() => setShowAuthModal(false)}>
          <form className="modal-panel" onSubmit={handleAuthSubmit} onClick={(e) => e.stopPropagation()}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                <PaatuMascot mood="guide" size={44} />
                <h3 style={{ margin: 0 }}>{authMode === 'login' ? 'Sign In to PAATHA' : 'Create PAATHA Account'}</h3>
              </div>
              <button type="button" className="icon-pill" onClick={() => setShowAuthModal(false)}>
                <X size={14} />
              </button>
            </div>

            {authMode === 'register' && (
              <input
                className="input-field"
                style={{ marginBottom: 10 }}
                placeholder="Full Name"
                value={authName}
                onChange={(e) => setAuthName(e.target.value)}
                required
              />
            )}
            <input
              className="input-field"
              style={{ marginBottom: 10 }}
              type="email"
              placeholder="Email"
              value={authEmail}
              onChange={(e) => setAuthEmail(e.target.value)}
              required
            />
            <input
              className="input-field"
              style={{ marginBottom: 10 }}
              type="password"
              placeholder="Password"
              value={authPassword}
              onChange={(e) => setAuthPassword(e.target.value)}
              required
            />
            {authError && <div style={{ color: 'var(--danger)', fontSize: 12, marginBottom: 10 }}>{authError}</div>}

            <div style={{ fontSize: 11, color: 'var(--text-secondary)', marginBottom: 12 }}>
              Local demo credentials pre-filled for admin evaluation (`admin@paatha.org` / `ChangeMeAdmin123!`).
            </div>

            <div style={{ display: 'flex', gap: 8, justifyContent: 'space-between' }}>
              <button
                type="button"
                className="btn-secondary"
                onClick={() => setAuthMode((m) => (m === 'login' ? 'register' : 'login'))}
              >
                {authMode === 'login' ? 'Need passenger account?' : 'Have an account?'}
              </button>
              <button className="btn-accent" type="submit">
                {authMode === 'login' ? 'Sign In' : 'Register'}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Safety, SMS & Ticket Wallet Modal */}
      {showSafetyModal && (
        <SafetyAndExtrasModal
          token={token}
          onClose={() => setShowSafetyModal(false)}
          onOpenAuth={() => {
            setShowSafetyModal(false);
            setShowAuthModal(true);
          }}
        />
      )}
    </div>
  );
}

export default App;
