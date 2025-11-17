"""
ExtracurricularsAgentV2 - v2.0 Extracurriculars Agent

Activity selection and leadership development.
Extends BaseAgent, uses v2.0 primitives.
"""

import logging
from typing import List
from ..primitives import BaseAgent, AgentQuery, FactCategory, FactSet

logger = logging.getLogger(__name__)


class ExtracurricularsAgentV2(BaseAgent):
    """v2.0 Extracurriculars Agent - Activity selection and leadership"""

    EC_INTELLIGENCE_IDS = [
        'TYPE-022',  # Activity Selection Framework
        'TYPE-023',  # Leadership Development Path
        'TYPE-024',  # Impact Measurement Protocol
        'TYPE-025',  # Time Optimization Strategy
        'TYPE-026',  # EC Narrative Integration
        'TYPE-044',  # Depth over Breadth Framework
    ]

    def __init__(self):
        super().__init__(agent_id='ecs', agent_name='ExtracurricularsAgentV2')
        self.logger.info('[INIT] ExtracurricularsAgentV2 initialized')

    def get_required_facts(self) -> List[FactCategory]:
        return [FactCategory.STUDENT_PROFILE, FactCategory.ACTIVITY_DATA, FactCategory.INTERESTS_DATA]

    def get_domain_intelligence_ids(self) -> List[str]:
        return self.EC_INTELLIGENCE_IDS

    async def generate_response(self, query: AgentQuery, facts: FactSet) -> str:
        return "Extracurriculars Agent ready! Let's build meaningful activities with depth and impact."

    def __repr__(self) -> str:
        return '<ExtracurricularsAgentV2>'
