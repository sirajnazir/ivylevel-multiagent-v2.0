/**
 * Orchestration Hooks
 *
 * React hooks for multi-agent orchestration:
 * - useOrchestration - Main orchestration hook
 * - useGoalProgress - Goal tracking hook
 *
 * File: frontend/lib/orchestration/useOrchestration.ts
 * Version: 1.0
 * Date: January 9, 2025
 */

import { useState, useEffect, useCallback } from 'react';
import { useAuth } from '../auth/AuthContext';

// ===== Types =====

export interface ConversationMessage {
  id: string;
  role: 'user' | 'agent' | 'system';
  content: string;
  agent_id?: string;
  timestamp: string;
  intelligence_data?: IntelligenceData;
}

export interface IntelligenceData {
  intelligence_type: string;
  confidence: number;
  reasoning?: string;
  evidence?: string[];
}

export interface HandoffContext {
  summary: string;
  key_findings?: string[];
  recommendations?: string[];
  data?: Record<string, any>;
}

export interface PendingHandoff {
  from_agent: string;
  to_agent: string;
  reason: string;
  context: HandoffContext;
  timestamp: string;
}

export interface AgentStatus {
  id: string;
  status: 'idle' | 'active' | 'thinking' | 'complete';
  progress?: number;
  last_active?: string;
}

export interface OrchestrationStatus {
  current_agent: string;
  current_phase: string;
  agents: AgentStatus[];
  pending_handoff?: PendingHandoff;
}

export interface GoalProgress {
  current_phase: string;
  completion_percentage: number;
  milestones: Record<string, boolean>;
  progress: {
    weeks_completed?: number;
    actions_completed?: number;
    awards_applied?: number;
    programs_applied?: number;
    scholarships_applied?: number;
    essays_written?: number;
  };
}

// ===== Configuration =====

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

// ===== useOrchestration Hook =====

