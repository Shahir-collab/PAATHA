import { Tabs } from 'expo-router';
import { useTheme } from '@/theme';
import { Ionicons } from '@expo/vector-icons';
import { useTranslation } from 'react-i18next';

export default function TabLayout() {
  const { colors } = useTheme();
  const { t } = useTranslation();

  return (
    <Tabs screenOptions={{
      headerShown: false,
      tabBarActiveTintColor: colors.primary,
      tabBarInactiveTintColor: colors.textSecondary,
      tabBarStyle: {
        backgroundColor: colors.card,
        borderTopColor: colors.border,
        height: 60,
        paddingBottom: 8,
      }
    }}>
      <Tabs.Screen name="index" options={{
        title: t('tabs.home', 'Home'),
        tabBarIcon: ({ color }) => <Ionicons name="home" size={24} color={color} />
      }} />
      <Tabs.Screen name="map" options={{
        title: t('tabs.map', 'Map'),
        tabBarIcon: ({ color }) => <Ionicons name="map" size={24} color={color} />
      }} />
      <Tabs.Screen name="search" options={{
        title: t('tabs.search', 'Search'),
        tabBarIcon: ({ color }) => <Ionicons name="search" size={24} color={color} />
      }} />
      <Tabs.Screen name="journeys" options={{
        title: t('tabs.journeys', 'Journeys'),
        tabBarIcon: ({ color }) => <Ionicons name="navigate" size={24} color={color} />
      }} />
      <Tabs.Screen name="profile" options={{
        title: t('tabs.profile', 'Profile'),
        tabBarIcon: ({ color }) => <Ionicons name="person" size={24} color={color} />
      }} />
    </Tabs>
  );
}
