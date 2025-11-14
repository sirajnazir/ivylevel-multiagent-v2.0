/**
 * Authentication Context
 *
 * Complete auth system with:
 * - JWT token management (access + refresh)
 * - Auto token refresh (25 min interval)
 * - Protected routes
 * - Role-based access
 * - Session persistence
 *
 * File: frontend/lib/auth/AuthContext.tsx
 * Version: 1.0
 * Date: January 9, 2025
 */

'use client';

import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { useRouter } from 'next/navigation';

// ===== Types =====

export interface User {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  role: 'student' | 'coach' | 'admin';
  student_id?: string;  // NEW: Student ID from students table (for student role)
  is_active: boolean;
  is_verified: boolean;
  mfa_enabled: boolean;
  created_at: string;
  updated_at: string;
}

export interface AuthTokens {
  access_token: string;
  refresh_token: string;
  token_type: string;
  state_version?: string;  // NEW: State version from login
  state_cleared?: boolean; // NEW: Whether state was cleared
}

export interface LoginCredentials {
  email: string;
  password: string;
}

export interface RegisterData extends LoginCredentials {
  first_name: string;
  last_name: string;
  role?: 'student' | 'coach';
}

interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (credentials: LoginCredentials) => Promise<void>;
  register: (data: RegisterData) => Promise<void>;
  logout: () => Promise<void>;
  refreshAccessToken: () => Promise<string | null>;
}

// ===== Context =====

const AuthContext = createContext<AuthContextType | undefined>(undefined);

// ===== API Configuration =====

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

// ===== Token Management =====

const TOKEN_KEY = 'ivylevel_access_token';
const REFRESH_TOKEN_KEY = 'ivylevel_refresh_token';
const USER_KEY = 'ivylevel_user';

function getStoredTokens(): AuthTokens | null {
  if (typeof window === 'undefined') return null;

  const access_token = localStorage.getItem(TOKEN_KEY);
  const refresh_token = localStorage.getItem(REFRESH_TOKEN_KEY);

  if (!access_token || !refresh_token) return null;

  return {
    access_token,
    refresh_token,
    token_type: 'bearer',
  };
}

function storeTokens(tokens: AuthTokens) {
  localStorage.setItem(TOKEN_KEY, tokens.access_token);
  localStorage.setItem(REFRESH_TOKEN_KEY, tokens.refresh_token);
}

