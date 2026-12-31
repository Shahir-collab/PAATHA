export interface TransportFacility {
  id: string;
  osm_type: string;
  osm_id: number;
  name: string | null;
  local_name: string | null;
  alt_name: string | null;
  transport_category: string;
  facility_type: string;
  latitude: number;
  longitude: number;
  address: string | null;
  district: string | null;
  city: string | null;
  operator: string | null;
  network: string | null;
  accessibility_info: Record<string, any>;
  stop_code: string | null;
  source: string;
  source_attribution: string;
  verification_status: string;
  data_quality_status: string;
  data_quality_score: number;
  quality_issues: string[];
  is_within_kerala: boolean;
  duplicate_review_status: string;
  last_osm_update_timestamp: string | null;
  last_imported_timestamp: string | null;
  osm_tags?: Record<string, any>;
  relationships?: Array<{
    id: string;
    parent_facility_id: string;
    child_facility_id: string;
    relationship_type: string;
    source: string;
  }>;
}

export interface DistrictInfo {
  code: string;
  name: string;
  name_ml: string;
  zone: string;
  osm_relation_id: number;
  overpass_area_id: number;
  bbox: [number, number, number, number] | null;
  centroid: [number, number] | null;
  facility_count: number;
}

export interface ImportJob {
  id: string;
  scope: string;
  district: string | null;
  city: string | null;
  categories: string[];
  status: string;
  total_fetched: number;
  inserted_count: number;
  updated_count: number;
  duplicate_flagged_count: number;
  invalid_rejected_count: number;
  incomplete_count: number;
  error_message: string | null;
  started_at: string;
  completed_at: string | null;
}

const API_BASE = import.meta.env.VITE_API_BASE || '';

async function request<T>(path: string, options: RequestInit = {}, token?: string | null): Promise<T> {
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...((options.headers as Record<string, string>) || {}),
  };
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const err = await res.json();
      detail = err.detail || JSON.stringify(err);
    } catch {
      detail = await res.text();
    }
    throw new Error(detail);
  }
  return res.json();
}

