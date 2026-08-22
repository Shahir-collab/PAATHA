import React from 'react';
import { View, Text, StyleSheet, ViewStyle } from 'react-native';
import { useTheme } from '../../theme';

interface BadgeProps {
  text?: string;
  color: string;
  variant?: 'filled' | 'outlined' | 'dot';
  style?: ViewStyle;
}

export const Badge: React.FC<BadgeProps> = ({ text, color, variant = 'filled', style }) => {
  const theme = useTheme();

  if (variant === 'dot') {
    return (
      <View
        style={[
          styles.dot,
          { backgroundColor: color, borderRadius: theme.borderRadius.full },
          style,
        ]}
      />
    );
  }

  const isOutlined = variant === 'outlined';

  return (
    <View
      style={[
        styles.container,
        {
          backgroundColor: isOutlined ? 'transparent' : color,
          borderColor: color,
          borderWidth: isOutlined ? 1 : 0,
          borderRadius: theme.borderRadius.sm,
          paddingHorizontal: theme.spacing.sm,
          paddingVertical: theme.spacing.xs / 2,
        },
        style,
      ]}
    >
      <Text
        style={[
          theme.typography.label,
          { color: isOutlined ? color : theme.colors.textInverse },
        ]}
      >
        {text}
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
  dot: {
    width: 8,
    height: 8,
  },
});
