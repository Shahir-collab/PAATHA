import { useQuery } from '@tanstack/react-query';
import { api } from '@/services/api';

export function useNearbyBuses(lat?: number, lon?: number, radius = 10) {
  return useQuery({
    queryKey: ['nearbyBuses', lat, lon, radius],
    queryFn: () => api.nearby.buses(lat!, lon!, radius),
    enabled: typeof lat === 'number' && typeof lon === 'number' && !isNaN(lat) && !isNaN(lon),
    refetchInterval: 30000, // 30 seconds
  });
}
