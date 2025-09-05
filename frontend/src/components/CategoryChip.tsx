// src/components/CategoryChip.tsx
import React from 'react';
import { TouchableOpacity, Text } from 'react-native';
import { theme } from '../styles/theme';
import { iconForCategory } from '../utils/categoryIcons';

export default function CategoryChip({
  name, selected, color, onPress,
}: { name:string; selected:boolean; color:string; onPress:()=>void }) {
  const Icon = iconForCategory(name);
  return (
    <TouchableOpacity
      onPress={onPress}
      activeOpacity={0.8}
      style={{
        flexDirection: 'row',
        alignItems: 'center',
        gap: 8,
        paddingHorizontal: 14,
        paddingVertical: 10,
        borderRadius: 12,
        borderWidth: 1,
        borderColor: selected ? color : theme.colors.border,
        backgroundColor: selected ? theme.alpha(color, 0.12) : theme.colors.surface,
      }}
    >
      {Icon ? <Icon width={18} height={18} color={selected ? theme.colors.background : color} /> : null}
      <Text style={{ color: selected ? color : theme.colors.text, fontWeight: '600' }}>
        {name}
      </Text>
    </TouchableOpacity>
  );
}
