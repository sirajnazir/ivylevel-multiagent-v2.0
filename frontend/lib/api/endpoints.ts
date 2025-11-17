/**
 * API Endpoints
 *
 * Type-safe API endpoint definitions.
 * All data fetched dynamically per CLAUDE.md Zero Hardcoding Principle.
 */

import { apiClient } from './client';

/**
 * Student API
 */
export const studentApi = {
  /**
   * Get student profile by ID
   */
  getProfile: (studentId: string) =>
    apiClient.get(`/api/students/${studentId}`),

  /**
   * Update student profile
   */
  updateProfile: (studentId: string, data: any) =>
    apiClient.patch(`/api/students/${studentId}`, data),

  /**
   * Get student's IvyScore
   */
  getIvyScore: (studentId: string) =>
    apiClient.get(`/api/students/${studentId}/ivyscore`),

  /**
   * Get student's timeline
   */
  getTimeline: (studentId: string) =>
    apiClient.get(`/api/students/${studentId}/timeline`),
};

/**
 * Intelligence API
 */
export const intelligenceApi = {
  /**
   * Execute an intelligence type
   */
  execute: (intelligenceType: string, context: any) =>
    apiClient.post('/api/intelligence/execute', {
      intelligenceType,
      context,
    }),

  /**
   * Get intelligence metadata
   */
  getMetadata: (intelligenceType: string) =>
    apiClient.get(`/api/intelligence/${intelligenceType}/metadata`),

  /**
   * Get all available intelligence types
   */
  listTypes: () =>
    apiClient.get('/api/intelligence/types'),
};

/**
 * Agent API
 */
export const agentApi = {
  /**
   * Send a message to an agent
   */
  chat: (agentType: string, message: string, studentId: string) =>
    apiClient.post(`/api/agents/${agentType}/chat`, {
      message,
      student_id: studentId,
    }),

  /**
   * Get agent metadata (name, description, capabilities)
   */
  getMetadata: (agentType: string) =>
    apiClient.get(`/api/agents/${agentType}/metadata`),

  /**
   * Get agent conversation history
   */
  getHistory: (agentType: string, studentId: string) =>
    apiClient.get(`/api/agents/${agentType}/history/${studentId}`),

  /**
   * Request agent handoff
   */
  handoff: (fromAgent: string, toAgent: string, context: any) =>
    apiClient.post('/api/agents/handoff', {
      from_agent: fromAgent,
      to_agent: toAgent,
      context,
    }),
};

/**
 * Agent API V2 (Universal endpoints for all 7 agents)
 */
export const agentApiV2 = {
  /**
   * Universal chat endpoint for all agents
   */
  chat: (agentType: string, message: string, studentId: string, studentName?: string) =>
    apiClient.post('/api/agents/v2/chat', {
      agent_type: agentType,
      student_id: studentId,
      message,
      student_name: studentName || 'there',
    }),

  /**
   * Get agent metadata (intelligence types, phases, description)
   */
  getMetadata: (agentType: string) =>
    apiClient.get(`/api/agents/v2/${agentType}/metadata`),

  /**
   * Get agent status for a student
   */
  getStatus: (agentType: string, studentId: string) =>
    apiClient.get(`/api/agents/v2/${agentType}/status/${studentId}`),

  /**
   * Request agent-to-agent handoff
   */
  handoff: (fromAgent: string, toAgent: string, studentId: string, context?: any) =>
    apiClient.post('/api/agents/v2/handoff', {
      from_agent: fromAgent,
      to_agent: toAgent,
      student_id: studentId,
      context,
    }),

  /**
   * Health check for v2 agents
   */
  health: () =>
    apiClient.get('/api/agents/v2/health'),

  /**
   * Reset a test account to clean slate (for testing)
   */
  reset: (studentId: string) =>
    apiClient.post('/api/agents/v2/reset', {
      student_id: studentId,
    }),
};

/**
 * Assessment API
 */
export const assessmentApi = {
  /**
   * Send message to assessment agent
   */
  sendMessage: (studentId: string, message: string) =>
    apiClient.post('/api/assessment/message', {
      student_id: studentId,
      message,
    }),

  /**
   * Get assessment status
   */
  getStatus: (studentId: string) =>
    apiClient.get(`/api/assessment/status/${studentId}`),

  /**
   * Submit assessment responses
   */
  submitResponses: (studentId: string, responses: any) =>
    apiClient.post('/api/assessment/submit', {
      student_id: studentId,
      responses,
    }),

  /**
   * Get gap analysis
   */
  getGapAnalysis: (studentId: string) =>
    apiClient.get(`/api/assessment/gaps/${studentId}`),
};

/**
 * GamePlan API
 */
export const gameplanApi = {
  /**
   * Create strategic gameplan
   */
  createGamePlan: (studentId: string, message: string = "Create my strategic plan") =>
    apiClient.post('/api/gameplan/create', {
      student_id: studentId,
      message,
    }),

  /**
   * Get student's gameplan
   */
  getGamePlan: (studentId: string) =>
    apiClient.get(`/api/gameplan/${studentId}`),

  /**
   * Trigger quarterly review
   */
  quarterlyReview: (studentId: string) =>
    apiClient.post(`/api/gameplan/${studentId}/quarterly-review`, {}),

  /**
   * Get gameplan status
   */
  getStatus: (studentId: string) =>
    apiClient.get(`/api/gameplan/${studentId}/status`),
};

