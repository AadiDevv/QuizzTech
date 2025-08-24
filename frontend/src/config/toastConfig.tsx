import React from 'react';
import { View, Text, ViewStyle, TextStyle } from 'react-native';

/**
 * 🍞 Configuration personnalisée pour react-native-toast-message
 * Permet de personnaliser l'apparence des notifications
 */

/**
 * Props pour les composants de toast personnalisés
 */
interface ToastProps {
  text1?: string;
  text2?: string;
  [key: string]: any;
}

/**
 * Styles pour le conteneur de toast
 */
const getToastContainerStyle = (backgroundColor: string, borderColor: string): ViewStyle => ({
  height: 80,
  width: '90%',
  backgroundColor,
  borderRadius: 12,
  borderLeftWidth: 6,
  borderLeftColor: borderColor,
  padding: 15,
  shadowColor: '#000',
  shadowOffset: {
    width: 0,
    height: 3,
  },
  shadowOpacity: 0.3,
  shadowRadius: 6,
  elevation: 8,
  flexDirection: 'row',
  alignItems: 'center',
});

/**
 * Styles pour le texte principal
 */
const titleTextStyle: TextStyle = {
  fontSize: 16,
  fontWeight: 'bold',
  color: '#fff',
  marginBottom: 4,
};

/**
 * Styles pour le texte secondaire
 */
const messageTextStyle: TextStyle = {
  fontSize: 14,
  color: '#fff',
  opacity: 0.9,
  lineHeight: 18,
};

/**
 * Composant de toast réutilisable
 */
const ToastComponent: React.FC<{
  backgroundColor: string;
  borderColor: string;
  text1?: string;
  text2?: string;
}> = ({ backgroundColor, borderColor, text1, text2 }) => (
  <View style={getToastContainerStyle(backgroundColor, borderColor)}>
    <View style={{ flex: 1 }}>
      <Text style={titleTextStyle}>
        {text1}
      </Text>
      {text2 && (
        <Text style={messageTextStyle}>
          {text2}
        </Text>
      )}
    </View>
  </View>
);

/**
 * Configuration des différents types de toasts
 */
const toastConfig = {
  /*
    🔴 Toast d'erreur personnalisé
  */
  error: ({ text1, text2, ...props }: ToastProps) => (
    <ToastComponent
      backgroundColor="#FF6B6B"
      borderColor="#E55656"
      text1={text1}
      text2={text2}
    />
  ),

  /*
    🟢 Toast de succès personnalisé
  */
  success: ({ text1, text2, ...props }: ToastProps) => (
    <ToastComponent
      backgroundColor="#51C878"
      borderColor="#45B864"
      text1={text1}
      text2={text2}
    />
  ),

  /*
    🔵 Toast d'information personnalisé
  */
  info: ({ text1, text2, ...props }: ToastProps) => (
    <ToastComponent
      backgroundColor="#3498DB"
      borderColor="#2E86C1"
      text1={text1}
      text2={text2}
    />
  ),

  /*
    🟡 Toast d'avertissement personnalisé
  */
  warning: ({ text1, text2, ...props }: ToastProps) => (
    <ToastComponent
      backgroundColor="#F39C12"
      borderColor="#E67E22"
      text1={text1}
      text2={text2}
    />
  ),
};

export default toastConfig;
