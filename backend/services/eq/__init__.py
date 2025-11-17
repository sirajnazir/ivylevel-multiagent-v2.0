"""
IvyLevel EQ Enhancement Service v2.3.0
Enterprise-grade coaching quality enhancement for all agents
"""

from .eq_enhancement_service import (
    # Core service
    EQEnhancementService,
    get_eq_enhancement_service,

    # Domain models
    EQContext,
    EQEnhancementRequest,
    EQEnhancementResponse,

    # Enums
    Coach,
    AgentType,
    SessionType,
    EQCue,
    MoveType,
)

from .agent_adapter import (
    # Base adapter
    EQAgentAdapter,

    # Agent-specific adapters
    AssessmentAgentAdapter,
    GamePlanAgentAdapter,
    ExecutionAgentAdapter,
    AwardsAgentAdapter,
    ExtracurricularsAgentAdapter,
    ProgramsAgentAdapter,
    ScholarshipsAgentAdapter,
)

__all__ = [
    # Service
    'EQEnhancementService',
    'get_eq_enhancement_service',

    # Models
    'EQContext',
    'EQEnhancementRequest',
    'EQEnhancementResponse',

    # Enums
    'Coach',
    'AgentType',
    'SessionType',
    'EQCue',
    'MoveType',

    # Adapters
    'EQAgentAdapter',
    'AssessmentAgentAdapter',
    'GamePlanAgentAdapter',
    'ExecutionAgentAdapter',
    'AwardsAgentAdapter',
    'ExtracurricularsAgentAdapter',
    'ProgramsAgentAdapter',
    'ScholarshipsAgentAdapter',
]

__version__ = '2.3.0'
