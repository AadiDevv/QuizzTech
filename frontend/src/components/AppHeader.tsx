// src/components/AppHeader.tsx
import React from 'react';
import { View, Text, TouchableOpacity } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { theme } from '../styles/theme';

type Props = {
  title: string;
  icon?: string;
  onBack?: () => void;
  rightAction?: React.ReactNode;
};
export default function AppHeader({ title, icon, onBack, rightAction }: Props) {
  return (
    <View style={{
      flexDirection: 'row',
      alignItems: 'center',
      justifyContent: 'space-between',
      paddingHorizontal: theme.spacing.lg,
      paddingVertical: theme.spacing.md,
      borderBottomWidth: 1,
      borderBottomColor: theme.colors.border,
      backgroundColor: theme.colors.success,
      
    }}>
      <View style={{ width: 32 }}>
        {onBack && (
          <TouchableOpacity onPress={onBack} hitSlop={{ top:8, bottom:8, left:8, right:8 }}>
            <Ionicons name="arrow-back" size={24} color={theme.colors.background} />
          </TouchableOpacity>
        )}
      </View>
      <Text style={{ fontSize: 18, fontWeight: '700', color: theme.colors.background, flexDirection: 'row', alignItems: 'center' }}
        numberOfLines={1}
      >
        {icon && (
          <Ionicons
            name={icon as any}
            size={20}
            color={theme.colors.background}
            style={{ marginRight: 6 }}
          />
        )}
        {title}
      </Text>
      <View style={{ width: 32, alignItems: 'flex-end' }}>
        {rightAction}
      </View>
    </View>
  );
}
