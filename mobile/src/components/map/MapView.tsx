import React, { forwardRef } from 'react';
import RNMapView, { Marker as RNMarker, Polyline as RNPolyline, Callout as RNCallout, MapViewProps, Region } from 'react-native-maps';

export const Marker = RNMarker;
export const Polyline = RNPolyline;
export const Callout = RNCallout;
export type { Region };

export const MapView = forwardRef<RNMapView, MapViewProps>((props, ref) => {
  return <RNMapView ref={ref} {...props} />;
});

export default MapView;
