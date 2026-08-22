import React from 'react';
import { View, Text, StyleSheet, ViewStyle } from 'react-native';
import { useTheme } from '../../theme';
import { busTypeColors } from '../../theme/colors';

interface BusTypeLabelProps {
  busType: string;
  size?: 'sm' | 'md';
  style?: ViewStyle;
}

export const BusTypeLabel: React.FC<BusTypeLabelProps> = ({ busType, size = 'md', style }) => {
  const theme = useTheme();
  const config = busTypeColors[busType] || busTypeColors.UNKNOWN;

  return (
    <View
      style={[
        styles.container,
        {
          backgroundColor: config.primary,
          borderRadius: theme.borderRadius.sm,
          paddingHorizontal: size === 'sm' ? theme.spacing.xs : theme.spacing.sm,
          paddingVertical: size === 'sm' ? 2 : 4,
          borderColor: config.accent || 'transparent',
          borderWidth: config.accent ? 1 : 0,
        },
        style,
      ]}
    >
      <Text
        style={[
          size === 'sm' ? theme.typography.label : theme.typography.captionMedium,
          { color: config.text },
        ]}
      >
        {busType.replace(/_/g, ' ')}
      </Text>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    alignSelf: 'flex-start',
    alignItems: 'center',
    justifyContent: 'center',
  },
});
