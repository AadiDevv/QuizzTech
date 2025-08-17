// modif Hamid: Modernisation complète du HomeScreen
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

/** ===== Types existants ===== */
type Category = { id: number; name: string };
type Difficulty = { id: number; name: string };

const BASE_URL = process.env.EXPO_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export default function HomeScreen({ navigation }: any) {
  const { token } = useContext(AuthContext);

  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState<string | null>(null);

  // retourne un élément au hasard dans un tableau
function pickRandom<T>(arr: T[]): T | null {
  if (!arr.length) return null;
  return arr[Math.floor(Math.random() * arr.length)];
}

  /** ======================================================================
   * [H1] Quiz du jour — config & handler de navigation
   * ====================================================================== */
      const [quizOfDay, setQuizOfDay] = useState<{ title:string; category:string; difficulty:string } | null>(null);

      useEffect(() => {
        if (categories.length) {
          const randomCat = pickRandom(categories);
          if (randomCat) {
            setQuizOfDay({
              title: `${randomCat.name} - Quiz du jour`,
              category: randomCat.name,
              difficulty: "Easy", // ⬅︎ par défaut
            });
          }
        }
      }, [categories]);

      function startQuizOfDay() {
    navigation.navigate("Quiz", {
      category: quizOfDay.category,
      difficulty: quizOfDay.difficulty,
    });
  }


  
  /** ======================================================================
   * [H2] Stats personnelles (graceful si 401)
   * ====================================================================== */
  const [stats, setStats] = useState<{ solved: number; success: number } | null>(null);
  const [statsErr, setStatsErr] = useState<string | null>(null);

  useEffect(() => {
    let mounted = true;
    (async () => {
      try {
        const headers: Record<string, string> = { "Content-Type": "application/json" };
        if (token) headers.Authorization = `Bearer ${token}`;
        const res = await fetch(`${BASE_URL}/users/stats`, { headers });
        if (!res.ok) throw new Error(String(res.status));
        const data = await res.json();
        // Adapte les clés si ton backend diffère
        const solved = Number(data?.questions_solved ?? data?.totalAnswers ?? 0);
        const success = Number(data?.success_rate ?? data?.successRate ?? 0); // 0..100
        if (mounted) setStats({ solved, success });
      } catch (e: any) {
        if (mounted) {
          setStats(null);
          setStatsErr(e?.message ?? "");
        }
      }
    })();
    return () => {
      mounted = false;
    };
  }, [token]);


  useEffect(() => {
    let mounted = true;
    (async () => {
      setLoading(true);
      setErr(null);
      try {
        const headers: Record<string, string> = { "Content-Type": "application/json" };
        if (token) headers.Authorization = `Bearer ${token}`;

        const catsRes = await fetch(`${BASE_URL}/types/categories`, { headers });

        if (!catsRes.ok) throw new Error(`Categories: ${catsRes.status}`);

        const cats = (await catsRes.json()) as Category[];

        if (!mounted) return;
        setCategories(cats);
      } catch (e: any) {
        if (!mounted) return;
        setErr(e?.message ?? "Erreur de chargement.");
        // fallback doux pour ne pas casser l’écran
        setCategories((prev) => prev.length ? prev : [{ id: 1, name: "Linux" }]);
      } finally {
        if (mounted) setLoading(false);
      }
    })();
    return () => { mounted = false; };
  }, [token]);


  
  /** ======================================================================
   * [H3] Explorer les catalogues — 4 catalogues : Front/Back/Réseaux/DevOps
   * modif Hamid: 4 catalogues au lieu de 2
   * ====================================================================== */
  const FRONT_KEYS = [
    "HTML",
    "CSS", 
    "JavaScript",
    "React",
    "VueJS",
    "Next.js",
  ];
  const BACK_KEYS = [
    "PHP",
    "Python",
    "nodeJS",
    "Laravel",
    "Django",
  ];
  const NETWORK_KEYS = [
    "Linux",
    "BASH", 
    "Ubuntu",
    "Postgres",
    "MySQL",
    "Apache Kafka",
  ];
  const DEVOPS_KEYS = [
    "Docker",
    "Kubernetes", 
    "Terraform",
    "Openshift",
    "cPanel",
    "WordPress",
  ];

  // [H3] helper: pick the first category name that actually exists in API results
function pickCategoryName(categories: { name: string }[], keys: string[]) {
  const set = new Set(keys.map((k) => k.toLowerCase()));
  const found = categories.find((c) => set.has(c.name.toLowerCase()));
  return found?.name || categories[0]?.name || null;
}

  function countByKeys(list: { name: string }[], keys: string[]) {
    const set = new Set(keys.map((k) => k.toLowerCase()));
    return list.filter((c) => set.has(c.name.toLowerCase())).length;
  }
  const frontCount = countByKeys(categories, FRONT_KEYS);
  const backCount = countByKeys(categories, BACK_KEYS);
  const networkCount = countByKeys(categories, NETWORK_KEYS);
  const devopsCount = countByKeys(categories, DEVOPS_KEYS);




 return (
    <SafeAreaView style={styles.container}>
      <StatusBar backgroundColor={theme.colors.background} barStyle="dark-content" />

      <ScrollView contentContainerStyle={{ paddingBottom: theme.spacing.xl }}>
        {/* ===== Header (existant) ===== */}
        <View style={styles.header}>
          <View style={styles.welcomeSection}>
            <Text style={styles.welcomeText}>Bienvenue sur</Text>
            <Text style={styles.appName}>QuizzTech</Text>
            <Text style={styles.tagline}>Testez vos connaissances en technologie</Text>
          </View>
        </View>

        {/* ================================================================== */}
        {/* [H3] SECTION — Explorer les catalogues */}
        {/* modif Hamid: Déplacement de la section en haut + centrage du titre */}
        {/* ================================================================== */}
        <View style={{ paddingHorizontal: theme.spacing.lg, marginTop: theme.spacing.md }}> {/* modif Hamid: espacement réduit */}
          <View style={{ flexDirection: "row", alignItems: "center", justifyContent: "center", marginBottom: 8 }}>
            <Ionicons name="folder-open-outline" size={18} color={theme.colors.text} style={{ marginRight: 6 }} />
            <Text style={{ fontWeight: "700", fontSize: 16 }}>Explorer les catalogues</Text>
          </View>

          <View style={styles.catalogGrid}>
            {/* modif Hamid: Grille 2x2 sans emojis - Front-End/Back-End en haut, Dev Ops/Réseaux en bas */}
            
            {/* Première ligne : Front-End et Back-End */}
            <View style={styles.catalogRow}>
              <TouchableOpacity
                style={styles.catalogCard}
                activeOpacity={0.9}
                onPress={() => navigation.navigate('CategorySelection', { type: 'frontend' })}
              >
                <Text style={styles.catalogTitle}>Front-End</Text>
                <Text style={styles.catalogSub}>{frontCount} catégories</Text>
              </TouchableOpacity>

              <TouchableOpacity
                style={styles.catalogCard}
                activeOpacity={0.9}
                onPress={() => navigation.navigate('CategorySelection', { type: 'backend' })}
              >
                <Text style={styles.catalogTitle}>Back-End</Text>
                <Text style={styles.catalogSub}>{backCount} catégories</Text>
              </TouchableOpacity>
            </View>

            {/* Deuxième ligne : Dev Ops et Réseaux */}
            <View style={styles.catalogRow}>
              <TouchableOpacity
                style={styles.catalogCard}
                activeOpacity={0.9}
                onPress={() => navigation.navigate('CategorySelection', { type: 'devops' })}
              >
                <Text style={styles.catalogTitle}>Dev Ops</Text>
                <Text style={styles.catalogSub}>{devopsCount} catégories</Text>
              </TouchableOpacity>

              <TouchableOpacity
                style={styles.catalogCard}
                activeOpacity={0.9}
                onPress={() => navigation.navigate('CategorySelection', { type: 'network' })}
              >
                <Text style={styles.catalogTitle}>Réseaux</Text>
                <Text style={styles.catalogSub}>{networkCount} catégories</Text>
              </TouchableOpacity>
            </View>

          </View>
        </View>

        {/* ===== Illustration (existant) ===== */}
        {/* <View style={styles.mainContent}>
          <View style={styles.imageContainer}>
            <Image source={require("../../assets/quiz.png")} style={styles.image} />
          </View>
          {/* Stats sous le logo volontairement retirées */}
        {/*</View> */}

        {/* ================================================================== */}
        {/* [H1] CARD — Quiz du jour */}
        {/* ================================================================== */}
        {quizOfDay && (
          <View style={styles.card}>
            <View style={{ marginBottom: 8 }}>
              <Text style={styles.cardKicker}>QUIZ DU JOUR</Text>
              <Text style={styles.cardTitle}>{quizOfDay.title}</Text>
            </View>

            <TouchableOpacity
              style={styles.primaryButton}
              onPress={() =>
                navigation.navigate("Quiz", {
                  category: quizOfDay.category,
                  difficulty: quizOfDay.difficulty,
                })
              }
              activeOpacity={0.9}
            >
              <Ionicons name="play" size={20} color={theme.colors.background} style={{ marginRight: 8 }} />
              <Text style={styles.primaryButtonText}>COMMENCER LE QUIZ DU JOUR</Text>
            </TouchableOpacity>
          </View>
        )}


        {/* ================================================================== */}
        {/* [H2] CARD — Stats personnelles : “Prêt pour recommencer ?” */}
        {/* ================================================================== */}
        <View style={styles.card}>
          <Text style={styles.cardTitle}>Prêt pour recommencer ?</Text>

          <View style={styles.statsRow}>
            <View style={styles.statBox}>
              <Text style={styles.statValue}>{stats ? stats.solved : "—"}</Text>
              <Text style={styles.statLabel}>Questions résolues</Text>
            </View>
            <View style={styles.statBox}>
              <Text style={styles.statValue}>{stats ? `${stats.success}%` : "—"}</Text>
              <Text style={styles.statLabel}>Taux de réussite</Text>
            </View>
          </View>

          <TouchableOpacity style={[styles.secondaryDarkButton, { marginTop: 12 }]} onPress={startQuizOfDay}>
            <Text style={styles.secondaryDarkButtonText}>RECOMMENCER</Text>
          </TouchableOpacity>

          {!!statsErr && (
            <Text style={{ color: "orange", marginTop: 8, fontSize: 12 }}>
              Connexion requise pour afficher tes stats
            </Text>
          )}
        </View>

      </ScrollView>
    </SafeAreaView>
  );
}

