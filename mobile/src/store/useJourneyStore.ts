import { create } from 'zustand';
import { Journey, ExitState } from '../types/journey';
import { VirtualBus } from '../types/bus';

interface JourneyState {
  activeJourney: Journey | null;
  isTracking: boolean;
  detectedBus: VirtualBus | null;
  exitState: ExitState;
  startJourney: (journey: Journey) => void;
  endJourney: () => void;
  updateDetectedBus: (bus: VirtualBus | null) => void;
  setExitState: (state: ExitState) => void;
}

export const useJourneyStore = create<JourneyState>((set) => ({
  activeJourney: null,
  isTracking: false,
  detectedBus: null,
  exitState: ExitState.ON_BUS,
  startJourney: (journey) => set({ activeJourney: journey, isTracking: true }),
  endJourney: () => set({ activeJourney: null, isTracking: false, detectedBus: null }),
  updateDetectedBus: (bus) => set({ detectedBus: bus }),
  setExitState: (state) => set({ exitState: state }),
}));
