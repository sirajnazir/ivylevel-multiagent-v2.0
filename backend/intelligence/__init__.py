"""
Intelligence Module - Python Intelligence Type Implementations

This module provides Python implementations of intelligence types.
These classes execute coaching logic using metadata from the database.

HYBRID ARCHITECTURE (v2.4.0):
- Database (primitives.IntelligenceRegistry) stores metadata, frameworks, tactics
- Python classes (intelligence.types) provide executable logic
- Agents inject database registry via set_dependencies()

Usage:
    # ✅ CORRECT: Get database registry (injected to agents)
    from primitives import IntelligenceRegistry

    registry = IntelligenceRegistry()
    type_080_data = await registry.get("TYPE-080")  # Database query

    # Instantiate Python class with database metadata
    from intelligence.types import TYPE080_FourPhaseAssessmentFlow
    type_080 = TYPE080_FourPhaseAssessmentFlow(intelligence_data=type_080_data)

    # Execute
    output = await type_080.execute(input_data)

    # ❌ WRONG: Don't use standalone Python registry (removed in v2.4.0)
    # from intelligence import get_intelligence_registry  # ← DELETED
"""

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
