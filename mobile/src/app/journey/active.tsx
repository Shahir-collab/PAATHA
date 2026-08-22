import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView, Alert } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useRouter } from 'expo-router';
import { useTheme } from '@/theme';
import { Ionicons } from '@expo/vector-icons';

export default function ActiveJourneyScreen() {
  const { colors } = useTheme();
  const router = useRouter();

  const handleBack = () => {
    if (router.canGoBack()) {
      router.back();
    } else {
      router.push('/(tabs)');
    }
  };

  const handleEndJourney = () => {
    Alert.alert('Journey Ended', 'Telemetry contribution stopped. Thank you for using PAATHA!');
    handleBack();
  };

  return (
    <SafeAreaView style={[styles.container, { backgroundColor: colors.background }]}>
      {/* Header */}
      <View style={[styles.header, { backgroundColor: colors.primary }]}>
        <TouchableOpacity onPress={handleBack} style={styles.backBtn}>
          <Ionicons name="arrow-back" size={24} color="#FFF" />
        </TouchableOpacity>
        <Text style={styles.title}>Active Passenger Tracking</Text>
      </View>

      <ScrollView contentContainerStyle={styles.content}>
        {/* Live Status Banner */}
        <View style={styles.statusBanner}>
          <View style={styles.pulseDot} />
          <Text style={styles.statusText}>ON BUS (LIVE SENSING)</Text>
        </View>

        {/* Telemetry Stats Card */}
        <View style={[styles.card, { backgroundColor: colors.card, borderColor: colors.border }]}>
          <Text style={[styles.busTitle, { color: colors.text }]}>Palakkad - Trivandrum Swift Super Fast</Text>
          <Text style={[styles.busSub, { color: colors.textSecondary }]}>Bus KL-15-A-1001 • Highway Corridor</Text>

          <View style={[styles.grid, { borderTopColor: colors.border }]}>
            <View style={styles.gridBox}>
              <Text style={[styles.gridVal, { color: colors.primary }]}>44 km/h</Text>
              <Text style={[styles.gridSub, { color: colors.textSecondary }]}>Sensed Speed</Text>
            </View>
            <View style={styles.gridBox}>
              <Text style={[styles.gridVal, { color: colors.primary }]}>HIGH (94%)</Text>
              <Text style={[styles.gridSub, { color: colors.textSecondary }]}>Confidence</Text>
            </View>
            <View style={styles.gridBox}>
              <Text style={[styles.gridVal, { color: colors.primary }]}>14</Text>
              <Text style={[styles.gridSub, { color: colors.textSecondary }]}>Contributors</Text>
            </View>
          </View>
        </View>

        {/* Next Stop Card */}
        <View style={[styles.nextStopCard, { backgroundColor: colors.card, borderColor: colors.border }]}>
          <Ionicons name="navigate-circle" size={32} color={colors.primary} />
          <View style={styles.nextInfo}>
            <Text style={[styles.nextLabel, { color: colors.textSecondary }]}>NEXT STOP ARRIVAL</Text>
            <Text style={[styles.nextStopName, { color: colors.text }]}>Vadakkencherry Junction</Text>
            <Text style={[styles.nextEta, { color: colors.primary }]}>ETA: ~4 mins (2.4 km)</Text>
          </View>
        </View>

        {/* Privacy Note */}
        <View style={styles.privacyNote}>
          <Ionicons name="shield-checkmark" size={16} color={colors.primary} />
          <Text style={[styles.privacyText, { color: colors.textSecondary }]}>
            Your location is transmitted anonymously. Tracking will auto-stop when you exit the bus.
          </Text>
        </View>
      </ScrollView>

      {/* Footer Exit Button */}
      <View style={[styles.footer, { backgroundColor: colors.surface, borderTopColor: colors.border }]}>
        <TouchableOpacity style={[styles.endBtn, { borderColor: colors.error }]} onPress={handleEndJourney}>
          <Ionicons name="log-out-outline" size={20} color={colors.error} />
          <Text style={[styles.endBtnText, { color: colors.error }]}>Exit Bus & Stop Tracking</Text>
        </TouchableOpacity>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  header: { flexDirection: 'row', alignItems: 'center', padding: 16, gap: 12 },
  backBtn: { padding: 4 },
  title: { fontSize: 20, fontWeight: 'bold', color: '#FFF' },
  content: { padding: 16 },
  statusBanner: { flexDirection: 'row', alignItems: 'center', justifyContent: 'center', backgroundColor: '#1B7D3C', padding: 12, borderRadius: 10, gap: 8, marginBottom: 16 },
  pulseDot: { width: 10, height: 10, borderRadius: 5, backgroundColor: '#FFF' },
  statusText: { color: '#FFF', fontWeight: 'bold', fontSize: 14 },
  card: { padding: 18, borderRadius: 14, borderWidth: 1, marginBottom: 16 },
  busTitle: { fontSize: 18, fontWeight: 'bold', marginBottom: 4 },
  busSub: { fontSize: 12, marginBottom: 16 },
  grid: { flexDirection: 'row', borderTopWidth: 1, paddingTop: 14, gap: 8 },
  gridBox: { flex: 1, alignItems: 'center' },
  gridVal: { fontSize: 13, fontWeight: 'bold', marginBottom: 2 },
  gridSub: { fontSize: 11 },
  nextStopCard: { flexDirection: 'row', alignItems: 'center', padding: 16, borderRadius: 14, borderWidth: 1, gap: 14, marginBottom: 16 },
  nextInfo: { flex: 1, gap: 2 },
  nextLabel: { fontSize: 10, fontWeight: 'bold', letterSpacing: 0.8 },
  nextStopName: { fontSize: 16, fontWeight: 'bold' },
  nextEta: { fontSize: 13, fontWeight: 'bold' },
  privacyNote: { flexDirection: 'row', alignItems: 'center', gap: 8, paddingHorizontal: 4 },
  privacyText: { flex: 1, fontSize: 12, lineHeight: 16 },
  footer: { padding: 16, borderTopWidth: 1 },
  endBtn: { flexDirection: 'row', padding: 16, borderRadius: 12, alignItems: 'center', justifyContent: 'center', borderWidth: 1.5, gap: 8 },
  endBtnText: { fontWeight: 'bold', fontSize: 15 },
});

