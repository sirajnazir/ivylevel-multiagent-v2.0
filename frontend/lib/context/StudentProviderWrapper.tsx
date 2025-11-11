'use client';

/**
 * Student Provider Wrapper
 *
 * Bridges AuthContext and StudentContext to pass the authenticated user's student_id
 * to the StudentProvider.
 */

import React from 'react';
import { useAuth } from '@/lib/auth/AuthContext';
import { StudentProvider } from './StudentContext';

export function StudentProviderWrapper({ children }: { children: React.ReactNode }) {
  const { user, isLoading, isAuthenticated } = useAuth();

  // CRITICAL: Only render StudentProvider when we have an authenticated user with student_id
  // This prevents loading huda-2025 data when user logs out or before login
  if (isLoading || !isAuthenticated || !user?.student_id) {
    // Render children without StudentProvider during auth transitions
    return <>{children}</>;
  }

  // Use the authenticated user's student_id
  const studentId = user.student_id;

  return <StudentProvider studentId={studentId}>{children}</StudentProvider>;
}
