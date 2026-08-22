import { useState } from 'react';
import { api } from '@/services/api';
import { locationService } from '@/services/location';
import { telemetryService } from '@/services/telemetry';
import { useJourneyStore } from '@/store/useJourneyStore';

export function useJourney() {
  const [isTracking, setIsTracking] = useState(false);
  const { activeJourney, setActiveJourney, clearActiveJourney } = useJourneyStore() as any;
  const [detectedBus, setDetectedBus] = useState<any>(null);

  const startJourney = async (stopId?: string) => {
    try {
      const sessionId = 'session-' + Date.now();
      const res = await api.journeys.start(sessionId, stopId);
      setActiveJourney(res);
      setIsTracking(true);
      
      locationService.startTracking((loc) => {
        const packet = telemetryService.buildPacket(loc);
        if (telemetryService.shouldSend(packet)) {
          telemetryService.sendPacket(res.journeyId, packet);
        }
      }, 'normal');
      
      return res;
    } catch (e) {
      console.error(e);
      throw e;
    }
  };

  const endJourney = async (reason = 'USER_INITIATED') => {
    if (!activeJourney) return;
    try {
      await api.journeys.end(activeJourney.journeyId, reason);
      locationService.stopTracking();
      setIsTracking(false);
      clearActiveJourney();
    } catch (e) {
      console.error(e);
    }
  };

  return { activeJourney, isTracking, detectedBus, startJourney, endJourney };
}
