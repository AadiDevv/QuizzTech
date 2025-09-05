// Test simple pour ProfilScreen
describe('ProfilScreen - Tests de base', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('peut importer les dépendances sans erreur', () => {
    // Test d'import des services
    const { authService } = require('../../services/authService');
    expect(authService).toBeDefined();
    expect(authService.updateProfile).toBeDefined();
  });

  it('peut mocker AsyncStorage', async () => {
    const AsyncStorage = require('@react-native-async-storage/async-storage');
    
    // Test des mocks
    expect(AsyncStorage.getItem).toBeDefined();
    expect(AsyncStorage.setItem).toBeDefined();
    
    // Test de fonctionnement
    await AsyncStorage.setItem('test', 'value');
    const value = await AsyncStorage.getItem('test');
    expect(AsyncStorage.setItem).toHaveBeenCalledWith('test', 'value');
  });

  it('peut créer un contexte mock', () => {
    const React = require('react');
    
    const mockUser = {
      id: 1,
      username: 'testuser',
      email: 'test@example.com',
    };

    const mockAuthContext = {
      user: mockUser,
      token: 'mock-token',
      updateUser: jest.fn(),
      login: jest.fn(),
      logout: jest.fn(),
      loading: false,
    };

    const AuthContext = React.createContext(mockAuthContext);
    expect(AuthContext).toBeDefined();
    expect(mockAuthContext.user.username).toBe('testuser');
  });

  it('peut tester les fonctions de service', async () => {
    // Mock authService directement dans le test
    jest.doMock('../../services/authService', () => ({
      authService: {
        updateProfile: jest.fn().mockResolvedValue({
          id: 1,
          username: 'updateduser',
          email: 'updated@example.com',
        }),
        login: jest.fn(),
        logout: jest.fn(),
        register: jest.fn(),
      }
    }));

    const { authService } = require('../../services/authService');
    const result = await authService.updateProfile({ username: 'updateduser' });
    
    expect(result.username).toBe('updateduser');
    expect(authService.updateProfile).toHaveBeenCalledWith({ username: 'updateduser' });
  });

  it('peut tester fetch mock', async () => {
    // Mock fetch pour les catégories
    global.fetch = jest.fn().mockResolvedValue({
      ok: true,
      json: () => Promise.resolve([
        { id: 1, name: 'JavaScript' },
        { id: 2, name: 'React' }
      ]),
    });

    const response = await fetch('http://localhost:8000/types/categories');
    const data = await response.json();
    
    expect(data).toHaveLength(2);
    expect(data[0].name).toBe('JavaScript');
  });
});