import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useTheme } from '@/theme';
import { useJourney } from '@/hooks/useJourney';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { useTranslation } from 'react-i18next';

const RECENT_JOURNEYS = [
  { id: 'j1', service: 'Palakkad - Trivandrum Swift', date: 'Yesterday, 07:30 AM', origin: 'Palakkad KSRTC', dest: 'Thrissur Sakthan', duration: '1h 45m', status: 'COMPLETED' },
  { id: 'j2', service: 'Thrissur - Kozhikode AC', date: '18 Aug, 09:15 AM', origin: 'Thrissur', dest: 'Kozhikode', duration: '2h 10m', status: 'COMPLETED' },
];

export default function JourneysScreen() {
  const { colors } = useTheme();
  const { activeJourney } = useJourney();
  const router = useRouter();
  const { t } = useTranslation();

  return (
    <SafeAreaView style={[styles.container, { backgroundColor: colors.background }]}>
      <ScrollView style={styles.content}>
        <Text style={[styles.title, { color: colors.text }]}>{t('journeys.title', 'My Journeys')}</Text>
        
        {activeJourney ? (
          <View style={[styles.card, { backgroundColor: colors.card, borderColor: colors.primary, borderWidth: 2 }]}>
            <View style={styles.activeHeader}>
              <View style={[styles.dot, { backgroundColor: colors.primary }]} />
              <Text style={{ color: colors.primary, fontWeight: 'bold', fontSize: 13 }}>{t('journeys.activeTracking', 'ACTIVE PASSENGER TRACKING')}</Text>
            </View>
            <TouchableOpacity onPress={() => router.push('/journey/active')} style={[styles.btn, { backgroundColor: colors.primary }]}>
              <Text style={styles.btnText}>{t('journeys.viewLive', 'View Live Journey')}</Text>
            </TouchableOpacity>
          </View>
        ) : (
          <TouchableOpacity onPress={() => router.push('/journey/active')} style={[styles.btn, { backgroundColor: colors.primary }]}>
            <Ionicons name="bus" size={20} color="#FFF" style={{ marginRight: 8 }} />
            <Text style={styles.btnText}>{t('journeys.startTracking', 'Start & Track New Journey')}</Text>
          </TouchableOpacity>
        )}

        <View style={styles.historySection}>
          <Text style={[styles.sectionTitle, { color: colors.textSecondary }]}>{t('journeys.recentHistory', 'RECENT TRIP HISTORY')}</Text>
          {RECENT_JOURNEYS.map((j) => (
            <View key={j.id} style={[styles.historyCard, { backgroundColor: colors.card, borderColor: colors.border }]}>
              <View style={styles.historyHeader}>
                <Text style={[styles.historyTitle, { color: colors.text }]}>{j.service}</Text>
                <Text style={[styles.badge, { backgroundColor: colors.primaryLight, color: colors.primary }]}>{t('journeys.completed', j.status)}</Text>
              </View>
              <Text style={[styles.historySub, { color: colors.textSecondary }]}>
                {j.origin} ➔ {j.dest}
              </Text>
              <View style={styles.historyMeta}>
                <Ionicons name="time-outline" size={14} color={colors.textSecondary} />
                <Text style={[styles.metaText, { color: colors.textSecondary }]}>{j.date} • {j.duration}</Text>
              </View>
            </View>
          ))}
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  content: { padding: 20 },
  title: { fontSize: 28, fontWeight: 'bold', marginBottom: 20 },
  card: { padding: 20, borderRadius: 14, marginBottom: 24 },
  activeHeader: { flexDirection: 'row', alignItems: 'center', gap: 8, marginBottom: 12 },
  dot: { width: 8, height: 8, borderRadius: 4 },
  btn: { flexDirection: 'row', padding: 16, borderRadius: 12, alignItems: 'center', justifyContent: 'center', marginBottom: 24 },
  btnText: { color: '#FFF', fontWeight: 'bold', fontSize: 16 },
  historySection: { gap: 12 },
  sectionTitle: { fontSize: 12, fontWeight: 'bold', letterSpacing: 0.8, marginBottom: 8 },
  historyCard: { padding: 16, borderRadius: 12, borderWidth: 1, gap: 6 },
  historyHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  historyTitle: { fontSize: 15, fontWeight: 'bold' },
  badge: { fontSize: 10, fontWeight: 'bold', paddingHorizontal: 8, paddingVertical: 4, borderRadius: 6 },
  historySub: { fontSize: 13, fontWeight: '500' },
  historyMeta: { flexDirection: 'row', alignItems: 'center', gap: 4, marginTop: 4 },
  metaText: { fontSize: 12 }
});

