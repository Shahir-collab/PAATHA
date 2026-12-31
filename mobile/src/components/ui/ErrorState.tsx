import React from 'react';
import { View, Text, StyleSheet, ViewStyle } from 'react-native';
import { useTheme } from '../../theme';
import { Button } from './Button';
import { useTranslation } from 'react-i18next';
import { PaatuMascot } from '../common/PaatuMascot';

interface ErrorStateProps {
  message?: string;
  onRetry?: () => void;
  style?: ViewStyle;
}

export const ErrorState: React.FC<ErrorStateProps> = ({ message, onRetry, style }) => {
  const theme = useTheme();
  const { t } = useTranslation();

  return (
    <View style={[styles.container, { padding: theme.spacing.xl }, style]}>
      <PaatuMascot mood="alert" size={84} />
      <Text style={[theme.typography.body, { color: theme.colors.textSecondary, marginTop: theme.spacing.md, textAlign: 'center' }]}>
        {message || t('errors.generic')}
      </Text>
      {onRetry && (
        <Button
          title={t('common.retry')}
          onPress={onRetry}
          variant="outline"
          style={{ marginTop: theme.spacing.lg }}
        />
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  container: { alignItems: 'center', justifyContent: 'center' },
});
