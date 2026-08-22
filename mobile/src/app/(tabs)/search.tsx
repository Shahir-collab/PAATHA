import React, { useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  ActivityIndicator,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useTheme } from '@/theme';
import { useTranslation } from 'react-i18next';
import { useRouter } from 'expo-router';
import { SearchBar } from '@/components/ui/SearchBar';
import { BusCard } from '@/components/bus/BusCard';
import { Ionicons } from '@expo/vector-icons';
import { api } from '@/services/api';

const POPULAR_SEARCHES = [
  'Palakkad',
  'Thrissur',
  'Ernakulam',
  'Trivandrum',
  'Kozhikode',
  'KSRTC Swift',
  'Super Fast',
  'Kottayam',
];

const LOCAL_DEMO_DATA = {
  stops: [
    { id: 's1', name: 'Palakkad KSRTC Bus Stand', nameMl: 'പാലക്കാട് കെ.എസ്.ആർ.ടി.സി', district: 'Palakkad', landmark: 'Central Stadium' },
    { id: 's2', name: 'Thrissur Sakthan Stand', nameMl: 'തൃശ്ശൂർ ശക്തൻ സ്റ്റാൻഡ്', district: 'Thrissur', landmark: 'Sakthan Nagar' },
    { id: 's3', name: 'Vytila Mobility Hub', nameMl: 'വൈറ്റില മൊബിലിറ്റി ഹബ്ബ്', district: 'Ernakulam', landmark: 'NH Bypass' },
    { id: 's4', name: 'Thiruvananthapuram Thampanoor', nameMl: 'തമ്പാനൂർ തിരുവനന്തപുരം', district: 'Trivandrum', landmark: 'Opp. Railway Station' },
    { id: 's5', name: 'Kozhikode New Bus Stand', nameMl: 'കോഴിക്കോട് പുതിയ ബസ് സ്റ്റാന്റ്', district: 'Kozhikode', landmark: 'Mavoor Road' },
  ],
  services: [
    { id: 'b1', displayId: 'KL-15-A-1001', serviceName: 'Palakkad - Trivandrum Swift Super Fast', busType: 'SWIFT', origin: 'Palakkad', destination: 'Trivandrum', viaText: 'Thrissur, Ernakulam', confidenceLevel: 'HIGH', contributorCount: 14, dataSource: 'LIVE' },
    { id: 'b2', displayId: 'KL-15-A-2045', serviceName: 'Thrissur - Kozhikode Low Floor AC', busType: 'LOW_FLOOR_AC', origin: 'Thrissur', destination: 'Kozhikode', viaText: 'Kuttippuram', confidenceLevel: 'HIGH', contributorCount: 8, dataSource: 'LIVE' },
    { id: 'b3', displayId: 'KL-15-A-3312', serviceName: 'Ernakulam - Sulthan Bathery Garuda AC', busType: 'GARUDA', origin: 'Ernakulam', destination: 'Sulthan Bathery', viaText: 'Calicut', confidenceLevel: 'MEDIUM', contributorCount: 4, dataSource: 'SCHEDULED' },
    { id: 'b4', displayId: 'KL-15-A-4109', serviceName: 'Guruvayur - Pathanamthitta Fast Passenger', busType: 'FAST', origin: 'Guruvayur', destination: 'Pathanamthitta', viaText: 'Kottayam', confidenceLevel: 'HIGH', contributorCount: 11, dataSource: 'LIVE' },
  ],
  routes: [
    { id: 'r1', name: 'NH-544 Palakkad - Ernakulam Corridor', origin: 'Palakkad', destination: 'Ernakulam', distanceKm: 142.5 },
    { id: 'r2', name: 'MC Road Trivandrum - Angamaly', origin: 'Trivandrum', destination: 'Angamaly', distanceKm: 240.0 },
    { id: 'r3', name: 'Coastal Highway Ernakulam - Kozhikode', origin: 'Ernakulam', destination: 'Kozhikode', distanceKm: 178.0 },
  ],
};

type FilterCategory = 'all' | 'services' | 'stops' | 'routes';