/** ======================= STYLES ======================= */
const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: theme.colors.background },

  // Header
  header: { paddingHorizontal: theme.spacing.lg, paddingTop: theme.spacing.lg, paddingBottom: theme.spacing.md },
  welcomeSection: { alignItems: "center" },
  welcomeText: { fontSize: 16, color: theme.colors.textSecondary, marginBottom: 6 },
  appName: { fontSize: 32, fontWeight: "bold", color: theme.colors.text, marginBottom: 6 },
  tagline: { fontSize: 14, color: theme.colors.textSecondary, textAlign: "center" },

  // Illustration
  mainContent: { paddingHorizontal: theme.spacing.lg, alignItems: "center" },
  imageContainer: { marginBottom: theme.spacing.lg }, // un peu moins d'espace depuis la suppression des stats
  image: { width: 180, height: 180, resizeMode: "contain" },

  // ===== [H1]/[H2] Card styles communs =====
  card: {
    backgroundColor: "#fff",
    borderRadius: theme.borderRadius.md,
    padding: theme.spacing.lg,
    marginHorizontal: theme.spacing.lg,
    marginTop: theme.spacing.md, // modif Hamid: espacement réduit entre les cards
    borderWidth: 1,
    borderColor: theme.colors.border,
  },
  cardKicker: {
    fontSize: 12,
    color: theme.colors.textSecondary,
    marginBottom: 4,
    textTransform: "uppercase",
    letterSpacing: 0.5,
  },
  cardTitle: { fontSize: 18, fontWeight: "700", color: theme.colors.text },

  // Tags (H1)
  tagsRow: { flexDirection: "row", flexWrap: "wrap", gap: 6, marginTop: 6 },
  tag: { backgroundColor: "#F2F4F7", borderRadius: 999, paddingVertical: 4, paddingHorizontal: 10, marginRight: 6, marginBottom: 6 },
  tagText: { fontSize: 12, color: theme.colors.textSecondary },

  // Stats (H2)
  statsRow: { flexDirection: "row", justifyContent: "space-between", marginTop: 12 },
  statBox: {
    flex: 1,
    alignItems: "center",
    paddingVertical: 8,
    borderWidth: 1,
    borderColor: theme.colors.border,
    borderRadius: theme.borderRadius.sm,
    marginRight: 8,
  },
  statValue: { fontSize: 20, fontWeight: "700", color: theme.colors.text },
  statLabel: { fontSize: 12, color: theme.colors.textSecondary, marginTop: 2 },
  secondaryDarkButton: {
    backgroundColor: "#1F2937",
    paddingVertical: theme.spacing.md,
    borderRadius: theme.borderRadius.md,
    alignItems: "center",
    justifyContent: "center",
  },
  secondaryDarkButtonText: { color: "#fff", fontWeight: "700" },

  // Explorer (H3)
  catalogGrid: { 
    gap: 12 // modif Hamid: grille 2x2 avec espacement
  },
  catalogRow: { 
    flexDirection: "row", 
    gap: 12, 
    marginBottom: 12 // modif Hamid: ligne horizontale dans la grille
  },
  catalogCard: {
    flex: 1, // modif Hamid: les cartes se partagent l'espace horizontal
    backgroundColor: "#fff",
    borderRadius: theme.borderRadius.md,
    padding: theme.spacing.md, // modif Hamid: padding réduit (md au lieu de lg)
    borderWidth: 2, // modif Hamid: bordure plus épaisse (2px)
    borderColor: theme.colors.success, // modif Hamid: bordure verte
    alignItems: "center", // modif Hamid: centrage horizontal
    justifyContent: "center", // modif Hamid: centrage vertical
  },
  catalogTitle: { 
    fontSize: 16, 
    fontWeight: "700", 
    marginBottom: 4, 
    color: theme.colors.text,
    textAlign: "center" // modif Hamid: texte centré
  },
  catalogSub: { 
    fontSize: 12, 
    color: theme.colors.textSecondary,
    textAlign: "center" // modif Hamid: texte centré
  },

  // Boutons - conservés pour les boutons dans les cards
  primaryButton: {
    backgroundColor: theme.colors.success,
    paddingVertical: theme.spacing.md,
    borderRadius: theme.borderRadius.md,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
  },
  primaryButtonText: { color: theme.colors.background, fontSize: 16, fontWeight: "bold" },
});
