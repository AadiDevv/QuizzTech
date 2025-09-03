import React, { useContext, useEffect, useState } from 'react';
import { 
  View, 
  Text, 
  TouchableOpacity, 
  StyleSheet, 
  SafeAreaView, 
  ActivityIndicator,
  ScrollView 
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { AuthContext } from '../context/AuthContext';
import { theme } from '../styles/theme';
import { colorForCatalog, CatalogType } from '../utils/catalogColors';

interface Category {
  id: number;
  name: string;
}

interface Difficulty {
  id: number;
  name: string;
}

interface CategorySelectionScreenProps {
  navigation: any;
  route: {
    params: {
      type: 'frontend' | 'backend' | 'network' | 'devops';
    };
  };
}

const BASE_URL = process.env.EXPO_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

const FRONT_KEYS = ["HTML", "CSS", "JavaScript", "React", "VueJS", "Next.js"]; // modif Hamid: catégories Front-End
const BACK_KEYS = ["PHP", "Python", "nodeJS", "Laravel", "Django"]; // modif Hamid: catégories Back-End  
const NETWORK_KEYS = ["Linux", "BASH", "Ubuntu", "Postgres", "MySQL", "Apache Kafka"]; // modif Hamid: catégories Réseaux
const DEVOPS_KEYS = ["Docker", "Kubernetes", "Terraform", "Openshift", "cPanel", "WordPress"]; // modif Hamid: catégories DevOps

export default function CategorySelectionScreen({ navigation, route }: CategorySelectionScreenProps) {
  const { token } = useContext(AuthContext);
  const { type } = route.params;
  const accent = colorForCatalog(type as CatalogType);
  
  const [categories, setCategories] = useState<Category[]>([]);
  const [difficulties, setDifficulties] = useState<Difficulty[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null);
  const [selectedDifficulty, setSelectedDifficulty] = useState<string | null>(null);

  const isBackend = type === 'backend';
  const isNetwork = type === 'network';
  const isDevops = type === 'devops';
  
  const title = isBackend ? 'Back-End' 
    : isNetwork ? 'Réseaux' 
    : isDevops ? 'Dev Ops'
    : 'Front-End';
    
  const targetKeys = isBackend ? BACK_KEYS 
    : isNetwork ? NETWORK_KEYS
    : isDevops ? DEVOPS_KEYS
    : FRONT_KEYS;

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const headers: Record<string, string> = { "Content-Type": "application/json" };
      if (token) headers.Authorization = `Bearer ${token}`;
      
      const [categoriesRes, difficultiesRes] = await Promise.all([
        fetch(`${BASE_URL}/types/categories`, { headers }),
        fetch(`${BASE_URL}/types/difficulties`, { headers })
      ]);
      
      if (!categoriesRes.ok || !difficultiesRes.ok) throw new Error('Erreur de chargement');
      
      const allCategories = await categoriesRes.json() as Category[];
      const allDifficulties = await difficultiesRes.json() as Difficulty[];
      
      const filteredCategories = allCategories.filter(cat => 
        targetKeys.map(k => k.toLowerCase()).includes(cat.name.toLowerCase())
      );
      
      setCategories(filteredCategories);
      setDifficulties(allDifficulties);
      
      // Sélection par défaut
      if (allDifficulties.length > 0) {
        setSelectedDifficulty(allDifficulties[0].name);
      }
    } catch (error) {
      console.error('Erreur:', error);
    } finally {
      setLoading(false);
    }
  };

  const startQuiz = () => {
    if (selectedCategory && selectedDifficulty) {
      navigation.navigate('Quiz', {
        category: selectedCategory,
        difficulty: selectedDifficulty
      });
    }
  };

  return (
    <SafeAreaView style={styles.container}>
      <View style={[styles.header, { borderBottomColor: accent }]}>
        <TouchableOpacity onPress={() => navigation.goBack()} style={styles.backButton}>
          <Ionicons name="arrow-back" size={24} color={accent} />
        </TouchableOpacity>
        <Text style={[styles.title, { color: accent }]}>Catégories {title}</Text>
      </View>

      {loading ? (
        <View style={styles.loading}>
          <ActivityIndicator size="large" color={theme.colors.success} />
        </View>
      ) : (
        <ScrollView style={styles.content}>
          <Text style={styles.subtitle}>
            Choisissez une catégorie pour commencer votre quiz
          </Text>
          
          {categories.map((category) => (
            <TouchableOpacity
              key={category.id}
              style={[
                styles.categoryItem,
                selectedCategory === category.name && {
               backgroundColor: accent,
               borderColor: accent,
             },
              ]}
              onPress={() => setSelectedCategory(category.name)}
            >
              <Text style={[
                styles.categoryText,
                selectedCategory === category.name && { color: theme.colors.background, fontWeight: 'bold' },
              ]}>
                {category.name}
              </Text>
              {selectedCategory === category.name && (
                <Ionicons name="checkmark" size={20} color={theme.colors.background} />
              )}
            </TouchableOpacity>
          ))}

          {/* Section Difficulté */}
          <Text style={styles.sectionTitle}>
            Niveau de difficulté
          </Text>
          
          <View style={styles.difficultyRow}>
            {difficulties
              .sort((a, b) => {
                const order = { 'easy': 1, 'medium': 2, 'hard': 3 };
                return order[a.name.toLowerCase()] - order[b.name.toLowerCase()];
              })
              .map((difficulty) => (
                <TouchableOpacity
                  key={difficulty.id}
                  style={[
                    styles.difficultyChip,
                    selectedDifficulty === difficulty.name && { backgroundColor: accent, borderColor: accent },
                  ]}
                  onPress={() => setSelectedDifficulty(difficulty.name)}
                >
                  <Text style={[
                    styles.difficultyText,
                   selectedDifficulty === difficulty.name && { color: theme.colors.background, fontWeight: 'bold' },
                  ]}>
                    {difficulty.name}
                  </Text>
                </TouchableOpacity>
              ))}
          </View>
          
          <TouchableOpacity
             style={[
              styles.startButton,
              { backgroundColor: accent },
              (!selectedCategory || !selectedDifficulty) && styles.startButtonDisabled,
            ]}
            onPress={startQuiz}
            disabled={!selectedCategory || !selectedDifficulty}
          >
            <Ionicons name="play" size={20} color={theme.colors.background} style={{ marginRight: 8 }} />
            <Text style={styles.startButtonText}>Commencer le Quiz</Text>
          </TouchableOpacity>
        </ScrollView>
      )}
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: theme.colors.background,
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: theme.spacing.lg,
    paddingVertical: theme.spacing.md,
    borderBottomWidth: 1,
    borderBottomColor: theme.colors.border,
  },
  backButton: {
    marginRight: theme.spacing.md,
  },
  title: {
    fontSize: 20,
    fontWeight: 'bold',
    color: theme.colors.text,
  },
  loading: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  content: {
    flex: 1,
    paddingHorizontal: theme.spacing.lg,
  },
  subtitle: {
    fontSize: 16,
    color: theme.colors.textSecondary,
    marginVertical: theme.spacing.lg,
    textAlign: 'center',
  },
  categoryItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: theme.spacing.lg,
    marginVertical: theme.spacing.xs,
    backgroundColor: theme.colors.surface,
    borderRadius: theme.borderRadius.md,
    borderWidth: 1,
    borderColor: theme.colors.border,
  },
  categoryItemSelected: {
    backgroundColor: theme.colors.success,
    borderColor: theme.colors.success,
  },
  categoryText: {
    fontSize: 16,
    color: theme.colors.text,
    fontWeight: '500',
  },
  categoryTextSelected: {
    color: theme.colors.background,
    fontWeight: 'bold',
  },
  startButton: {
    backgroundColor: theme.colors.success,
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    padding: theme.spacing.lg,
    borderRadius: theme.borderRadius.md,
    marginTop: theme.spacing.xl,
    marginBottom: theme.spacing.xl,
  },
  startButtonDisabled: {
    backgroundColor: theme.colors.textSecondary,
    opacity: 0.5,
  },
  startButtonText: {
    color: theme.colors.background,
    fontSize: 16,
    fontWeight: 'bold',
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: theme.colors.text,
    marginTop: theme.spacing.xl,
    marginBottom: theme.spacing.md,
    textAlign: 'center',
  },
  difficultyRow: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: theme.spacing.sm,
    marginBottom: theme.spacing.xl,
    justifyContent : 'center',
  },
  difficultyChip: {
    paddingHorizontal: theme.spacing.lg,
    paddingVertical: theme.spacing.sm,
    backgroundColor: theme.colors.surface,
    borderRadius: theme.borderRadius.md,
    borderWidth: 1,
    borderColor: theme.colors.border,
  },
  difficultyChipSelected: {
    backgroundColor: theme.colors.success,
    borderColor: theme.colors.success,
  },
  difficultyText: {
    fontSize: 14,
    color: theme.colors.text,
    fontWeight: '500',
  },
  difficultyTextSelected: {
    color: theme.colors.background,
    fontWeight: 'bold',
  },
}); 