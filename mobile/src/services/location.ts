import * as Location from 'expo-location';

class LocationService {
  private subscription: Location.LocationSubscription | null = null;
  private currentMode: 'normal' | 'approaching' | 'exit' | 'stopped' = 'stopped';
  private trackingCallback: ((loc: Location.LocationObject) => void) | null = null;

  async requestPermissions(): Promise<boolean> {
    const { status: fgStatus } = await Location.requestForegroundPermissionsAsync();
    if (fgStatus !== 'granted') return false;
    
    // Background permissions can be requested here if needed
    return true;
  }

  async getCurrentLocation() {
    try {
      const { status } = await Location.getForegroundPermissionsAsync();
      if (status === 'granted') {
        return await Location.getCurrentPositionAsync({
          accuracy: Location.Accuracy.Balanced,
        });
      }
    } catch (e) {
      console.warn('Location request failed, using default Kerala location:', e);
    }
    
    // Default fallback location (Palakkad Central)
    return {
      coords: {
        latitude: 10.7867,
        longitude: 76.6548,
        altitude: 0,
        accuracy: 10,
        altitudeAccuracy: 0,
        heading: 0,
        speed: 0,
      },
      timestamp: Date.now(),
    } as Location.LocationObject;
  }

  async startTracking(callback: (loc: Location.LocationObject) => void, mode: 'normal' | 'approaching' | 'exit' = 'normal') {
    this.trackingCallback = callback;
    await this.setAdaptiveMode(mode);
  }

  async stopTracking() {
    if (this.subscription) {
      this.subscription.remove();
      this.subscription = null;
    }
    this.currentMode = 'stopped';
  }

  async setAdaptiveMode(mode: 'normal' | 'approaching' | 'exit' | 'stopped') {
    if (mode === this.currentMode) return;
    
    if (this.subscription) {
      this.subscription.remove();
      this.subscription = null;
    }

    this.currentMode = mode;
    if (mode === 'stopped') return;

    let timeInterval = 30000;
    let distanceInterval = 50;
    let accuracy = Location.Accuracy.Balanced;

    switch (mode) {
      case 'normal':
        timeInterval = 30000;
        distanceInterval = 50;
        accuracy = Location.Accuracy.Balanced;
        break;
      case 'approaching':
        timeInterval = 10000;
        distanceInterval = 20;
        accuracy = Location.Accuracy.High;
        break;
      case 'exit':
        timeInterval = 5000;
        distanceInterval = 10;
        accuracy = Location.Accuracy.BestForNavigation;
        break;
    }

    if (this.trackingCallback) {
      this.subscription = await Location.watchPositionAsync(
        {
          accuracy,
          timeInterval,
          distanceInterval,
        },
        this.trackingCallback
      );
    }
  }
}

export const locationService = new LocationService();
