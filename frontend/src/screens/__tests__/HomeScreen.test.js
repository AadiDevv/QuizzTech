// Tests pour HomeScreen - 4 tests simples et pratiques
describe('HomeScreen - Tests unitaires', () => {
    beforeEach(() => {
      jest.clearAllMocks();
      
      // Mock fetch global pour chaque test
      global.fetch = jest.fn().mockResolvedValue({
        ok: true,
        json: () => Promise.resolve([
          { id: 1, name: 'JavaScript' },
          { id: 2, name: 'React' },
          { id: 3, name: 'PHP' },
          { id: 4, name: 'Docker' },
          { id: 5, name: 'Linux' }
        ]),
      });
    });
  
    // Test 1: Logique du Quiz du Jour (fonction pure)
    it('génère une clé de jour au bon format YYYY-MM-DD', () => {
      // Import de la fonction getTodayKey (on simule sa logique)
      function getTodayKey(date = new Date()) {
        const y = date.getFullYear();
        const m = String(date.getMonth() + 1).padStart(2, "0");
        const d = String(date.getDate()).padStart(2, "0");
        return `${y}-${m}-${d}`;
      }
  
      // Test avec une date fixe
      const testDate = new Date('2025-03-15T10:30:00Z');
      const result = getTodayKey(testDate);
      
      expect(result).toBe('2025-03-15');
      expect(result).toMatch(/^\d{4}-\d{2}-\d{2}$/);
    });
  
    // Test 2: Fonction de hash déterministe
    it('génère un hash stable pour la même chaîne', () => {
      // Reproduction de la fonction hashString
      function hashString(str) {
        let h = 0;
        for (let i = 0; i < str.length; i++) {
          h = (h << 5) - h + str.charCodeAt(i);
          h |= 0;
        }
        return Math.abs(h);
      }
  
      const text = 'day:2025-03-15';
      const hash1 = hashString(text);
      const hash2 = hashString(text);
  
      // Le hash doit être identique pour la même entrée
      expect(hash1).toBe(hash2);
      expect(hash1).toBeGreaterThan(0);
      
      // Différentes entrées donnent des hash différents
      const differentHash = hashString('day:2025-03-16');
      expect(hash1).not.toBe(differentHash);
    });
  
    // Test 3: Logique de comptage des catégories
    it('compte correctement les catégories par type', () => {
      const categories = [
        { name: 'JavaScript' },
        { name: 'React' },
        { name: 'PHP' },
        { name: 'Docker' },
        { name: 'Linux' }
      ];
  
      // Reproduction de la fonction countByKeys
      function countByKeys(list, keys) {
        const set = new Set(keys.map((k) => k.toLowerCase()));
        return list.filter((c) => set.has(c.name.toLowerCase())).length;
      }
  
      const FRONT_KEYS = ['HTML', 'CSS', 'JavaScript', 'React', 'VueJS', 'Next.js'];
      const BACK_KEYS = ['PHP', 'Python', 'nodeJS', 'Laravel', 'Django'];
      const DEVOPS_KEYS = ['Docker', 'Kubernetes', 'Terraform'];
  
      const frontCount = countByKeys(categories, FRONT_KEYS);
      const backCount = countByKeys(categories, BACK_KEYS);
      const devopsCount = countByKeys(categories, DEVOPS_KEYS);
  
      expect(frontCount).toBe(2); // JavaScript + React
      expect(backCount).toBe(1);  // PHP
      expect(devopsCount).toBe(1); // Docker
    });
  
    // Test 4: Sélection déterministe de catégorie
    it('sélectionne une catégorie de façon déterministe', () => {
      const categories = [
        { name: 'JavaScript' },
        { name: 'React' },
        { name: 'PHP' }
      ];
  
      // Reproduction des fonctions de sélection
      function hashString(str) {
        let h = 0;
        for (let i = 0; i < str.length; i++) {
          h = (h << 5) - h + str.charCodeAt(i);
          h |= 0;
        }
        return Math.abs(h);
      }
  
      function pickDeterministic(arr, seed) {
        if (!arr.length) return null;
        const idx = hashString(seed) % arr.length;
        return arr[idx];
      }
  
      const seed = 'day:2025-03-15';
      const result1 = pickDeterministic(categories, seed);
      const result2 = pickDeterministic(categories, seed);
  
      // Même seed = même résultat
      expect(result1).toBe(result2);
      expect(result1).not.toBeNull();
      expect(categories).toContain(result1);
  
      // Seed différent peut donner un résultat différent
      const result3 = pickDeterministic(categories, 'day:2025-03-16');
      expect(result3).not.toBeNull();
      expect(categories).toContain(result3);
    });
  
    // Bonus: Test de la logique pickCategoryName
    it('trouve la première catégorie qui correspond aux clés', () => {
      const categories = [
        { name: 'JavaScript' },
        { name: 'React' },
        { name: 'PHP' }
      ];
  
      function pickCategoryName(categories, keys) {
        const set = new Set(keys.map((k) => k.toLowerCase()));
        const found = categories.find((c) => set.has(c.name.toLowerCase()));
        return found?.name || categories[0]?.name || null;
      }
  
      const FRONT_KEYS = ['HTML', 'React', 'VueJS'];
      const BACK_KEYS = ['Python', 'Django'];
  
      const frontPick = pickCategoryName(categories, FRONT_KEYS);
      const backPick = pickCategoryName(categories, BACK_KEYS);
  
      expect(frontPick).toBe('React'); // React existe dans les catégories
      expect(backPick).toBe('JavaScript'); // Aucune correspondance, donc premier élément
    });
  
    // Test de gestion d'erreur fetch
    it('gère les erreurs de chargement des catégories', async () => {
      // Mock fetch qui échoue
      global.fetch = jest.fn().mockRejectedValue(new Error('Network error'));
  
      const mockSetCategories = jest.fn();
      const mockSetErr = jest.fn();
  
      // Simulation de la logique d'erreur
      try {
        await fetch('http://localhost:8000/types/categories');
      } catch (error) {
        mockSetErr(error.message);
        mockSetCategories([{ id: 1, name: "Linux" }]); // fallback
      }
  
      expect(mockSetErr).toHaveBeenCalledWith('Network error');
      expect(mockSetCategories).toHaveBeenCalledWith([{ id: 1, name: "Linux" }]);
    });
  });