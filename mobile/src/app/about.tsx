import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useTheme } from '@/theme';
import { Ionicons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';

export default function AboutScreen() {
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
      <View style={[styles.header, { backgroundColor: colors.surface, borderBottomColor: colors.border }]}>
        <TouchableOpacity onPress={handleBack} style={styles.backBtn}>
          <Ionicons name="arrow-back" size={24} color={colors.text} />
        </TouchableOpacity>
        <Text style={[styles.headerTitle, { color: colors.text }]}>About PAATHA</Text>
      </View>

      <ScrollView style={styles.content}>
        <View style={styles.brandHero}>
          <View style={[styles.logoCircle, { backgroundColor: colors.primary }]}>
            <Ionicons name="bus-outline" size={44} color="#FFF" />
          </View>
          <Text style={[styles.brandTitle, { color: colors.text }]}>PAATHA</Text>
          <Text style={[styles.brandTag, { color: colors.primary }]}>Your Bus. Your Journey. Live.</Text>
          <Text style={[styles.versionText, { color: colors.textSecondary }]}>v1.1 (Crowdsourced Kerala MVP)</Text>
        </View>

        <View style={[styles.card, { backgroundColor: colors.card, borderColor: colors.border }]}>
          <Text style={[styles.cardTitle, { color: colors.text }]}>Mission</Text>
          <Text style={[styles.paragraph, { color: colors.textSecondary }]}>
            PAATHA is a hardware-free, crowdsourced real-time bus tracking intelligence platform for Kerala. By converting passenger smartphones into distributed GPS sensors, PAATHA tracks public buses without requiring expensive hardware installed on buses.
          </Text>
        </View>

        <View style={styles.statsRow}>
          {[
            { value: '12', label: 'Kerala Districts' },
            { value: '4,252', label: 'KSRTC Buses' },
            { value: '100%', label: 'Hardware Free' },
          ].map((stat) => (
            <View key={stat.label} style={[styles.statBox, { backgroundColor: colors.card, borderColor: colors.border }]}>
              <Text style={[styles.statVal, { color: colors.primary }]}>{stat.value}</Text>
              <Text style={[styles.statSub, { color: colors.textSecondary }]}>{stat.label}</Text>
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
  content: { flex: 1, padding: 16 },
  brandHero: { alignItems: 'center', paddingVertical: 24, gap: 6 },
  logoCircle: { width: 84, height: 84, borderRadius: 42, justifyContent: 'center', alignItems: 'center', marginBottom: 8 },
  brandTitle: { fontSize: 28, fontWeight: 'bold' },
  brandTag: { fontSize: 14, fontWeight: 'bold' },
  versionText: { fontSize: 12 },
  card: { padding: 18, borderRadius: 14, borderWidth: 1, marginBottom: 16, gap: 6 },
  cardTitle: { fontSize: 16, fontWeight: 'bold' },
  paragraph: { fontSize: 13, lineHeight: 18 },
  statsRow: { flexDirection: 'row', gap: 10, marginBottom: 30 },
  statBox: { flex: 1, padding: 14, borderRadius: 12, borderWidth: 1, alignItems: 'center' },
  statVal: { fontSize: 20, fontWeight: 'bold', marginBottom: 2 },
  statSub: { fontSize: 11, textAlign: 'center' },
});