function clearTokens() {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(REFRESH_TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
}

function getStoredUser(): User | null {
  if (typeof window === 'undefined') return null;

  const userStr = localStorage.getItem(USER_KEY);
  if (!userStr) return null;

  try {
    return JSON.parse(userStr);
  } catch {
    return null;
  }
}

function storeUser(user: User) {
  localStorage.setItem(USER_KEY, JSON.stringify(user));
}

// ===== Provider Component =====

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Refresh access token
  const refreshAccessToken = useCallback(async (): Promise<string | null> => {
    const tokens = getStoredTokens();
    if (!tokens) return null;

    try {
      const response = await fetch(`${API_URL}/auth/refresh`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          refresh_token: tokens.refresh_token,
        }),
      });

      if (!response.ok) {
        clearTokens();
        setUser(null);
        return null;
      }

      const data = await response.json();
      storeTokens(data);
      return data.access_token;
    } catch (error) {
      console.error('Token refresh failed:', error);
      clearTokens();
      setUser(null);
      return null;
    }
  }, []);

  // Fetch current user
  const fetchUser = useCallback(async (access_token: string): Promise<User | null> => {
    try {
      const response = await fetch(`${API_URL}/auth/me`, {
        headers: {
          Authorization: `Bearer ${access_token}`,
        },
      });

      if (!response.ok) {
        // Try to refresh token
        const newToken = await refreshAccessToken();
        if (!newToken) return null;

        // Retry with new token
        const retryResponse = await fetch(`${API_URL}/auth/me`, {
          headers: {
            Authorization: `Bearer ${newToken}`,
          },
        });

        if (!retryResponse.ok) return null;

        const userData = await retryResponse.json();
        storeUser(userData);
        return userData;
      }

      const userData = await response.json();
      storeUser(userData);
      return userData;
    } catch (error) {
      console.error('Fetch user failed:', error);
      return null;
    }
  }, [refreshAccessToken]);

  // Login
  const login = useCallback(async (credentials: LoginCredentials) => {
    try {
      const response = await fetch(`${API_URL}/auth/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(credentials),
      });

      if (!response.ok) {
        const error = await response.json();
        // Handle Pydantic validation errors (422)
        if (Array.isArray(error.detail)) {
          const messages = error.detail.map((e: any) => e.msg).join(', ');
          throw new Error(messages || 'Validation failed');
        }
        // Handle string error messages
        throw new Error(typeof error.detail === 'string' ? error.detail : 'Login failed');
      }

      const data = await response.json();
      storeTokens(data);

      // NEW: Capture state_version for verification
      if (data.state_version) {
        console.log('[AUTH] State version received:', data.state_version);
        sessionStorage.setItem('expected_state_version', data.state_version);
      }

      if (data.state_cleared) {
        console.log('[AUTH] State was cleared on login');
      }

      const userData = await fetchUser(data.access_token);
      if (!userData) {
        throw new Error('Failed to fetch user data');
      }

      setUser(userData);
      router.push('/dashboard');
    } catch (error) {
      console.error('Login error:', error);
      throw error;
    }
  }, [fetchUser, router]);

  // Register
  const register = useCallback(async (data: RegisterData) => {
    try {
      const response = await fetch(`${API_URL}/auth/register`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          ...data,
          role: data.role || 'student',
        }),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Registration failed');
      }

      const tokens = await response.json();
      storeTokens(tokens);

      const userData = await fetchUser(tokens.access_token);
      if (!userData) {
        throw new Error('Failed to fetch user data');
      }

      setUser(userData);
      router.push('/dashboard');
    } catch (error) {
      console.error('Registration error:', error);
      throw error;
    }
  }, [fetchUser, router]);

  // Logout
  const logout = useCallback(async () => {
    const tokens = getStoredTokens();
    if (tokens) {
      try {
        await fetch(`${API_URL}/auth/logout`, {
          method: 'POST',
          headers: {
            Authorization: `Bearer ${tokens.access_token}`,
          },
        });
      } catch (error) {
        console.error('Logout request failed:', error);
      }
    }

    clearTokens();
    setUser(null);
    router.push('/auth/login');
  }, [router]);

  // Initialize auth state on mount
  useEffect(() => {
    const initAuth = async () => {
      const storedUser = getStoredUser();
      const tokens = getStoredTokens();

      if (storedUser && tokens) {
        // Verify token is still valid
        const userData = await fetchUser(tokens.access_token);
        if (userData) {
          setUser(userData);
        }
      }

      setIsLoading(false);
    };

    initAuth();
  }, [fetchUser]);

  // Auto-refresh token every 25 minutes
  useEffect(() => {
    if (!user) return;

    const interval = setInterval(() => {
      refreshAccessToken();
    }, 25 * 60 * 1000); // 25 minutes

    return () => clearInterval(interval);
  }, [user, refreshAccessToken]);

  const value: AuthContextType = {
    user,
    isAuthenticated: !!user,
    isLoading,
    login,
    register,
    logout,
    refreshAccessToken,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

// ===== Hook =====

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}

// ===== Protected Route Component =====

interface ProtectedRouteProps {
  children: React.ReactNode;
  requiredRoles?: Array<'student' | 'coach' | 'admin'>;
}

export function ProtectedRoute({ children, requiredRoles }: ProtectedRouteProps) {
  const { user, isLoading, isAuthenticated } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      router.push('/auth/login');
    }
  }, [isLoading, isAuthenticated, router]);

  useEffect(() => {
    if (!isLoading && isAuthenticated && requiredRoles && user) {
      if (!requiredRoles.includes(user.role)) {
        router.push('/unauthorized');
      }
    }
  }, [isLoading, isAuthenticated, requiredRoles, user, router]);

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return null;
  }

  if (requiredRoles && user && !requiredRoles.includes(user.role)) {
    return null;
  }

  return <>{children}</>;
}
