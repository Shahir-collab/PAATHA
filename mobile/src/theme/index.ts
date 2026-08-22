import { lightTheme, darkTheme, Theme } from './colors';
import { spacing, borderRadius, iconSize } from './spacing';
import { typography } from './typography';
import { useSettingsStore } from '../store/useSettingsStore';
import { useColorScheme } from 'react-native';

export { lightTheme, darkTheme, spacing, borderRadius, iconSize, typography };
export type { Theme };

export function useTheme(): Theme & {
  spacing: typeof spacing;
  borderRadius: typeof borderRadius;
  iconSize: typeof iconSize;
  typography: typeof typography;
} {
  const themeMode = useSettingsStore((s) => s.theme);
  const systemScheme = useColorScheme();
  
  const resolvedMode = themeMode === 'system' ? (systemScheme ?? 'light') : themeMode;
  const theme = resolvedMode === 'dark' ? darkTheme : lightTheme;
  
  return { ...theme, spacing, borderRadius, iconSize, typography };
}
