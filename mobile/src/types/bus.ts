export enum BusType {
  ORDINARY = 'ORDINARY',
  FAST = 'FAST',
  SUPER_FAST = 'SUPER_FAST',
  SWIFT = 'SWIFT',
  AC = 'AC',
  SUPER_EXPRESS = 'SUPER_EXPRESS',
  LOW_FLOOR_AC = 'LOW_FLOOR_AC',
  GARUDA = 'GARUDA',
  TOWN_TO_TOWN = 'TOWN_TO_TOWN',
  UNKNOWN = 'UNKNOWN',
}

export enum BusState {
  MOVING = 'MOVING',
  APPROACHING_STOP = 'APPROACHING_STOP',
  ARRIVED = 'ARRIVED',
  STOPPED = 'STOPPED',
  DEPARTED = 'DEPARTED',
  TRAFFIC_DELAY = 'TRAFFIC_DELAY',
  UNEXPECTED_STOP = 'UNEXPECTED_STOP',
  POSSIBLE_INCIDENT = 'POSSIBLE_INCIDENT',
  OFFLINE = 'OFFLINE',
  UNKNOWN = 'UNKNOWN',
}

export enum ConfidenceLevel {
  HIGH = 'HIGH',
  MEDIUM = 'MEDIUM',
  LOW = 'LOW',
  UNKNOWN = 'UNKNOWN',
}

export enum DataSource {
  LIVE = 'LIVE',
  SCHEDULED = 'SCHEDULED',
  DEMO = 'DEMO',
  ESTIMATED = 'ESTIMATED',
}

export interface VirtualBus {
  id: string;
  displayId: string;
  serviceName: string;
  busType: BusType;
  origin: string;
  destination: string;
  viaText?: string;
  latitude: number;
  longitude: number;
  speed: number;
  heading: number;
  nextStop?: StopBrief;
  previousStop?: StopBrief;
  confidence: number;
  confidenceLevel: ConfidenceLevel;
  contributorCount: number;
  state: BusState;
  dataSource: DataSource;
  estimatedDelayMinutes: number;
  routeProgress?: number;
  lastUpdated: string;
}

export interface BusBrief {
  id: string;
  displayId: string;
  busType: BusType;
  serviceName: string;
  destination: string;
  latitude: number;
  longitude: number;
  speed: number;
  confidenceLevel: ConfidenceLevel;
  state: BusState;
  dataSource: DataSource;
  lastUpdated: string;
}

export interface StopBrief {
  id: string;
  name: string;
  latitude: number;
  longitude: number;
}

export interface UpcomingBus {
  busId: string;
  serviceName: string;
  busType: BusType;
  destination: string;
  etaMinutes: number;
  confidenceLevel: ConfidenceLevel;
  dataSource: DataSource;
  distanceKm: number;
}
