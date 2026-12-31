import React, { forwardRef, useImperativeHandle, ReactNode } from 'react';
import { View, StyleSheet, Text, ViewStyle, TouchableOpacity } from 'react-native';

export interface Region {
  latitude: number;
  longitude: number;
  latitudeDelta: number;
  longitudeDelta: number;
}

export interface WebMapViewProps {
  style?: ViewStyle;
  initialRegion?: Region;
  region?: Region;
  showsUserLocation?: boolean;
  children?: ReactNode;
}

export interface MarkerProps {
  coordinate: { latitude: number; longitude: number };
  onPress?: () => void;
  title?: string;
  description?: string;
  children?: ReactNode;
  anchor?: { x: number; y: number };
  zIndex?: number;
  tracksViewChanges?: boolean;
}

export const Marker: React.FC<MarkerProps> = ({ coordinate, children, onPress }) => {
  return (
    <TouchableOpacity style={styles.webMarker} onPress={onPress} activeOpacity={0.8}>
      {children}
    </TouchableOpacity>
  );
};

export const Polyline: React.FC<any> = () => null;
export const Callout: React.FC<any> = ({ children }) => <View>{children}</View>;

export const MapView = forwardRef<any, WebMapViewProps>((props, ref) => {
  const { style, initialRegion, children } = props;
  const lat = initialRegion?.latitude ?? 10.8505;
  const lon = initialRegion?.longitude ?? 76.2711;

  useImperativeHandle(ref, () => ({
    animateToRegion: () => {},
  }));

  // OpenStreetMap Web embed
  const osmUrl = `https://www.openstreetmap.org/export/embed.html?bbox=${lon - 0.2}%2C${lat - 0.2}%2C${lon + 0.2}%2C${lat + 0.2}&layer=mapnik&marker=${lat}%2C${lon}`;

  return (
    <View style={[styles.container, style]}>
      <iframe
        title="PAATHA Map"
        src={osmUrl}
        style={{
          width: '100%',
          height: '100%',
          border: 'none',
          pointerEvents: 'auto',
        }}
      />
      <View style={styles.overlayContainer}>
        {children}
      </View>
    </View>
  );
});

const styles = StyleSheet.create({
  container: {
    position: 'relative',
    overflow: 'hidden',
    backgroundColor: '#e5e3df',
  },
  overlayContainer: {
    position: 'absolute',
    top: 16,
    left: 16,
    right: 16,
    pointerEvents: 'box-none',
  },
  webMarker: {
    cursor: 'pointer',
    margin: 4,
  },
});

export default MapView;