export default function SearchScreen() {
  const { colors } = useTheme();
  const { t } = useTranslation();
  const router = useRouter();

  const [query, setQuery] = useState('');
  const [activeFilter, setActiveFilter] = useState<FilterCategory>('all');
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<{ stops: any[]; services: any[]; routes: any[] }>({
    stops: [],
    services: [],
    routes: [],
  });

  const performSearch = async (text: string) => {
    setQuery(text);
    if (!text.trim()) {
      setResults({ stops: [], services: [], routes: [] });
      return;
    }

    setLoading(true);
    try {
      const data = await api.search.search(text.trim());
      if (data && (data.stops?.length || data.services?.length || data.routes?.length)) {
        setResults(data);
      } else {
        throw new Error('Fallback');
      }
    } catch {
      // Local rich fallback
      const q = text.toLowerCase();
      setResults({
        stops: LOCAL_DEMO_DATA.stops.filter(
          (s) => s.name.toLowerCase().includes(q) || s.district.toLowerCase().includes(q) || (s.nameMl && s.nameMl.includes(q))
        ),
        services: LOCAL_DEMO_DATA.services.filter(
          (s) => s.serviceName.toLowerCase().includes(q) || s.origin.toLowerCase().includes(q) || s.destination.toLowerCase().includes(q) || s.busType.toLowerCase().includes(q)
        ),
        routes: LOCAL_DEMO_DATA.routes.filter(
          (r) => r.name.toLowerCase().includes(q) || r.origin.toLowerCase().includes(q) || r.destination.toLowerCase().includes(q)
        ),
      });
    } finally {
      setLoading(false);
    }
  };

  const totalResults =
    (results.services?.length || 0) + (results.stops?.length || 0) + (results.routes?.length || 0);

  return (
    <SafeAreaView style={[styles.container, { backgroundColor: colors.background }]}>
      {/* Search Header */}
      <View style={[styles.header, { backgroundColor: colors.surface, borderBottomColor: colors.border }]}>
        <Text style={[styles.headerTitle, { color: colors.text }]}>{t('search.title', 'Search')}</Text>
        <SearchBar
          value={query}
          onChangeText={performSearch}
          placeholder={t('search.placeholder', 'Search bus stands, routes, bus numbers...')}
        />

        {/* Filter Categories */}
        <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.filterBar}>
          {(['all', 'services', 'stops', 'routes'] as FilterCategory[]).map((cat) => (
            <TouchableOpacity
              key={cat}
              onPress={() => setActiveFilter(cat)}
              style={[
                styles.chip,
                {
                  backgroundColor: activeFilter === cat ? colors.primary : colors.surfaceVariant,
                },
              ]}
            >
              <Text
                style={[
                  styles.chipText,
                  { color: activeFilter === cat ? '#FFF' : colors.textSecondary },
                ]}
              >
                {cat.toUpperCase()}
              </Text>
            </TouchableOpacity>
          ))}
        </ScrollView>
      </View>

      {/* Main Content */}
      <ScrollView style={styles.content}>
        {/* Popular Searches when query is empty */}
        {!query.trim() && (
          <View style={styles.section}>
            <Text style={[styles.sectionTitle, { color: colors.textSecondary }]}>
              Popular Destinations & Routes
            </Text>
            <View style={styles.popularWrap}>
              {POPULAR_SEARCHES.map((item) => (
                <TouchableOpacity
                  key={item}
                  onPress={() => performSearch(item)}
                  style={[styles.popularTag, { backgroundColor: colors.surfaceVariant, borderColor: colors.border }]}
                >
                  <Ionicons name="search-outline" size={14} color={colors.primary} />
                  <Text style={[styles.popularText, { color: colors.text }]}>{item}</Text>
                </TouchableOpacity>
              ))}
            </View>
          </View>
        )}

        {/* Loading Spinner */}
        {loading && <ActivityIndicator size="large" color={colors.primary} style={{ margin: 30 }} />}

        {/* Search Results */}
        {query.trim() && !loading && (
          <View style={styles.resultsContainer}>
            {totalResults === 0 ? (
              <View style={styles.emptyState}>
                <Ionicons name="bus-outline" size={48} color={colors.textTertiary} />
                <Text style={[styles.emptyText, { color: colors.textSecondary }]}>
                  No buses or stops found matching "{query}"
                </Text>
              </View>
            ) : (
              <>
                {/* Services / Buses Section */}
                {(activeFilter === 'all' || activeFilter === 'services') && results.services?.length > 0 && (
                  <View style={styles.resultGroup}>
                    <Text style={[styles.groupHeader, { color: colors.primary }]}>
                      BUSES & SERVICES ({results.services.length})
                    </Text>
                    {results.services.map((bus) => (
                      <TouchableOpacity
                        key={bus.id}
                        onPress={() => router.push(`/bus/${bus.id}`)}
                        style={styles.cardItem}
                      >
                        <BusCard bus={bus} />
                      </TouchableOpacity>
                    ))}
                  </View>
                )}

                {/* Stops Section */}
                {(activeFilter === 'all' || activeFilter === 'stops') && results.stops?.length > 0 && (
                  <View style={styles.resultGroup}>
                    <Text style={[styles.groupHeader, { color: colors.primary }]}>
                      BUS STOPS & STANDS ({results.stops.length})
                    </Text>
                    {results.stops.map((stop) => (
                      <TouchableOpacity
                        key={stop.id}
                        onPress={() => router.push(`/stop/${stop.id}`)}
                        style={[styles.resultCard, { backgroundColor: colors.card, borderColor: colors.border }]}
                      >
                        <View style={[styles.iconWrap, { backgroundColor: colors.primaryLight }]}>
                          <Ionicons name="location" size={20} color={colors.primary} />
                        </View>
                        <View style={styles.cardInfo}>
                          <Text style={[styles.cardTitle, { color: colors.text }]}>{stop.name}</Text>
                          {stop.nameMl && (
                            <Text style={[styles.cardSubMl, { color: colors.primary }]}>{stop.nameMl}</Text>
                          )}
                          <Text style={[styles.cardSub, { color: colors.textSecondary }]}>
                            {stop.district} District • {stop.landmark || 'Bus Stop'}
                          </Text>
                        </View>
                        <Ionicons name="chevron-forward" size={20} color={colors.textTertiary} />
                      </TouchableOpacity>
                    ))}
                  </View>
                )}

                {/* Routes Section */}
                {(activeFilter === 'all' || activeFilter === 'routes') && results.routes?.length > 0 && (
                  <View style={styles.resultGroup}>
                    <Text style={[styles.groupHeader, { color: colors.primary }]}>
                      ROUTES ({results.routes.length})
                    </Text>
                    {results.routes.map((routeItem) => (
                      <TouchableOpacity
                        key={routeItem.id}
                        onPress={() => router.push(`/route/${routeItem.id}`)}
                        style={[styles.resultCard, { backgroundColor: colors.card, borderColor: colors.border }]}
                      >
                        <View style={[styles.iconWrap, { backgroundColor: colors.secondaryLight }]}>
                          <Ionicons name="git-network" size={20} color={colors.secondary} />
                        </View>
                        <View style={styles.cardInfo}>
                          <Text style={[styles.cardTitle, { color: colors.text }]}>{routeItem.name}</Text>
                          <Text style={[styles.cardSub, { color: colors.textSecondary }]}>
                            {routeItem.origin} ➔ {routeItem.destination} ({routeItem.distanceKm} km)
                          </Text>
                        </View>
                        <Ionicons name="chevron-forward" size={20} color={colors.textTertiary} />
                      </TouchableOpacity>
                    ))}
                  </View>
                )}
              </>
            )}
          </View>
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  header: { padding: 16, borderBottomWidth: 1, gap: 12 },
  headerTitle: { fontSize: 24, fontWeight: 'bold' },
  filterBar: { flexDirection: 'row', marginTop: 4 },
  chip: { paddingHorizontal: 14, paddingVertical: 6, borderRadius: 16, marginRight: 8 },
  chipText: { fontSize: 12, fontWeight: 'bold' },
  content: { flex: 1, padding: 16 },
  section: { marginBottom: 24 },
  sectionTitle: { fontSize: 13, fontWeight: 'bold', textTransform: 'uppercase', marginBottom: 12, letterSpacing: 0.5 },
  popularWrap: { flexDirection: 'row', flexWrap: 'wrap', gap: 8 },
  popularTag: { flexDirection: 'row', alignItems: 'center', gap: 6, paddingHorizontal: 12, paddingVertical: 8, borderRadius: 20, borderWidth: 1 },
  popularText: { fontSize: 13, fontWeight: '500' },
  resultsContainer: { gap: 16, paddingBottom: 40 },
  emptyState: { alignItems: 'center', justifyContent: 'center', paddingTop: 60, gap: 12 },
  emptyText: { fontSize: 14, textAlign: 'center' },
  resultGroup: { gap: 10, marginBottom: 16 },
  groupHeader: { fontSize: 12, fontWeight: 'bold', letterSpacing: 0.8, marginBottom: 4 },
  cardItem: { marginBottom: 8 },
  resultCard: { flexDirection: 'row', alignItems: 'center', padding: 14, borderRadius: 12, borderWidth: 1, gap: 12, marginBottom: 8 },
  iconWrap: { padding: 10, borderRadius: 10 },
  cardInfo: { flex: 1 },
  cardTitle: { fontSize: 15, fontWeight: 'bold', marginBottom: 2 },
  cardSubMl: { fontSize: 13, fontWeight: '600', marginBottom: 2 },
  cardSub: { fontSize: 12 },
});

