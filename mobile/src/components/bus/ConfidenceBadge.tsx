import React from 'react';
import { View, Text, StyleSheet, ViewStyle } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useTheme } from '../../theme';
import { confidenceColors } from '../../theme/colors';
import { ConfidenceLevel } from '../../types/bus';
import { useTranslation } from 'react-i18next';

interface ConfidenceBadgeProps {
  level: ConfidenceLevel;
  style?: ViewStyle;
}

export const ConfidenceBadge: React.FC<ConfidenceBadgeProps> = ({ level, style }) => {
  const theme = useTheme();
  const { t } = useTranslation();
  
  const color = confidenceColors[level] || confidenceColors.UNKNOWN;

  const getIcon = () => {
    switch (level) {
      case ConfidenceLevel.HIGH: return 'checkmark-circle';
      case ConfidenceLevel.MEDIUM: return 'alert-circle';
      case ConfidenceLevel.LOW: return 'close-circle';
      default: return 'help-circle';
    }
  };

  return (
    <View style={[styles.container, { backgroundColor: theme.colors.surfaceVariant, borderRadius: theme.borderRadius.sm }, style]}>
      <Ionicons name={getIcon()} size={theme.iconSize.sm} color={color} />
      <Text style={[theme.typography.captionMedium, { color, marginLeft: 4 }]}>
        {t(`bus.${level.toLowerCase()}`)}
      </Text>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 6,
    paddingVertical: 2,
    alignSelf: 'flex-start',
  },
});
