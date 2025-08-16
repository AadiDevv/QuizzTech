// modif Hamid: Modernisation complète du HomeScreen
import React from "react";
import { 
  View, 
  Text, 
  Image, 
  StyleSheet, 
  TouchableOpacity,
  SafeAreaView,
  StatusBar 
} from "react-native";
import { Ionicons } from '@expo/vector-icons';
import { theme } from '../styles/theme';

export default function HomeScreen({ navigation }: any) {
  return (
    <SafeAreaView style={styles.container}>
      <StatusBar backgroundColor={theme.colors.background} barStyle="dark-content" />
      
      {/* Header avec gradient visuel */}
      <View style={styles.header}>
        <View style={styles.welcomeSection}>
          <Text style={styles.welcomeText}>Bienvenue sur</Text>
          <Text style={styles.appName}>QuizzTech</Text>
          <Text style={styles.tagline}>Testez vos connaissances en technologie</Text>
        </View>
      </View>

      {/* Section principale avec image */}
      <View style={styles.mainContent}>
        <View style={styles.imageContainer}>
          <Image 
            source={require("../../assets/quiz.png")} 
            style={styles.image} 
          />
          <View style={styles.imageOverlay}>
            <Ionicons name="flash" size={24} color={theme.colors.success} />
          </View>
        </View>

        {/* Description */}
        <View style={styles.descriptionContainer}>
          <Text style={styles.description}>
            Défiez-vous avec nos quiz interactifs et suivez votre progression en temps réel
          </Text>
          
          {/* Stats rapides */}
          <View style={styles.statsContainer}>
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
          </View>
        </View>
      </View>

      {/* Call to Action */}
      <View style={styles.ctaContainer}>
        <TouchableOpacity 
          style={styles.primaryButton}
          onPress={() => navigation.navigate("Quiz")}
          activeOpacity={0.8}
        >
          <Ionicons name="play" size={20} color={theme.colors.background} style={{ marginRight: 8 }} />
          <Text style={styles.primaryButtonText}>Commencer un Quiz</Text>
        </TouchableOpacity>

        <TouchableOpacity 
          style={styles.secondaryButton}
          onPress={() => navigation.navigate("Profil")}
          activeOpacity={0.8}
        >
          <Ionicons name="person-outline" size={20} color={theme.colors.success} style={{ marginRight: 8 }} />
          <Text style={styles.secondaryButtonText}>Voir mon Profil</Text>
        </TouchableOpacity>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: theme.colors.background,
  },
  
  // Header section
  header: {
    paddingHorizontal: theme.spacing.lg,
    paddingTop: theme.spacing.lg,
    paddingBottom: theme.spacing.md,
  },
  welcomeSection: {
    alignItems: 'center',
  },
  welcomeText: {
    fontSize: 16,
    color: theme.colors.textSecondary,
    marginBottom: theme.spacing.xs,
  },
  appName: {
    fontSize: 32,
    fontWeight: 'bold',
    color: theme.colors.text,
    marginBottom: theme.spacing.xs,
  },
  tagline: {
    fontSize: 14,
    color: theme.colors.textSecondary,
    textAlign: 'center',
    lineHeight: 20,
  },

  // Main content
  mainContent: {
    flex: 1,
    paddingHorizontal: theme.spacing.lg,
    justifyContent: 'center',
    alignItems: 'center',
  },
  imageContainer: {
    position: 'relative',
    marginBottom: theme.spacing.xl,
  },
  image: {
    width: 180,
    height: 180,
    resizeMode: "contain",
  },
  imageOverlay: {
    position: 'absolute',
    bottom: -10,
    right: -10,
    backgroundColor: theme.colors.background,
    borderRadius: 20,
    padding: 8,
    ...theme.shadow.web,
  },

  // Description
  descriptionContainer: {
    alignItems: 'center',
    marginBottom: theme.spacing.xl,
  },
  description: {
    fontSize: 16,
    color: theme.colors.textSecondary,
    textAlign: 'center',
    lineHeight: 24,
    marginBottom: theme.spacing.lg,
    paddingHorizontal: theme.spacing.md,
  },

  // Stats
  statsContainer: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    width: '100%',
    paddingHorizontal: theme.spacing.md,
  },
  statItem: {
    alignItems: 'center',
    flex: 1,
  },
  statText: {
    fontSize: 12,
    color: theme.colors.textSecondary,
    marginTop: theme.spacing.xs,
    textAlign: 'center',
  },

  // CTA Buttons
  ctaContainer: {
    paddingHorizontal: theme.spacing.lg,
    paddingBottom: theme.spacing.xl,
    gap: theme.spacing.md,
  },
  primaryButton: {
    backgroundColor: theme.colors.success, // modif Hamid: bleu → vert
    paddingVertical: theme.spacing.md,
    paddingHorizontal: theme.spacing.lg,
    borderRadius: theme.borderRadius.md,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    ...theme.shadow.web,
  },
  primaryButtonText: {
    color: theme.colors.background,
    fontSize: 16,
    fontWeight: 'bold',
  },
  secondaryButton: {
    backgroundColor: 'transparent',
    paddingVertical: theme.spacing.md,
    paddingHorizontal: theme.spacing.lg,
    borderRadius: theme.borderRadius.md,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    borderWidth: 1,
    borderColor: theme.colors.success, // modif Hamid: bleu → vert
  },
  secondaryButtonText: {
    color: theme.colors.success, // modif Hamid: bleu → vert
    fontSize: 16,
    fontWeight: '600',
  },
});
