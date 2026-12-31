import { create } from 'zustand';
import { VirtualBus } from '../types/bus';

interface BusState {
  liveBuses: Map<string, VirtualBus>;
  selectedBusId: string | null;
  updateBus: (bus: VirtualBus) => void;
  removeBus: (busId: string) => void;
  setSelectedBus: (busId: string | null) => void;
  clearAll: () => void;
}

export const useBusStore = create<BusState>((set) => ({
  liveBuses: new Map(),
  selectedBusId: null,
  updateBus: (bus) =>
    set((state) => {
      const newMap = new Map(state.liveBuses);
      newMap.set(bus.id, bus);
      return { liveBuses: newMap };
    }),
  removeBus: (busId) =>
    set((state) => {
      const newMap = new Map(state.liveBuses);
      newMap.delete(busId);
      return { liveBuses: newMap };
    }),
  setSelectedBus: (busId) => set({ selectedBusId: busId }),
  clearAll: () => set({ liveBuses: new Map(), selectedBusId: null }),
}));
