import React from 'react';
import { View, Text, StyleSheet, SafeAreaView } from 'react-native';
import { useTheme } from '@/theme';

export default function GenericScreen() {
  const { colors } = useTheme();
  return (
    <SafeAreaView style={[styles.container, { backgroundColor: colors.background }]}>
      <View style={styles.content}>
        <Text style={{ color: colors.text }}>Onboarding Screen</Text>
      </View>
    </SafeAreaView>
  );
}
const styles = StyleSheet.create({ container: { flex: 1 }, content: { padding: 20, alignItems: 'center', justifyContent: 'center', flex: 1 } });
