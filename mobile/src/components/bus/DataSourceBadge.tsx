import React from 'react';
import { View, Text, StyleSheet, ViewStyle } from 'react-native';
import { useTheme } from '../../theme';
import { DataSource } from '../../types/bus';
import { useTranslation } from 'react-i18next';
import { StatusIndicator } from '../ui/StatusIndicator';

interface DataSourceBadgeProps {
  source: DataSource;
  style?: ViewStyle;
}

export const DataSourceBadge: React.FC<DataSourceBadgeProps> = ({ source, style }) => {
  const theme = useTheme();
  const { t } = useTranslation();

  const getConfig = () => {
    switch (source) {
      case DataSource.LIVE:
        return { color: theme.colors.liveBadge, label: 'home.liveLabel', status: 'live' as const };
      case DataSource.SCHEDULED:
        return { color: theme.colors.scheduledBadge, label: 'home.scheduledLabel', status: 'scheduled' as const };
      case DataSource.DEMO:
        return { color: theme.colors.demoBadge, label: 'home.demoLabel', status: 'demo' as const };
      case DataSource.ESTIMATED:
        return { color: theme.colors.textSecondary, label: 'home.estimatedLabel', status: 'offline' as const };
      default:
        return { color: theme.colors.textSecondary, label: 'home.estimatedLabel', status: 'offline' as const };
    }
  };

  const config = getConfig();

  return (
    <View style={[styles.container, { borderColor: config.color, borderRadius: theme.borderRadius.sm }, style]}>
      <StatusIndicator status={config.status} size={8} style={{ marginRight: 4 }} />
      <Text style={[theme.typography.label, { color: config.color }]}>
        {t(config.label)}
      </Text>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    alignItems: 'center',
    borderWidth: 1,
    paddingHorizontal: 6,
    paddingVertical: 2,
    alignSelf: 'flex-start',
  },
});
