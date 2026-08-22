import React from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { useTheme } from '@/theme';
import { Ionicons } from '@expo/vector-icons';

const DEMO_ROUTE_STOPS = [
  { seq: 1, name: 'Palakkad KSRTC Stand', ml: 'പാലക്കാട് കെ.എസ്.ആർ.ടി.സി', dist: '0.0 km' },
  { seq: 2, name: 'Alathur Swaraj Bus Stand', ml: 'ആലത്തൂർ', dist: '24.0 km' },
  { seq: 3, name: 'Vadakkencherry Junction', ml: 'വടക്കഞ്ചേരി', dist: '34.5 km' },
  { seq: 4, name: 'Mannuthy Bypass', ml: 'മണ്ണൂത്തി', dist: '62.0 km' },
  { seq: 5, name: 'Thrissur Sakthan Stand', ml: 'തൃശ്ശൂർ ശക്തൻ സ്റ്റാൻഡ്', dist: '68.0 km' },
  { seq: 6, name: 'Chalakudy Bus Station', ml: 'ചാലക്കുടി', dist: '98.5 km' },
  { seq: 7, name: 'Angamaly KSRTC', ml: 'അങ്കമാലി', dist: '114.0 km' },
  { seq: 8, name: 'Ernakulam Vyttila Mobility Hub', ml: 'വൈറ്റില മൊബിലിറ്റി ഹബ്ബ്', dist: '142.5 km' },
];

export default function RouteDetailScreen() {
  const { id } = useLocalSearchParams();
  const { colors } = useTheme();
  const router = useRouter();

  const handleBack = () => {
    if (router.canGoBack()) {
      router.back();
    } else {
      router.push('/(tabs)');
    }
  };

  return (
    <SafeAreaView style={[styles.container, { backgroundColor: colors.background }]}>
      {/* Header */}
      <View style={[styles.header, { backgroundColor: colors.surface, borderBottomColor: colors.border }]}>
        <TouchableOpacity onPress={handleBack} style={styles.backBtn}>
          <Ionicons name="arrow-back" size={24} color={colors.text} />
        </TouchableOpacity>
        <Text style={[styles.headerTitle, { color: colors.text }]}>Route Corridor</Text>
      </View>

      <ScrollView contentContainerStyle={styles.content}>
        {/* Banner */}
        <View style={[styles.card, { backgroundColor: colors.card, borderColor: colors.border }]}>
          <View style={[styles.iconWrap, { backgroundColor: colors.secondaryLight }]}>
            <Ionicons name="git-network" size={26} color={colors.secondary} />
          </View>
          <View style={styles.cardInfo}>
            <Text style={[styles.routeName, { color: colors.text }]}>
              {id === 'r2' ? 'MC Road Trivandrum - Angamaly' : 'NH-544 Palakkad - Ernakulam Corridor'}
            </Text>
            <Text style={[styles.routeSub, { color: colors.textSecondary }]}>
              Total Distance: {id === 'r2' ? '240.0 km' : '142.5 km'} • 8 Major Stops
            </Text>
            <View style={styles.activeBusesBadge}>
              <Ionicons name="bus" size={14} color={colors.primary} />
              <Text style={[styles.activeText, { color: colors.primary }]}>6 Live Buses Active on Route</Text>
            </View>
          </View>
        </View>

        {/* Route Stops Sequence */}
        <Text style={[styles.sectionTitle, { color: colors.text }]}>Stop Sequence Timeline</Text>
        <View style={[styles.stopsCard, { backgroundColor: colors.card, borderColor: colors.border }]}>
          {DEMO_ROUTE_STOPS.map((stop, idx) => (
            <View key={stop.seq} style={styles.stopRow}>
              <View style={styles.seqBadge}>
                <Text style={styles.seqText}>{stop.seq}</Text>
              </View>
              <View style={styles.stopTextWrap}>
                <Text style={[styles.stopName, { color: colors.text }]}>{stop.name}</Text>
                <Text style={[styles.stopMl, { color: colors.primary }]}>{stop.ml}</Text>
              </View>
              <Text style={[styles.distVal, { color: colors.textSecondary }]}>{stop.dist}</Text>
            </View>
          ))}
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  header: { flexDirection: 'row', alignItems: 'center', padding: 16, borderBottomWidth: 1, gap: 12 },
  backBtn: { padding: 4 },
  headerTitle: { fontSize: 20, fontWeight: 'bold' },
  content: { padding: 16 },
  card: { padding: 16, borderRadius: 14, borderWidth: 1, gap: 12, marginBottom: 20 },
  iconWrap: { width: 44, height: 44, borderRadius: 12, justifyContent: 'center', alignItems: 'center' },
  cardInfo: { gap: 4 },
  routeName: { fontSize: 18, fontWeight: 'bold' },
  routeSub: { fontSize: 12 },
  activeBusesBadge: { flexDirection: 'row', alignItems: 'center', gap: 6, marginTop: 4 },
  activeText: { fontSize: 13, fontWeight: 'bold' },
  sectionTitle: { fontSize: 16, fontWeight: 'bold', marginBottom: 12 },
  stopsCard: { padding: 16, borderRadius: 14, borderWidth: 1, gap: 14 },
  stopRow: { flexDirection: 'row', alignItems: 'center', gap: 12 },
  seqBadge: { width: 24, height: 24, borderRadius: 12, backgroundColor: '#1565C0', justifyContent: 'center', alignItems: 'center' },
  seqText: { color: '#FFF', fontSize: 12, fontWeight: 'bold' },
  stopTextWrap: { flex: 1 },
  stopName: { fontSize: 14, fontWeight: 'bold' },
  stopMl: { fontSize: 12, fontWeight: '600' },
  distVal: { fontSize: 12 },
});

