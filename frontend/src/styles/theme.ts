// src/theme.ts
export const theme = {
  colors: {
    primary: '#3498db',
    secondary: '#9b59b6',
    background: '#e8e8e8',
    surface: '#f8f9fa',
    text: '#333333',
    textSecondary: '#666666',
    success: '#2ecc71',
    danger: '#e74c3c',
    border: '#f9f9f9',
    catalog: {
      frontend: '#2196F3', // bleu
      backend:  '#4CAF50', // vert
      network:  '#FF9800', // orange
      devops:   '#9C27B0', // violet
    },
  },
  // petit utilitaire pour des fonds translucides
  alpha(hex: string, a: number) {
    const n = Math.round(a * 255)
      .toString(16)
      .padStart(2, '0');
    return `${hex}${n}`;
  },
  borderRadius: {
    sm: 4,
    md: 8,
    lg: 16,
  },
  spacing: {
    xxs: 2,
    xs: 4,
    sm: 8,
    md: 16,
    lg: 24,
    xl: 32,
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