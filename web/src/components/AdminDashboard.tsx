import React, { useEffect, useState } from 'react';
import {
  CheckCircle2,
  Database,
  Download,
  RefreshCw,
  RotateCcw,
  ShieldCheck,
  AlertTriangle,
  CopyCheck,
} from 'lucide-react';
import { DistrictInfo, ImportJob, paathaApi } from '../services/api';
import { PaatuMascot } from './PaatuMascot';

interface AdminDashboardProps {
  token: string | null;
  userRole: string | null;
  districts: DistrictInfo[];
  onOpenAuth: () => void;
  onDataChanged: () => void;
}

const ALL_CATEGORIES = ['bus', 'railway', 'metro', 'ferry', 'airport', 'taxi', 'parking_interchange'];

export const AdminDashboard: React.FC<AdminDashboardProps> = ({
  token,
  userRole,
  districts,
  onOpenAuth,
  onDataChanged,
}) => {
  const [stats, setStats] = useState<any>(null);
  const [coverage, setCoverage] = useState<any>(null);
  const [history, setHistory] = useState<ImportJob[]>([]);
  const [duplicates, setDuplicates] = useState<any[]>([]);
  const [auditLogs, setAuditLogs] = useState<any[]>([]);
  const [selectedDistrict, setSelectedDistrict] = useState<string>('Ernakulam');
  const [selectedCategories, setSelectedCategories] = useState<string[]>(ALL_CATEGORIES);
  const [busyMsg, setBusyMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  const isAdminOrOperator = userRole === 'admin' || userRole === 'operator_admin';

  const loadAll = async () => {
    setLoading(true);
    try {
      const [st, cov] = await Promise.all([paathaApi.getStatistics(), paathaApi.getCoverage()]);
      setStats(st);
      setCoverage(cov);
      if (token && isAdminOrOperator) {
        const [hist, dups] = await Promise.all([
          paathaApi.getImportHistory(token),
          paathaApi.getDuplicates(token),
        ]);
        setHistory(hist.items || []);
        setDuplicates(dups.items || []);
        if (userRole === 'admin') {
          const logs = await paathaApi.getAuditLogs(token);
          setAuditLogs(logs.items || []);
        }
      }
    } catch (err: any) {
      setErrorMsg(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, [token, userRole]);

  // Auto-poll import history while any job is running/queued
  useEffect(() => {
    if (!token || !isAdminOrOperator) return;
    const hasRunning = history.some((j) => j.status === 'running' || j.status === 'queued');
    if (!hasRunning) return;
    const timer = setInterval(loadAll, 3500);
    return () => clearInterval(timer);
  }, [history, token, isAdminOrOperator]);

  const toggleCategory = (cat: string) => {
    setSelectedCategories((prev) =>
      prev.includes(cat) ? (prev.length > 1 ? prev.filter((c) => c !== cat) : prev) : [...prev, cat]
    );
  };

  const handleImport = async (scope: 'kerala' | 'district') => {
    if (!token) {
      onOpenAuth();
      return;
    }
    setErrorMsg(null);
    setBusyMsg(
      scope === 'kerala'
        ? 'Queued Kerala-wide Overpass extraction in background...'
        : `Queued Overpass extraction for ${selectedDistrict} district...`
    );
    try {
      await paathaApi.triggerOsmImport(
        {
          scope,
          district: scope === 'district' ? selectedDistrict : undefined,
          categories: selectedCategories,
          run_async: true,
        },
        token
      );
      await loadAll();
      onDataChanged();
    } catch (err: any) {
      setErrorMsg(err.message);
      setBusyMsg(null);
    }
  };

  const handleLocalGtfsImport = async () => {
    if (!token) {
      onOpenAuth();
      return;
    }
    setBusyMsg('Importing KMRL, KochiTransport & KSRTC local seed datasets...');
    setErrorMsg(null);
    try {
      await paathaApi.importLocalDatasets(token);
      setBusyMsg('Local GTFS & KSRTC datasets imported successfully.');
      await loadAll();
      onDataChanged();
    } catch (err: any) {
      setErrorMsg(err.message);
      setBusyMsg(null);
    }
  };

  const handleResolveDup = async (id: string, action: 'confirm_duplicate' | 'mark_distinct') => {
    if (!token) return;
    try {
      await paathaApi.resolveDuplicate(id, action, token);
      await loadAll();
      onDataChanged();
    } catch (err: any) {
      setErrorMsg(err.message);
    }
  };

  const handleRetryJob = async (jobId: string) => {
    if (!token) return;
    try {
      await paathaApi.retryImport(jobId, token);
      await loadAll();
    } catch (err: any) {
      setErrorMsg(err.message);
    }
  };

  const byCat = stats?.by_category || {};
  const byFtype = stats?.by_facility_type || {};
  const byVerif = stats?.by_verification_status || {};

  return (
    <div className="dashboard-scroll">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 18, flexWrap: 'wrap', gap: 12 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <PaatuMascot mood={loading ? 'searching' : 'guide'} size={52} />
          <div>
            <h2 style={{ margin: 0, fontSize: 22 }}>Transport Infrastructure & OSM Import Console</h2>
            <div style={{ fontSize: 13, color: 'var(--text-secondary)' }}>
              OpenStreetMap Overpass Ingestion, Kerala 14-District Coverage, Deduplication & Data Quality Monitoring
            </div>
          </div>
        </div>
        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          <a className="btn-secondary" href={paathaApi.exportUrl('geojson', selectedDistrict)} target="_blank" rel="noreferrer">
            <Download size={14} /> Export {selectedDistrict} GeoJSON
          </a>
          <a className="btn-secondary" href={paathaApi.exportUrl('csv')} target="_blank" rel="noreferrer">
            <Download size={14} /> Export All CSV
          </a>
          <button className="btn-secondary" onClick={loadAll}>
            <RefreshCw size={14} /> Refresh
          </button>
        </div>
      </div>

      {!isAdminOrOperator && (
        <div className="card" style={{ marginBottom: 16, borderColor: 'var(--border-strong)', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 12, flexWrap: 'wrap' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <ShieldCheck size={22} color="var(--accent)" />
            <div>
              <strong>Admin / Operator Sign-In Required for Import & Verification Controls</strong>
              <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                Public statistics and GeoJSON exports remain viewable; protected ingestion endpoints enforce JWT RBAC.
              </div>
            </div>
          </div>
          <button className="btn-accent" onClick={onOpenAuth}>
            Sign In as Admin / Operator
          </button>
        </div>
      )}

      {busyMsg && (
        <div className="card" style={{ marginBottom: 14, borderColor: 'var(--accent)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <span style={{ fontSize: 13 }}>{busyMsg}</span>
          <button className="icon-pill" onClick={() => setBusyMsg(null)}>Dismiss</button>
        </div>
      )}
      {errorMsg && (
        <div className="card" style={{ marginBottom: 14, borderColor: 'var(--danger)', color: 'var(--danger)' }}>
          {errorMsg}
        </div>
      )}

      {/* KPI Metrics */}
      <div className="kpi-grid">
        <div className="kpi-card">
          <div className="kpi-label">Total Facilities</div>
          <div className="kpi-value">{stats?.total_facilities ?? '—'}</div>
          <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>Latest: {stats?.latest_import_status || '—'}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Bus Stops & Stations</div>
          <div className="kpi-value">{byCat.bus ?? 0}</div>
          <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>Stations: {byFtype.bus_station ?? 0}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Railway / Metro</div>
          <div className="kpi-value">
            {(byCat.railway ?? 0)} / {(byCat.metro ?? 0)}
          </div>
          <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>Stations, halts & entrances</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Ferry / Airport / Taxi</div>
          <div className="kpi-value">
            {(byCat.ferry ?? 0)} / {(byCat.airport ?? 0)} / {(byCat.taxi ?? 0)}
          </div>
          <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>Multimodal interchanges: {byCat.parking_interchange ?? 0}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Flagged Duplicates</div>
          <div className="kpi-value" style={{ color: 'var(--warning)' }}>{stats?.flagged_duplicates_count ?? 0}</div>
          <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>Pending human review</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Incomplete / Verified</div>
          <div className="kpi-value">
            {stats?.incomplete_records_count ?? 0} / {(byVerif.admin_verified ?? 0) + (byVerif.operator_verified ?? 0)}
          </div>
          <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>OSM imported: {byVerif.osm_imported ?? 0}</div>
        </div>
      </div>

      {/* Import Controls */}
      {isAdminOrOperator && (
        <div className="card" style={{ marginBottom: 18 }}>
          <h3 style={{ marginTop: 0, marginBottom: 10 }}>Non-Blocking Overpass & Dataset Import Controls</h3>
          <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', alignItems: 'center', marginBottom: 12 }}>
            <select
              className="select-field"
              style={{ maxWidth: 260 }}
              value={selectedDistrict}
              onChange={(e) => setSelectedDistrict(e.target.value)}
            >
              {districts.map((d) => (
                <option key={d.code} value={d.name}>
                  {d.name} ({d.name_ml}) — {d.facility_count}
                </option>
              ))}
            </select>

            <button className="btn-accent" onClick={() => handleImport('district')}>
              <Database size={15} /> Import {selectedDistrict} (Overpass)
            </button>
            <button className="btn-secondary" onClick={() => handleImport('kerala')}>
              <Database size={15} /> Import All Kerala (14 Districts)
            </button>
            <button className="btn-secondary" onClick={handleLocalGtfsImport}>
              <CheckCircle2 size={15} /> Import Local GTFS / KSRTC Seeds
            </button>
          </div>
          <div className="chip-row">
            {ALL_CATEGORIES.map((cat) => (
              <button
                key={cat}
                className={`filter-chip ${selectedCategories.includes(cat) ? 'active' : ''}`}
                onClick={() => toggleCategory(cat)}
              >
                {cat}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* District Coverage Matrix */}
      <div className="card" style={{ marginBottom: 18, overflowX: 'auto' }}>
        <h3 style={{ marginTop: 0 }}>Kerala 14-District Infrastructure Coverage</h3>
        <table className="data-table">
          <thead>
            <tr>
              <th>District</th>
              <th>Zone</th>
              <th>Total</th>
              <th>Bus</th>
              <th>Railway</th>
              <th>Metro</th>
              <th>Ferry</th>
              <th>Airport</th>
              <th>Taxi</th>
              <th>Interchange</th>
            </tr>
          </thead>
          <tbody>
            {(coverage?.districts || []).map((row: any) => (
              <tr key={row.code}>
                <td>
                  <strong>{row.district}</strong>
                  <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>{row.district_ml}</div>
                </td>
                <td>{row.zone}</td>
                <td><strong>{row.total}</strong></td>
                <td>{row.categories.bus}</td>
                <td>{row.categories.railway}</td>
                <td>{row.categories.metro}</td>
                <td>{row.categories.ferry}</td>
                <td>{row.categories.airport}</td>
                <td>{row.categories.taxi}</td>
                <td>{row.categories.parking_interchange}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Import History */}
      {isAdminOrOperator && (
        <div className="card" style={{ marginBottom: 18, overflowX: 'auto' }}>
          <h3 style={{ marginTop: 0 }}>OSM Import History</h3>
          {history.length === 0 ? (
            <div style={{ color: 'var(--text-secondary)', fontSize: 13 }}>No import jobs logged yet.</div>
          ) : (
            <table className="data-table">
              <thead>
                <tr>
                  <th>Scope</th>
                  <th>Status</th>
                  <th>Fetched</th>
                  <th>Inserted / Updated</th>
                  <th>Duplicates Flagged</th>
                  <th>Incomplete</th>
                  <th>Started</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {history.map((job) => (
                  <tr key={job.id}>
                    <td>
                      {job.scope} {job.district ? `(${job.district})` : ''}
                    </td>
                    <td>
                      <span
                        className={`status-badge ${
                          job.status === 'completed'
                            ? 'status-verified'
                            : job.status === 'failed'
                            ? 'status-danger'
                            : 'status-warn'
                        }`}
                      >
                        {job.status}
                      </span>
                    </td>
                    <td>{job.total_fetched}</td>
                    <td>
                      {job.inserted_count} / {job.updated_count}
                    </td>
                    <td>{job.duplicate_flagged_count}</td>
                    <td>{job.incomplete_count}</td>
                    <td>{new Date(job.started_at).toLocaleString()}</td>
                    <td>
                      {(job.status === 'failed' || job.status === 'partial_failed') && (
                        <button className="icon-pill" onClick={() => handleRetryJob(job.id)}>
                          <RotateCcw size={12} /> Retry
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}

      {/* Flagged Duplicate Review Queue */}
      {isAdminOrOperator && (
        <div className="card" style={{ marginBottom: 18, overflowX: 'auto' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 10 }}>
            <CopyCheck size={18} color="var(--warning)" />
            <h3 style={{ margin: 0 }}>Flagged Geographical Duplicate Review Queue ({duplicates.length} shown)</h3>
          </div>
          {duplicates.length === 0 ? (
            <div style={{ color: 'var(--text-secondary)', fontSize: 13 }}>
              No flagged geographical duplicate candidates pending review.
            </div>
          ) : (
            <table className="data-table">
              <thead>
                <tr>
                  <th>Incoming Facility</th>
                  <th>Category / Type</th>
                  <th>District</th>
                  <th>Potential Match</th>
                  <th>Resolution</th>
                </tr>
              </thead>
              <tbody>
                {duplicates.slice(0, 20).map((d) => (
                  <tr key={d.id}>
                    <td>
                      <strong>{d.name || 'Unnamed'}</strong>
                      <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>
                        {d.osm_type}/{d.osm_id}
                      </div>
                    </td>
                    <td>
                      {d.transport_category} · {d.facility_type}
                    </td>
                    <td>{d.district}</td>
                    <td>
                      {d.candidate_target ? (
                        <>
                          <strong>{d.candidate_target.name || 'Unnamed'}</strong>
                          <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>
                            {d.candidate_target.osm_type}/{d.candidate_target.osm_id} ({d.candidate_target.facility_type})
                          </div>
                        </>
                      ) : (
                        '—'
                      )}
                    </td>
                    <td>
                      <div style={{ display: 'flex', gap: 6 }}>
                        <button
                          className="icon-pill"
                          onClick={() => handleResolveDup(d.id, 'mark_distinct')}
                        >
                          Keep Distinct
                        </button>
                        <button
                          className="icon-pill"
                          style={{ borderColor: 'var(--warning)' }}
                          onClick={() => handleResolveDup(d.id, 'confirm_duplicate')}
                        >
                          <AlertTriangle size={12} /> Archive Duplicate
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}

      {/* Audit Log Trail */}
      {userRole === 'admin' && auditLogs.length > 0 && (
        <div className="card" style={{ overflowX: 'auto' }}>
          <h3 style={{ marginTop: 0 }}>System Audit Trail (FR-105)</h3>
          <table className="data-table">
            <thead>
              <tr>
                <th>Time</th>
                <th>Role</th>
                <th>Action</th>
                <th>Resource</th>
                <th>Details</th>
              </tr>
            </thead>
            <tbody>
              {auditLogs.slice(0, 15).map((a) => (
                <tr key={a.id}>
                  <td>{new Date(a.created_at).toLocaleString()}</td>
                  <td>{a.actor_role}</td>
                  <td><code>{a.action}</code></td>
                  <td>{a.resource_type}</td>
                  <td style={{ fontSize: 11, color: 'var(--text-secondary)' }}>{JSON.stringify(a.details)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
