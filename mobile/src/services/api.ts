import axios from 'axios';
import { useAuthStore } from '@/store/useAuthStore';
import { VirtualBus } from '@/types/bus';
import { Route, Stop } from '@/types/route';
import { Journey } from '@/types/journey';

type BusHistoryEntry = Record<string, any>;


const BASE_URL = process.env.EXPO_PUBLIC_API_URL || 'http://localhost:8000/api';

export const apiClient = axios.create({
  baseURL: BASE_URL,
  timeout: 10000,
});

apiClient.interceptors.request.use((config) => {
  const token = useAuthStore.getState().token;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    // Handle global errors, token expiration etc.
    return Promise.reject(error);
  }
);

export const api = {
  auth: {
    register: (data: any) => apiClient.post('/auth/register', data).then(res => res.data),
    login: (data: any) => apiClient.post('/auth/login', data).then(res => res.data),
    guest: () => apiClient.post('/auth/guest').then(res => res.data),
    getMe: () => apiClient.get('/auth/me').then(res => res.data),
  },
  buses: {
    getAll: (params?: any) => apiClient.get('/buses', { params }).then(res => res.data),
    getLive: () => apiClient.get('/buses/live').then(res => res.data),
    getById: (id: string): Promise<VirtualBus> => apiClient.get(`/buses/${id}`).then(res => res.data),
    getHistory: (id: string, minutes?: number): Promise<BusHistoryEntry[]> => apiClient.get(`/buses/${id}/history`, { params: { minutes } }).then(res => res.data),
  },
  routes: {
    getAll: (params?: any) => apiClient.get('/routes', { params }).then(res => res.data),
    getById: (id: string): Promise<Route> => apiClient.get(`/routes/${id}`).then(res => res.data),
    getBuses: (routeId: string): Promise<VirtualBus[]> => apiClient.get(`/routes/${routeId}/buses`).then(res => res.data),
  },
  stops: {
    getAll: (params?: any) => apiClient.get('/stops', { params }).then(res => res.data),
    getById: (id: string): Promise<Stop> => apiClient.get(`/stops/${id}`).then(res => res.data),
    getBuses: (stopId: string) => apiClient.get(`/stops/${stopId}/buses`).then(res => res.data),
  },
  nearby: {
    buses: (lat: number, lon: number, radius = 5, limit = 20) => apiClient.get('/nearby/buses', { params: { lat, lon, radius_km: radius, limit } }).then(res => res.data),
    stops: (lat: number, lon: number, radius = 5, limit = 20) => apiClient.get('/nearby/stops', { params: { lat, lon, radius_km: radius, limit } }).then(res => res.data),
  },
  search: {
    search: (query: string, type?: string) => apiClient.get('/search', { params: { q: query, type } }).then(res => res.data),
  },
  journeys: {
    start: (sessionId: string, originStopId?: string, destStopId?: string) => apiClient.post('/journeys/start', { sessionId, originStopId, destStopId }).then(res => res.data),
    sendTelemetry: (journeyId: string, point: any) => apiClient.post(`/journeys/${journeyId}/telemetry`, point).then(res => res.data),
    sendTelemetryBatch: (journeyId: string, points: any[]) => apiClient.post(`/journeys/${journeyId}/telemetry/batch`, { points }).then(res => res.data),
    end: (journeyId: string, reason?: string) => apiClient.post(`/journeys/${journeyId}/end`, { reason }).then(res => res.data),
    getActive: (): Promise<Journey[]> => apiClient.get('/journeys/active').then(res => res.data),
    getById: (journeyId: string): Promise<Journey> => apiClient.get(`/journeys/${journeyId}`).then(res => res.data),
  },
  reports: {
    submit: (report: any) => apiClient.post('/reports', report).then(res => res.data),
    getActive: (lat: number, lon: number, radius = 10) => apiClient.get('/reports/active', { params: { lat, lon, radius } }).then(res => res.data),
  },
  notifications: {
    getAll: (unreadOnly = false, page = 1) => apiClient.get('/notifications', { params: { unreadOnly, page } }).then(res => res.data),
    markRead: (id: string) => apiClient.patch(`/notifications/${id}/read`).then(res => res.data),
    markAllRead: () => apiClient.post('/notifications/read-all').then(res => res.data),
  },
  favorites: {
    getAll: () => apiClient.get('/favorites').then(res => res.data),
    add: (fav: any) => apiClient.post('/favorites', fav).then(res => res.data),
    remove: (id: string) => apiClient.delete(`/favorites/${id}`).then(res => res.data),
  },
  stats: {
    getDistricts: () => apiClient.get('/stats/districts').then(res => res.data),
    getSystem: () => apiClient.get('/stats/system').then(res => res.data),
  },
  transport: {
    listFacilities: (params?: any) => apiClient.get('/v1/transport/facilities/', { params }).then(res => res.data),
    nearby: (lat: number, lon: number, radiusKm = 3, category?: string) =>
      apiClient.get('/v1/transport/facilities/nearby/', { params: { lat, lon, radius_km: radiusKm, category } }).then(res => res.data),
    search: (q: string, category?: string, district?: string) =>
      apiClient.get('/v1/transport/facilities/search/', { params: { q, category, district } }).then(res => res.data),
    districts: () => apiClient.get('/v1/transport/districts/').then(res => res.data),
    categories: () => apiClient.get('/v1/transport/categories/').then(res => res.data),
  },
  planner: {
    plan: (payload: any) => apiClient.post('/v1/planner/plan/', payload).then(res => res.data),
  }
};
