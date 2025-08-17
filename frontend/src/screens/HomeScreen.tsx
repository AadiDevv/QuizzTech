// // modif Hamid: Modernisation complète du HomeScreen
// import React from "react";
// import { 
//   View, 
//   Text, 
//   Image, 
//   StyleSheet, 
//   TouchableOpacity,
//   SafeAreaView,
//   StatusBar 
// } from "react-native";
// import { Ionicons } from '@expo/vector-icons';
// import { theme } from '../styles/theme';

// export default function HomeScreen({ navigation }: any) {
//   return (
//     <SafeAreaView style={styles.container}>
//       <StatusBar backgroundColor={theme.colors.background} barStyle="dark-content" />
      
//       {/* Header avec gradient visuel */}
//       <View style={styles.header}>
//         <View style={styles.welcomeSection}>
//           <Text style={styles.welcomeText}>Bienvenue sur</Text>
//           <Text style={styles.appName}>QuizzTech</Text>
//           <Text style={styles.tagline}>Testez vos connaissances en technologie</Text>
//         </View>
//       </View>

//       {/* Section principale avec image */}
//       <View style={styles.mainContent}>
//         <View style={styles.imageContainer}>
//           <Image 
//             source={require("../../assets/quiz.png")} 
//             style={styles.image} 
//           />
//           {/* modif Hamid: Suppression de l'overlay avec l'icône flash */}
//         </View>

//         {/* Description */}
//         <View style={styles.descriptionContainer}>
//           <Text style={styles.description}>
//             Défiez-vous avec nos quiz interactifs et suivez votre progression en temps réel
//           </Text>
          
//           {/* Stats rapides */}
//           <View style={styles.statsContainer}>
//             <View style={styles.statItem}>
//               <Ionicons name="help-circle-outline" size={20} color={theme.colors.success} />
//               <Text style={styles.statText}>1000+ Questions</Text>
//             </View>
//             <View style={styles.statItem}>
//               <Ionicons name="trophy-outline" size={20} color={theme.colors.success} />
//               <Text style={styles.statText}>Classements</Text>
//             </View>
//             <View style={styles.statItem}>
//               <Ionicons name="trending-up-outline" size={20} color={theme.colors.secondary} />
//               <Text style={styles.statText}>Progression</Text>
//             </View>
//           </View>
//         </View>
//       </View>

//       {/* Call to Action */}
//       <View style={styles.ctaContainer}>
//         <TouchableOpacity 
//           style={styles.primaryButton}
//           onPress={() => navigation.navigate("Quiz")}
//           activeOpacity={0.8}
//         >
//           <Ionicons name="play" size={20} color={theme.colors.background} style={{ marginRight: 8 }} />
//           <Text style={styles.primaryButtonText}>Commencer un Quiz</Text>
//         </TouchableOpacity>

//         <TouchableOpacity 
//           style={styles.secondaryButton}
//           onPress={() => navigation.navigate("Profil")}
//           activeOpacity={0.8}
//         >
//           <Ionicons name="person-outline" size={20} color={theme.colors.success} style={{ marginRight: 8 }} />
//           <Text style={styles.secondaryButtonText}>Voir mon Profil</Text>
//         </TouchableOpacity>
//       </View>
//     </SafeAreaView>
//   );
// }

// const styles = StyleSheet.create({
//   container: {
//     flex: 1,
//     backgroundColor: theme.colors.background,
//   },
  
//   // Header section
//   header: {
//     paddingHorizontal: theme.spacing.lg,
//     paddingTop: theme.spacing.lg,
//     paddingBottom: theme.spacing.md,
//   },
//   welcomeSection: {
//     alignItems: 'center',
//   },
//   welcomeText: {
//     fontSize: 16,
//     color: theme.colors.textSecondary,
//     marginBottom: theme.spacing.xs,
//   },
//   appName: {
//     fontSize: 32,
//     fontWeight: 'bold',
//     color: theme.colors.text,
//     marginBottom: theme.spacing.xs,
//   },
//   tagline: {
//     fontSize: 14,
//     color: theme.colors.textSecondary,
//     textAlign: 'center',
//     lineHeight: 20,
//   },

