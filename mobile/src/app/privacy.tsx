import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useTheme } from '@/theme';
import { Ionicons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';

export default function PrivacyScreen() {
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
        <Text style={[styles.headerTitle, { color: colors.text }]}>Privacy & Security</Text>
      </View>

      <ScrollView style={styles.content}>
        <View style={[styles.card, { backgroundColor: colors.card, borderColor: colors.border }]}>
          <View style={styles.iconHeader}>
            <Ionicons name="shield-checkmark-outline" size={36} color={colors.primary} />
            <Text style={[styles.cardHeaderTitle, { color: colors.text }]}>Hardware-Free Crowdsourced Privacy</Text>
          </View>
          <Text style={[styles.paragraph, { color: colors.textSecondary }]}>
            PAATHA protects passenger privacy by design. Telemetry sent during bus tracking is strictly anonymous, transient, and never tied to personal identity.
          </Text>
        </View>

        {[
          { title: '1. Anonymous Telemetry', desc: 'GPS points are aggregated into virtual buses. Individual passenger routes are never stored permanently.' },
          { title: '2. Automatic Exit Detection', desc: 'Location tracking stops automatically within 3 minutes of exiting a bus.' },
          { title: '3. Data Retention', desc: 'Raw position data is purged automatically after 7 days.' },
          { title: '4. Zero Hardware Requirement', desc: 'No physical GPS devices installed on buses. Operates 100% on passenger consensus algorithm.' },
        ].map((item) => (
          <View key={item.title} style={[styles.sectionCard, { backgroundColor: colors.card, borderColor: colors.border }]}>
            <Text style={[styles.sectionTitle, { color: colors.text }]}>{item.title}</Text>
            <Text style={[styles.paragraph, { color: colors.textSecondary }]}>{item.desc}</Text>
          </View>
        ))}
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
  card: { padding: 18, borderRadius: 14, borderWidth: 1, marginBottom: 16, gap: 8 },
  iconHeader: { flexDirection: 'row', alignItems: 'center', gap: 10 },
  cardHeaderTitle: { fontSize: 16, fontWeight: 'bold', flex: 1 },
  sectionCard: { padding: 16, borderRadius: 12, borderWidth: 1, marginBottom: 12, gap: 4 },
  sectionTitle: { fontSize: 14, fontWeight: 'bold' },
  paragraph: { fontSize: 13, lineHeight: 18 },
});

