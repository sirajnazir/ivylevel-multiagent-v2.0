/**
 * Agent UI Components Barrel Export
 *
 * Layer 2: Agent-specific UI components
 * Built on top of primitives for agent interactions
 */

// Assessment Agent Components
export { ProgressBar, StepProgress } from './ProgressBar';
export type { ProgressBarProps, StepProgressProps } from './ProgressBar';

export { MultiStepForm } from './MultiStepForm';
export type { MultiStepFormProps, FormStep } from './MultiStepForm';

export { GapAnalysisCard, GapAnalysisGrid } from './GapAnalysisCard';
export type { GapAnalysisCardProps, GapAnalysisGridProps, GapDimension } from './GapAnalysisCard';

export { AgentChat } from './AgentChat';
export type { AgentChatProps, ChatMessage } from './AgentChat';

export { IvyScoreChart } from './IvyScoreChart';
export type { IvyScoreChartProps, IvyScoreData, DimensionScore } from './IvyScoreChart';

// GamePlan Agent Components
export { Timeline, TimelineYear } from './Timeline';
export type { TimelineProps, TimelineYearProps, TimelineEvent } from './Timeline';

export { MilestoneCard } from './MilestoneCard';
export type { MilestoneCardProps, Milestone, MilestoneTask } from './MilestoneCard';

export { ResourceAllocationChart } from './ResourceAllocationChart';
export type { ResourceAllocationChartProps, ResourceCategory } from './ResourceAllocationChart';

export { YearPlanCard } from './YearPlanCard';
export type { YearPlanCardProps, YearPlan, YearGoal } from './YearPlanCard';

// Execution Agent Components
export { WeekScheduler } from './WeekScheduler';
export type { WeekSchedulerProps, TimeBlock } from './WeekScheduler';

export { TaskBoard } from './TaskBoard';
export type { TaskBoardProps, Task } from './TaskBoard';

export { CheckInForm } from './CheckInForm';
export type { CheckInFormProps, CheckInData } from './CheckInForm';

export { ProgressTracker } from './ProgressTracker';
export type { ProgressTrackerProps, ProgressMetric, StreakData, WeeklyProgress } from './ProgressTracker';

export { TimeBlocker } from './TimeBlocker';
export type { TimeBlockerProps, TimeBlockTemplate } from './TimeBlocker';

// Orchestration Components (Layer 3)
export { AgentHandoff } from './AgentHandoff';
export type { AgentHandoffProps, AgentHandoffEvent, HandoffContext } from './AgentHandoff';

export { MultiAgentChat } from './MultiAgentChat';
export type { MultiAgentChatProps, MultiAgentMessage, AgentTypingState } from './MultiAgentChat';

export { SpecialistPanel } from './SpecialistPanel';
export type { SpecialistPanelProps, SpecialistAgent, SpecialistRecommendation } from './SpecialistPanel';

export { IntelligenceViewer } from './IntelligenceViewer';
export type { IntelligenceViewerProps, IntelligenceExecution } from './IntelligenceViewer';

export { ConversationFlow } from './ConversationFlow';
export type { ConversationFlowProps, ConversationNode } from './ConversationFlow';

// Advanced Features Components (Phase 6)
export { NotificationCenter } from './NotificationCenter';
export type { NotificationCenterProps, Notification } from './NotificationCenter';

export { AnalyticsDashboard } from './AnalyticsDashboard';
export type { AnalyticsDashboardProps, IvyScoreTrend, ActivityDay, GoalMetrics, BenchmarkData } from './AnalyticsDashboard';

export { AutoScheduler } from './AutoScheduler';
export type { AutoSchedulerProps, SchedulingConstraint, ScheduleSuggestion, OptimizationResult } from './AutoScheduler';

export { SettingsPanel } from './SettingsPanel';
export type { SettingsPanelProps, NotificationPreference, DisplaySettings, AgentPreferences } from './SettingsPanel';