//   // Main content
//   mainContent: {
//     flex: 1,
//     paddingHorizontal: theme.spacing.lg,
//     justifyContent: 'center',
//     alignItems: 'center',
//   },
//   imageContainer: {
//     position: 'relative',
//     marginBottom: theme.spacing.xl,
//   },
//   image: {
//     width: 180,
//     height: 180,
//     resizeMode: "contain",
//   },
//   imageOverlay: {
//     position: 'absolute',
//     bottom: -10,
//     right: -10,
//     backgroundColor: theme.colors.background,
//     borderRadius: 20,
//     padding: 8,
//     ...theme.shadow.web,
//   },

//   // Description
//   descriptionContainer: {
//     alignItems: 'center',
//     marginBottom: theme.spacing.xl,
//   },
//   description: {
//     fontSize: 16,
//     color: theme.colors.textSecondary,
//     textAlign: 'center',
//     lineHeight: 24,
//     marginBottom: theme.spacing.lg,
//     paddingHorizontal: theme.spacing.md,
//   },

//   // Stats
//   statsContainer: {
//     flexDirection: 'row',
//     justifyContent: 'space-around',
//     width: '100%',
//     paddingHorizontal: theme.spacing.md,
//   },
//   statItem: {
//     alignItems: 'center',
//     flex: 1,
//   },
//   statText: {
//     fontSize: 12,
//     color: theme.colors.textSecondary,
//     marginTop: theme.spacing.xs,
//     textAlign: 'center',
//   },

//   // CTA Buttons
//   ctaContainer: {
//     paddingHorizontal: theme.spacing.lg,
//     paddingBottom: theme.spacing.xl,
//     gap: theme.spacing.md,
//   },
//   primaryButton: {
//     backgroundColor: theme.colors.success, // modif Hamid: bleu → vert
//     paddingVertical: theme.spacing.md,
//     paddingHorizontal: theme.spacing.lg,
//     borderRadius: theme.borderRadius.md,
//     flexDirection: 'row',
//     alignItems: 'center',
//     justifyContent: 'center',
//     ...theme.shadow.web,
//   },
//   primaryButtonText: {
//     color: theme.colors.background,
//     fontSize: 16,
//     fontWeight: 'bold',
//   },
//   secondaryButton: {
//     backgroundColor: 'transparent',
//     paddingVertical: theme.spacing.md,
//     paddingHorizontal: theme.spacing.lg,
//     borderRadius: theme.borderRadius.md,
//     flexDirection: 'row',
//     alignItems: 'center',
//     justifyContent: 'center',
//     borderWidth: 1,
//     borderColor: theme.colors.success, // modif Hamid: bleu → vert
//   },
//   secondaryButtonText: {
//     color: theme.colors.success, // modif Hamid: bleu → vert
//     fontSize: 16,
//     fontWeight: '600',
//   },
// });