/**
 * Execution API
 */
export const executionApi = {
  /**
   * Plan weekly 168-hour schedule
   */
  planWeek: (studentId: string) =>
    apiClient.post('/api/execution/plan-week', {
      student_id: studentId,
      message: 'Plan my week',
    }),

  /**
   * Daily check-in
   */
  dailyCheckin: (studentId: string, message: string = 'Daily check-in') =>
    apiClient.post('/api/execution/daily-checkin', {
      student_id: studentId,
      message,
    }),

  /**
   * Get mid-week support
   */
  getSupport: (studentId: string, message: string) =>
    apiClient.post('/api/execution/support', {
      student_id: studentId,
      message,
    }),

  /**
   * Weekly review
   */
  weeklyReview: (studentId: string) =>
    apiClient.post('/api/execution/weekly-review', {
      student_id: studentId,
      message: 'Weekly review',
    }),

  /**
   * Get current weekly schedule
   */
  getSchedule: (studentId: string) =>
    apiClient.get(`/api/execution/${studentId}/schedule`),

  /**
   * Get execution status
   */
  getStatus: (studentId: string) =>
    apiClient.get(`/api/execution/${studentId}/status`),
};

/**
 * Awards API
 */
export const awardsApi = {
  /**
   * Discover awards and competitions
   */
  discover: (studentId: string, message: string = "Find awards for me") =>
    apiClient.post('/api/awards/discover', {
      student_id: studentId,
      message,
    }),

  /**
   * Get application strategy
   */
  applicationStrategy: (studentId: string, message: string) =>
    apiClient.post('/api/awards/application-strategy', {
      student_id: studentId,
      message,
    }),

  /**
   * Get essay writing help
   */
  essayHelp: (studentId: string, message: string) =>
    apiClient.post('/api/awards/essay-help', {
      student_id: studentId,
      message,
    }),

  /**
   * Get existing recommendations
   */
  getRecommendations: (studentId: string) =>
    apiClient.get(`/api/awards/${studentId}`),

  /**
   * Get awards status
   */
  getStatus: (studentId: string) =>
    apiClient.get(`/api/awards/${studentId}/status`),
};

/**
 * Extracurriculars API
 */
export const ecsApi = {
  /**
   * Get EC recommendations
   */
  recommend: (studentId: string, message: string = "Recommend ECs for me") =>
    apiClient.post('/api/ecs/recommend', {
      student_id: studentId,
      message,
    }),

  /**
   * Get existing recommendations
   */
  getRecommendations: (studentId: string) =>
    apiClient.get(`/api/ecs/${studentId}`),

  /**
   * Get current ECs
   */
  getCurrentECs: (studentId: string) =>
    apiClient.get(`/api/ecs/${studentId}/current`),

  /**
   * Get ECs status
   */
  getStatus: (studentId: string) =>
    apiClient.get(`/api/ecs/${studentId}/status`),
};

/**
 * Programs API
 */
export const programsApi = {
  /**
   * Get summer program recommendations
   */
  recommend: (studentId: string, message: string = "Find summer programs for me") =>
    apiClient.post('/api/programs/recommend', {
      student_id: studentId,
      message,
    }),

  /**
   * Get existing recommendations
   */
  getRecommendations: (studentId: string) =>
    apiClient.get(`/api/programs/${studentId}`),

  /**
   * Get programs status
   */
  getStatus: (studentId: string) =>
    apiClient.get(`/api/programs/${studentId}/status`),
};

/**
 * Scholarships API
 */
export const scholarshipsApi = {
  /**
   * Discover scholarships
   */
  discover: (studentId: string, message: string = "Find scholarships for me") =>
    apiClient.post('/api/scholarships/discover', {
      student_id: studentId,
      message,
    }),

  /**
   * Get existing recommendations
   */
  getRecommendations: (studentId: string) =>
    apiClient.get(`/api/scholarships/${studentId}`),

  /**
   * Get scholarships status
   */
  getStatus: (studentId: string) =>
    apiClient.get(`/api/scholarships/${studentId}/status`),
};

/**
 * Intake Form API (v3.2.0 MVA Optimization)
 */
export const intakeApi = {
  /**
   * Submit intake form data (pre-populates 6 MVA facts)
   */
  submit: (data: {
    student_id: string;
    student_name: string;
    grade: string;
    school_name: string;
    interests: string;
    activities?: string;
    gpa?: number;
    dream_school?: string;
  }) =>
    apiClient.post('/intake/submit', data),

  /**
   * Get intake form completion status
   */
  getStatus: (studentId: string) =>
    apiClient.get(`/intake/status/${studentId}`),
};

/**
 * Export all APIs
 */
export const api = {
  student: studentApi,
  intelligence: intelligenceApi,
  agent: agentApi,
  agentV2: agentApiV2,
  assessment: assessmentApi,
  gameplan: gameplanApi,
  execution: executionApi,
  awards: awardsApi,
  ecs: ecsApi,
  programs: programsApi,
  scholarships: scholarshipsApi,
  intake: intakeApi,
};
