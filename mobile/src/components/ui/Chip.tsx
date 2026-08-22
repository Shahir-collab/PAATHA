import React from 'react';
import { TouchableOpacity, Text, StyleSheet, ViewStyle } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useTheme } from '../../theme';

interface ChipProps {
  label: string;
  selected?: boolean;
  onPress?: () => void;
  icon?: keyof typeof Ionicons.glyphMap;
  style?: ViewStyle;
}

export const Chip: React.FC<ChipProps> = ({ label, selected = false, onPress, icon, style }) => {
  const theme = useTheme();

  return (
    <TouchableOpacity
      onPress={onPress}
      disabled={!onPress}
      activeOpacity={0.7}
      style={[
        styles.container,
        {
          backgroundColor: selected ? theme.colors.primary : theme.colors.chipBg,
          borderRadius: theme.borderRadius.full,
          paddingHorizontal: theme.spacing.md,
          paddingVertical: theme.spacing.sm,
          borderColor: selected ? theme.colors.primary : theme.colors.border,
          borderWidth: 1,
        },
        style,
      ]}
    >
      {icon && (
        <Ionicons
          name={icon}
          size={theme.iconSize.sm}
          color={selected ? theme.colors.textInverse : theme.colors.chipText}
          style={styles.icon}
        />
      )}
      <Text
        style={[
          theme.typography.bodySmMedium,
          { color: selected ? theme.colors.textInverse : theme.colors.chipText },
        ]}
      >
        {label}
      </Text>
    </TouchableOpacity>
  );
};

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    alignItems: 'center',
    alignSelf: 'flex-start',
  },
  icon: {
    marginRight: 4,
  },
});
