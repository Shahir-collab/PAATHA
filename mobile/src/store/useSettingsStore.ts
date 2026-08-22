import { create } from 'zustand';
import AsyncStorage from '@react-native-async-storage/async-storage';
import i18n from '../i18n';

interface SettingsState {
  theme: 'system' | 'light' | 'dark';
  language: 'en' | 'ml' | 'hi' | 'ta';
  demoMode: boolean;
  notificationsEnabled: boolean;
  hasCompletedOnboarding: boolean;
  setTheme: (theme: 'system' | 'light' | 'dark') => void;
  setLanguage: (lang: 'en' | 'ml' | 'hi' | 'ta') => void;
  setDemoMode: (val: boolean) => void;
  setNotificationsEnabled: (val: boolean) => void;
  completeOnboarding: () => void;
}

export const useSettingsStore = create<SettingsState>((set) => ({
  theme: 'system',
  language: 'en',
  demoMode: true,
  notificationsEnabled: true,
  hasCompletedOnboarding: false,
  setTheme: (theme) => {
    set({ theme });
    AsyncStorage.setItem('theme', theme);
  },
  setLanguage: (lang) => {
    set({ language: lang });
    i18n.changeLanguage(lang);
    AsyncStorage.setItem('language', lang);
  },
  setDemoMode: (val) => {
    set({ demoMode: val });
    AsyncStorage.setItem('demoMode', JSON.stringify(val));
  },
  setNotificationsEnabled: (val) => {
    set({ notificationsEnabled: val });
    AsyncStorage.setItem('notifications', JSON.stringify(val));
  },
  completeOnboarding: () => {
    set({ hasCompletedOnboarding: true });
    AsyncStorage.setItem('onboarding', 'done');
  },
}));
