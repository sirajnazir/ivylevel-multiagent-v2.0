"""
Type definitions for v2.0 primitives

This module contains all type hints, enums, and data classes used by the primitives.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional
from datetime import datetime


class FactCategory(Enum):
    """Categories of facts that agents can request"""
    STUDENT_PROFILE = 'profile'
    ACADEMIC_DATA = 'academic'
    ACTIVITY_DATA = 'activities'
    INTERESTS_DATA = 'interests'
    PSYCHOLOGY_DATA = 'psychology'
    CONTEXT_DATA = 'context'
    STRATEGY_DATA = 'strategy'
    AWARDS_DATA = 'awards'
    PROGRAMS_DATA = 'programs'
    SCHOLARSHIPS_DATA = 'scholarships'


class IntelligenceCategory(Enum):
    """Categories of intelligence types"""
    UNIVERSAL = 'UNIVERSAL'
    DOMAIN_SPECIFIC = 'DOMAIN_SPECIFIC'


@dataclass
class AgentQuery:
    """
    Represents a query to an agent

    This is the input to BaseAgent.handle_query()
    """
    query_id: str
    student_id: str
    message: str
    context: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            'query_id': self.query_id,
            'student_id': self.student_id,
            'message': self.message,
            'context': self.context,
            'timestamp': self.timestamp.isoformat()
        }


@dataclass
class AgentResponse:
    """
    Represents a response from an agent

    This is the output from BaseAgent.handle_query()
    """
    response_id: str
    query_id: str
    response_text: str
    intelligence_used: List[str] = field(default_factory=list)
    facts_used: List[str] = field(default_factory=list)
    confidence: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            'response_id': self.response_id,
            'query_id': self.query_id,
            'response_text': self.response_text,
            'intelligence_used': self.intelligence_used,
            'facts_used': self.facts_used,
            'confidence': self.confidence,
            'metadata': self.metadata,
            'timestamp': self.timestamp.isoformat()
        }


@dataclass
class IntelligenceResult:
    """
    Result from processing an intelligence type

    Each intelligence type returns this after processing
    """
    type_id: str
    activated: bool
    framework_applied: Optional[str] = None
    tactics_used: List[str] = field(default_factory=list)
    techniques_executed: List[str] = field(default_factory=list)
    chips_retrieved: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    adaptations_applied: List[str] = field(default_factory=list)
    confidence: float = 0.0
    evidence: List[str] = field(default_factory=list)
    execution_time_ms: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'type_id': self.type_id,
            'activated': self.activated,
            'framework_applied': self.framework_applied,
            'tactics_used': self.tactics_used,
            'techniques_executed': self.techniques_executed,
            'chips_retrieved': self.chips_retrieved,
            'recommendations': self.recommendations,
            'adaptations_applied': self.adaptations_applied,
            'confidence': self.confidence,
            'evidence': self.evidence,
            'execution_time_ms': self.execution_time_ms
        }


@dataclass
class Fact:
    """
    Universal fact data unit

    Represents a single piece of verified information
    """
    fact_id: str
    student_id: str
    kind: str  # References fact_kinds table
    value: Any
    confidence: float
    extraction_source: str  # 'regex', 'llm', 'manual'
    source_type: Optional[str] = None
    provenance: Optional[Dict[str, Any]] = None
    validation_status: str = 'pending'
    created_at: Optional[datetime] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'fact_id': self.fact_id,
            'student_id': self.student_id,
            'kind': self.kind,
            'value': self.value,
            'confidence': self.confidence,
            'extraction_source': self.extraction_source,
            'source_type': self.source_type,
            'provenance': self.provenance,
            'validation_status': self.validation_status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


@dataclass
class FactSet:
    """
    Collection of facts with convenience methods

    Returned by FactStore.get_facts()
    """
    facts: List[Fact] = field(default_factory=list)

    def has_sufficient_data(self, required_categories: List[FactCategory]) -> bool:
        """Check if we have facts from all required categories"""
        available_categories = {self._get_category(fact.kind) for fact in self.facts}
        return all(cat in available_categories for cat in required_categories)

    def get_facts_by_category(self, category: FactCategory) -> List[Fact]:
        """Filter facts by category"""
        return [f for f in self.facts if self._get_category(f.kind) == category]

    def get_fact_by_kind(self, kind: str) -> Optional[Fact]:
        """Get a specific fact by kind"""
        for fact in self.facts:
            if fact.kind == kind:
                return fact
        return None

    def get_all_fact_ids(self) -> List[str]:
        """Get list of all fact IDs"""
        return [f.fact_id for f in self.facts]

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'facts': [f.to_dict() for f in self.facts],
            'count': len(self.facts)
        }

    @staticmethod
    def _get_category(kind: str) -> FactCategory:
        """Map fact kind to category (simplified)"""
        # This is a simplified mapping - in reality, query fact_kinds table
        if kind.startswith('profile_'):
            return FactCategory.STUDENT_PROFILE
        elif kind.startswith('gpa_') or kind.startswith('sat_') or kind.startswith('act_') or kind.startswith('ap_'):
            return FactCategory.ACADEMIC_DATA
        elif kind.startswith('activities_'):
            return FactCategory.ACTIVITY_DATA
        elif kind.startswith('interests_'):
            return FactCategory.INTERESTS_DATA
        elif kind.startswith('psychology_'):
            return FactCategory.PSYCHOLOGY_DATA
        elif kind.startswith('context_'):
            return FactCategory.CONTEXT_DATA
        else:
            return FactCategory.STUDENT_PROFILE  # Default
