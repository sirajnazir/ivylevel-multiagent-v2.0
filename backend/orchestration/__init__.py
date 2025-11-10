"""
Orchestration Layer

Multi-agent coordination, goal tracking, and context transfer.
"""

from .orchestrator import AgentOrchestrator, AgentType, HandoffDecision
from .goal_tracker import GoalTracker, CoachingPhase
from .context_transfer import ContextTransfer

__all__ = [
    'AgentOrchestrator',
    'AgentType',
    'HandoffDecision',
    'GoalTracker',
    'CoachingPhase',
    'ContextTransfer',
]
