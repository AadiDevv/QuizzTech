import React from 'react';

export const mockUser = {
  id: 1,
  username: 'testuser',
  email: 'test@example.com',
};

export const mockAuthContext = {
  user: mockUser,
  token: 'mock-token',
  updateUser: jest.fn(),
  login: jest.fn(),
  logout: jest.fn(),
  loading: false,
};

export const AuthContext = React.createContext(mockAuthContext);