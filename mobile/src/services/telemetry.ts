import { api } from './api';
import { haversineDistance, bearing } from '../utils/distance';

export interface TelemetryPoint {
  lat: number;
  lon: number;
  accuracy: number;
  speed: number;
  heading: number;
  timestamp: string;
}

class TelemetryService {
  private lastPacket: TelemetryPoint | null = null;
  private stats = { sent: 0, skipped: 0, errors: 0 };
  
  buildPacket(location: any): TelemetryPoint {
    return {
      lat: location.coords.latitude,
      lon: location.coords.longitude,
      accuracy: location.coords.accuracy || 0,
      speed: location.coords.speed || 0,
      heading: location.coords.heading || 0,
      timestamp: new Date(location.timestamp).toISOString(),
    };
  }

  shouldSend(newPacket: TelemetryPoint): boolean {
    if (!this.lastPacket) return true;

    const timeDiffMs = new Date(newPacket.timestamp).getTime() - new Date(this.lastPacket.timestamp).getTime();
    if (timeDiffMs > 60000) return true; // Max interval
    if (timeDiffMs < 5000) return false; // Min interval

    const distance = haversineDistance(
      this.lastPacket.lat, this.lastPacket.lon,
      newPacket.lat, newPacket.lon
    ) * 1000; // in meters

    const speedDelta = Math.abs(newPacket.speed - this.lastPacket.speed) * 3.6; // km/h
    const headingDelta = Math.abs(newPacket.heading - this.lastPacket.heading);

    if (distance < 5 && speedDelta < 3 && headingDelta < 15) {
      return false;
    }

    return true;
  }

  async sendPacket(journeyId: string, packet: TelemetryPoint) {
    try {
      await api.journeys.sendTelemetry(journeyId, packet);
      this.lastPacket = packet;
      this.stats.sent++;
    } catch (e) {
      this.stats.errors++;
      console.error('Failed to send telemetry', e);
    }
  }

  getStats() {
    return this.stats;
  }
}

export const telemetryService = new TelemetryService();
