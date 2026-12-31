import React from 'react';
import { View, Text, StyleSheet, SafeAreaView, TouchableOpacity } from 'react-native';
import { useRouter } from 'expo-router';
import { useTheme } from '@/theme';
import { PaatuMascot } from '@/components/common/PaatuMascot';

export default function OnboardingScreen() {
  const { colors } = useTheme();
  const router = useRouter();
  return (
    <SafeAreaView style={[styles.container, { backgroundColor: colors.background }]}>
      <View style={styles.content}>
        <PaatuMascot mood="happy" size={130} />
        <Text style={[styles.title, { color: colors.text }]}>PAATHA • പാത</Text>
        <Text style={[styles.tagline, { color: colors.accent }]}>Every Journey, One Platform.</Text>
        <Text style={[styles.desc, { color: colors.textSecondary }]}>
          Meet PAATU, your smart Kerala mobility companion. Discover bus stops, KSRTC, Kochi Metro, Water Metro ferries, railways, airports and taxi stands across all 14 districts.
        </Text>
        <TouchableOpacity
          style={[styles.cta, { backgroundColor: colors.accent }]}
          onPress={() => router.replace('/(tabs)')}
        >
          <Text style={[styles.ctaText, { color: colors.textInverse }]}>Start Exploring Kerala</Text>
        </TouchableOpacity>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  content: { padding: 28, alignItems: 'center', justifyContent: 'center', flex: 1, gap: 14 },
  title: { fontSize: 28, fontWeight: '800' },
  tagline: { fontSize: 15, fontWeight: '700' },
  desc: { fontSize: 14, textAlign: 'center', lineHeight: 22, marginBottom: 12 },
  cta: { paddingHorizontal: 28, paddingVertical: 14, borderRadius: 999 },
  ctaText: { fontSize: 15, fontWeight: '800' },
});
