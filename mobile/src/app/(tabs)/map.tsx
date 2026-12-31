import React, { useRef, useState } from 'react';
import { View, StyleSheet, TouchableOpacity, Text } from 'react-native';
import { MapView, Marker } from '@/components/map/MapView';
import { useTheme } from '@/theme';
import { useLiveBuses } from '@/hooks/useLiveBuses';
import { useLocation } from '@/hooks/useLocation';
import { BottomSheet } from '@/components/ui/BottomSheet';
import { BusCard } from '@/components/bus/BusCard';
import { Ionicons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';
import { VirtualBus } from '@/types/bus';

export default function MapScreen() {
  const { colors } = useTheme();
  const { buses } = useLiveBuses();
  const { location } = useLocation();
  const mapRef = useRef<any>(null);
  const [selectedBusId, setSelectedBusId] = useState<string | null>(null);
  const router = useRouter();

  const busesList: any[] = Array.isArray(buses) ? buses : [];
  const selectedBus: VirtualBus | undefined = busesList.find((b: any) => b.id === selectedBusId) as
    | VirtualBus
    | undefined;

  const centerOnUser = () => {
    if (location) {
      mapRef.current?.animateToRegion({
        latitude: location.coords.latitude,
        longitude: location.coords.longitude,
        latitudeDelta: 0.05,
        longitudeDelta: 0.05,
      });
    }
  };

  return (
    <View style={styles.container}>
      <MapView
        ref={mapRef}
        style={styles.map}
        showsUserLocation
        initialRegion={{
          latitude: 10.8505,
          longitude: 76.2711,
          latitudeDelta: 3,
          longitudeDelta: 3,
        }}
      >
        {busesList.map((bus: any) => (
          <Marker
            key={bus.id}
            coordinate={{
              latitude: bus.location?.lat ?? bus.latitude ?? 10.8505,
              longitude: bus.location?.lon ?? bus.longitude ?? 76.2711,
            }}
            onPress={() => setSelectedBusId(bus.id)}
          >
            <View style={[styles.marker, { backgroundColor: colors.primary }]}>
              <Ionicons name="bus" size={16} color="#A3E635" />
            </View>
          </Marker>
        ))}
      </MapView>

      <TouchableOpacity style={[styles.fab, { backgroundColor: colors.card }]} onPress={centerOnUser}>
        <Ionicons name="locate" size={24} color={colors.primary} />
      </TouchableOpacity>

      {selectedBus && (
        <BottomSheet visible={true} onClose={() => setSelectedBusId(null)}>
          <View style={styles.bottomSheetContent}>
            <BusCard bus={selectedBus} />
            <TouchableOpacity
              style={[styles.btn, { backgroundColor: colors.primary }]}
              onPress={() => router.push(`/bus/${selectedBus.id}`)}
            >
              <Text style={styles.btnText}>View Full Details</Text>
            </TouchableOpacity>
          </View>
        </BottomSheet>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  map: { width: '100%', height: '100%' },
  marker: { padding: 4, borderRadius: 12, borderWidth: 2, borderColor: '#A3E635' },
  fab: { position: 'absolute', right: 16, bottom: 100, padding: 12, borderRadius: 30, elevation: 4 },
  bottomSheetContent: { padding: 16 },
  btn: { marginTop: 16, padding: 16, borderRadius: 8, alignItems: 'center' },
  btnText: { color: '#F0FDF4', fontWeight: 'bold' },
});
