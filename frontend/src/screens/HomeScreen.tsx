// src/screens/HomeScreen.tsx
import React, { useContext, useEffect, useState } from "react";
import AsyncStorage from "@react-native-async-storage/async-storage";
import {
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

// state unique pour stocker le quiz du jour
const [quizOfDay, setQuizOfDay] = useState<{ title:string; category:string; difficulty:string } | null>(null);

// clé du jour au format local YYYY-MM-DD
function getTodayKey(date = new Date()) {
  const y = date.getFullYear();
  const m = String(date.getMonth() + 1).padStart(2, "0");
  const d = String(date.getDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}

// hash simple et stable d'une string → entier positif
function hashString(str: string) {
  let h = 0;
  for (let i = 0; i < str.length; i++) {
    h = (h << 5) - h + str.charCodeAt(i);
    h |= 0; // 32-bit
  }
  return Math.abs(h);
}

// choisit un élément de façon déterministe en fonction d'une seed
function pickDeterministic<T>(arr: T[], seed: string): T | null {
  if (!arr.length) return null;
  const idx = hashString(seed) % arr.length;
  return arr[idx];
}

// effet : définit le quiz du jour à partir des catégories, avec cache par jour
useEffect(() => {
  (async () => {
    if (!categories.length) { setQuizOfDay(null); return; }

    // clé du jour locale YYYY-MM-DD
    const today = getTodayKey();
    const storageKey = `quizOfDay:${today}`;

    // 1) Tenter de lire le cache du jour
    try {
      const cached = await AsyncStorage.getItem(storageKey);
      if (cached) {
        const parsed = JSON.parse(cached);
        if (parsed?.category && parsed?.difficulty) {
          setQuizOfDay(parsed);
          return; // on s'arrête là si trouvé
        }
      }
    } catch {
      // on ignore les erreurs de cache et on calcule
    }

    // 2) Calcul déterministe si pas de cache
    const sorted = [...categories].sort((a, b) => a.name.localeCompare(b.name));
    const seed = `day:${today}`; 

    const picked = pickDeterministic(sorted, seed);
    if (picked) {
      const qod = {
        title: `${picked.name} - Quiz du jour`,
        category: picked.name,
        difficulty: "Easy",
      };
      setQuizOfDay(qod);

      // 3) Écrire le cache du jour
      try { await AsyncStorage.setItem(storageKey, JSON.stringify(qod)); } catch {}
    }
  })();
}, [categories]);


// fonction pour lancer le quiz du jour
function startQuizOfDay() {
  if (!quizOfDay) return;
  navigation.navigate("Quiz", {
    category: quizOfDay.category,
    difficulty: quizOfDay.difficulty,
  });
}

  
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
        <View style={{ paddingHorizontal: theme.spacing.lg, marginTop: theme.spacing.md }}>
          <View style={{ flexDirection: "row", alignItems: "center", justifyContent: "center", marginBottom: 8 }}>
            <Ionicons name="folder-open-outline" size={18} color={theme.colors.text} style={{ marginRight: 6 }} />
            <Text style={{ fontWeight: "700", fontSize: 16 }}>Explorer les catalogues</Text>
          </View>

          <View style={styles.catalogGrid}>
            {/* modif Hamid: Grille 2x2  - Front-End/Back-End en haut, Dev Ops/Réseaux en bas */}
            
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