// src/screens/HomeScreen.tsx
import React, { useContext, useEffect, useState } from "react";
import {
  ActivityIndicator,
  Image,
  SafeAreaView,
  ScrollView,
  StatusBar,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from "react-native";
import { Ionicons } from "@expo/vector-icons";
import { AuthContext } from "../context/AuthContext";
import { theme } from "../styles/theme";

type Category = { id: number; name: string };
type Difficulty = { id: number; name: string };

const BASE_URL = process.env.EXPO_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export default function HomeScreen({ navigation }: any) {
  const { token } = useContext(AuthContext);

  const [categories, setCategories] = useState<Category[]>([]);
  const [difficulties, setDifficulties] = useState<Difficulty[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null);
  const [selectedDifficulty, setSelectedDifficulty] = useState<string | null>(null);

  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    let mounted = true;
    (async () => {
      setLoading(true);
      setErr(null);
      try {
        const headers: Record<string, string> = { "Content-Type": "application/json" };
        if (token) headers.Authorization = `Bearer ${token}`;

        const [catsRes, diffsRes] = await Promise.all([
          fetch(`${BASE_URL}/types/categories`, { headers }),
          fetch(`${BASE_URL}/types/difficulties`, { headers }),
        ]);

        if (!catsRes.ok) throw new Error(`Categories: ${catsRes.status}`);
        if (!diffsRes.ok) throw new Error(`Difficulties: ${diffsRes.status}`);

        const cats = (await catsRes.json()) as Category[];
        const diffs = (await diffsRes.json()) as Difficulty[];

        if (!mounted) return;
        setCategories(cats);
        setDifficulties(diffs);

        // présélection UX
        setSelectedCategory(cats[0]?.name ?? null);
        setSelectedDifficulty(diffs[0]?.name ?? null);
      } catch (e: any) {
        if (!mounted) return;
        setErr(e?.message ?? "Erreur de chargement.");
        // fallback doux pour ne pas casser l’écran
        setCategories((prev) => prev.length ? prev : [{ id: 1, name: "Linux" }]);
        setDifficulties((prev) => prev.length ? prev : [{ id: 1, name: "Easy" }]);
        setSelectedCategory((v) => v ?? "Linux");
        setSelectedDifficulty((v) => v ?? "Easy");
      } finally {
        if (mounted) setLoading(false);
      }
    })();
    return () => { mounted = false; };
  }, [token]);

  const canStart = !!selectedCategory && !!selectedDifficulty;

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar backgroundColor={theme.colors.background} barStyle="dark-content" />
      <ScrollView contentContainerStyle={{ paddingBottom: theme.spacing.xl }}>
        {/* Header */}
        <View style={styles.header}>
          <View style={styles.welcomeSection}>
            <Text style={styles.welcomeText}>Bienvenue sur</Text>
            <Text style={styles.appName}>QuizzTech</Text>
            <Text style={styles.tagline}>Testez vos connaissances en technologie</Text>
          </View>
        </View>

        {/* Illustration + stats */}
        <View style={styles.mainContent}>
          <View style={styles.imageContainer}>
            <Image source={require("../../assets/quiz.png")} style={styles.image} />
          </View>

          {/* <View style={styles.statsContainer}>
            <View style={styles.statItem}>
              <Ionicons name="help-circle-outline" size={20} color={theme.colors.success} />
              <Text style={styles.statText}>1000+ Questions</Text>
            </View>
            <View style={styles.statItem}>
              <Ionicons name="trophy-outline" size={20} color={theme.colors.success} />
              <Text style={styles.statText}>Classements</Text>
            </View>
            <View style={styles.statItem}>
              <Ionicons name="trending-up-outline" size={20} color={theme.colors.secondary} />
              <Text style={styles.statText}>Progression</Text>
            </View>
          </View> */}
        </View>

        {/* Sélecteurs */}
        <View style={styles.selectorBlock}>
          <Text style={styles.selectorTitle}>Choisis une catégorie</Text>
          {loading ? (
            <ActivityIndicator />
          ) : err ? (
            <Text style={{ color: "red", marginBottom: 8 }}>{err}</Text>
          ) : null}
          <View style={styles.chipsRow}>
            {categories.map((c) => {
              const active = selectedCategory === c.name;
              return (
                <TouchableOpacity
                  key={`${c.id}-${c.name}`}
                  style={[styles.chip, active && styles.chipActive]}
                  onPress={() => setSelectedCategory(c.name)}
                  activeOpacity={0.8}
                >
                  <Text style={[styles.chipText, active && styles.chipTextActive]}>{c.name}</Text>
                </TouchableOpacity>
              );
            })}
          </View>

          <View style={{ height: theme.spacing.lg }} />

          <Text style={styles.selectorTitle}>Niveau de difficulté</Text>
          {loading ? <ActivityIndicator /> : null}
          <View style={styles.chipsRow}>
            {difficulties.map((d) => {
              const active = selectedDifficulty === d.name;
              return (
                <TouchableOpacity
                  key={`${d.id}-${d.name}`}
                  style={[styles.chip, active && styles.chipActive]}
                  onPress={() => setSelectedDifficulty(d.name)}
                  activeOpacity={0.8}
                >
                  <Text style={[styles.chipText, active && styles.chipTextActive]}>{d.name}</Text>
                </TouchableOpacity>
              );
            })}
          </View>
        </View>

        {/* CTA */}
        <View style={styles.ctaContainer}>
          <TouchableOpacity
            style={[styles.primaryButton, !canStart && { opacity: 0.5 }]}
            disabled={!canStart}
            onPress={() =>
              navigation.navigate("Quiz", {
                category: selectedCategory,
                difficulty: selectedDifficulty,
              })
            }
            activeOpacity={0.9}
          >
            <Ionicons name="play" size={20} color={theme.colors.background} style={{ marginRight: 8 }} />
            <Text style={styles.primaryButtonText}>Commencer un Quiz</Text>
          </TouchableOpacity>

          <TouchableOpacity style={styles.secondaryButton} onPress={() => navigation.navigate("Profil")} activeOpacity={0.8}>
            <Ionicons name="person-outline" size={20} color={theme.colors.success} style={{ marginRight: 8 }} />
            <Text style={styles.secondaryButtonText}>Voir mon Profil</Text>
          </TouchableOpacity>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: theme.colors.background },
  header: { paddingHorizontal: theme.spacing.lg, paddingTop: theme.spacing.lg, paddingBottom: theme.spacing.md },
  welcomeSection: { alignItems: "center" },
  welcomeText: { fontSize: 16, color: theme.colors.textSecondary, marginBottom: 6 },
  appName: { fontSize: 32, fontWeight: "bold", color: theme.colors.text, marginBottom: 6 },
  tagline: { fontSize: 14, color: theme.colors.textSecondary, textAlign: "center" },
  mainContent: { paddingHorizontal: theme.spacing.lg, alignItems: "center" },
  imageContainer: { marginBottom: theme.spacing.xl },
  image: { width: 180, height: 180, resizeMode: "contain" },
  statsContainer: { flexDirection: "row", justifyContent: "space-around", width: "100%", paddingHorizontal: theme.spacing.md },
  statItem: { alignItems: "center", flex: 1 },
  statText: { fontSize: 12, color: theme.colors.textSecondary, marginTop: 4, textAlign: "center" },

  selectorBlock: { paddingHorizontal: theme.spacing.lg, marginTop: theme.spacing.lg },
  selectorTitle: { fontSize: 16, fontWeight: "700", marginBottom: theme.spacing.sm, color: theme.colors.text },
  chipsRow: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  chip: { borderWidth: 1, paddingVertical: 8, paddingHorizontal: 12, borderRadius: 999, marginRight: 8, marginBottom: 8 },
  chipActive: { backgroundColor: theme.colors.success, borderColor: theme.colors.success },
  chipText: { color: theme.colors.text },
  chipTextActive: { color: theme.colors.background, fontWeight: "700" },

  ctaContainer: { paddingHorizontal: theme.spacing.lg, paddingTop: theme.spacing.xl, gap: theme.spacing.md },
  primaryButton: {
    backgroundColor: theme.colors.success,
    paddingVertical: theme.spacing.md,
    borderRadius: theme.borderRadius.md,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
  },
  primaryButtonText: { color: theme.colors.background, fontSize: 16, fontWeight: "bold" },
  secondaryButton: {
    backgroundColor: "transparent",
    paddingVertical: theme.spacing.md,
    borderRadius: theme.borderRadius.md,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    borderWidth: 1,
    borderColor: theme.colors.success,
  },
  secondaryButtonText: { color: theme.colors.success, fontSize: 16, fontWeight: "600" },
});
