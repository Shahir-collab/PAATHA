import React from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, ActivityIndicator, Platform } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useTheme } from '@/theme';
import { useTranslation } from 'react-i18next';
import { useRouter } from 'expo-router';
import { useNearbyBuses } from '@/hooks/useNearbyBuses';
import { useLocation } from '@/hooks/useLocation';
import { BusCard } from '@/components/bus/BusCard';
import { SearchBar } from '@/components/ui/SearchBar';
import { Ionicons } from '@expo/vector-icons';


const DEMO_HOME_BUSES = [
  { id: 'b1', displayId: 'KL-15-A-1001', serviceName: 'Palakkad - Trivandrum Swift Super Fast', busType: 'SWIFT', origin: 'Palakkad', destination: 'Trivandrum', viaText: 'Thrissur, Ernakulam', confidenceLevel: 'HIGH', contributorCount: 14, dataSource: 'LIVE' },
  { id: 'b2', displayId: 'KL-15-A-2045', serviceName: 'Thrissur - Kozhikode Low Floor AC', busType: 'LOW_FLOOR_AC', origin: 'Thrissur', destination: 'Kozhikode', viaText: 'Kuttippuram', confidenceLevel: 'HIGH', contributorCount: 8, dataSource: 'LIVE' },
  { id: 'b3', displayId: 'KL-15-A-4109', serviceName: 'Guruvayur - Pathanamthitta Fast Passenger', busType: 'FAST', origin: 'Guruvayur', destination: 'Pathanamthitta', viaText: 'Kottayam', confidenceLevel: 'HIGH', contributorCount: 11, dataSource: 'LIVE' },
];

