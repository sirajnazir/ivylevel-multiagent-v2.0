"""
v2.0 Primitives - Core foundational classes for IvyLevel architecture

These are the 5 primitives that form the foundation of v2.0:
1. BaseAgent - Abstract agent foundation
2. IntelligenceType - Intelligence unit with 5-level hierarchy
3. IntelligenceRegistry - Central registry for all intelligence types
4. FactStore - Single source of truth for facts
5. Fact - Universal fact data unit
"""

from .base_agent import BaseAgent
from .fact_store import FactStore
from .intelligence_registry import IntelligenceRegistry
from .intelligence_type import (
    IntelligenceType,
    IntelligenceComponents,
    IntelligenceCategory,
    Framework,
    Tactic,
    SuccessMetrics,
    Triggers,
    IntelligenceResult as IntelligenceTypeResult,
)
from .types import (
    AgentQuery,
    AgentResponse,
    FactCategory,
    IntelligenceResult,
    Fact,
    FactSet,
)

__all__ = [
    'BaseAgent',
    'FactStore',
    'IntelligenceRegistry',
    'IntelligenceType',
    'IntelligenceComponents',
    'IntelligenceCategory',
    'Framework',
    'Tactic',
    'SuccessMetrics',
    'Triggers',
    'IntelligenceTypeResult',
    'AgentQuery',
    'AgentResponse',
    'FactCategory',
    'IntelligenceResult',
    'Fact',
    'FactSet',
]

__version__ = '2.0.0'
