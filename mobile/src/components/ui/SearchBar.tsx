import React from 'react';
import { View, TextInput, TouchableOpacity, StyleSheet, ViewStyle } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useTheme } from '../../theme';

interface SearchBarProps {
  value?: string;
  onChangeText?: (text: string) => void;
  placeholder?: string;
  onFocus?: () => void;
  onSubmit?: () => void;
  style?: ViewStyle;
  editable?: boolean;
  pointerEvents?: 'none' | 'box-none' | 'box-only' | 'auto';
}

export const SearchBar: React.FC<SearchBarProps> = ({
  value = '',
  onChangeText = () => {},
  placeholder = 'Search...',
  onFocus,
  onSubmit,
  style,
  editable = true,
}) => {
  const theme = useTheme();

  return (
    <View
      style={[
        styles.container,
        {
          backgroundColor: theme.colors.inputBg,
          borderRadius: theme.borderRadius.md,
          paddingHorizontal: theme.spacing.md,
        },
        style,
      ]}
    >
      <Ionicons name="search" size={theme.iconSize.md} color={theme.colors.textSecondary} />
      <TextInput
        style={[
          styles.input,
          theme.typography.body,
          { color: theme.colors.text },
        ]}
        value={value}
        onChangeText={onChangeText}
        placeholder={placeholder}
        placeholderTextColor={theme.colors.textTertiary}
        onFocus={onFocus}
        onSubmitEditing={onSubmit}
        returnKeyType="search"
        editable={editable}
      />
      {value.length > 0 && (
        <TouchableOpacity onPress={() => onChangeText('')} style={styles.clearBtn}>
          <Ionicons name="close-circle" size={theme.iconSize.md} color={theme.colors.textTertiary} />
        </TouchableOpacity>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    alignItems: 'center',
    height: 48,
  },
  input: {
    flex: 1,
    marginLeft: 8,
    height: '100%',
  },
  clearBtn: {
    padding: 4,
  },
});
