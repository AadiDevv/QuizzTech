import React from 'react';
import { View, Text, Image, StyleSheet, Button } from 'react-native';
import { styles } from '../styles/styles'; // Importez les styles depuis un fichier commun si vous le souhaitez

function QuizScreen({ navigation }: any) {
  return (
    <View style={styles.container}>
      <Image 
        source={require('../../assets/quiz.png')} 
        style={styles.image} 
      />
      <Text style={styles.title}>QuizzTech</Text>
      <Text style={styles.subtitle}>
        Testez vos connaissances !!!
      </Text>
      <View style={styles.buttonWelcome}>
        <Button 
          title="Commencer le Quiz" 
          onPress={() => navigation.navigate('Quizz')} 
          color="#4CAF50"
        />
      </View>
    </View>
  );
}

export default QuizScreen;
