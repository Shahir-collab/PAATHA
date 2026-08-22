import { useState, useEffect } from 'react';
import { locationService } from '@/services/location';
import * as Location from 'expo-location';

export function useLocation() {
  const [location, setLocation] = useState<Location.LocationObject | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [hasPermission, setHasPermission] = useState(false);

  const requestPermission = async () => {
    try {
      const granted = await locationService.requestPermissions();
      setHasPermission(granted);
      const loc = await locationService.getCurrentLocation();
      setLocation(loc);
    } catch (e: any) {
      setError(e.message);
      const loc = await locationService.getCurrentLocation();
      setLocation(loc);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    requestPermission();
  }, []);

  return { location, error, loading, hasPermission, requestPermission };
}
