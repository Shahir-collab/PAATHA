import React, { useState } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useTheme } from '@/theme';
import { Ionicons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';

const SAVED_FAVORITES = [
  { id: 'f1', type: 'stop', name: 'Palakkad KSRTC Bus Stand', sub: 'Palakkad District • Main Station', icon: 'location', route: '/stop/s1' },
  { id: 'f2', type: 'service', name: 'Palakkad - Trivandrum Swift Super Fast', sub: 'Bus KL-15-A-1001 • Dep: 06:30 AM', icon: 'bus', route: '/bus/b1' },
  { id: 'f3', type: 'route', name: 'NH-544 Palakkad - Ernakulam Corridor', sub: '142.5 km • via Thrissur, Chalakudy', icon: 'git-network', route: '/route/r1' },
  { id: 'f4', type: 'stop', name: 'Thrissur Sakthan Stand', sub: 'Thrissur District • Sakthan Nagar', icon: 'location', route: '/stop/s2' },
];

export default function FavoritesScreen() {
  const { colors } = useTheme();
  const router = useRouter();
  const [favs, setFavs] = useState(SAVED_FAVORITES);

  const removeFav = (id: string) => {
    setFavs(favs.filter((f) => f.id !== id));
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
      <View style={[styles.header, { backgroundColor: colors.surface, borderBottomColor: colors.border }]}>
        <TouchableOpacity onPress={handleBack} style={styles.backBtn}>
          <Ionicons name="arrow-back" size={24} color={colors.text} />
        </TouchableOpacity>
        <Text style={[styles.headerTitle, { color: colors.text }]}>Favorites / പ്രിയപ്പെട്ടവ</Text>
      </View>

      <ScrollView style={styles.content}>
        {favs.length === 0 ? (
          <View style={styles.emptyWrap}>
            <Ionicons name="heart-dislike-outline" size={48} color={colors.textTertiary} />
            <Text style={[styles.emptyText, { color: colors.textSecondary }]}>No saved favorites yet</Text>
          </View>
        ) : (
          <View style={styles.list}>
            {favs.map((item) => (
              <TouchableOpacity
                key={item.id}
                onPress={() => router.push(item.route as any)}
                style={[styles.card, { backgroundColor: colors.card, borderColor: colors.border }]}
              >
                <View style={[styles.iconWrap, { backgroundColor: colors.primaryLight }]}>
                  <Ionicons name={item.icon as any} size={20} color={colors.primary} />
                </View>
                <View style={styles.cardInfo}>
                  <Text style={[styles.cardTitle, { color: colors.text }]}>{item.name}</Text>
                  <Text style={[styles.cardSub, { color: colors.textSecondary }]}>{item.sub}</Text>
                </View>
                <TouchableOpacity onPress={() => removeFav(item.id)} style={styles.trashBtn}>
                  <Ionicons name="heart" size={22} color={colors.error} />
                </TouchableOpacity>
              </TouchableOpacity>
            ))}
          </View>
        )}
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
  list: { gap: 12 },
  card: { flexDirection: 'row', alignItems: 'center', padding: 14, borderRadius: 14, borderWidth: 1, gap: 12 },
  iconWrap: { padding: 10, borderRadius: 10 },
  cardInfo: { flex: 1 },
  cardTitle: { fontSize: 15, fontWeight: 'bold', marginBottom: 2 },
  cardSub: { fontSize: 12 },
  trashBtn: { padding: 6 },
  emptyWrap: { alignItems: 'center', justifyContent: 'center', paddingTop: 80, gap: 12 },
  emptyText: { fontSize: 15 },
});

