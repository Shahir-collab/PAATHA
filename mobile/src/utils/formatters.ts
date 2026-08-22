export function formatEta(minutes: number): string {
  if (minutes < 1) return 'Due';
  if (minutes < 60) return `${minutes} min`;
  const h = Math.floor(minutes / 60);
  const m = minutes % 60;
  return `${h} hr ${m} min`;
}

export function formatTimeAgo(dateString: string): string {
  const diff = (new Date().getTime() - new Date(dateString).getTime()) / 1000;
  if (diff < 60) return `${Math.round(diff)} sec ago`;
  const min = Math.floor(diff / 60);
  if (min < 60) return `${min} min ago`;
  return 'Over an hour ago';
}

export function formatSpeed(kmh: number): string {
  return `${Math.round(kmh)} km/h`;
}

export function formatTime(dateString: string): string {
  return new Date(dateString).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}
