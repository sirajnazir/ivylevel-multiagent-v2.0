"""
v2.0 Agents - All 7 specialized coaching agents

Following validated hybrid architecture pattern.
"""

from .assessment_agent_v2 import AssessmentAgentV2
from .gameplan_agent_v2 import GamePlanAgentV2
from .execution_agent_v2 import ExecutionAgentV2
from .awards_agent_v2 import AwardsAgentV2
from .extracurriculars_agent_v2 import ExtracurricularsAgentV2
from .programs_agent_v2 import ProgramsAgentV2
from .scholarships_agent_v2 import ScholarshipsAgentV2

__all__ = [
    'AssessmentAgentV2',
    'GamePlanAgentV2',
    'ExecutionAgentV2',
    'AwardsAgentV2',
    'ExtracurricularsAgentV2',
    'ProgramsAgentV2',
    'ScholarshipsAgentV2',
]

__version__ = '2.0.0'
