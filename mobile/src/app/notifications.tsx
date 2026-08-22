import React, { useState } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useTheme } from '@/theme';
import { Ionicons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';

const DEMO_NOTIFS = [
  { id: 'n1', title: 'Bus Approaching', body: 'Swift Super Fast KL-15-A-1001 is 2 mins away from Palakkad KSRTC Stand.', time: '5 mins ago', read: false, icon: 'bus', color: '#1B7D3C' },
  { id: 'n2', title: 'Traffic Delay Alert', body: 'Moderate traffic reported on NH-544 near Alathur. Estimated delay +10 mins.', time: '25 mins ago', read: false, icon: 'warning', color: '#E65100' },
  { id: 'n3', title: 'Journey Completed', body: 'You arrived at Thrissur Sakthan Stand. Thank you for contributing telemetry!', time: 'Yesterday', read: true, icon: 'checkmark-circle', color: '#1565C0' },
];

export default function NotificationsScreen() {
  const { colors } = useTheme();
  const router = useRouter();
  const [items, setItems] = useState(DEMO_NOTIFS);

  const markAllRead = () => {
    setItems(items.map((i) => ({ ...i, read: true })));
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
        <Text style={[styles.headerTitle, { color: colors.text }]}>Notifications / അറിയിപ്പുകൾ</Text>
        <TouchableOpacity onPress={markAllRead} style={styles.readAllBtn}>
          <Text style={[styles.readAllText, { color: colors.primary }]}>Mark all read</Text>
        </TouchableOpacity>
      </View>

      <ScrollView style={styles.content}>
        <View style={styles.list}>
          {items.map((notif) => (
            <View
              key={notif.id}
              style={[
                styles.card,
                {
                  backgroundColor: notif.read ? colors.card : colors.surfaceVariant,
                  borderColor: colors.border,
                },
              ]}
            >
              <View style={[styles.iconWrap, { backgroundColor: notif.color + '20' }]}>
                <Ionicons name={notif.icon as any} size={20} color={notif.color} />
              </View>
              <View style={styles.cardInfo}>
                <View style={styles.titleRow}>
                  <Text style={[styles.cardTitle, { color: colors.text }]}>{notif.title}</Text>
                  {!notif.read && <View style={[styles.unreadDot, { backgroundColor: colors.primary }]} />}
                </View>
                <Text style={[styles.cardBody, { color: colors.textSecondary }]}>{notif.body}</Text>
                <Text style={[styles.cardTime, { color: colors.textTertiary }]}>{notif.time}</Text>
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
  header: { flexDirection: 'row', alignItems: 'center', padding: 16, borderBottomWidth: 1, gap: 12 },
  backBtn: { padding: 4 },
  headerTitle: { flex: 1, fontSize: 18, fontWeight: 'bold' },
  readAllBtn: { padding: 4 },
  readAllText: { fontSize: 13, fontWeight: 'bold' },
  content: { flex: 1, padding: 16 },
  list: { gap: 12 },
  card: { flexDirection: 'row', padding: 14, borderRadius: 14, borderWidth: 1, gap: 12 },
  iconWrap: { width: 40, height: 40, borderRadius: 20, justifyContent: 'center', alignItems: 'center' },
  cardInfo: { flex: 1 },
  titleRow: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginBottom: 4 },
  cardTitle: { fontSize: 15, fontWeight: 'bold' },
  unreadDot: { width: 8, height: 8, borderRadius: 4 },
  cardBody: { fontSize: 13, lineHeight: 18, marginBottom: 6 },
  cardTime: { fontSize: 11 },
});

