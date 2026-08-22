import React from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  Switch,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useTheme } from '@/theme';
import { useSettingsStore } from '@/store/useSettingsStore';
import { Ionicons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';
import { useTranslation } from 'react-i18next';

export default function SettingsScreen() {
  const { colors } = useTheme();
  const router = useRouter();
  const { t } = useTranslation();

  const theme = useSettingsStore((s) => s.theme);
  const setTheme = useSettingsStore((s) => s.setTheme);
  const language = useSettingsStore((s) => s.language);
  const setLanguage = useSettingsStore((s) => s.setLanguage);
  const demoMode = useSettingsStore((s) => s.demoMode);
  const setDemoMode = useSettingsStore((s) => s.setDemoMode);
  const notificationsEnabled = useSettingsStore((s) => s.notificationsEnabled);
  const setNotificationsEnabled = useSettingsStore((s) => s.setNotificationsEnabled);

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
        <Text style={[styles.headerTitle, { color: colors.text }]}>{t('settings.title', 'Settings')}</Text>
      </View>

      <ScrollView style={styles.content}>
        {/* Appearance / Theme */}
        <View style={styles.section}>
          <Text style={[styles.sectionHeader, { color: colors.primary }]}>{t('settings.appearance', 'APPEARANCE')}</Text>
          <View style={[styles.card, { backgroundColor: colors.card, borderColor: colors.border }]}>
            <Text style={[styles.cardTitle, { color: colors.text }]}>{t('settings.themeMode', 'Theme Mode')}</Text>

            <View style={styles.optionRow}>
              {[
                { label: t('settings.light', 'Light'), value: 'light', icon: 'sunny-outline' },
                { label: t('settings.dark', 'Dark'), value: 'dark', icon: 'moon-outline' },
                { label: t('settings.system', 'System'), value: 'system', icon: 'desktop-outline' },
              ].map((opt) => (
                <TouchableOpacity
                  key={opt.value}
                  onPress={() => setTheme(opt.value as any)}
                  style={[
                    styles.themeChip,
                    {
                      backgroundColor: theme === opt.value ? colors.primary : colors.surfaceVariant,
                    },
                  ]}
                >
                  <Ionicons
                    name={opt.icon as any}
                    size={18}
                    color={theme === opt.value ? '#FFF' : colors.textSecondary}
                  />
                  <Text
                    style={[
                      styles.themeText,
                      { color: theme === opt.value ? '#FFF' : colors.textSecondary },
                    ]}
                  >
                    {opt.label}
                  </Text>
                </TouchableOpacity>
              ))}
            </View>
          </View>
        </View>

        {/* Language */}
        <View style={styles.section}>
          <Text style={[styles.sectionHeader, { color: colors.primary }]}>{t('settings.languageSection', 'LANGUAGE')}</Text>
          <View style={[styles.card, { backgroundColor: colors.card, borderColor: colors.border }]}>
            {[
              { label: 'English', sub: 'English', value: 'en' },
              { label: 'മലയാളം', sub: 'Malayalam', value: 'ml' },
              { label: 'हिन्दी', sub: 'Hindi', value: 'hi' },
              { label: 'தமிழ்', sub: 'Tamil', value: 'ta' },
            ].map((lang, idx) => (
              <TouchableOpacity
                key={lang.value}
                onPress={() => setLanguage(lang.value as any)}
                style={[
                  styles.listRow,
                  idx > 0 && { borderTopWidth: 1, borderTopColor: colors.border },
                ]}
              >
                <View>
                  <Text style={[styles.rowTitle, { color: colors.text }]}>{lang.label}</Text>
                  <Text style={[styles.rowSub, { color: colors.textSecondary }]}>{lang.sub}</Text>
                </View>
                {language === lang.value && (
                  <Ionicons name="checkmark-circle" size={24} color={colors.primary} />
                )}
              </TouchableOpacity>
            ))}
          </View>
        </View>

        {/* Preferences */}
        <View style={styles.section}>
          <Text style={[styles.sectionHeader, { color: colors.primary }]}>{t('settings.preferences', 'PREFERENCES')}</Text>
          <View style={[styles.card, { backgroundColor: colors.card, borderColor: colors.border }]}>
            <View style={styles.switchRow}>
              <View style={styles.switchTextWrap}>
                <Text style={[styles.rowTitle, { color: colors.text }]}>{t('settings.demoMode', 'Demo Mode')}</Text>
                <Text style={[styles.rowSub, { color: colors.textSecondary }]}>
                  {t('settings.demoSub', 'Show simulated buses when live server is offline')}
                </Text>
              </View>
              <Switch
                value={demoMode}
                onValueChange={setDemoMode}
                trackColor={{ false: colors.border, true: colors.primary }}
              />
            </View>

            <View style={[styles.switchRow, { borderTopWidth: 1, borderTopColor: colors.border }]}>
              <View style={styles.switchTextWrap}>
                <Text style={[styles.rowTitle, { color: colors.text }]}>{t('settings.pushNotifs', 'Push Notifications')}</Text>
                <Text style={[styles.rowSub, { color: colors.textSecondary }]}>
                  {t('settings.pushSub', 'Alerts for approaching buses and route delays')}
                </Text>
              </View>
              <Switch
                value={notificationsEnabled}
                onValueChange={setNotificationsEnabled}
                trackColor={{ false: colors.border, true: colors.primary }}
              />
            </View>
          </View>
        </View>

        {/* About App */}
        <View style={styles.section}>
          <Text style={[styles.sectionHeader, { color: colors.primary }]}>{t('settings.aboutSection', 'ABOUT')}</Text>
          <View style={[styles.card, { backgroundColor: colors.card, borderColor: colors.border }]}>
            <View style={styles.listRow}>
              <Text style={[styles.rowTitle, { color: colors.text }]}>PAATHA Platform</Text>
              <Text style={[styles.rowSub, { color: colors.textSecondary }]}>{t('settings.version', 'v1.1 (Build 2026)')}</Text>
            </View>
          </View>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 16,
    borderBottomWidth: 1,
    gap: 12,
  },
  backBtn: { padding: 4 },
  headerTitle: { fontSize: 20, fontWeight: 'bold' },
  content: { flex: 1, padding: 16 },
  section: { marginBottom: 24 },
  sectionHeader: {
    fontSize: 12,
    fontWeight: 'bold',
    letterSpacing: 0.8,
    marginBottom: 8,
  },
  card: { borderRadius: 12, borderWidth: 1, overflow: 'hidden' },
  cardTitle: { fontSize: 14, fontWeight: 'bold', padding: 14, paddingBottom: 8 },
  optionRow: { flexDirection: 'row', gap: 8, padding: 14, paddingTop: 4 },
  themeChip: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 6,
    paddingVertical: 10,
    borderRadius: 10,
  },
  themeText: { fontSize: 13, fontWeight: '600' },
  listRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 14,
  },
  rowTitle: { fontSize: 15, fontWeight: '600', marginBottom: 2 },
  rowSub: { fontSize: 12 },
  switchRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 14,
  },
  switchTextWrap: { flex: 1, paddingRight: 12 },
});

