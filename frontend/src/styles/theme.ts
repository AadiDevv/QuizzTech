// src/theme.ts

export const theme = {
  colors: {
    primary: '#3498db',
    secondary: '#9b59b6',
    background: '#ffffff',
    text: '#333333',
    success: '#2ecc71',
    danger: '#e74c3c',
  },
  borderRadius: {
    sm: 4,
    md: 8,
    lg: 16,
  },
  spacing: {
    xs: 4,
    sm: 8,
    md: 16,
    lg: 24,
  },
  shadow: {
    ios: {
      shadowColor: '#000',
      shadowOffset: { width: 0, height: 2 },
      shadowOpacity: 0.2,
      shadowRadius: 3.84,
    },
    android: {
      elevation: 5,
    },
    web: {
      shadowColor: 'rgba(0,0,0,0.15)',
      shadowOffset: { width: 0, height: 2 },
      shadowOpacity: 1,
      shadowRadius: 4,
    },
  },
};