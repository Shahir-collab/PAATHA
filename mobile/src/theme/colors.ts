export const palette = {
  // Kerala branding
  green: {
    50: '#E8F5E9',
    100: '#C8E6C9',
    200: '#A5D6A7',
    300: '#81C784',
    400: '#66BB6A',
    500: '#1B7D3C', // Primary
    600: '#177035',
    700: '#12592A',
    800: '#0D421F',
    900: '#082B14',
  },
  blue: {
    50: '#E3F2FD',
    100: '#BBDEFB',
    200: '#90CAF9',
    300: '#64B5F6',
    400: '#42A5F5',
    500: '#1565C0', // Secondary
    600: '#1256A8',
    700: '#0D4080',
    800: '#092B58',
    900: '#041630',
  },
  red: { 500: '#D32F2F', 600: '#C62828', 700: '#B71C1C' },
  orange: { 500: '#E65100', 600: '#BF360C' },
  yellow: { 400: '#FFC107', 500: '#FFB300' },
  grey: {
    50: '#FAFAFA', 100: '#F5F5F5', 200: '#EEEEEE', 300: '#E0E0E0',
    400: '#BDBDBD', 500: '#9E9E9E', 600: '#757575',
    700: '#616161', 800: '#424242', 900: '#212121',
  },
  white: '#FFFFFF',
  black: '#000000',
};

// Bus type colors
export const busTypeColors: Record<string, { primary: string; accent?: string; text: string }> = {
  ORDINARY: { primary: '#1976D2', text: '#FFFFFF' },
  FAST: { primary: '#D32F2F', text: '#FFFFFF' },
  SUPER_FAST: { primary: '#D32F2F', accent: '#FFC107', text: '#FFFFFF' },
  SWIFT: { primary: '#E65100', text: '#FFFFFF' },
  AC: { primary: '#E65100', accent: '#1565C0', text: '#FFFFFF' },
  SUPER_EXPRESS: { primary: '#D32F2F', accent: '#1565C0', text: '#FFFFFF' },
  LOW_FLOOR_AC: { primary: '#1565C0', accent: '#E65100', text: '#FFFFFF' },
  GARUDA: { primary: '#6A1B9A', text: '#FFFFFF' },
  TOWN_TO_TOWN: { primary: '#00695C', text: '#FFFFFF' },
  UNKNOWN: { primary: '#757575', text: '#FFFFFF' },
};

// Confidence colors
export const confidenceColors = {
  HIGH: '#2E7D32',
  MEDIUM: '#F57F17',
  LOW: '#C62828',
  UNKNOWN: '#9E9E9E',
};

// State colors
export const stateColors = {
  MOVING: '#2E7D32',
  APPROACHING_STOP: '#1565C0',
  ARRIVED: '#1565C0',
  STOPPED: '#F57F17',
  DEPARTED: '#2E7D32',
  TRAFFIC_DELAY: '#E65100',
  UNEXPECTED_STOP: '#F57F17',
  POSSIBLE_INCIDENT: '#C62828',
  OFFLINE: '#9E9E9E',
  UNKNOWN: '#9E9E9E',
};

export const lightTheme = {
  mode: 'light' as const,
  colors: {
    primary: palette.green[500],
    primaryLight: palette.green[100],
    secondary: palette.blue[500],
    secondaryLight: palette.blue[100],
    background: palette.grey[50],
    surface: palette.white,
    surfaceVariant: palette.grey[100],
    card: palette.white,
    text: palette.grey[900],
    textSecondary: palette.grey[600],
    textTertiary: palette.grey[500],
    textInverse: palette.white,
    border: palette.grey[200],
    divider: palette.grey[200],
    error: '#C62828',
    warning: '#F57F17',
    success: '#2E7D32',
    info: '#1565C0',
    shadow: 'rgba(0,0,0,0.08)',
    overlay: 'rgba(0,0,0,0.5)',
    skeleton: palette.grey[200],
    statusBar: 'dark-content' as const,
    tabBar: palette.white,
    tabBarBorder: palette.grey[200],
    headerBg: palette.green[500],
    headerText: palette.white,
    mapOverlay: 'rgba(255,255,255,0.95)',
    inputBg: palette.grey[100],
    badge: palette.green[500],
    chipBg: palette.grey[100],
    chipText: palette.grey[800],
    liveBadge: '#2E7D32',
    scheduledBadge: '#1565C0',
    demoBadge: '#E65100',
  },
};

export const darkTheme = {
  mode: 'dark' as const,
  colors: {
    primary: '#4CAF50',
    primaryLight: '#1B3A1E',
    secondary: '#42A5F5',
    secondaryLight: '#0D2137',
    background: '#121212',
    surface: '#1E1E1E',
    surfaceVariant: '#2A2A2A',
    card: '#1E1E1E',
    text: '#E0E0E0',
    textSecondary: '#9E9E9E',
    textTertiary: '#757575',
    textInverse: '#121212',
    border: '#333333',
    divider: '#333333',
    error: '#EF5350',
    warning: '#FFB74D',
    success: '#66BB6A',
    info: '#42A5F5',
    shadow: 'rgba(0,0,0,0.3)',
    overlay: 'rgba(0,0,0,0.7)',
    skeleton: '#333333',
    statusBar: 'light-content' as const,
    tabBar: '#1E1E1E',
    tabBarBorder: '#333333',
    headerBg: '#1E1E1E',
    headerText: '#E0E0E0',
    mapOverlay: 'rgba(30,30,30,0.95)',
    inputBg: '#2A2A2A',
    badge: '#4CAF50',
    chipBg: '#2A2A2A',
    chipText: '#E0E0E0',
    liveBadge: '#66BB6A',
    scheduledBadge: '#42A5F5',
    demoBadge: '#FFB74D',
  },
};

export type Theme = typeof lightTheme | typeof darkTheme;

export type ThemeColors = typeof lightTheme.colors | typeof darkTheme.colors;
