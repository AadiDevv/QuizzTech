# 🎨 Guide : Utiliser le fichier `theme.ts`

## ✅ Qu'est-ce que `theme.ts` ?

Le fichier `theme.ts` contient **toutes les variables de style** de l'application :
- Couleurs
- Bordures
- Espacements
- Ombres

💡 C’est **l’équivalent de `:root` en CSS**, mais pour React Native.

---

## ✅ Comment l’utiliser ?
Cette section explique pas à pas comment intégrer ton thème dans tes composants.

### 1. Importer le thème
Dans les fichiers .tsx ou .ts :

```ts
import { theme } from '../theme';
```
Bonne pratique : place ton fichier theme.ts dans un dossier src/ ou src/styles/ pour bien l’isoler.

### 2. Utiliser dans les styles
✅ Couleurs
Au lieu d’écrire :
```ts
backgroundColor: '#3498db'
```
fais :
```ts
backgroundColor: theme.colors.primary
```
✅ Bordures
Au lieu de :
```ts
borderRadius: 8
```
fais :
```ts
borderRadius: theme.borderRadius.md
```
✅ Espacements
Au lieu de :
```ts
padding: 16
```
fais :
```ts
padding: theme.spacing.md
```
✅ Ombres
Pour appliquer une ombre compatible iOS, Android et Web :
```ts
import { Platform } from 'react-native';

<View
  style={{
    backgroundColor: theme.colors.background,
    ...Platform.select({
      ios: theme.shadow.ios,
      android: theme.shadow.android,
      web: theme.shadow.web,
    }),
  }}
>
```
## ✅ Bonnes pratiques
### 1. Nommer les couleurs selon leur rôle.
✅ primary, background, danger
❌ blue1, red2

### 2. Éviter les valeurs magiques (magic numbers).
Pas ça : borderRadius: 8
Mais ça : borderRadius: theme.borderRadius.md

### 3. Utiliser Platform.select pour gérer les styles spécifiques iOS, Android, Web.
✅ Centraliser TOUT dans le thème :
Couleurs, Marges, Typographies (si besoin), Ombres, Radius

→ le design sera cohérent et évolutif.

## 4. Exemple court
Voici un composant complet utilisant le thème :

```ts
import React from 'react';
import { View, Text, Platform } from 'react-native';
import { theme } from '../theme';

export default function MyCard() {
  return (
    <View
      style={{
        backgroundColor: theme.colors.primary,
        borderRadius: theme.borderRadius.md,
        padding: theme.spacing.md,
        ...Platform.select({
          ios: theme.shadow.ios,
          android: theme.shadow.android,
          web: theme.shadow.web,
        }),
      }}
    >
      <Text style={{ color: theme.colors.background }}>
        Bonjour depuis mon thème !
      </Text>
    </View>
  );
}
```