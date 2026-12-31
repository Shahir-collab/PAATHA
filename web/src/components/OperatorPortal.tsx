import React, { useEffect, useState } from 'react';
import { AlertOctagon, Bus, CheckCircle, FileSpreadsheet, ShieldAlert, Wrench } from 'lucide-react';
import { paathaApi } from '../services/api';
import { PaatuMascot } from './PaatuMascot';

interface OperatorPortalProps {
  token: string | null;
  userRole: string | null;
  onOpenAuth: () => void;
}

const SAMPLE_CSV = `name,origin,destination,mode,via_text,distance_km,base_fare_inr
Kochi Water Metro Vyttila - Kakkanad,Vyttila Hub,Kakkanad Jetty,ferry,Chambakkara Canal,8.2,30
KSRTC Swift Ernakulam - Thrissur,Ernakulam,Thrissur,bus,Angamaly - Chalakudy,74.5,115`;

export const OperatorPortal: React.FC<OperatorPortalProps> = ({ token, userRole, onOpenAuth }) => {
  const [analytics, setAnalytics] = useState<any>(null);
  const [operators, setOperators] = useState<any[]>([]);
  const [disruptions, setDisruptions] = useState<any[]>([]);
  const [vehicles, setVehicles] = useState<any[]>([]);
  const [vehRegVerify, setVehRegVerify] = useState('');
  const [vehVerifyResult, setVehVerifyResult] = useState<any>(null);

  // Disruption form
  const [alertType, setAlertType] = useState('flood');
  const [alertTitle, setAlertTitle] = useState('');
  const [alertDistrict, setAlertDistrict] = useState('Ernakulam');
  const [alertSource, setAlertSource] = useState('KSDMA / District Control Room');
  const [alertDesc, setAlertDesc] = useState('');

  // Bulk CSV form
  const [csvText, setCsvText] = useState(SAMPLE_CSV);
  const [csvResult, setCsvResult] = useState<any>(null);

  // Vehicle registration form
  const [newReg, setNewReg] = useState('');
  const [newVType, setNewVType] = useState('SWIFT');
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  const canManageFleet =
    userRole === 'admin' || userRole === 'operator_admin' || userRole === 'fleet_manager';

  const loadData = async () => {
    try {
      const [an, ops, dis] = await Promise.all([
        paathaApi.getFleetAnalytics(),
        paathaApi.getOperators(),
        paathaApi.getDisruptions(),
      ]);
      setAnalytics(an);
      setOperators(ops.items || []);
      setDisruptions(dis.items || []);
      if (token && canManageFleet) {
        const vehs = await paathaApi.getVehicles(token);
        setVehicles(vehs.items || []);
      }
    } catch {
      // handled cleanly via empty states
    }
  };

  useEffect(() => {
    loadData();
  }, [token, userRole]);

  const handlePublishDisruption = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!token) return onOpenAuth();
    try {
      await paathaApi.publishDisruption(
        {
          alert_type: alertType,
          title: alertTitle,
          description: alertDesc || alertTitle,
          affected_district: alertDistrict,
          source: alertSource,
          severity: 'high',
          expires_in_hours: 24,
        },
        token
      );
      setStatusMsg('Verified disruption alert published with source and 24h expiry.');
      setAlertTitle('');
      setAlertDesc('');
      loadData();
    } catch (err: any) {
      setStatusMsg(`Error: ${err.message}`);
    }
  };

  const handleBulkValidate = async (dryRun: boolean) => {
    if (!token) return onOpenAuth();
    try {
      const res = await paathaApi.bulkImportRoutes(csvText, dryRun, token);
      setCsvResult(res);
      if (res.accepted && !dryRun) {
        setStatusMsg(`Published ${res.published_count} routes from validated CSV.`);
      }
    } catch (err: any) {
      setStatusMsg(`CSV Error: ${err.message}`);
    }
  };

  const handleRegisterVehicle = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!token) return onOpenAuth();
    try {
      await paathaApi.registerVehicle(
        { registration_number: newReg, vehicle_type: newVType, mode: 'bus', capacity: 45 },
        token
      );
      setNewReg('');
      setStatusMsg('Vehicle registered with QR verification token.');
      loadData();
    } catch (err: any) {
      setStatusMsg(`Error: ${err.message}`);
    }
  };

  const handleVerifyVehicle = async () => {
    if (!vehRegVerify.trim()) return;
    const res = await paathaApi.verifyVehicle(vehRegVerify.trim());
    setVehVerifyResult(res);
  };

  return (
    <div className="dashboard-scroll">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16, flexWrap: 'wrap', gap: 12 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <PaatuMascot mood="happy" size={50} />
          <div>
            <h2 style={{ margin: 0, fontSize: 22 }}>Operator, Fleet & Disruption Control Portal</h2>
            <div style={{ fontSize: 13, color: 'var(--text-secondary)' }}>
              KSRTC / KMRL / Private Bus Fleet Registry, Verified Disruptions, CSV Bulk Importer & Analytics
            </div>
          </div>
        </div>
        {!canManageFleet && (
          <button className="btn-accent" onClick={onOpenAuth}>
            Sign In as Operator / Fleet Manager
          </button>
        )}
      </div>

      {statusMsg && (
        <div className="card" style={{ marginBottom: 14, borderColor: 'var(--accent)' }}>
          {statusMsg}
        </div>
      )}

      {/* Fleet KPIs */}
      <div className="kpi-grid">
        <div className="kpi-card">
          <div className="kpi-label">Registered Operators</div>
          <div className="kpi-value">{operators.length}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Registered Fleet Vehicles</div>
          <div className="kpi-value">{analytics?.fleet?.total_vehicles ?? 0}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Active Disruption Alerts</div>
          <div className="kpi-value" style={{ color: 'var(--warning)' }}>{disruptions.length}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Open Fleet Incidents</div>
          <div className="kpi-value">{analytics?.fleet?.open_incidents ?? 0}</div>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))', gap: 16, marginBottom: 18 }}>
        {/* Disruption Publisher */}
        <form className="card" onSubmit={handlePublishDisruption} style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <AlertOctagon size={18} color="var(--warning)" />
            <h3 style={{ margin: 0 }}>Publish Verified Kerala Disruption (FR-110)</h3>
          </div>
          <div style={{ display: 'flex', gap: 8 }}>
            <select className="select-field" value={alertType} onChange={(e) => setAlertType(e.target.value)}>
              <option value="flood">Flood / Waterlogging</option>
              <option value="landslide">Landslide</option>
              <option value="ghat_closure">Ghat Road Closure</option>
              <option value="hartal">Hartal / Strike</option>
              <option value="festival_diversion">Festival Diversion</option>
              <option value="weather_warning">IMD Weather Warning</option>
            </select>
            <input
              className="input-field"
              value={alertDistrict}
              onChange={(e) => setAlertDistrict(e.target.value)}
              placeholder="District"
            />
          </div>
          <input
            className="input-field"
            required
            value={alertTitle}
            onChange={(e) => setAlertTitle(e.target.value)}
            placeholder="Title (e.g., Thamarassery Ghat single-lane diversion)"
          />
          <input
            className="input-field"
            required
            value={alertSource}
            onChange={(e) => setAlertSource(e.target.value)}
            placeholder="Issuing source (required by BR-011)"
          />
          <button className="btn-accent" type="submit" disabled={!canManageFleet}>
            Publish Alert (24h Expiry)
          </button>
        </form>

        {/* Vehicle QR / Reg Verification + Registration */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <Bus size={18} color="var(--accent)" />
            <h3 style={{ margin: 0 }}>Vehicle Registry & QR Check (FR-080, FR-118)</h3>
          </div>
          <div style={{ display: 'flex', gap: 8 }}>
            <input
              className="input-field"
              value={vehRegVerify}
              onChange={(e) => setVehRegVerify(e.target.value)}
              placeholder="Verify Reg / QR (e.g. KL-15-A-1001)"
            />
            <button className="btn-secondary" type="button" onClick={handleVerifyVehicle}>
              Verify
            </button>
          </div>
          {vehVerifyResult && (
            <div style={{ fontSize: 12, padding: 8, borderRadius: 10, background: 'var(--bg-deep)' }}>
              {vehVerifyResult.verified ? (
                <span style={{ color: 'var(--success)' }}>
                  <CheckCircle size={13} /> Verified: {vehVerifyResult.registration_number} ({vehVerifyResult.vehicle_type})
                </span>
              ) : (
                <span style={{ color: 'var(--warning)' }}>{vehVerifyResult.message}</span>
              )}
            </div>
          )}

          {canManageFleet && (
            <form onSubmit={handleRegisterVehicle} style={{ display: 'flex', gap: 8, marginTop: 4 }}>
              <input
                className="input-field"
                required
                value={newReg}
                onChange={(e) => setNewReg(e.target.value)}
                placeholder="New Reg (KL-15-A-9001)"
              />
              <select className="select-field" style={{ maxWidth: 140 }} value={newVType} onChange={(e) => setNewVType(e.target.value)}>
                <option value="SWIFT">SWIFT</option>
                <option value="SUPER_FAST">SUPER FAST</option>
                <option value="LOW_FLOOR_AC">LOW FLOOR AC</option>
                <option value="ORDINARY">ORDINARY</option>
              </select>
              <button className="btn-accent" type="submit">Add</button>
            </form>
          )}
        </div>
      </div>

      {/* Bulk CSV Validator */}
      {canManageFleet && (
        <div className="card" style={{ marginBottom: 18 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 10 }}>
            <FileSpreadsheet size={18} color="var(--accent)" />
            <h3 style={{ margin: 0 }}>Operator Bulk CSV Route Importer with Pre-Publish Validation (FR-138, AC-18)</h3>
          </div>
          <textarea
            className="input-field"
            rows={4}
            value={csvText}
            onChange={(e) => setCsvText(e.target.value)}
            style={{ fontFamily: 'monospace', marginBottom: 10 }}
          />
          <div style={{ display: 'flex', gap: 8 }}>
            <button className="btn-secondary" onClick={() => handleBulkValidate(true)}>
              Validate Only (Dry Run)
            </button>
            <button className="btn-accent" onClick={() => handleBulkValidate(false)}>
              Validate & Publish Routes
            </button>
          </div>
          {csvResult && (
            <pre style={{ fontSize: 12, marginTop: 10, padding: 10, borderRadius: 10, background: 'var(--bg-deep)', overflowX: 'auto' }}>
              {JSON.stringify(csvResult, null, 2)}
            </pre>
          )}
        </div>
      )}

      {/* KSRTC District Performance Table from user's data/ */}
      <div className="card" style={{ overflowX: 'auto' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 10 }}>
          <Wrench size={18} color="var(--accent)" />
          <h3 style={{ margin: 0 }}>KSRTC District-Wise Operational Baseline (Local Dataset)</h3>
        </div>
        <table className="data-table">
          <thead>
            <tr>
              <th>District</th>
              <th>KSRTC Zone</th>
              <th>Buses in Service</th>
              <th>Schedules</th>
              <th>Effective KM (Lakh)</th>
              <th>Passengers (Lakh)</th>
            </tr>
          </thead>
          <tbody>
            {(analytics?.ksrtc_district_performance || []).map((row: any) => (
              <tr key={row.district}>
                <td><strong>{row.district}</strong></td>
                <td>{row.ksrtc_zone}</td>
                <td>{row.buses_in_service}</td>
                <td>{row.schedules}</td>
                <td>{row.effective_km_lakh}</td>
                <td>{row.passengers_lakh}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
