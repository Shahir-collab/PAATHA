import React, { useState } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView, TextInput, Alert } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useTheme } from '@/theme';
import { Ionicons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';

const INCIDENT_TYPES = [
  { id: 'HEAVY_TRAFFIC', title: 'Heavy Traffic / Jam', icon: 'car-sport-outline' },
  { id: 'BREAKDOWN', title: 'Bus Breakdown', icon: 'build-outline' },
  { id: 'ROAD_BLOCKED', title: 'Road Blocked / Diversion', icon: 'warning-outline' },
  { id: 'BUS_NOT_STOPPING', title: 'Bus Not Stopping', icon: 'close-circle-outline' },
  { id: 'BUS_CANCELLED', title: 'Service Cancelled', icon: 'calendar-outline' },
  { id: 'OTHER', title: 'Other Incident', icon: 'alert-circle-outline' },
];

export default function ReportScreen() {
  const { colors } = useTheme();
  const router = useRouter();

  const [selectedType, setSelectedType] = useState('HEAVY_TRAFFIC');
  const [description, setDescription] = useState('');
  const [submitted, setSubmitted] = useState(false);

  const handleBack = () => {
    if (router.canGoBack()) {
      router.back();
    } else {
      router.push('/(tabs)');
    }
  };

  const handleSubmit = () => {
    setSubmitted(true);
    setTimeout(() => {
      setSubmitted(false);
      Alert.alert('Report Submitted', 'Thank you for reporting! Nearby passengers have been notified anonymously.');
      handleBack();
    }, 1200);
  };

  return (
    <SafeAreaView style={[styles.container, { backgroundColor: colors.background }]}>
      <View style={[styles.header, { backgroundColor: colors.surface, borderBottomColor: colors.border }]}>
        <TouchableOpacity onPress={handleBack} style={styles.backBtn}>
          <Ionicons name="arrow-back" size={24} color={colors.text} />
        </TouchableOpacity>
        <Text style={[styles.headerTitle, { color: colors.text }]}>Report Issue / പരാതി</Text>
      </View>

      <ScrollView style={styles.content}>
        <Text style={[styles.subTitle, { color: colors.textSecondary }]}>
          Help other passengers by reporting real-time traffic jams, bus breakdowns, or delays.
        </Text>

        <Text style={[styles.sectionHeader, { color: colors.primary }]}>INCIDENT TYPE</Text>
        <View style={styles.grid}>
          {INCIDENT_TYPES.map((type) => {
            const isSelected = selectedType === type.id;
            return (
              <TouchableOpacity
                key={type.id}
                onPress={() => setSelectedType(type.id)}
                style={[
                  styles.gridCard,
                  {
                    backgroundColor: isSelected ? colors.primaryLight : colors.card,
                    borderColor: isSelected ? colors.primary : colors.border,
                    borderWidth: isSelected ? 2 : 1,
                  },
                ]}
              >
                <Ionicons name={type.icon as any} size={24} color={isSelected ? colors.primary : colors.textSecondary} />
                <Text style={[styles.gridText, { color: isSelected ? colors.primary : colors.text }]}>
                  {type.title}
                </Text>
              </TouchableOpacity>
            );
          })}
        </View>

        <Text style={[styles.sectionHeader, { color: colors.primary, marginTop: 24 }]}>DETAILS (OPTIONAL)</Text>
        <TextInput
          style={[
            styles.input,
            {
              backgroundColor: colors.card,
              borderColor: colors.border,
              color: colors.text,
            },
          ]}
          placeholder="Add landmark, bus number, or delay details..."
          placeholderTextColor={colors.textTertiary}
          multiline
          numberOfLines={4}
          value={description}
          onChangeText={setDescription}
        />

        <TouchableOpacity
          onPress={handleSubmit}
          disabled={submitted}
          style={[styles.submitBtn, { backgroundColor: colors.primary }]}
        >
          <Ionicons name="send-outline" size={20} color="#FFF" />
          <Text style={styles.submitText}>{submitted ? 'Submitting...' : 'Submit Anonymous Report'}</Text>
        </TouchableOpacity>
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
  sectionHeader: { fontSize: 12, fontWeight: 'bold', letterSpacing: 0.8, marginBottom: 10 },
  grid: { flexDirection: 'row', flexWrap: 'wrap', gap: 10 },
  gridCard: { width: '48%', padding: 16, borderRadius: 14, gap: 8, alignItems: 'center' },
  gridText: { fontSize: 12, fontWeight: 'bold', textAlign: 'center' },
  input: { borderWidth: 1, borderRadius: 12, padding: 14, fontSize: 14, textAlignVertical: 'top', height: 100 },
  submitBtn: { flexDirection: 'row', padding: 16, borderRadius: 12, alignItems: 'center', justifyContent: 'center', gap: 8, marginTop: 24, marginBottom: 40 },
  submitText: { color: '#FFF', fontWeight: 'bold', fontSize: 16 },
});

