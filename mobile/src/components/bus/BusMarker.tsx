import React from 'react';
import { View, StyleSheet } from 'react-native';
import { Marker } from '@/components/map/MapView';
import { Ionicons } from '@expo/vector-icons';
import { busTypeColors } from '../../theme/colors';
import { VirtualBus } from '../../types/bus';
import { useTheme } from '../../theme';

interface BusMarkerProps {
  bus: VirtualBus;
  onPress?: () => void;
  selected?: boolean;
}

export const BusMarker: React.FC<BusMarkerProps> = ({ bus, onPress, selected }) => {
  const theme = useTheme();
  const config = busTypeColors[bus.busType] || busTypeColors.UNKNOWN;

  return (
    <Marker
      coordinate={{ latitude: bus.latitude, longitude: bus.longitude }}
      onPress={onPress}
      anchor={{ x: 0.5, y: 0.5 }}
      zIndex={selected ? 2 : 1}
      tracksViewChanges={false} // Performance optimization
    >
      <View
        style={[
          styles.container,
          {
            backgroundColor: config.primary,
            borderColor: selected ? theme.colors.surface : config.accent || 'white',
            borderWidth: selected ? 3 : 2,
            transform: [{ rotate: `${bus.heading}deg` }],
          },
        ]}
      >
        <Ionicons name="arrow-up" size={14} color={config.text} style={styles.icon} />
      </View>
    </Marker>
  );
};

const styles = StyleSheet.create({
  container: {
    width: 28,
    height: 28,
    borderRadius: 14,
    alignItems: 'center',
    justifyContent: 'center',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.25,
    shadowRadius: 3.84,
    elevation: 5,
  },
  icon: {
    marginTop: -2,
  },
});
