import { create } from 'zustand';
import { Favorite } from '../types/api';

interface FavoriteState {
  favorites: Favorite[];
  loadFavorites: () => Promise<void>;
  addFavorite: (fav: Favorite) => void;
  removeFavorite: (id: string) => void;
}

export const useFavoriteStore = create<FavoriteState>((set) => ({
  favorites: [],
  loadFavorites: async () => {
    // Mock load
    set({ favorites: [] });
  },
  addFavorite: (fav) => set((state) => ({ favorites: [...state.favorites, fav] })),
  removeFavorite: (id) => set((state) => ({ favorites: state.favorites.filter((f) => f.id !== id) })),
}));
