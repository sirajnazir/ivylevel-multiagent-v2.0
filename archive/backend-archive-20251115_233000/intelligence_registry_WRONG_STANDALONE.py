"""
Intelligence Registry - Central registry for all intelligence types

The registry manages all intelligence types and provides lookup functionality.
Agents use this to access intelligence types by ID.

Usage:
    from intelligence import IntelligenceRegistry

    # Get registry (singleton)
    registry = IntelligenceRegistry.get_instance()

    # Get intelligence type
    type_080 = registry.get("TYPE-080")

    # Execute
    output = await type_080.execute(input_data)
"""

import logging
from typing import Dict, List, Optional

from intelligence.types import (
    BaseIntelligenceType,
    TYPE080_FourPhaseAssessmentFlow,
    TYPE081_IvyScoreCalculation,
    TYPE082_GapAnalysisMatrix,
    TYPE083_PotentialIndicatorExtraction,
    TYPE084_ModeSwitchingEngine,
    TYPE085_RubricScoringEngine,
)

logger = logging.getLogger(__name__)


class IntelligenceRegistry:
    """
    Central registry for all intelligence types

    Singleton pattern - only one registry exists per application.
    All agents share the same registry instance.
    """

    _instance: Optional["IntelligenceRegistry"] = None

    def __init__(self):
        """Initialize registry and register all intelligence types"""
        self._types: Dict[str, BaseIntelligenceType] = {}
        self._register_all_types()

    @classmethod
    def get_instance(cls) -> "IntelligenceRegistry":
        """
        Get singleton instance of registry

        Returns:
            Shared registry instance
        """
        if cls._instance is None:
            cls._instance = cls()
            logger.info("[REGISTRY] Intelligence Registry initialized")
        return cls._instance

    def _register_all_types(self):
        """Register all available intelligence types"""
        # Assessment types (TYPE-080 through TYPE-085)
        self.register(TYPE080_FourPhaseAssessmentFlow())
        self.register(TYPE081_IvyScoreCalculation())
        self.register(TYPE082_GapAnalysisMatrix())
        self.register(TYPE083_PotentialIndicatorExtraction())
        self.register(TYPE084_ModeSwitchingEngine())
        self.register(TYPE085_RubricScoringEngine())

        # TODO: Add more types as they are implemented
        # GamePlan types: TYPE-015, TYPE-016, TYPE-017, etc.
        # Execution types: TYPE-030, TYPE-031, TYPE-032, etc.

        logger.info(f"[REGISTRY] Registered {len(self._types)} intelligence types")

    def register(self, intelligence_type: BaseIntelligenceType):
        """
        Register an intelligence type

        Args:
            intelligence_type: Intelligence type instance to register
        """
        type_id = intelligence_type.type_id
        self._types[type_id] = intelligence_type
        logger.debug(f"[REGISTRY] Registered {type_id}: {intelligence_type.name}")

    def get(self, type_id: str) -> Optional[BaseIntelligenceType]:
        """
        Get intelligence type by ID

        Args:
            type_id: Intelligence type ID (e.g., "TYPE-080")

        Returns:
            Intelligence type instance or None if not found
        """
        return self._types.get(type_id)

    def has(self, type_id: str) -> bool:
        """
        Check if intelligence type is registered

        Args:
            type_id: Intelligence type ID

        Returns:
            True if registered, False otherwise
        """
        return type_id in self._types

    def list_types(self) -> List[str]:
        """
        Get list of all registered type IDs

        Returns:
            List of type IDs
        """
        return list(self._types.keys())

    def get_by_category(self, category: str) -> List[BaseIntelligenceType]:
        """
        Get all intelligence types for a category

        Args:
            category: Category name (e.g., "assessment", "gameplan")

        Returns:
            List of intelligence types in that category
        """
        return [
            t for t in self._types.values()
            if t.category.value == category
        ]


# Convenience function
def get_intelligence_registry() -> IntelligenceRegistry:
    """
    Get global intelligence registry instance

    Returns:
        Shared registry instance
    """
    return IntelligenceRegistry.get_instance()
