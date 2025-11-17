"""
Intelligence Types Module

Exports all intelligence types and base classes.

Intelligence types are extracted coaching strategies from real coaching sessions (W001-W200+).
Each type implements specific logic for guiding students through college preparation.

Usage:
    from intelligence.types import TYPE080_FourPhaseAssessmentFlow
    from intelligence.types import IntelligenceRegistry

    # Get intelligence type
    registry = IntelligenceRegistry()
    type_080 = registry.get("TYPE-080")

    # Execute
    output = await type_080.execute(input_data)
"""

from .base_intelligence_type import (
    BaseIntelligenceType,
    IntelligenceTypeMetadata,
    IntelligenceCategory,
    IntelligenceInput,
    IntelligenceOutput,
    AdaptiveQuestion,
    QuestionPriority,
    ExtractedFact,
    create_question,
    create_fact,
)

from .type_080_assessment_flow import (
    TYPE080_FourPhaseAssessmentFlow,
    AssessmentPhase,
)

from .type_081_ivyscore_calculation import (
    TYPE081_IvyScoreCalculation,
    RubricDimension,
    CompetitivenessTier,
    DimensionScore,
    IvyScoreCalculationResult,
)

from .type_082_gap_analysis_matrix import (
    TYPE082_GapAnalysisMatrix,
    GapCategory,
    GapPriority,
    Gap,
    GapAnalysisResult,
)

from .type_083_potential_indicator_extraction import (
    TYPE083_PotentialIndicatorExtraction,
    IndicatorType,
    PotentialIndicator,
    PotentialIndicatorResult,
)

from .type_084_mode_switching_engine import (
    TYPE084_ModeSwitchingEngine,
    AssessmentMode,
    ResponseQuality,
    DiscoveryFailure,
    PrescriptivePath,
    ModeSwitchingResult,
)

from .type_085_rubric_scoring_engine import (
    TYPE085_RubricScoringEngine,
    RubricDimensionType,
    DimensionScore,
    RubricScoringResult,
)

__all__ = [
    # Base classes
    "BaseIntelligenceType",
    "IntelligenceTypeMetadata",
    "IntelligenceCategory",
    "IntelligenceInput",
    "IntelligenceOutput",
    "AdaptiveQuestion",
    "QuestionPriority",
    "ExtractedFact",
    "create_question",
    "create_fact",

    # Assessment types
    "TYPE080_FourPhaseAssessmentFlow",
    "AssessmentPhase",
    "TYPE081_IvyScoreCalculation",
    "RubricDimension",
    "CompetitivenessTier",
    "DimensionScore",
    "IvyScoreCalculationResult",
    "TYPE082_GapAnalysisMatrix",
    "GapCategory",
    "GapPriority",
    "Gap",
    "GapAnalysisResult",
    "TYPE083_PotentialIndicatorExtraction",
    "IndicatorType",
    "PotentialIndicator",
    "PotentialIndicatorResult",
    "TYPE084_ModeSwitchingEngine",
    "AssessmentMode",
    "ResponseQuality",
    "DiscoveryFailure",
    "PrescriptivePath",
    "ModeSwitchingResult",
    "TYPE085_RubricScoringEngine",
    "RubricDimensionType",
    "DimensionScore",
    "RubricScoringResult",
]
