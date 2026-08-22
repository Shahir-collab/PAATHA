import React from 'react';
import { View, Text, StyleSheet, ViewStyle } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useTheme } from '../../theme';
import { StopBrief, UpcomingBus } from '../../types/bus';
import { Card } from '../ui/Card';
import { useTranslation } from 'react-i18next';
import { ETABadge } from '../bus/ETABadge';

interface StopCardProps {
  stop: StopBrief & { district?: string; upcomingBuses?: UpcomingBus[] };
  onPress?: () => void;
  style?: ViewStyle;
}

export const StopCard: React.FC<StopCardProps> = ({ stop, onPress, style }) => {
  const theme = useTheme();
  const { t } = useTranslation();

  return (
    <Card onPress={onPress} style={[styles.container, style]}>
      <View style={styles.header}>
        <View style={styles.iconContainer}>
          <Ionicons name="bus-outline" size={24} color={theme.colors.primary} />
        </View>
        <View style={styles.info}>
          <Text style={[theme.typography.h4, { color: theme.colors.text }]} numberOfLines={1}>
            {stop.name}
          </Text>
          {stop.district && (
            <Text style={[theme.typography.bodySm, { color: theme.colors.textSecondary }]}>
              {stop.district}
            </Text>
          )}
        </View>
      </View>

      {stop.upcomingBuses && stop.upcomingBuses.length > 0 && (
        <View style={[styles.upcoming, { borderTopColor: theme.colors.divider }]}>
          {stop.upcomingBuses.slice(0, 2).map((bus, i) => (
            <View key={i} style={styles.busRow}>
              <View style={styles.busInfo}>
                <Text style={[theme.typography.bodyMedium, { color: theme.colors.text }]} numberOfLines={1}>
                  To {bus.destination}
                </Text>
                <Text style={[theme.typography.caption, { color: theme.colors.textSecondary }]}>
                  {bus.serviceName} • {bus.busType.replace(/_/g, ' ')}
                </Text>
              </View>
              <ETABadge minutes={bus.etaMinutes} />
            </View>
          ))}
        </View>
      )}
    </Card>
  );
};

const styles = StyleSheet.create({
  container: {
    marginBottom: 12,
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  iconContainer: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: '#1B7D3C15',
    alignItems: 'center',
    justifyContent: 'center',
    marginRight: 12,
  },
  info: {
    flex: 1,
  },
  upcoming: {
    marginTop: 12,
    paddingTop: 12,
    borderTopWidth: 1,
  },
  busRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginBottom: 8,
  },
  busInfo: {
    flex: 1,
    marginRight: 12,
  },
});
