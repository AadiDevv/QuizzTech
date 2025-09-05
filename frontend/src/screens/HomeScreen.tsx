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
  Image,
} from "react-native";
import { Ionicons } from "@expo/vector-icons";
import { AuthContext } from "../context/AuthContext";
import { theme } from "../styles/theme";
import AppHeader from '../components/AppHeader';
import { colorForCatalog } from '../utils/catalogColors';

/** ===== Types existants ===== */
type Category = { id: number; name: string };
type Difficulty = { id: number; name: string };
type QuizPrefs = { frontend: boolean; backend: boolean; devops: boolean; network: boolean };
const PREFS_KEY = "prefs:quiz-groups";

const BASE_URL = process.env.EXPO_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export default function HomeScreen({ navigation }: any) {
  const { token, logout } = useContext(AuthContext);

  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState<string | null>(null);

  // retourne un élément au hasard dans un tableau
function pickRandom<T>(arr: T[]): T | null {
  if (!arr.length) return null;
  return arr[Math.floor(Math.random() * arr.length)];
}
/* chargement des prefs*/

// + ADD
const [prefs, setPrefs] = useState<QuizPrefs>({
  frontend: true,
  backend: true,
  devops: true,
  network: true,
});

useEffect(() => {
  (async () => {
    try {
      const raw = await AsyncStorage.getItem(PREFS_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        setPrefs((p) => ({ ...p, ...parsed }));
      }
    } catch {}
  })();
}, []);

// ✅ liste fine de catégories préférées (langages/technos cochés dans Profil)
const PREFS_CATS_KEY = "prefs:quiz-categories";
const [preferredCategories, setPreferredCategories] = useState<string[]>([]);

useEffect(() => {
  (async () => {
    try {
      const raw = await AsyncStorage.getItem(PREFS_CATS_KEY);
      if (raw) setPreferredCategories(JSON.parse(raw));
    } catch {}
  })();
}, []);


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

// hash d'une liste (ordre-indépendant) — AJOUTER
function hashList(arr: string[]) {
  const sorted = [...arr].sort((a, b) => a.localeCompare(b));
  return hashString(sorted.join("|"));
}

// choisit un élément de façon déterministe en fonction d'une seed
function pickDeterministic<T>(arr: T[], seed: string): T | null {
  if (!arr.length) return null;
  const idx = hashString(seed) % arr.length;
  return arr[idx];
}

  

// personnalisation du quiz du jour pour l'utilisateur en fonction de ses préférences
function applyCategoryPreferences(all: Category[], p: QuizPrefs, fine: string[]): Category[] {
  if (fine?.length) {
    const setFine = new Set(fine.map((n) => n.toLowerCase()));
    return all.filter((c) => setFine.has(c.name.toLowerCase()));
  }

  const FRONT_KEYS = ["HTML","CSS","JavaScript","React","VueJS","Next.js"];
  const BACK_KEYS  = ["PHP","Python","nodeJS","Laravel","Django"];
  const NET_KEYS   = ["Linux","BASH","Ubuntu","Postgres","MySQL","Apache Kafka"];
  const DEVOPS_KEYS= ["Docker","Kubernetes","Terraform","Openshift","cPanel","WordPress"];

  const families: string[] = []
    .concat(p.frontend ? FRONT_KEYS : [])
    .concat(p.backend  ? BACK_KEYS  : [])
    .concat(p.devops   ? DEVOPS_KEYS: [])
    .concat(p.network  ? NET_KEYS   : []);

  if (!families.length) return all; // rien coché → pas de filtre

  const set = new Set(families.map((k) => k.toLowerCase()));
  return all.filter((c) => set.has(c.name.toLowerCase()));
}



// effet : définit le quiz du jour à partir des catégories, avec cache par jour
useEffect(() => {
  (async () => {
    if (!categories.length) { setQuizOfDay(null); return; }

// Pool filtrée selon préférences (chips prioritaire)
const today = getTodayKey();
const pool = applyCategoryPreferences(categories, prefs, preferredCategories);
const base = pool.length ? pool : categories;
const sorted = [...base].sort((a, b) => a.name.localeCompare(b.name));
const allowedNames = sorted.map((c) => c.name);
const prefHash = hashList(allowedNames);
const storageKey = `quizOfDay:${today}:${prefHash}`;

// 1) Tenter de lire le cache (jour + prefs)
try {
  const cached = await AsyncStorage.getItem(storageKey);
  if (cached) {
    const parsed = JSON.parse(cached);
    if (parsed?.category && parsed?.difficulty) {
      setQuizOfDay(parsed);
      return;
    }
  }
} catch {}

// 2) Tenter l'API /quiz/daily (avec validation)
const seed = `day:${today}`;
try {
  const apiDaily = await fetchDailyQuizFromApi(today, allowedNames);
  const isAllowed = allowedNames
    .map((n) => n.toLowerCase())
    .includes(String(apiDaily.category).toLowerCase());

  if (isAllowed) {
    const qod = {
      title: apiDaily.title || `${apiDaily.category} - Quiz du jour`,
      category: apiDaily.category,
      difficulty: apiDaily.difficulty,
    };
    setQuizOfDay(qod);
    try { await AsyncStorage.setItem(storageKey, JSON.stringify(qod)); } catch {}
    return;
  }
  // sinon on passe au fallback local
} catch (_) {
  // ignore → fallback local
}

// 3) Fallback local déterministe + validation de difficulté
const picked = pickDeterministic(sorted, seed);
if (picked) {
  const chosenDifficulty = await pickDifficultyForCategory(picked.name);
  const qod = {
    title: `${picked.name} - Quiz du jour`,
    category: picked.name,
    difficulty: chosenDifficulty,
  };
  setQuizOfDay(qod);
  try { await AsyncStorage.setItem(storageKey, JSON.stringify(qod)); } catch {}
}
// 4) Dernier filet (au cas où picked est null ou tout a échoué)
if (!quizOfDay && allowedNames.length) {
  const name = allowedNames[0];
  const chosenDifficulty = await pickDifficultyForCategory(name);
  const qod = {
    title: `${name} - Quiz du jour`,
    category: name,
    difficulty: chosenDifficulty,
  };
  setQuizOfDay(qod);
  try { await AsyncStorage.setItem(storageKey, JSON.stringify(qod)); } catch {}
}
  })();
},
[categories, prefs, preferredCategories]);


// fonction pour lancer le quiz du jour
function startQuizOfDay() {
  if (!quizOfDay) return;
  navigation.navigate("Quiz", {
    category: quizOfDay.category,
    difficulty: quizOfDay.difficulty,
  });
}

// Difficultés à tester si l'API ne fournit pas directement un quiz
const DIFF_ORDER: Difficulty["name"][] = ["Easy", "Medium", "Hard"];

// Essaie de trouver la 1re difficulté dispo pour une catégorie (fallback)
async function pickDifficultyForCategory(category: string): Promise<Difficulty["name"]> {
  for (const diff of DIFF_ORDER) {
    const qs = `category=${encodeURIComponent(category)}&difficulty=${encodeURIComponent(diff)}`;
    try {
      const res = await fetch(`${BASE_URL}/quiz?${qs}`, { method: "HEAD" });
      if (res.ok) return diff;
      if (res.status === 405 || res.status === 501) {
        const get = await fetch(`${BASE_URL}/quiz?${qs}`);
        if (get.ok) return diff;
      }
    } catch {}
  }
  return "Medium";
}

// 🔹 Tente d'obtenir le "daily quiz" directement depuis l'API.
// Convention d'URL: /quiz/daily?seed=YYYY-MM-DD&categories=A,B,C
// Si ton backend a un autre chemin, adapte la route ici.
async function fetchDailyQuizFromApi(seed: string, allowedCategories: string[]) {
  const qs = new URLSearchParams({
    seed,
    categories: allowedCategories.join(","), // vide = toutes
  }).toString();

  const res = await fetch(`${BASE_URL}/quiz/daily?${qs}`);
  if (!res.ok) throw new Error(String(res.status));
  // On attend un objet { category: string; difficulty: string; title?: string }
  return res.json() as Promise<{ category: string; difficulty: string; title?: string }>;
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
      <AppHeader
      title="Accueil"
      icon="home"
      rightAction={
        <TouchableOpacity onPress={logout} accessibilityLabel="Se déconnecter">
          <Ionicons name="power" size={22} color={theme.colors.text} />
        </TouchableOpacity>
      }
    />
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
                style={[
                  styles.catalogCard,
                    {
                      borderColor: colorForCatalog('frontend'),
                      backgroundColor: theme.alpha(colorForCatalog('frontend'), 0.08),
                    },
                  ]}
                onPress={() => navigation.navigate('CategorySelection', { type: 'frontend' })}
              >
                <Text style={[styles.catalogTitle, { color: colorForCatalog('frontend') }]}>Front-End</Text>
                <Text style={styles.catalogSub}>{frontCount} catégories</Text>
              </TouchableOpacity>

              <TouchableOpacity
                style={[
                  styles.catalogCard,
                  {
                    borderColor: colorForCatalog('backend'),
                    backgroundColor: theme.alpha(colorForCatalog('backend'), 0.08),
                  },
                ]}
                onPress={() => navigation.navigate('CategorySelection', { type: 'backend' })}
              >
                <Text style={[styles.catalogTitle, { color: colorForCatalog('backend') }]}>
                  Back-End
                </Text>
                <Text style={styles.catalogSub}>{backCount} catégories</Text>
              </TouchableOpacity>
            </View>

            {/* Deuxième ligne : Dev Ops et Réseaux */}
            <View style={styles.catalogRow}>
              <TouchableOpacity
                style={[
                  styles.catalogCard,
                  {
                    borderColor: colorForCatalog('devops'),
                    backgroundColor: theme.alpha(colorForCatalog('devops'), 0.08),
                  },
                ]}
                onPress={() => navigation.navigate('CategorySelection', { type: 'devops' })}
              >
                <Text style={[styles.catalogTitle, { color: colorForCatalog('devops') }]}>
                  Dev Ops
                </Text>
                <Text style={styles.catalogSub}>{devopsCount} catégories</Text>
              </TouchableOpacity>

              <TouchableOpacity
                style={[
                  styles.catalogCard,
                  {
                    borderColor: colorForCatalog('network'),
                    backgroundColor: theme.alpha(colorForCatalog('network'), 0.08),
                  },
                ]}
                onPress={() => navigation.navigate('CategorySelection', { type: 'network' })}
              >
                <Text style={[styles.catalogTitle, { color: colorForCatalog('network') }]}>
                  Réseaux
                </Text>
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
            {preferredCategories.length === 0 && (
                <Text style={{ textAlign: "center", color: theme.colors.textSecondary, marginTop: 8 }}>
                  Conseil : sélectionne tes technos préférées dans ton profil pour personnaliser le quiz du jour.
                </Text>
              )}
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
