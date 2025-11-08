"""Intelligence Type Registry

Central registry for all 46 intelligence types.
"""

from typing import Dict, Optional
from backend.intelligence.types.base import BaseIntelligenceType
from backend.intelligence.types.gap_analysis import GapAnalysisEngine

class IntelligenceRegistry:
    """Registry for all intelligence types"""

    def __init__(self):
        self.types: Dict[str, BaseIntelligenceType] = {}
        self._register_all_types()

    def _register_all_types(self):
        """Register all intelligence types"""
        # Register TYPE-082 (example)
        self.register(GapAnalysisEngine())

        # TODO: Register remaining 45 types as we build them
        # self.register(FourPhaseAssessmentFlow())  # TYPE-080
        # self.register(IvyScoreCalculation())      # TYPE-081
        # etc.

    def register(self, intelligence_type: BaseIntelligenceType):
        """Register an intelligence type"""
        self.types[intelligence_type.type_code] = intelligence_type

    def get(self, type_code: str) -> Optional[BaseIntelligenceType]:
        """Get intelligence type by code"""
        return self.types.get(type_code)

    def get_by_agent(self, agent_name: str) -> Dict[str, BaseIntelligenceType]:
        """Get all intelligence types for an agent"""
        # Mapping of agents to their intelligence types
        agent_types = {
            'assessment': ['TYPE-080', 'TYPE-081', 'TYPE-082', 'TYPE-083', 'TYPE-084', 'TYPE-085', 'TYPE-086'],
            'gameplan': ['TYPE-001', 'TYPE-002', 'TYPE-003', 'TYPE-004', 'TYPE-006', 'TYPE-007'],
            'execution': [f'TYPE-{i:03d}' for i in range(49, 64)],  # TYPE-049 through TYPE-063
            'awards': ['TYPE-017', 'TYPE-022', 'TYPE-023', 'TYPE-024', 'TYPE-025', 'TYPE-026', 'TYPE-027'],
            'ecs': ['TYPE-013', 'TYPE-014', 'TYPE-015', 'TYPE-016', 'TYPE-017', 'TYPE-019'],
            'programs': ['TYPE-028', 'TYPE-029', 'TYPE-030'],
            'scholarships': ['TYPE-031', 'TYPE-032', 'TYPE-033'],
        }

        type_codes = agent_types.get(agent_name, [])
        return {code: self.types[code] for code in type_codes if code in self.types}

    def list_all(self) -> Dict[str, Dict[str, str]]:
        """List all registered types"""
        return {
            code: intel_type.get_info()
            for code, intel_type in self.types.items()
        }

# Global registry instance
intelligence_registry = IntelligenceRegistry()
