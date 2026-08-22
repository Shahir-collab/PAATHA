import { useEffect, useState } from 'react';
import { wsClient } from '@/services/websocket';
import { useBusStore } from '@/store/useBusStore';
import { VirtualBus } from '@/types/bus';

export function useLiveBuses() {
  const [isConnected, setIsConnected] = useState(wsClient.state === 'CONNECTED');
  const liveBusesMap = useBusStore((state: any) => state.liveBuses);
  const buses = Array.from(liveBusesMap?.values?.() || []);

  useEffect(() => {
    wsClient.connect();

    const unsubState = wsClient.on('connectionState', (state) => {
      setIsConnected(state === 'CONNECTED');
    });

    const unsubBus = wsClient.onBusUpdate((bus: VirtualBus) => {
      // Update individual bus in store
      useBusStore.getState().updateBus(bus);
    });

    wsClient.subscribe('live_buses');

    return () => {
      unsubState();
      unsubBus();
      wsClient.unsubscribe('live_buses');
    };
  }, []);

  return { buses, isConnected };
}
