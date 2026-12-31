import React from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, Alert } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { useTheme } from '@/theme';
import { Ionicons } from '@expo/vector-icons';
import { BusTypeLabel } from '@/components/bus/BusTypeLabel';
import { ConfidenceBadge } from '@/components/bus/ConfidenceBadge';
import { DataSourceBadge } from '@/components/bus/DataSourceBadge';
import { ConfidenceLevel, DataSource } from '@/types/bus';

const DEMO_TIMELINE = [
  { id: 't1', stopName: 'Palakkad KSRTC Bus Stand', time: '06:30 AM', status: 'DEPARTED', passed: true },
  { id: 't2', stopName: 'Alathur Junction', time: '07:05 AM', status: 'PASSED', passed: true },
  { id: 't3', stopName: 'Vadakkencherry Stop', time: '07:22 AM', status: 'APPROACHING', current: true },
  { id: 't4', stopName: 'Thrissur Sakthan Stand', time: '08:00 AM', status: 'SCHEDULED', next: true },
  { id: 't5', stopName: 'Ernakulam Vyttila Mobility Hub', time: '09:45 AM', status: 'SCHEDULED' },
];

export default function BusDetailScreen() {
  const { id } = useLocalSearchParams();
  const { colors } = useTheme();
  const router = useRouter();

  const handleStartTracking = () => {
    Alert.alert('Passenger Telemetry Started', 'You are now contributing anonymous location updates for this bus!');
    router.push('/journey/active');
  };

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
        <View style={styles.headerInfo}>
          <Text style={[styles.headerTitle, { color: colors.text }]}>Bus #{id || 'KL-15-A-1001'}</Text>
          <Text style={[styles.headerSub, { color: colors.textSecondary }]}>Palakkad ➔ Trivandrum</Text>
        </View>
      </View>

      <ScrollView contentContainerStyle={styles.content}>
        {/* Main Status Card */}
        <View style={[styles.card, { backgroundColor: colors.card, borderColor: colors.border }]}>
          <View style={styles.badgeRow}>
            <BusTypeLabel busType="SWIFT" size="sm" />
            <DataSourceBadge source={DataSource.LIVE} />
            <ConfidenceBadge level={ConfidenceLevel.HIGH} />
          </View>

          <Text style={[styles.routeName, { color: colors.text }]}>
            Palakkad KSRTC ➔ Trivandrum Thampanoor
          </Text>
          <Text style={[styles.viaText, { color: colors.textSecondary }]}>
            via Thrissur, Ernakulam, Alappuzha (NH-544)
          </Text>

          <View style={[styles.statsGrid, { borderTopColor: colors.border }]}>
            <View style={styles.statBox}>
              <Ionicons name="speedometer-outline" size={18} color={colors.primary} />
              <Text style={[styles.statVal, { color: colors.text }]}>42 km/h</Text>
              <Text style={[styles.statSub, { color: colors.textSecondary }]}>Live Speed</Text>
            </View>
            <View style={styles.statBox}>
              <Ionicons name="time-outline" size={18} color={colors.primary} />
              <Text style={[styles.statVal, { color: colors.primary }]}>5 min ETA</Text>
              <Text style={[styles.statSub, { color: colors.textSecondary }]}>Next Stop</Text>
            </View>
            <View style={styles.statBox}>
              <Ionicons name="people-outline" size={18} color={colors.primary} />
              <Text style={[styles.statVal, { color: colors.text }]}>14</Text>
              <Text style={[styles.statSub, { color: colors.textSecondary }]}>Contributors</Text>
            </View>
          </View>
        </View>

        {/* Timeline Section */}
        <Text style={[styles.sectionTitle, { color: colors.text }]}>Live Route Timeline</Text>
        <View style={[styles.timelineCard, { backgroundColor: colors.card, borderColor: colors.border }]}>
          {DEMO_TIMELINE.map((item, idx) => (
            <View key={item.id} style={styles.timelineRow}>
              <View style={styles.leftCol}>
                <View
                  style={[
                    styles.nodeDot,
                    {
                      backgroundColor: item.current ? colors.primary : item.passed ? colors.primaryLight : colors.border,
                      borderColor: item.current ? colors.primary : 'transparent',
                      borderWidth: item.current ? 3 : 0,
                    },
                  ]}
                />
                {idx < DEMO_TIMELINE.length - 1 && (
                  <View
                    style={[
                      styles.nodeLine,
                      { backgroundColor: item.passed ? colors.primary : colors.border },
                    ]}
                  />
                )}
              </View>
              <View style={styles.rightCol}>
                <View style={styles.stopInfo}>
                  <Text style={[styles.stopName, { color: colors.text }, item.current && { color: colors.primary, fontWeight: 'bold' }]}>
                    {item.stopName}
                  </Text>
                  <Text style={[styles.stopStatus, { color: item.current ? colors.primary : colors.textSecondary }]}>
                    {item.status} • {item.time}
                  </Text>
                </View>
              </View>
            </View>
          ))}
        </View>
      </ScrollView>

      {/* Footer Action */}
      <View style={[styles.footer, { backgroundColor: colors.surface, borderTopColor: colors.border }]}>
        <TouchableOpacity
          onPress={handleStartTracking}
          style={[styles.trackBtn, { backgroundColor: colors.primary }]}
        >
          <Ionicons name="location" size={20} color="#FFF" />
          <Text style={styles.trackBtnText}>Board & Contribute Telemetry</Text>
        </TouchableOpacity>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  header: { flexDirection: 'row', alignItems: 'center', padding: 16, borderBottomWidth: 1, gap: 12 },
  backBtn: { padding: 4 },
  headerInfo: { flex: 1 },
  headerTitle: { fontSize: 18, fontWeight: 'bold' },
  headerSub: { fontSize: 12 },
  content: { padding: 16, paddingBottom: 40 },
  card: { padding: 18, borderRadius: 14, borderWidth: 1, marginBottom: 20 },
  badgeRow: { flexDirection: 'row', gap: 8, alignItems: 'center', marginBottom: 12 },
  routeName: { fontSize: 18, fontWeight: 'bold', marginBottom: 4 },
  viaText: { fontSize: 12, marginBottom: 16 },
  statsGrid: { flexDirection: 'row', borderTopWidth: 1, paddingTop: 14, gap: 8 },
  statBox: { flex: 1, alignItems: 'center', gap: 2 },
  statVal: { fontSize: 14, fontWeight: 'bold' },
  statSub: { fontSize: 11 },
  sectionTitle: { fontSize: 16, fontWeight: 'bold', marginBottom: 12 },
  timelineCard: { padding: 18, borderRadius: 14, borderWidth: 1 },
  timelineRow: { flexDirection: 'row', minHeight: 54 },
  leftCol: { width: 30, alignItems: 'center' },
  nodeDot: { width: 14, height: 14, borderRadius: 7 },
  nodeLine: { width: 2, flex: 1, marginVertical: 2 },
  rightCol: { flex: 1, paddingBottom: 16 },
  stopInfo: { gap: 2 },
  stopName: { fontSize: 14, fontWeight: '600' },
  stopStatus: { fontSize: 11 },
  footer: { padding: 16, borderTopWidth: 1 },
  trackBtn: { flexDirection: 'row', padding: 16, borderRadius: 12, alignItems: 'center', justifyContent: 'center', gap: 8 },
  trackBtnText: { color: '#FFF', fontWeight: 'bold', fontSize: 15 },
});