export default function HomeScreen() {
  const { colors } = useTheme();
  const { t } = useTranslation();
  const router = useRouter();
  const { location } = useLocation();
  const { data: nearbyBuses, isLoading } = useNearbyBuses(location?.coords.latitude, location?.coords.longitude);

  const displayBuses = (nearbyBuses && nearbyBuses.length > 0) 
    ? nearbyBuses.map((item: any) => item.bus || item) 
    : DEMO_HOME_BUSES;

  return (
    <SafeAreaView style={[styles.container, { backgroundColor: colors.background }]}>
      <View style={[styles.header, { backgroundColor: colors.primary }]}>
        <View style={styles.headerTop}>
          <Text style={styles.title}>PAATHA</Text>
          <TouchableOpacity onPress={() => router.push('/settings')}>
            <Ionicons name="settings-outline" size={24} color="#FFF" />
          </TouchableOpacity>
        </View>
        <Text style={styles.subtitle}>{t('home.tagline', 'Crowdsourced Bus Tracking for Kerala')}</Text>
        
        <TouchableOpacity style={styles.searchContainer} onPress={() => router.push('/(tabs)/search')}>
          <SearchBar placeholder={t('home.search_placeholder', 'Where are you going?')} editable={false} pointerEvents="none" />
        </TouchableOpacity>
      </View>

      <ScrollView style={styles.content}>
        {/* Quick Action Buttons */}
        <View style={styles.quickActionsRow}>
          {[
            { label: t('home.quickActions.liveMap', 'Live Map'), icon: 'map-outline', route: '/(tabs)/map', color: '#1B7D3C' },
            { label: t('home.quickActions.searchRoutes', 'Search Routes'), icon: 'search-outline', route: '/(tabs)/search', color: '#1565C0' },
            { label: t('home.quickActions.myJourneys', 'My Journeys'), icon: 'navigate-outline', route: '/(tabs)/journeys', color: '#E65100' },
            { label: t('home.quickActions.reportIssue', 'Report Issue'), icon: 'alert-circle-outline', route: '/report', color: '#D32F2F' },
          ].map((act) => (
            <TouchableOpacity
              key={act.route}
              onPress={() => router.push(act.route as any)}
              style={[styles.actionBtn, { backgroundColor: colors.card, borderColor: colors.border }]}
            >
              <View style={[styles.actionIcon, { backgroundColor: colors.surfaceVariant }]}>
                <Ionicons name={act.icon as any} size={20} color={act.color} />
              </View>
              <Text style={[styles.actionLabel, { color: colors.text }]}>{act.label}</Text>
            </TouchableOpacity>
          ))}
        </View>

        {/* Demo Banner */}
        <View style={styles.demoBanner}>
          <Ionicons name="information-circle-outline" size={16} color="#FFF" />
          <Text style={styles.demoText}>LIVE KERALA BUS DEMO DATA ACTIVE</Text>
        </View>

        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: colors.text }]}>{t('home.live_buses', 'Live Buses Nearby')}</Text>
          {isLoading ? (
            <ActivityIndicator size="large" color={colors.primary} style={{ margin: 20 }} />
          ) : (
            <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.hScroll}>
              {displayBuses.map((bus: any) => (
                <TouchableOpacity key={bus.id} onPress={() => router.push(`/bus/${bus.id}`)} style={styles.cardWrapper}>
                  <BusCard bus={bus} />
                </TouchableOpacity>
              ))}
            </ScrollView>
          )}
        </View>

        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: colors.text }]}>{t('home.stats', 'PAATHA Network')}</Text>
          <View style={styles.statsGrid}>
            <View style={[styles.statCard, { backgroundColor: colors.card, borderColor: colors.border, borderWidth: 1 }]}>
              <Text style={[styles.statValue, { color: colors.primary }]}>1,204</Text>
              <Text style={[styles.statLabel, { color: colors.textSecondary }]}>{t('home.liveBusesCount', 'Live Buses')}</Text>
            </View>
            <View style={[styles.statCard, { backgroundColor: colors.card, borderColor: colors.border, borderWidth: 1 }]}>
              <Text style={[styles.statValue, { color: colors.primary }]}>8,432</Text>
              <Text style={[styles.statLabel, { color: colors.textSecondary }]}>{t('home.contributorsCount', 'Contributors')}</Text>
            </View>
          </View>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  header: { padding: 20, paddingBottom: 24, borderBottomLeftRadius: 24, borderBottomRightRadius: 24 },
  headerTop: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 },
  title: { fontSize: 28, fontWeight: 'bold', color: '#FFF' },
  subtitle: { fontSize: 14, color: '#E0F2F1', marginBottom: 16 },
  searchContainer: { marginTop: 4 },
  content: { flex: 1, paddingTop: 14 },
  quickActionsRow: { flexDirection: 'row', gap: 10, paddingHorizontal: 16, marginBottom: 16 },
  actionBtn: { flex: 1, alignItems: 'center', padding: 12, borderRadius: 14, borderWidth: 1, gap: 6 },
  actionIcon: { padding: 10, borderRadius: 12 },
  actionLabel: { fontSize: 11, fontWeight: 'bold', textAlign: 'center' },
  demoBanner: { flexDirection: 'row', gap: 6, backgroundColor: '#E65100', padding: 10, alignItems: 'center', justifyContent: 'center', marginHorizontal: 16, borderRadius: 10, marginBottom: 20 },
  demoText: { color: '#FFF', fontWeight: 'bold', fontSize: 12 },
  section: { marginBottom: 24 },
  sectionTitle: { fontSize: 18, fontWeight: 'bold', paddingHorizontal: 16, marginBottom: 12 },
  hScroll: { paddingHorizontal: 16, gap: 12 },
  cardWrapper: { width: 300, marginRight: 12 },
  statsGrid: { flexDirection: 'row', paddingHorizontal: 16, gap: 12 },
  statCard: { flex: 1, padding: 16, borderRadius: 14, alignItems: 'center', elevation: 2 },
  statValue: { fontSize: 24, fontWeight: 'bold', marginBottom: 4 },
  statLabel: { fontSize: 12 }
});
