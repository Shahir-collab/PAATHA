import React from 'react';
import { View, Text, StyleSheet, ViewStyle } from 'react-native';
import { useTheme } from '../../theme';
import { useTranslation } from 'react-i18next';
import { Ionicons } from '@expo/vector-icons';

interface DemoLabelProps {
  style?: ViewStyle;
}

export const DemoLabel: React.FC<DemoLabelProps> = ({ style }) => {
  const theme = useTheme();
  const { t } = useTranslation();

  return (
    <View style={[styles.container, { backgroundColor: theme.colors.warning }, style]}>
      <Ionicons name="warning" size={12} color={theme.colors.textInverse} />
      <Text style={[theme.typography.label, { color: theme.colors.textInverse, marginLeft: 4 }]}>
        {t('home.demoLabel')}
      </Text>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 12,
    alignSelf: 'center',
    position: 'absolute',
    top: 8,
    zIndex: 100,
  },
});
