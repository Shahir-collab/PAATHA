import React from 'react';
import { View, Text, StyleSheet, ViewStyle } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useTheme } from '../../theme';
import { useTranslation } from 'react-i18next';

interface ContributorCountProps {
  count: number;
  style?: ViewStyle;
}

export const ContributorCount: React.FC<ContributorCountProps> = ({ count, style }) => {
  const theme = useTheme();
  const { t } = useTranslation();

  return (
    <View style={[styles.container, style]}>
      <Ionicons name="people-outline" size={theme.iconSize.sm} color={theme.colors.primary} />
      <Text style={[theme.typography.captionMedium, { color: theme.colors.textSecondary, marginLeft: 4 }]}>
        {t('home.contributors', { count })}
      </Text>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    alignItems: 'center',
  },
});
