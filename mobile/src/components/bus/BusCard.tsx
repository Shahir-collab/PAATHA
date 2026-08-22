import React from 'react';
import { View, Text, StyleSheet, ViewStyle } from 'react-native';
import { useTheme } from '../../theme';
import { VirtualBus, DataSource } from '../../types/bus';
import { Card } from '../ui/Card';
import { BusTypeLabel } from './BusTypeLabel';
import { ConfidenceBadge } from './ConfidenceBadge';
import { DataSourceBadge } from './DataSourceBadge';
import { busTypeColors } from '../../theme/colors';
import { useTranslation } from 'react-i18next';
import { Ionicons } from '@expo/vector-icons';

interface BusCardProps {
  bus: VirtualBus;
  onPress?: () => void;
  style?: ViewStyle;
}

export const BusCard: React.FC<BusCardProps> = ({ bus, onPress, style }) => {
  const theme = useTheme();
  const { t } = useTranslation();
  
  const config = busTypeColors[bus.busType] || busTypeColors.UNKNOWN;

  return (
    <Card onPress={onPress} style={[styles.container, style]}>
      <View style={[styles.stripe, { backgroundColor: config.primary }]} />
      
      <View style={styles.content}>
        <View style={styles.header}>
          <BusTypeLabel busType={bus.busType} size="sm" />
          <DataSourceBadge source={bus.dataSource} />
        </View>

        <View style={styles.routeContainer}>
          <Text style={[theme.typography.h3, { color: theme.colors.text }]} numberOfLines={1}>
            {bus.origin} <Ionicons name="arrow-forward" size={16} /> {bus.destination}
          </Text>
          {bus.viaText && (
            <Text style={[theme.typography.bodySm, { color: theme.colors.textSecondary }]} numberOfLines={1}>
              via {bus.viaText}
            </Text>
          )}
        </View>

        <View style={styles.detailsRow}>
          {bus.nextStop && (
            <View style={styles.nextStop}>
              <Text style={[theme.typography.caption, { color: theme.colors.textSecondary }]}>
                {t('bus.nextStop')}
              </Text>
              <Text style={[theme.typography.bodyMedium, { color: theme.colors.text }]} numberOfLines={1}>
                {bus.nextStop.name}
              </Text>
            </View>
          )}
        </View>

        <View style={[styles.footer, { borderTopColor: theme.colors.divider }]}>
          <ConfidenceBadge level={bus.confidenceLevel} />
          
          <View style={styles.meta}>
            <Ionicons name="people" size={14} color={theme.colors.textSecondary} />
            <Text style={[theme.typography.caption, { color: theme.colors.textSecondary, marginLeft: 4 }]}>
              {bus.contributorCount}
            </Text>
          </View>
        </View>
      </View>
    </Card>
  );
};

const styles = StyleSheet.create({
  container: {
    padding: 0,
    flexDirection: 'row',
    marginBottom: 12,
  },
  stripe: {
    width: 6,
    borderTopLeftRadius: 14,
    borderBottomLeftRadius: 14,
  },
  content: {
    flex: 1,
    padding: 16,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 12,
  },
  routeContainer: {
    marginBottom: 12,
  },
  detailsRow: {
    flexDirection: 'row',
    marginBottom: 12,
  },
  nextStop: {
    flex: 1,
  },
  footer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingTop: 12,
    borderTopWidth: 1,
  },
  meta: {
    flexDirection: 'row',
    alignItems: 'center',
  },
});
