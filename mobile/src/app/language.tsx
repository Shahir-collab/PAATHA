import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useTheme } from '@/theme';
import { useSettingsStore } from '@/store/useSettingsStore';
import { Ionicons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';

import { useTranslation } from 'react-i18next';

const LANGUAGES = [
  { id: 'en', name: 'English', native: 'English', region: 'Default System Language' },
  { id: 'ml', name: 'Malayalam', native: 'മലയാളം', region: 'കേരളം (Kerala Primary)' },
  { id: 'hi', name: 'Hindi', native: 'हिन्दी', region: 'National' },
  { id: 'ta', name: 'Tamil', native: 'தமிழ்', region: 'Neighbour State' },
];

export default function LanguageScreen() {
  const { colors } = useTheme();
  const router = useRouter();
  const { t } = useTranslation();
  const currentLang = useSettingsStore((s) => s.language);
  const setLanguage = useSettingsStore((s) => s.setLanguage);

  const handleBack = () => {
    if (router.canGoBack()) {
      router.back();
    } else {
      router.push('/(tabs)');
    }
  };

  const handleSelectLanguage = (langId: string) => {
    setLanguage(langId as any);
  };

  return (
    <SafeAreaView style={[styles.container, { backgroundColor: colors.background }]}>
      <View style={[styles.header, { backgroundColor: colors.surface, borderBottomColor: colors.border }]}>
        <TouchableOpacity onPress={handleBack} style={styles.backBtn}>
          <Ionicons name="arrow-back" size={24} color={colors.text} />
        </TouchableOpacity>
        <Text style={[styles.headerTitle, { color: colors.text }]}>{t('language.title', 'Select Language / ഭാഷ')}</Text>
      </View>

      <ScrollView style={styles.content}>
        <Text style={[styles.subTitle, { color: colors.textSecondary }]}>
          {t('language.subtitle', 'Choose your preferred app language for UI text and notifications')}
        </Text>

        <View style={styles.list}>
          {LANGUAGES.map((item) => {
            const isSelected = currentLang === item.id;
            return (
              <TouchableOpacity
                key={item.id}
                onPress={() => handleSelectLanguage(item.id)}
                style={[
                  styles.card,
                  {
                    backgroundColor: colors.card,
                    borderColor: isSelected ? colors.primary : colors.border,
                    borderWidth: isSelected ? 2 : 1,
                  },
                ]}
              >
                <View style={styles.cardInfo}>
                  <Text style={[styles.nativeText, { color: colors.text }]}>{item.native}</Text>
                  <Text style={[styles.nameText, { color: colors.textSecondary }]}>
                    {item.name} • {item.region}
                  </Text>
                </View>
                {isSelected ? (
                  <Ionicons name="checkmark-circle" size={26} color={colors.primary} />
                ) : (
                  <Ionicons name="ellipse-outline" size={24} color={colors.border} />
                )}
              </TouchableOpacity>
            );
          })}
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
  subTitle: { fontSize: 13, marginBottom: 16, lineHeight: 18 },
  list: { gap: 12 },
  card: { flexDirection: 'row', alignItems: 'center', padding: 16, borderRadius: 14, gap: 12 },
  cardInfo: { flex: 1 },
  nativeText: { fontSize: 18, fontWeight: 'bold', marginBottom: 2 },
  nameText: { fontSize: 12 },
});

