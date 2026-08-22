export enum JourneyStatus {
  ACTIVE = 'ACTIVE',
  COMPLETED = 'COMPLETED',
  ABANDONED = 'ABANDONED',
  EXPIRED = 'EXPIRED',
}

export enum MotionState {
  STATIONARY = 'STATIONARY',
  WALKING = 'WALKING',
  RUNNING = 'RUNNING',
  CYCLING = 'CYCLING',
  VEHICLE = 'VEHICLE',
  UNKNOWN = 'UNKNOWN',
}

export enum ExitState {
  ON_BUS = 'ON_BUS',
  BUS_STOPPED = 'BUS_STOPPED',
  CHECKING = 'CHECKING',
  POSSIBLE_EXIT = 'POSSIBLE_EXIT',
  GRACE_PERIOD = 'GRACE_PERIOD',
  REJOINED = 'REJOINED',
  DIVERGED = 'DIVERGED',
}

export interface Journey {
  id: string;
  sessionId: string;
  status: JourneyStatus;
  startedAt: string;
  endedAt?: string;
  detectedBus?: import('./bus').BusBrief;
  confidence: number;
  originStop?: import('./bus').StopBrief;
  destinationStop?: import('./bus').StopBrief;
}

export interface TelemetryPoint {
  latitude: number;
  longitude: number;
  speed?: number;
  heading?: number;
  accuracy?: number;
  motionState?: MotionState;
  batteryLevel?: number;
  timestamp: number;
}
