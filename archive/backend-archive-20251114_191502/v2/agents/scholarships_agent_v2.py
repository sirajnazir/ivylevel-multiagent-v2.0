"""
ScholarshipsAgentV2 - v2.0 Scholarships Agent

Financial aid and scholarship strategy.
Extends BaseAgent, uses v2.0 primitives.
"""

import logging
from typing import List
from ..primitives import BaseAgent, AgentQuery, FactCategory, FactSet

logger = logging.getLogger(__name__)


class ScholarshipsAgentV2(BaseAgent):
    """v2.0 Scholarships Agent - Financial aid and scholarships"""

    SCHOLARSHIPS_INTELLIGENCE_IDS = [
        'TYPE-032',  # Scholarship Search Strategy
        'TYPE-033',  # Financial Aid Framework
        'TYPE-034',  # Essay Adaptation Protocol
        'TYPE-035',  # Application Tracking System
        'TYPE-036',  # Interview Preparation
        'TYPE-046',  # Local Scholarship Mining
    ]

    def __init__(self):
        super().__init__(agent_id='scholarships', agent_name='ScholarshipsAgentV2')
        self.logger.info('[INIT] ScholarshipsAgentV2 initialized')

    def get_required_facts(self) -> List[FactCategory]:
        return [FactCategory.STUDENT_PROFILE, FactCategory.ACADEMIC_DATA, FactCategory.CONTEXT_DATA]

    def get_domain_intelligence_ids(self) -> List[str]:
        return self.SCHOLARSHIPS_INTELLIGENCE_IDS

    async def generate_response(self, query: AgentQuery, facts: FactSet) -> str:
        return "Scholarships Agent ready! Let's maximize your financial aid and scholarship opportunities."

    def __repr__(self) -> str:
        return '<ScholarshipsAgentV2>'
