export function getBusTypeColor(busType: string) {
  switch (busType?.toLowerCase()) {
    case 'ordinary': return { primary: '#1976D2', text: '#FFF' };
    case 'fast_passenger': return { primary: '#D32F2F', text: '#FFF' };
    case 'super_fast': return { primary: '#D32F2F', accent: '#FFC107', text: '#FFF' };
    case 'swift': return { primary: '#E65100', text: '#FFF' };
    case 'ac': return { primary: '#E65100', accent: '#1565C0', text: '#FFF' };
    default: return { primary: '#1B7D3C', text: '#FFF' };
  }
}

export function getConfidenceColor(level: string): string {
  switch (level?.toUpperCase()) {
    case 'HIGH': return '#2E7D32';
    case 'MEDIUM': return '#F57F17';
    case 'LOW': return '#C62828';
    default: return '#757575';
  }
}

export function getStateColor(state: string): string {
  if (state === 'MOVING') return '#2E7D32';
  if (state === 'STOPPED') return '#F57F17';
  if (state === 'TRAFFIC_DELAY') return '#C62828';
  return '#757575';
}