export function useOrchestration(studentId?: string) {
  const { user, refreshAccessToken } = useAuth();
  const effectiveStudentId = studentId || user?.id;

  const [currentAgent, setCurrentAgent] = useState<string>('assessment');
  const [conversation, setConversation] = useState<ConversationMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [pendingHandoff, setPendingHandoff] = useState<PendingHandoff | null>(null);
  const [orchestrationStatus, setOrchestrationStatus] = useState<OrchestrationStatus | null>(null);

  // Fetch orchestration status
  const fetchStatus = useCallback(async () => {
    if (!effectiveStudentId) return;

    try {
      const token = await refreshAccessToken();
      if (!token) return;

      const response = await fetch(`${API_URL}/orchestration/status/${effectiveStudentId}`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      if (response.ok) {
        const data = await response.json();
        setOrchestrationStatus(data);
        setCurrentAgent(data.current_agent);
        if (data.pending_handoff) {
          setPendingHandoff(data.pending_handoff);
        }
      }
    } catch (error) {
      console.error('Failed to fetch orchestration status:', error);
    }
  }, [effectiveStudentId, refreshAccessToken]);

  // Send message
  const sendMessage = useCallback(async (content: string, agentId?: string) => {
    if (!effectiveStudentId) {
      setError('No student ID available');
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      const token = await refreshAccessToken();
      if (!token) {
        throw new Error('Authentication required');
      }

      // Add user message to conversation immediately
      const userMessage: ConversationMessage = {
        id: `user-${Date.now()}`,
        role: 'user',
        content,
        timestamp: new Date().toISOString(),
      };
      setConversation((prev) => [...prev, userMessage]);

      const response = await fetch(`${API_URL}/orchestration/message`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          student_id: effectiveStudentId,
          message: content,
          current_agent: agentId || currentAgent,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to send message');
      }

      const data = await response.json();

      // Add agent response to conversation
      const agentMessage: ConversationMessage = {
        id: `agent-${Date.now()}`,
        role: 'agent',
        content: data.response,
        agent_id: data.agent,
        timestamp: new Date().toISOString(),
        intelligence_data: data.intelligence_data,
      };
      setConversation((prev) => [...prev, agentMessage]);

      // Update current agent
      setCurrentAgent(data.agent);

      // Check for handoff
      if (data.handoff) {
        setPendingHandoff({
          from_agent: data.agent,
          to_agent: data.handoff.to_agent,
          reason: data.handoff.reason,
          context: data.handoff.context,
          timestamp: new Date().toISOString(),
        });
      }

      // Refresh status
      await fetchStatus();
    } catch (error: any) {
      setError(error.message || 'Failed to send message');
      console.error('Send message error:', error);
    } finally {
      setIsLoading(false);
    }
  }, [effectiveStudentId, currentAgent, refreshAccessToken, fetchStatus]);

  // Accept handoff
  const acceptHandoff = useCallback(async () => {
    if (!effectiveStudentId || !pendingHandoff) return;

    setIsLoading(true);
    setError(null);

    try {
      const token = await refreshAccessToken();
      if (!token) {
        throw new Error('Authentication required');
      }

      const response = await fetch(`${API_URL}/orchestration/handoff/accept`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          student_id: effectiveStudentId,
          from_agent: pendingHandoff.from_agent,
          to_agent: pendingHandoff.to_agent,
          accept: true,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to accept handoff');
      }

      setCurrentAgent(pendingHandoff.to_agent);
      setPendingHandoff(null);

      // Add system message
      const systemMessage: ConversationMessage = {
        id: `system-${Date.now()}`,
        role: 'system',
        content: `Handoff accepted: ${pendingHandoff.from_agent} → ${pendingHandoff.to_agent}`,
        timestamp: new Date().toISOString(),
      };
      setConversation((prev) => [...prev, systemMessage]);

      await fetchStatus();
    } catch (error: any) {
      setError(error.message || 'Failed to accept handoff');
      console.error('Accept handoff error:', error);
    } finally {
      setIsLoading(false);
    }
  }, [effectiveStudentId, pendingHandoff, refreshAccessToken, fetchStatus]);

  // Decline handoff
  const declineHandoff = useCallback(async (reason?: string) => {
    if (!effectiveStudentId || !pendingHandoff) return;

    setIsLoading(true);
    setError(null);

    try {
      const token = await refreshAccessToken();
      if (!token) {
        throw new Error('Authentication required');
      }

      const response = await fetch(`${API_URL}/orchestration/handoff/accept`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          student_id: effectiveStudentId,
          from_agent: pendingHandoff.from_agent,
          to_agent: pendingHandoff.to_agent,
          accept: false,
          reason,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to decline handoff');
      }

      setPendingHandoff(null);

      // Add system message
      const systemMessage: ConversationMessage = {
        id: `system-${Date.now()}`,
        role: 'system',
        content: `Handoff declined: Continuing with ${pendingHandoff.from_agent}`,
        timestamp: new Date().toISOString(),
      };
      setConversation((prev) => [...prev, systemMessage]);

      await fetchStatus();
    } catch (error: any) {
      setError(error.message || 'Failed to decline handoff');
      console.error('Decline handoff error:', error);
    } finally {
      setIsLoading(false);
    }
  }, [effectiveStudentId, pendingHandoff, refreshAccessToken, fetchStatus]);

  // Switch agent manually
  const switchAgent = useCallback((agentId: string) => {
    setCurrentAgent(agentId);
    setPendingHandoff(null);
  }, []);

  // Clear error
  const clearError = useCallback(() => {
    setError(null);
  }, []);

  // Initialize on mount
  useEffect(() => {
    if (effectiveStudentId) {
      fetchStatus();
    }
  }, [effectiveStudentId, fetchStatus]);

  return {
    currentAgent,
    conversation,
    isLoading,
    error,
    pendingHandoff,
    orchestrationStatus,
    sendMessage,
    acceptHandoff,
    declineHandoff,
    switchAgent,
    clearError,
    refreshStatus: fetchStatus,
  };
}

// ===== useGoalProgress Hook =====

export function useGoalProgress(studentId?: string) {
  const { user, refreshAccessToken } = useAuth();
  const effectiveStudentId = studentId || user?.id;

  const [goals, setGoals] = useState<GoalProgress | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchGoals = useCallback(async () => {
    if (!effectiveStudentId) return;

    setIsLoading(true);
    setError(null);

    try {
      const token = await refreshAccessToken();
      if (!token) {
        throw new Error('Authentication required');
      }

      const response = await fetch(`${API_URL}/orchestration/goals/${effectiveStudentId}`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to fetch goals');
      }

      const data = await response.json();
      setGoals(data);
    } catch (error: any) {
      setError(error.message || 'Failed to fetch goals');
      console.error('Fetch goals error:', error);
    } finally {
      setIsLoading(false);
    }
  }, [effectiveStudentId, refreshAccessToken]);

  // Initialize on mount
  useEffect(() => {
    if (effectiveStudentId) {
      fetchGoals();
    }
  }, [effectiveStudentId, fetchGoals]);

  return {
    goals,
    isLoading,
    error,
    refresh: fetchGoals,
  };
}
