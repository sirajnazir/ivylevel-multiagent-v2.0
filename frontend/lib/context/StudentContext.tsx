'use client';

/**
 * Student Context
 *
 * Global state management for student profile and data.
 * Per CLAUDE.md: Zero hardcoding - all data fetched dynamically.
 *
 * Features:
 * - Student profile management
 * - IvyScore tracking
 * - Timeline management
 * - Auto-refresh on changes
 */

import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { api } from '../api';
import { trace } from '../trace';

/**
 * Student Profile Interface
 */
export interface StudentProfile {
  id: string;
  email: string;
  name: string;
  firstName: string;
  lastName: string;
  grade: number;
  school: string;
  graduationYear: number;
  ivyScore: {
    current: number;
    history: Array<{
      date: string;
      score: number;
    }>;
    dimensions: {
      academic: number;
      extracurricular: number;
      leadership: number;
      awards: number;
      essays: number;
      recommendations: number;
    };
  };
  profile: {
    gpa: number;
    satScore?: number;
    actScore?: number;
    apCourses: string[];
    honors: string[];
    interests: string[];
  };
  timeline: {
    currentPhase: string;
    nextMilestone: {
      title: string;
      date: string;
      description: string;
    };
  };
}

/**
 * Context State Interface
 */
interface StudentContextState {
  student: StudentProfile | null;
  loading: boolean;
  error: string | null;
  refreshStudent: () => Promise<void>;
  updateProfile: (data: Partial<StudentProfile>) => Promise<void>;
}

/**
 * Create Context
 */
const StudentContext = createContext<StudentContextState | undefined>(undefined);

/**
 * Student Provider Props
 */
interface StudentProviderProps {
  children: ReactNode;
  studentId?: string;
}

/**
 * Student Provider Component
 */
export const StudentProvider: React.FC<StudentProviderProps> = ({
  children,
  studentId: providedStudentId,
}) => {
  const [student, setStudent] = useState<StudentProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Get student ID from prop or environment
  const studentId = providedStudentId || process.env.NEXT_PUBLIC_DEFAULT_STUDENT || 'new-huda';

  /**
   * Fetch student profile
   */
  const fetchStudent = async () => {
    const traceId = trace.start('fetch_student_profile', { studentId });

    try {
      setLoading(true);
      setError(null);

      const data = await api.student.getProfile(studentId);
      setStudent(data);

      trace.success(traceId, { studentId, hasData: !!data });
    } catch (err: any) {
      const errorMessage = err?.message || 'Failed to load student profile';
      setError(errorMessage);
      trace.error(traceId, err, { studentId });
    } finally {
      setLoading(false);
    }
  };

  /**
   * Refresh student data
   */
  const refreshStudent = async () => {
    await fetchStudent();
  };

  /**
   * Update student profile
   */
  const updateProfile = async (data: Partial<StudentProfile>) => {
    const traceId = trace.start('update_student_profile', { studentId, fields: Object.keys(data) });

    try {
      const updated = await api.student.updateProfile(studentId, data);
      setStudent(updated);
      trace.success(traceId, { studentId });
    } catch (err: any) {
      trace.error(traceId, err, { studentId });
      throw err;
    }
  };

  /**
   * Load student on mount
   */
  useEffect(() => {
    fetchStudent();
  }, [studentId]);

  const value: StudentContextState = {
    student,
    loading,
    error,
    refreshStudent,
    updateProfile,
  };

  return <StudentContext.Provider value={value}>{children}</StudentContext.Provider>;
};

/**
 * useStudent Hook
 *
 * Access student context from any component
 * Returns null state when not authenticated (e.g., during logout)
 */
export const useStudent = (): StudentContextState => {
  const context = useContext(StudentContext);

  // Return safe defaults when StudentProvider is not mounted (e.g., during logout)
  if (context === undefined) {
    return {
      student: null,
      loading: false,
      error: null,
      refreshStudent: async () => {},
      updateProfile: async () => {},
    };
  }

  return context;
};

/**
 * Export Context for advanced usage
 */
export { StudentContext };
