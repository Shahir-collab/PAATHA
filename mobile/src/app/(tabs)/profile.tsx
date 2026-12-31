import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useTheme } from '@/theme';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { useTranslation } from 'react-i18next';

export default function ProfileScreen() {
  const { colors } = useTheme();
  const router = useRouter();
  const { t } = useTranslation();

  const MenuItem = ({ icon, titleKey, defaultTitle, route }: any) => (
    <TouchableOpacity style={[styles.menuItem, { borderBottomColor: colors.border }]} onPress={() => router.push(route)}>
      <View style={styles.menuItemLeft}>
        <Ionicons name={icon} size={24} color={colors.textSecondary} />
        <Text style={[styles.menuItemText, { color: colors.text }]}>{String(t(titleKey, defaultTitle))}</Text>
      </View>
      <Ionicons name="chevron-forward" size={20} color={colors.textSecondary} />
    </TouchableOpacity>
  );

  return (
    <SafeAreaView style={[styles.container, { backgroundColor: colors.background }]}>
      <ScrollView>
        <View style={styles.header}>
          <View style={[styles.avatar, { backgroundColor: colors.primary }]}>
            <Ionicons name="person" size={40} color="#FFF" />
          </View>
          <Text style={[styles.name, { color: colors.text }]}>{t('profile.guestUser', 'Guest User')}</Text>
        </View>

        <View style={[styles.section, { backgroundColor: colors.card }]}>
          <MenuItem icon="settings-outline" titleKey="profile.settings" defaultTitle="Settings" route="/settings" />
          <MenuItem icon="language-outline" titleKey="profile.language" defaultTitle="Language" route="/language" />
          <MenuItem icon="heart-outline" titleKey="profile.favorites" defaultTitle="Favorites" route="/favorites" />
          <MenuItem icon="notifications-outline" titleKey="profile.notifications" defaultTitle="Notifications" route="/notifications" />
          <MenuItem icon="warning-outline" titleKey="profile.report" defaultTitle="Report Issue" route="/report" />
          <MenuItem icon="shield-checkmark-outline" titleKey="profile.privacy" defaultTitle="Privacy" route="/privacy" />
          <MenuItem icon="information-circle-outline" titleKey="profile.about" defaultTitle="About PAATHA" route="/about" />
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  header: { padding: 32, alignItems: 'center' },
  avatar: { width: 80, height: 80, borderRadius: 40, justifyContent: 'center', alignItems: 'center', marginBottom: 16 },
  name: { fontSize: 24, fontWeight: 'bold' },
  section: { marginHorizontal: 16, borderRadius: 12, overflow: 'hidden', elevation: 1 },
  menuItem: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', padding: 16, borderBottomWidth: 1 },
  menuItemLeft: { flexDirection: 'row', alignItems: 'center' },
  menuItemText: { fontSize: 16, marginLeft: 16 }
});
