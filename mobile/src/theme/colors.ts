export const palette = {
  // Kerala Emerald – Smart Mobility branding
  emerald: {
    50: '#F0FDF4',
    100: '#DCFCE7',
    200: '#9CB8A9',
    300: '#4ADE80',
    500: '#064E3B', // Primary Emerald
    600: '#0B2E2B', // Secondary Emerald
    700: '#102820', // Surface Emerald
    900: '#071713', // Deep Background
  },
  lime: {
    400: '#A3E635', // Accent Lime
    500: '#84CC16',
  },
  blue: {
    50: '#E3F2FD',
    100: '#BBDEFB',
    500: '#0284C7',
    700: '#0C4A6E',
  },
  red: { 500: '#DC2626', 600: '#F87171' },
  orange: { 500: '#D97706', 600: '#FBBF24' },
  yellow: { 400: '#FACC15', 500: '#FFB300' },
  grey: {
    50: '#F4FAF6', 100: '#E6F4EE', 200: '#D1E7DC', 300: '#9CB8A9',
    500: '#5C7A6E', 600: '#3D5A50', 800: '#102820', 900: '#071713',
  },
  white: '#FFFFFF',
  black: '#000000',
};

export const busTypeColors: Record<string, { primary: string; accent?: string; text: string }> = {
  ORDINARY: { primary: '#0284C7', text: '#FFFFFF' },
  FAST: { primary: '#DC2626', text: '#FFFFFF' },
  SUPER_FAST: { primary: '#DC2626', accent: '#A3E635', text: '#FFFFFF' },
  SWIFT: { primary: '#D97706', text: '#FFFFFF' },
  AC: { primary: '#0284C7', accent: '#A3E635', text: '#FFFFFF' },
  SUPER_EXPRESS: { primary: '#064E3B', accent: '#A3E635', text: '#F0FDF4' },
  LOW_FLOOR_AC: { primary: '#0284C7', accent: '#064E3B', text: '#FFFFFF' },
  GARUDA: { primary: '#6A1B9A', text: '#FFFFFF' },
  TOWN_TO_TOWN: { primary: '#064E3B', text: '#F0FDF4' },
  UNKNOWN: { primary: '#5C7A6E', text: '#FFFFFF' },
};

export const confidenceColors = {
  HIGH: '#4ADE80',
  MEDIUM: '#FBBF24',
  LOW: '#F87171',
  UNKNOWN: '#9CB8A9',
};

export const stateColors = {
  MOVING: '#4ADE80',
  APPROACHING_STOP: '#38BDF8',
  ARRIVED: '#A3E635',
  STOPPED: '#FBBF24',
  DEPARTED: '#4ADE80',
  TRAFFIC_DELAY: '#F59E0B',
  UNEXPECTED_STOP: '#FBBF24',
  POSSIBLE_INCIDENT: '#F87171',
  OFFLINE: '#9CB8A9',
  UNKNOWN: '#9CB8A9',
};

export const lightTheme = {
  mode: 'light' as const,
  colors: {
    primary: palette.emerald[500],
    primaryLight: palette.emerald[100],
    secondary: palette.blue[500],
    secondaryLight: palette.blue[100],
    accent: palette.lime[500],
    background: palette.grey[50],
    surface: palette.white,
    surfaceVariant: palette.grey[100],
    card: palette.white,
    text: palette.emerald[900],
    textSecondary: palette.grey[600],
    textTertiary: palette.grey[500],
    textInverse: palette.emerald[50],
    border: palette.grey[200],
    divider: palette.grey[200],
    error: '#DC2626',
    warning: '#D97706',
    success: '#15803D',
    info: '#0284C7',
    shadow: 'rgba(6, 78, 59, 0.08)',
    overlay: 'rgba(7, 23, 19, 0.55)',
    skeleton: palette.grey[200],
    statusBar: 'dark-content' as const,
    tabBar: palette.white,
    tabBarBorder: palette.grey[200],
    headerBg: palette.emerald[500],
    headerText: palette.emerald[50],
    mapOverlay: 'rgba(244, 250, 246, 0.95)',
    inputBg: palette.grey[100],
    badge: palette.emerald[500],
    chipBg: palette.grey[100],
    chipText: palette.emerald[900],
    liveBadge: '#15803D',
    scheduledBadge: '#0284C7',
    demoBadge: '#D97706',
  },
};

export const darkTheme = {
  mode: 'dark' as const,
  colors: {
    primary: palette.emerald[500],
    primaryLight: '#14332A',
    secondary: '#38BDF8',
    secondaryLight: '#0C4A6E',
    accent: palette.lime[400],
    background: palette.emerald[900], // #071713
    surface: palette.emerald[700],    // #102820
    surfaceVariant: palette.emerald[600], // #0B2E2B
    card: palette.emerald[700],       // #102820
    text: palette.emerald[50],        // #F0FDF4
    textSecondary: palette.emerald[200], // #9CB8A9
    textTertiary: '#6B8B7B',
    textInverse: palette.emerald[900],
    border: 'rgba(156, 184, 169, 0.2)',
    divider: 'rgba(156, 184, 169, 0.16)',
    error: '#F87171',
    warning: '#FBBF24',
    success: '#4ADE80',
    info: '#38BDF8',
    shadow: 'rgba(0, 0, 0, 0.4)',
    overlay: 'rgba(4, 14, 11, 0.72)',
    skeleton: '#14332A',
    statusBar: 'light-content' as const,
    tabBar: palette.emerald[600],
    tabBarBorder: 'rgba(156, 184, 169, 0.18)',
    headerBg: palette.emerald[600],
    headerText: palette.emerald[50],
    mapOverlay: 'rgba(16, 40, 32, 0.94)',
    inputBg: palette.emerald[900],
    badge: palette.lime[400],
    chipBg: palette.emerald[600],
    chipText: palette.emerald[50],
    liveBadge: '#4ADE80',
    scheduledBadge: '#38BDF8',
    demoBadge: '#FBBF24',
  },
};

export type Theme = typeof lightTheme | typeof darkTheme;
export type ThemeColors = typeof lightTheme.colors | typeof darkTheme.colors;
