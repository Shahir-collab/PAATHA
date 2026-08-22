import { useQuery } from '@tanstack/react-query';
import { api } from '@/services/api';

export function useNearbyStops(lat?: number, lon?: number, radius = 5) {
  return useQuery({
    queryKey: ['nearbyStops', lat, lon, radius],
    queryFn: () => api.nearby.stops(lat!, lon!, radius),
    enabled: typeof lat === 'number' && typeof lon === 'number' && !isNaN(lat) && !isNaN(lon),
    refetchInterval: 60000,
  });
}
