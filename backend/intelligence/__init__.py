"""
Intelligence Module

Central module for all intelligence types and registry.

Usage:
    from intelligence import IntelligenceRegistry, IntelligenceInput, IntelligenceOutput

    # Get registry
    registry = IntelligenceRegistry.get_instance()

    # Get intelligence type
    type_080 = registry.get("TYPE-080")

    # Execute
    input_data = IntelligenceInput(
        student_id="student-123",
        query="What should I do?",
        facts={"grade": "11", "gpa": "3.8"}
    )

    output = await type_080.execute(input_data)
"""

from .registry import IntelligenceRegistry, get_intelligence_registry
from .intelligence_tracer import IntelligenceTracer, TraceCategory
from .types import (
    BaseIntelligenceType,
    IntelligenceTypeMetadata,
    IntelligenceCategory,
    IntelligenceInput,
    IntelligenceOutput,
    AdaptiveQuestion,
    QuestionPriority,
    ExtractedFact,
    TYPE080_FourPhaseAssessmentFlow,
)

__all__ = [
    # Registry
    "IntelligenceRegistry",
    "get_intelligence_registry",

    # Tracing
    "IntelligenceTracer",
    "TraceCategory",

    # Base classes
    "BaseIntelligenceType",
    "IntelligenceTypeMetadata",
    "IntelligenceCategory",
    "IntelligenceInput",
    "IntelligenceOutput",
    "AdaptiveQuestion",
    "QuestionPriority",
    "ExtractedFact",

    # Intelligence types
    "TYPE080_FourPhaseAssessmentFlow",
]
