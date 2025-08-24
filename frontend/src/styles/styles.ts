import { StyleSheet } from 'react-native';
import {theme} from './theme'

export const styles = StyleSheet.create({
  // === STYLES EXISTANTS (gardés intacts) ===
  container: {
    flex: 1,
    backgroundColor: '#fff',
    alignItems: 'center',
    justifyContent: 'center',
    padding: 20,
  },
  center: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
  },
  image: {
    width: 200,
    height: 200,
    marginBottom: 20,
    resizeMode: 'contain',
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    marginBottom: 10,
    color: '#333',
  },
  subtitle: {
    fontSize: 16,
    textAlign: 'center',
    color: '#666',
    marginBottom: 20,
  },
  
  // 🔥 RENOMMÉ : button → buttonWelcome (pour la page d'accueil)
  buttonWelcome: {
    marginTop: 10,
    width: '60%',
  },

  // Auth screens
  scrollContainer: {
    flexGrow: 1,
    justifyContent: 'center',
    backgroundColor: theme.colors.background,
    padding: theme.spacing.lg,
  },

  titleAuth: {
    fontSize: 28,
    fontWeight: 'bold',
    color: theme.colors.text,
    textAlign: 'center',
    marginBottom: theme.spacing.lg,
  },

  input: {
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: theme.borderRadius.md,
    padding: theme.spacing.md,
    marginBottom: theme.spacing.md,
    fontSize: 16,
    backgroundColor: theme.colors.background,
  },

  // 🔥 RENOMMÉ : button → buttonAuth (pour les pages de connexion)
  buttonAuth: {
    backgroundColor: theme.colors.success, // modif Hamid: Changement couleur bleu → vert
    padding: theme.spacing.md,
    borderRadius: theme.borderRadius.md,
    alignItems: 'center',
    marginBottom: theme.spacing.md,
    ...theme.shadow.web,
  },

  buttonText: {
    color: theme.colors.background,
    fontSize: 16,
    fontWeight: 'bold',
  },

  linkButton: {
    padding: theme.spacing.sm,
    alignItems: 'center',
  },

  linkText: {
    color: theme.colors.success, // modif Hamid: Changement couleur bleu → vert
    fontSize: 16,
  },
  
  
  buttonDisabled: {
    backgroundColor: '#cccccc',
  },


});
