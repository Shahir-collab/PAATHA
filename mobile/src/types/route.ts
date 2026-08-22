import { UpcomingBus } from './bus';

export interface Route {
  id: string;
  name: string;
  origin: string;
  destination: string;
  viaText?: string;
  distanceKm?: number;
  stops: RouteStop[];
  geometry?: number[][];
}

export interface RouteStop {
  id: string;
  name: string;
  latitude: number;
  longitude: number;
  sequence: number;
  scheduledArrivalOffset?: number;
}

export interface Stop {
  id: string;
  name: string;
  nameMl?: string;
  latitude: number;
  longitude: number;
  district?: string;
  landmark?: string;
  upcomingBuses: UpcomingBus[];
}
