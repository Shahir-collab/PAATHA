import React from 'react';
import { View, Text, StyleSheet, ViewStyle } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useTheme } from '../../theme';
import { useTranslation } from 'react-i18next';

interface SpeedIndicatorProps {
  speed: number;
  style?: ViewStyle;
}

export const SpeedIndicator: React.FC<SpeedIndicatorProps> = ({ speed, style }) => {
  const theme = useTheme();
  const { t } = useTranslation();

  return (
    <View style={[styles.container, style]}>
      <Ionicons name="speedometer-outline" size={theme.iconSize.sm} color={theme.colors.textSecondary} />
      <Text style={[theme.typography.captionMedium, { color: theme.colors.textSecondary, marginLeft: 4 }]}>
        {t('bus.kmh', { speed: Math.round(speed) })}
      </Text>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    alignItems: 'center',
  },
});