export const paathaApi = {
  health: () => request<any>('/api/health'),
  login: (email: string, password: string) =>
    request<{ access_token: string; user: any }>('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    }),
  register: (name: string, email: string, password: string) =>
    request<{ access_token: string; user: any }>('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify({ name, email, password }),
    }),
  guestToken: () => request<{ access_token: string; user: any }>('/api/auth/guest', { method: 'POST', body: '{}' }),

  // Transport Infrastructure v1
  listFacilities: (params: Record<string, string | number | boolean | undefined>) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== '') qs.set(k, String(v));
    });
    return request<{ items: TransportFacility[]; total: number; spatial_engine: string; attribution: string }>(
      `/api/v1/transport/facilities/?${qs.toString()}`
    );
  },
  getFacility: (id: string) => request<TransportFacility>(`/api/v1/transport/facilities/${id}/`),
  nearbyFacilities: (lat: number, lon: number, radiusKm = 3, category?: string) => {
    const qs = new URLSearchParams({ lat: String(lat), lon: String(lon), radius_km: String(radiusKm), limit: '40' });
    if (category) qs.set('category', category);
    return request<{ items: (TransportFacility & { distance_meters: number; distance_km: number })[] }>(
      `/api/v1/transport/facilities/nearby/?${qs.toString()}`
    );
  },
  searchFacilities: (q: string, category?: string, district?: string) => {
    const qs = new URLSearchParams({ q, limit: '30' });
    if (category) qs.set('category', category);
    if (district) qs.set('district', district);
    return request<{ items: TransportFacility[]; count: number }>(`/api/v1/transport/facilities/search/?${qs.toString()}`);
  },
  suggestCorrection: (id: string, proposed_changes: Record<string, any>, reason: string, token?: string | null) =>
    request(`/api/v1/transport/facilities/${id}/suggest-correction/`, {
      method: 'POST',
      body: JSON.stringify({ proposed_changes, reason }),
    }, token),
  getCategories: () => request<{ categories: any[] }>('/api/v1/transport/categories/'),
  getDistricts: (includeGeojson = false) =>
    request<{ districts: DistrictInfo[]; geojson?: any }>(
      `/api/v1/transport/districts/?include_geojson=${includeGeojson}`
    ),
  getStatistics: () => request<any>('/api/v1/transport/statistics/'),
  getCoverage: () => request<any>('/api/v1/transport/coverage/'),
  exportUrl: (format: 'geojson' | 'csv' | 'json', district?: string, category?: string) => {
    const qs = new URLSearchParams({ format });
    if (district) qs.set('district', district);
    if (category) qs.set('category', category);
    return `${API_BASE}/api/v1/transport/facilities/export/?${qs.toString()}`;
  },

  // Multimodal Journey Planner
  planJourney: (payload: any) =>
    request<any>('/api/v1/planner/plan/', { method: 'POST', body: JSON.stringify(payload) }),
  smsDepartures: (stopCode: string) =>
    request<any>(`/api/v1/planner/sms-departures/?stop_code=${encodeURIComponent(stopCode)}`),

  // Admin OSM & Governance
  triggerOsmImport: (payload: any, token: string) =>
    request<{ job: ImportJob; message: string }>(
      '/api/v1/admin/osm/import/',
      { method: 'POST', body: JSON.stringify(payload) },
      token
    ),
  getImportHistory: (token: string) =>
    request<{ items: ImportJob[]; total: number }>('/api/v1/admin/osm/import-history/', {}, token),
  retryImport: (jobId: string, token: string) =>
    request<{ job: ImportJob }>(`/api/v1/admin/osm/import/${jobId}/retry/`, { method: 'POST' }, token),
  getDuplicates: (token: string) =>
    request<{ items: any[]; total: number }>('/api/v1/admin/osm/duplicates/', {}, token),
  resolveDuplicate: (id: string, action: 'confirm_duplicate' | 'mark_distinct', token: string) =>
    request(`/api/v1/admin/osm/duplicates/${id}/resolve/`, { method: 'POST', body: JSON.stringify({ action }) }, token),
  verifyFacility: (id: string, verification_status: string, token: string) =>
    request(
      `/api/v1/admin/transport/facilities/${id}/verify/`,
      { method: 'POST', body: JSON.stringify({ verification_status }) },
      token
    ),
  correctFacility: (id: string, changes: Record<string, any>, token: string) =>
    request(
      `/api/v1/admin/transport/facilities/${id}/correct/`,
      { method: 'POST', body: JSON.stringify(changes) },
      token
    ),
  importLocalDatasets: (token: string) =>
    request('/api/v1/admin/datasets/import-local/', { method: 'POST', body: JSON.stringify({ include_seed: true, include_kmrl: true, include_kochi_transport: true }) }, token),
  getAuditLogs: (token: string) => request<{ items: any[] }>('/api/v1/admin/audit-logs/', {}, token),

  // Fleet & Safety & Ticketing
  getFleetAnalytics: () => request<any>('/api/v1/fleet/analytics/'),
  getOperators: () => request<{ items: any[] }>('/api/v1/fleet/operators/'),
  getVehicles: (token: string) => request<{ items: any[] }>('/api/v1/fleet/vehicles/', {}, token),
  registerVehicle: (payload: any, token: string) =>
    request('/api/v1/fleet/vehicles/', { method: 'POST', body: JSON.stringify(payload) }, token),
  verifyVehicle: (ident: string) => request<any>(`/api/v1/fleet/vehicles/verify/${encodeURIComponent(ident)}/`),
  logMaintenance: (payload: any, token: string) =>
    request('/api/v1/fleet/maintenance/', { method: 'POST', body: JSON.stringify(payload) }, token),
  bulkImportRoutes: (csv_content: string, dry_run: boolean, token: string) =>
    request<{ accepted: boolean; published_count?: number; row_errors?: any[] }>(
      '/api/v1/fleet/bulk-import/',
      { method: 'POST', body: JSON.stringify({ csv_content, dry_run }) },
      token
    ),
  getDisruptions: () => request<{ items: any[] }>('/api/v1/safety/disruptions/'),
  publishDisruption: (payload: any, token: string) =>
    request('/api/v1/safety/disruptions/', { method: 'POST', body: JSON.stringify(payload) }, token),
  getCommunityReports: () => request<{ items: any[] }>('/api/v1/safety/community-reports/'),
  submitCommunityReport: (payload: any, token?: string | null) =>
    request('/api/v1/safety/community-reports/', { method: 'POST', body: JSON.stringify(payload) }, token),
  getEmergencyContacts: () => request<any>('/api/v1/safety/emergency-contacts/'),
  triggerSos: (payload: any, token: string) =>
    request('/api/v1/safety/sos/', { method: 'POST', body: JSON.stringify(payload) }, token),
  purchaseTicket: (payload: any, token: string) =>
    request<any>('/api/v1/ticketing/purchase/', { method: 'POST', body: JSON.stringify(payload) }, token),
  getTicketWallet: (token: string) => request<{ tickets: any[] }>('/api/v1/ticketing/wallet/', {}, token),
};
