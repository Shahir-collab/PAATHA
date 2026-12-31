import React from 'react';
import { Bus, Train, TramFront, Ship, Plane, CarTaxiFront, ParkingSquare, Footprints } from 'lucide-react';

export const CATEGORY_STYLE: Record<
  string,
  { label: string; labelMl: string; color: string; bg: string; markerGlyph: string }
> = {
  bus: { label: 'Bus', labelMl: 'ബസ്', color: '#A3E635', bg: '#064E3B', markerGlyph: 'B' },
  railway: { label: 'Railway', labelMl: 'റെയിൽ', color: '#38BDF8', bg: '#0C4A6E', markerGlyph: 'R' },
  metro: { label: 'Metro', labelMl: 'മെട്രോ', color: '#2DD4BF', bg: '#134E4A', markerGlyph: 'M' },
  ferry: { label: 'Ferry / Boat', labelMl: 'ബോട്ട്', color: '#60A5FA', bg: '#1E3A8A', markerGlyph: 'F' },
  airport: { label: 'Airport', labelMl: 'എയർപോർട്ട്', color: '#C084FC', bg: '#4C1D95', markerGlyph: '✈' },
  taxi: { label: 'Taxi / Auto', labelMl: 'ടാക്സി', color: '#FACC15', bg: '#713F12', markerGlyph: 'T' },
  parking_interchange: {
    label: 'Parking / Hub',
    labelMl: 'പാർക്കിംഗ്',
    color: '#FB923C',
    bg: '#7C2D12',
    markerGlyph: 'P',
  },
  walk: { label: 'Walk', labelMl: 'നടത്തം', color: '#9CB8A9', bg: '#102820', markerGlyph: 'W' },
  auto: { label: 'Auto', labelMl: 'ഓട്ടോ', color: '#FACC15', bg: '#3F6212', markerGlyph: 'A' },
};

export const ModeIcon: React.FC<{ mode: string; size?: number }> = ({ mode, size = 16 }) => {
  const key = mode.toLowerCase();
  const color = CATEGORY_STYLE[key]?.color || '#A3E635';
  switch (key) {
    case 'bus':
      return <Bus size={size} color={color} />;
    case 'railway':
      return <Train size={size} color={color} />;
    case 'metro':
      return <TramFront size={size} color={color} />;
    case 'ferry':
      return <Ship size={size} color={color} />;
    case 'airport':
      return <Plane size={size} color={color} />;
    case 'taxi':
    case 'auto':
      return <CarTaxiFront size={size} color={color} />;
    case 'parking_interchange':
      return <ParkingSquare size={size} color={color} />;
    case 'walk':
      return <Footprints size={size} color={color} />;
    default:
      return <Bus size={size} color={color} />;
  }
};
