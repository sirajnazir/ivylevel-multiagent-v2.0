"""
v2.0 Agents - All agents extend BaseAgent

This package contains all v2.0 agent implementations that use the
new architecture with fact-first enforcement and intelligence types.
"""

from .assessment_agent_v2 import AssessmentAgentV2

__all__ = [
    'AssessmentAgentV2',
]

__version__ = '2.0.0'
