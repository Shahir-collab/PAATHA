import { create } from 'zustand';
import * as SecureStore from 'expo-secure-store';
import { UserResponse } from '../types/api';
import i18n from '../i18n';

interface AuthState {
  token: string | null;
  user: UserResponse | null;
  isGuest: boolean;
  isLoading: boolean;
  login: (email: string, pass: string) => Promise<void>;
  register: (name: string, email: string, pass: string) => Promise<void>;
  loginAsGuest: () => Promise<void>;
  logout: () => Promise<void>;
  loadToken: () => Promise<void>;
  setLanguage: (lang: string) => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  token: null,
  user: null,
  isGuest: false,
  isLoading: true,
  login: async (email, pass) => {
    // Mock login
    const token = 'mock_token';
    await SecureStore.setItemAsync('token', token);
    set({ token, isGuest: false });
  },
  register: async (name, email, pass) => {
    // Mock register
    const token = 'mock_token';
    await SecureStore.setItemAsync('token', token);
    set({ token, isGuest: false });
  },
  loginAsGuest: async () => {
    set({ isGuest: true });
  },
  logout: async () => {
    await SecureStore.deleteItemAsync('token');
    set({ token: null, user: null, isGuest: false });
  },
  loadToken: async () => {
    const token = await SecureStore.getItemAsync('token');
    set({ token, isLoading: false });
  },
  setLanguage: (lang) => {
    i18n.changeLanguage(lang);
  },
}));
