"""
Universal Intelligence Executor Registry v2.6.0

Maps database metadata records to executable Python classes.
Provides clean separation between data models and business logic.

This solves the fundamental confusion between IntelligenceType (DB model)
and executable intelligence classes (Python implementations).

Architecture:
- Database layer: IntelligenceType records (metadata only)
- Execution layer: Python classes (TYPE080_FourPhaseAssessmentFlow, etc.)
- Registry layer: THIS MODULE - bridges the two

Created: 2025-11-16
Version: 2.6.0
"""

import logging
from typing import Dict, Type, Optional, Any, List
from dataclasses import dataclass

from primitives.intelligence_type import IntelligenceType
from intelligence.types.base_intelligence_type import (
    BaseIntelligenceType,
    IntelligenceInput,
    IntelligenceOutput
)

logger = logging.getLogger(__name__)


@dataclass
class ExecutorRegistration:
    """Registration for an executable intelligence type"""
    type_id: str
    metadata: Optional[IntelligenceType] = None  # DB record
    executor_class: Optional[Type[BaseIntelligenceType]] = None  # Python class
    singleton_instance: Optional[BaseIntelligenceType] = None  # Cached instance


class IntelligenceExecutorRegistry:
    """
    Universal registry that maps DB metadata to executable classes

    This is the MISSING LAYER that bridges:
    - Database models (IntelligenceType records)
    - Python implementations (TYPE080_FourPhaseAssessmentFlow, etc.)

    Key Features:
    - Auto-discovers all intelligence type implementations
    - Creates singleton instances for performance
    - Injects metadata from DB into executors
    - Clean separation: metadata vs. execution logic

    Usage:
        registry = get_executor_registry()
        executor = await registry.get_executor("TYPE-080", metadata)
        output = await executor.execute(input_data)
    """

    def __init__(self):
        self._registrations: Dict[str, ExecutorRegistration] = {}
        self._auto_register_all()

    def _auto_register_all(self):
        """
        Auto-register all known intelligence types

        This is the CRITICAL mapping that was missing - it maps
        type IDs from the database to actual Python implementation classes.
        """

        # Map of type_id → Python class path
        # Only includes types that are currently implemented
        mappings = {
            # Assessment Intelligence Types (TYPE-080 through TYPE-085) - ALL IMPLEMENTED
            'TYPE-080': 'intelligence.types.type_080_assessment_flow.TYPE080_FourPhaseAssessmentFlow',
            'TYPE-081': 'intelligence.types.type_081_ivyscore_calculation.TYPE081_IvyScoreCalculation',
            'TYPE-082': 'intelligence.types.type_082_gap_analysis_matrix.TYPE082_GapAnalysisMatrix',
            'TYPE-083': 'intelligence.types.type_083_potential_indicator_extraction.TYPE083_PotentialIndicatorExtraction',
            'TYPE-084': 'intelligence.types.type_084_mode_switching_engine.TYPE084_ModeSwitchingEngine',
            'TYPE-085': 'intelligence.types.type_085_rubric_scoring_engine.TYPE085_RubricScoringEngine',

            # Universal Intelligence Types - Add as they are implemented
            # 'TYPE-005': 'intelligence.types.type_005_rejection_protocol.TYPE005_RejectionProtocol',
            # 'TYPE-010': 'intelligence.types.type_010_permission_field.TYPE010_PermissionField',
            # 'TYPE-011': 'intelligence.types.type_011_celebration_science.TYPE011_CelebrationScience',
            # 'TYPE-012': 'intelligence.types.type_012_rejection_alchemy.TYPE012_RejectionAlchemy',
            # 'TYPE-018': 'intelligence.types.type_018_strategic_pivot.TYPE018_StrategicPivotProtocol',
            # 'TYPE-020': 'intelligence.types.type_020_opportunity_pipeline.TYPE020_OpportunityPipeline',
            # 'TYPE-021': 'intelligence.types.type_021_parent_navigation.TYPE021_ParentNavigationMatrix',

            # Other Agent Types - Add as they are implemented
            # 'TYPE-030': 'intelligence.types.type_030_gameplan_core.TYPE030_GamePlanCore',
            # 'TYPE-040': 'intelligence.types.type_040_execution_core.TYPE040_ExecutionCore',
            # 'TYPE-050': 'intelligence.types.type_050_awards_core.TYPE050_AwardsCore',
            # 'TYPE-060': 'intelligence.types.type_060_extracurriculars_core.TYPE060_ExtracurricularsCore',
            # 'TYPE-070': 'intelligence.types.type_070_programs_core.TYPE070_ProgramsCore',
            # 'TYPE-090': 'intelligence.types.type_090_scholarships_core.TYPE090_ScholarshipsCore',
        }

        registered_count = 0
        not_available_count = 0

        for type_id, class_path in mappings.items():
            try:
                # Dynamic import - this allows us to load classes at runtime
                module_path, class_name = class_path.rsplit('.', 1)
                module = __import__(module_path, fromlist=[class_name])
                executor_class = getattr(module, class_name)

                # Register without metadata (will be added when loaded from DB)
                self._registrations[type_id] = ExecutorRegistration(
                    type_id=type_id,
                    metadata=None,  # Will be set when loaded from DB
                    executor_class=executor_class,
                    singleton_instance=None
                )

                registered_count += 1
                logger.debug(f"[EXECUTOR_REGISTRY] Registered {type_id} → {class_name}")

            except (ImportError, AttributeError) as e:
                # This is expected - not all types are implemented yet
                not_available_count += 1
                logger.debug(f"[EXECUTOR_REGISTRY] {type_id} not available: {e}")

        logger.info(
            f"[EXECUTOR_REGISTRY] Auto-registered {registered_count} intelligence types "
            f"({not_available_count} not yet implemented)"
        )

    def register(
        self,
        type_id: str,
        executor_class: Type[BaseIntelligenceType],
        metadata: Optional[IntelligenceType] = None
    ):
        """
        Manually register an intelligence type executor

        Use this to add custom intelligence types at runtime.

        Args:
            type_id: Intelligence type ID (e.g., 'TYPE-999')
            executor_class: Python class that implements BaseIntelligenceType
            metadata: Optional DB metadata to inject
        """

        self._registrations[type_id] = ExecutorRegistration(
            type_id=type_id,
            metadata=metadata,
            executor_class=executor_class,
            singleton_instance=None
        )

        logger.info(f"[EXECUTOR_REGISTRY] Manually registered {type_id}")

    async def get_executor(
        self,
        type_id: str,
        metadata: Optional[IntelligenceType] = None
    ) -> Optional[BaseIntelligenceType]:
        """
        Get executable instance for an intelligence type

        This is the KEY method that was missing - it returns an EXECUTABLE
        Python class instance, not a database record.

        Args:
            type_id: Intelligence type ID (e.g., 'TYPE-080')
            metadata: Optional DB metadata (will be injected into executor)

        Returns:
            Executable intelligence instance with .execute() method
        """

        registration = self._registrations.get(type_id)
        if not registration:
            logger.debug(f"[EXECUTOR_REGISTRY] No executor registered for {type_id}")
            return None

        if not registration.executor_class:
            logger.warning(f"[EXECUTOR_REGISTRY] No executor class for {type_id}")
            return None

        # Update metadata if provided
        if metadata:
            registration.metadata = metadata

        # Create singleton instance if needed
        if not registration.singleton_instance:
            try:
                # Instantiate with metadata if available
                if registration.metadata:
                    # Try to pass metadata to constructor
                    try:
                        registration.singleton_instance = registration.executor_class(
                            intelligence_data=registration.metadata
                        )
                        logger.debug(
                            f"[EXECUTOR_REGISTRY] Created {type_id} instance with metadata"
                        )
                    except TypeError:
                        # Fallback: constructor doesn't accept metadata
                        registration.singleton_instance = registration.executor_class()
                        logger.debug(
                            f"[EXECUTOR_REGISTRY] Created {type_id} instance (no metadata support)"
                        )
                else:
                    # No metadata, use default constructor
                    registration.singleton_instance = registration.executor_class()
                    logger.debug(
                        f"[EXECUTOR_REGISTRY] Created {type_id} instance (no metadata)"
                    )

            except Exception as e:
                logger.error(
                    f"[EXECUTOR_REGISTRY] Failed to create {type_id} instance: {e}",
                    exc_info=True
                )
                return None

        return registration.singleton_instance

    async def execute(
        self,
        type_id: str,
        input_data: IntelligenceInput,
        metadata: Optional[IntelligenceType] = None
    ) -> Optional[IntelligenceOutput]:
        """
        Execute an intelligence type directly

        Convenience method that gets executor and runs it in one call.

        Args:
            type_id: Intelligence type ID
            input_data: Input for the intelligence type
            metadata: Optional DB metadata

        Returns:
            Intelligence output or None if execution fails
        """

        executor = await self.get_executor(type_id, metadata)
        if not executor:
            logger.warning(f"[EXECUTOR_REGISTRY] Cannot execute {type_id} - no executor")
            return None

        try:
            output = await executor.execute(input_data)
            logger.debug(f"[EXECUTOR_REGISTRY] Executed {type_id} successfully")
            return output

        except Exception as e:
            logger.error(
                f"[EXECUTOR_REGISTRY] Execution failed for {type_id}: {e}",
                exc_info=True
            )
            return None

    def get_available_types(self) -> List[str]:
        """
        Get list of registered type IDs

        Returns:
            List of type IDs that have registered executors
        """
        return [
            type_id
            for type_id, reg in self._registrations.items()
            if reg.executor_class is not None
        ]

    def has_executor(self, type_id: str) -> bool:
        """
        Check if executor is registered for type

        Args:
            type_id: Intelligence type ID to check

        Returns:
            True if executor exists, False otherwise
        """
        registration = self._registrations.get(type_id)
        return registration is not None and registration.executor_class is not None

    def get_registration_info(self) -> Dict[str, Any]:
        """
        Get detailed registration information for debugging

        Returns:
            Dict with registration statistics and details
        """
        total = len(self._registrations)
        with_executors = sum(
            1 for reg in self._registrations.values()
            if reg.executor_class is not None
        )
        with_instances = sum(
            1 for reg in self._registrations.values()
            if reg.singleton_instance is not None
        )

        return {
            'total_registered': total,
            'with_executors': with_executors,
            'with_instances': with_instances,
            'available_types': self.get_available_types(),
            'registrations': {
                type_id: {
                    'has_executor': reg.executor_class is not None,
                    'has_instance': reg.singleton_instance is not None,
                    'has_metadata': reg.metadata is not None
                }
                for type_id, reg in self._registrations.items()
            }
        }


# ============================================================================
# GLOBAL SINGLETON
# ============================================================================

_executor_registry: Optional[IntelligenceExecutorRegistry] = None

def get_executor_registry() -> IntelligenceExecutorRegistry:
    """
    Get or create the global executor registry

    This is a singleton - only one instance exists across the application.

    Returns:
        The global IntelligenceExecutorRegistry instance
    """
    global _executor_registry
    if _executor_registry is None:
        _executor_registry = IntelligenceExecutorRegistry()
        logger.info(
            f"[EXECUTOR_REGISTRY] Initialized global registry with "
            f"{len(_executor_registry.get_available_types())} available types"
        )
    return _executor_registry


# ============================================================================
# CONVENIENCE EXPORTS
# ============================================================================

__all__ = [
    'IntelligenceExecutorRegistry',
    'ExecutorRegistration',
    'get_executor_registry'
]
