export type RootStackParamList = {
  '(tabs)': undefined;
  'bus/[id]': { id: string };
  'stop/[id]': { id: string };
  'route/[id]': { id: string };
  'journey/active': undefined;
  report: undefined;
  notifications: undefined;
  favorites: undefined;
  settings: undefined;
  language: undefined;
  privacy: undefined;
  about: undefined;
  onboarding: undefined;
  auth: undefined;
};

export type TabParamList = {
  index: undefined;
  map: undefined;
  search: undefined;
  journeys: undefined;
  profile: undefined;
};
