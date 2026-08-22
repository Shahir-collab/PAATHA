import React, { useState } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { useTheme } from '@/theme';
import { Ionicons } from '@expo/vector-icons';
import { BusTypeLabel } from '@/components/bus/BusTypeLabel';
import { DataSourceBadge } from '@/components/bus/DataSourceBadge';

const DEMO_UPCOMING_BUSES = [
  { busId: 'b1', serviceName: 'Palakkad - Trivandrum Swift', busType: 'SWIFT', destination: 'Trivandrum', etaMinutes: 5, dataSource: 'LIVE', distanceKm: 2.1 },
  { busId: 'b2', serviceName: 'Thrissur - Kozhikode Low Floor', busType: 'LOW_FLOOR_AC', destination: 'Kozhikode', etaMinutes: 14, dataSource: 'LIVE', distanceKm: 6.8 },
  { busId: 'b3', serviceName: 'Guruvayur - Pathanamthitta Fast', busType: 'FAST', destination: 'Pathanamthitta', etaMinutes: 28, dataSource: 'SCHEDULED', distanceKm: 14.5 },
];

export default function StopDetailScreen() {
  const { id } = useLocalSearchParams();
  const { colors } = useTheme();
  const router = useRouter();
  const [isSaved, setIsSaved] = useState(false);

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
        <Text style={[styles.headerTitle, { color: colors.text }]}>Bus Stop Details</Text>
        <TouchableOpacity onPress={() => setIsSaved(!isSaved)} style={styles.favBtn}>
          <Ionicons name={isSaved ? 'heart' : 'heart-outline'} size={24} color={isSaved ? colors.error : colors.text} />
        </TouchableOpacity>
      </View>

      <ScrollView contentContainerStyle={styles.content}>
        {/* Stop Info Banner */}
        <View style={[styles.card, { backgroundColor: colors.card, borderColor: colors.border }]}>
          <View style={[styles.iconWrap, { backgroundColor: colors.primaryLight }]}>
            <Ionicons name="location" size={28} color={colors.primary} />
          </View>
          <View style={styles.stopTextWrap}>
            <Text style={[styles.stopName, { color: colors.text }]}>
              {id === 's2' ? 'Thrissur Sakthan Stand' : 'Palakkad KSRTC Stand'}
            </Text>
            <Text style={[styles.stopMl, { color: colors.primary }]}>
              {id === 's2' ? 'തൃശ്ശൂർ ശക്തൻ സ്റ്റാൻഡ്' : 'പാലക്കാട് കെ.എസ്.ആർ.ടി.സി'}
            </Text>
            <Text style={[styles.stopSub, { color: colors.textSecondary }]}>
              District: {id === 's2' ? 'Thrissur' : 'Palakkad'} • Central Depot Station
            </Text>
          </View>
        </View>

        {/* Upcoming Buses Section */}
        <Text style={[styles.sectionTitle, { color: colors.text }]}>Upcoming Live Buses</Text>
        <View style={styles.busList}>
          {DEMO_UPCOMING_BUSES.map((bus) => (
            <TouchableOpacity
              key={bus.busId}
              onPress={() => router.push(`/bus/${bus.busId}`)}
              style={[styles.busCard, { backgroundColor: colors.card, borderColor: colors.border }]}
            >
              <View style={styles.busHeader}>
                <BusTypeLabel busType={bus.busType} size="sm" />
                <DataSourceBadge source={bus.dataSource as any} />
              </View>
              <Text style={[styles.busTitle, { color: colors.text }]}>{bus.serviceName}</Text>
              <Text style={[styles.busDest, { color: colors.textSecondary }]}>Heading to {bus.destination}</Text>
              <View style={[styles.etaRow, { borderTopColor: colors.border }]}>
                <Text style={[styles.etaVal, { color: colors.primary }]}>Arriving in {bus.etaMinutes} mins</Text>
                <Text style={[styles.distText, { color: colors.textTertiary }]}>{bus.distanceKm} km away</Text>
              </View>
            </TouchableOpacity>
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
  headerTitle: { flex: 1, fontSize: 18, fontWeight: 'bold' },
  favBtn: { padding: 4 },
  content: { padding: 16 },
  card: { flexDirection: 'row', padding: 16, borderRadius: 14, borderWidth: 1, gap: 14, marginBottom: 20 },
  iconWrap: { width: 50, height: 50, borderRadius: 12, justifyContent: 'center', alignItems: 'center' },
  stopTextWrap: { flex: 1 },
  stopName: { fontSize: 18, fontWeight: 'bold', marginBottom: 2 },
  stopMl: { fontSize: 14, fontWeight: '600', marginBottom: 4 },
  stopSub: { fontSize: 12 },
  sectionTitle: { fontSize: 16, fontWeight: 'bold', marginBottom: 12 },
  busList: { gap: 12 },
  busCard: { padding: 16, borderRadius: 14, borderWidth: 1, gap: 8 },
  busHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  busTitle: { fontSize: 16, fontWeight: 'bold' },
  busDest: { fontSize: 13 },
  etaRow: { flexDirection: 'row', justifyContent: 'space-between', borderTopWidth: 1, paddingTop: 10, marginTop: 4 },
  etaVal: { fontSize: 14, fontWeight: 'bold' },
  distText: { fontSize: 12 },
});

