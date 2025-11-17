"""
ProgramsAgentV2 - v2.0 Programs Agent

Summer programs and enrichment opportunities.
Extends BaseAgent, uses v2.0 primitives.
"""

import logging
from typing import List
from ..primitives import BaseAgent, AgentQuery, FactCategory, FactSet

logger = logging.getLogger(__name__)


class ProgramsAgentV2(BaseAgent):
    """v2.0 Programs Agent - Summer programs and enrichment"""

    PROGRAMS_INTELLIGENCE_IDS = [
        'TYPE-027',  # Program Discovery Framework
        'TYPE-028',  # Application Strategy
        'TYPE-029',  # Program Maximization Protocol
        'TYPE-030',  # Multi-Summer Progression
        'TYPE-031',  # Program Leverage Strategy
        'TYPE-045',  # Summer Portfolio Development
    ]

    def __init__(self):
        super().__init__(agent_id='programs', agent_name='ProgramsAgentV2')
        self.logger.info('[INIT] ProgramsAgentV2 initialized')

    def get_required_facts(self) -> List[FactCategory]:
        return [FactCategory.STUDENT_PROFILE, FactCategory.ACADEMIC_DATA, FactCategory.INTERESTS_DATA]

    def get_domain_intelligence_ids(self) -> List[str]:
        return self.PROGRAMS_INTELLIGENCE_IDS

    async def generate_response(self, query: AgentQuery, facts: FactSet) -> str:
        return "Programs Agent ready! Let's find perfect summer programs to accelerate your growth."

    def __repr__(self) -> str:
        return '<ProgramsAgentV2>'
