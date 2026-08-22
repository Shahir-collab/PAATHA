export interface ApiResponse<T> {
  data: T;
  status: number;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  pageSize: number;
}

export interface AuthResponse {
  accessToken: string;
  tokenType: string;
  user: UserResponse;
}

export interface UserResponse {
  id: string;
  name?: string;
  email?: string;
  language: string;
  isGuest: boolean;
  createdAt: string;
}

export interface SearchResults {
  stops: import('./bus').StopBrief[];
  routes: import('./route').Route[];
  services: ServiceBrief[];
}

export interface ServiceBrief {
  id: string;
  serviceName: string;
  busType: string;
  origin: string;
  destination: string;
  departureTime: string;
  reservationAvailable: boolean;
}

export interface DistrictStats {
  unit: string;
  busesInService: number;
  numberOfSchedules: number;
  effectiveKmOperated: number;
  passengers: number;
}

export interface SystemStats {
  activeVirtualBuses: number;
  activeJourneys: number;
  activeContributors: number;
  totalServices: number;
  totalStops: number;
  totalRoutes: number;
}

export interface Notification {
  id: string;
  type: string;
  title: string;
  body: string;
  data?: Record<string, any>;
  sentAt: string;
  read: boolean;
}

export interface Favorite {
  id: string;
  label?: string;
  stop?: import('./bus').StopBrief;
  route?: { id: string; name: string; origin: string; destination: string };
  serviceName?: string;
}

export interface IncidentReport {
  incidentType: string;
  description?: string;
  virtualBusId?: string;
  latitude: number;
  longitude: number;
}

export interface WSMessage {
  type: string;
  data: Record<string, any>;
  timestamp: number;
}
