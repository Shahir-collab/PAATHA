import React from 'react';
import { View, Text, StyleSheet, ViewStyle } from 'react-native';
import { useTheme } from '../../theme';
import { useTranslation } from 'react-i18next';

interface ETABadgeProps {
  minutes: number;
  style?: ViewStyle;
}

export const ETABadge: React.FC<ETABadgeProps> = ({ minutes, style }) => {
  const theme = useTheme();
  const { t } = useTranslation();

  const isSoon = minutes <= 5;
  const isDelayed = minutes > 30;
  
  const color = isSoon ? theme.colors.success : (isDelayed ? theme.colors.warning : theme.colors.info);
  const bgColor = isSoon ? theme.colors.success + '20' : (isDelayed ? theme.colors.warning + '20' : theme.colors.info + '20');

  return (
    <View style={[styles.container, { backgroundColor: bgColor }, style]}>
      <Text style={[theme.typography.label, { color }]}>
        {t('bus.eta')}
      </Text>
      <View style={styles.timeContainer}>
        <Text style={[theme.typography.h2, { color }]}>
          {minutes}
        </Text>
        <Text style={[theme.typography.captionMedium, { color, marginLeft: 2, marginBottom: 4 }]}>
          min
        </Text>
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    borderRadius: 8,
    padding: 8,
    alignItems: 'center',
    justifyContent: 'center',
    minWidth: 64,
  },
  timeContainer: {
    flexDirection: 'row',
    alignItems: 'flex-end',
  },
});
