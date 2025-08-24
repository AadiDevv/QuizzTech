import React from 'react';
import { View, Text } from 'react-native';

/**
 * 🍞 Configuration personnalisée pour react-native-toast-message
 * Permet de personnaliser l'apparence des notifications
 */

const toastConfig = {
  /*
    🔴 Toast d'erreur personnalisé
  */
  error: ({ text1, text2, ...props }) => (
    <View style={{
      height: 80,
      width: '90%',
      backgroundColor: '#FF6B6B',
      borderRadius: 12,
      borderLeftWidth: 6,
      borderLeftColor: '#E55656',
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
    }}>
      <View style={{ flex: 1 }}>
        <Text style={{
          fontSize: 16,
          fontWeight: 'bold',
          color: '#fff',
          marginBottom: 4,
        }}>
          {text1}
        </Text>
        {text2 && (
          <Text style={{
            fontSize: 14,
            color: '#fff',
            opacity: 0.9,
            lineHeight: 18,
          }}>
            {text2}
          </Text>
        )}
      </View>
    </View>
  ),

  /*
    🟢 Toast de succès personnalisé
  */
  success: ({ text1, text2, ...props }) => (
    <View style={{
      height: 80,
      width: '90%',
      backgroundColor: '#51C878',
      borderRadius: 12,
      borderLeftWidth: 6,
      borderLeftColor: '#45B864',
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
    }}>
      <View style={{ flex: 1 }}>
        <Text style={{
          fontSize: 16,
          fontWeight: 'bold',
          color: '#fff',
          marginBottom: 4,
        }}>
          {text1}
        </Text>
        {text2 && (
          <Text style={{
            fontSize: 14,
            color: '#fff',
            opacity: 0.9,
            lineHeight: 18,
          }}>
            {text2}
          </Text>
        )}
      </View>
    </View>
  ),

  /*
    🔵 Toast d'information personnalisé
  */
  info: ({ text1, text2, ...props }) => (
    <View style={{
      height: 80,
      width: '90%',
      backgroundColor: '#3498DB',
      borderRadius: 12,
      borderLeftWidth: 6,
      borderLeftColor: '#2E86C1',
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
    }}>
      <View style={{ flex: 1 }}>
        <Text style={{
          fontSize: 16,
          fontWeight: 'bold',
          color: '#fff',
          marginBottom: 4,
        }}>
          {text1}
        </Text>
        {text2 && (
          <Text style={{
            fontSize: 14,
            color: '#fff',
            opacity: 0.9,
            lineHeight: 18,
          }}>
            {text2}
          </Text>
        )}
      </View>
    </View>
  ),

  /*
    🟡 Toast d'avertissement personnalisé
  */
  warning: ({ text1, text2, ...props }) => (
    <View style={{
      height: 80,
      width: '90%',
      backgroundColor: '#F39C12',
      borderRadius: 12,
      borderLeftWidth: 6,
      borderLeftColor: '#E67E22',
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
    }}>
      <View style={{ flex: 1 }}>
        <Text style={{
          fontSize: 16,
          fontWeight: 'bold',
          color: '#fff',
          marginBottom: 4,
        }}>
          {text1}
        </Text>
        {text2 && (
          <Text style={{
            fontSize: 14,
            color: '#fff',
            opacity: 0.9,
            lineHeight: 18,
          }}>
            {text2}
          </Text>
        )}
      </View>
    </View>
  ),
};

export default toastConfig;
