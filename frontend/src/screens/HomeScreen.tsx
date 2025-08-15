// src/screens/Home.tsx
import React from "react";
import { View, Text, Image, StyleSheet, Button } from "react-native";

export default function HomeScreen({ navigation }: any) {
  return (
    <View style={styles.container}>
      <Image source={require("../../assets/quiz.png")} style={styles.image} />
      <Text style={styles.title}>QuizzTech</Text>
      <Text style={styles.subtitle}>Testez vos connaissances !!!</Text>
      <View style={styles.buttonWelcome}>
        <Button
          title="Commencer le Quiz"
          // IMPORTANT: Navigue vers le nom exact de l’onglet: "Mes Quiz"
          onPress={() => navigation.navigate("Quiz")}
          color="#4CAF50"
        />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, alignItems: "center", justifyContent: "center", padding: 16 },
  image: { width: 200, height: 200, marginBottom: 24, resizeMode: "contain" },
  title: { fontSize: 28, fontWeight: "bold", marginBottom: 8 },
  subtitle: { fontSize: 16, color: "#555", marginBottom: 24, textAlign: "center" },
  buttonWelcome: { width: "100%", maxWidth: 320 },
});
