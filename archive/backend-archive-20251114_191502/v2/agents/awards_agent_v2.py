"""
AwardsAgentV2 - v2.0 Awards Agent

Award discovery and application strategy.
Extends BaseAgent, uses v2.0 primitives.
"""

import logging
from typing import List
from ..primitives import BaseAgent, AgentQuery, FactCategory, FactSet

logger = logging.getLogger(__name__)


class AwardsAgentV2(BaseAgent):
    """v2.0 Awards Agent - Award discovery and strategy"""

    AWARDS_INTELLIGENCE_IDS = [
        'TYPE-014',  # Award Search Strategy
        'TYPE-015',  # Application Timeline Management
        'TYPE-016',  # Award Essay Framework
        'TYPE-017',  # Interview Preparation
        'TYPE-019',  # Award Portfolio Development
        'TYPE-043',  # Recommendation Letter Strategy
    ]

    def __init__(self):
        super().__init__(agent_id='awards', agent_name='AwardsAgentV2')
        self.logger.info('[INIT] AwardsAgentV2 initialized')

    def get_required_facts(self) -> List[FactCategory]:
        return [FactCategory.STUDENT_PROFILE, FactCategory.ACADEMIC_DATA, FactCategory.ACTIVITY_DATA]

    def get_domain_intelligence_ids(self) -> List[str]:
        return self.AWARDS_INTELLIGENCE_IDS

    async def generate_response(self, query: AgentQuery, facts: FactSet) -> str:
        return "Awards Agent ready! Let's find scholarships and recognition opportunities for you."

    def __repr__(self) -> str:
        return '<AwardsAgentV2>'
