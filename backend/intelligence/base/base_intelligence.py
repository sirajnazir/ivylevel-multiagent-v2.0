"""
Base Intelligence Framework - Hybrid Edition
============================================

This module provides the foundational infrastructure for IvyLevel's hybrid intelligence system.
It combines database-backed intelligence (v10 coaching frameworks) with executable Python code.

Architecture:
- BaseIntelligenceType: Abstract base for all executable intelligence types
- BaseAgent: Abstract base for all agents that use intelligence
- FactStore: In-memory fact store for student data
- Fact: Individual fact with provenance tracking

Hybrid Pattern:
1. Load intelligence data from database (IntelligenceType Pydantic model)
2. Instantiate Python class with that data
3. Execute deterministic code with database-backed intelligence
4. Use LLM to fill gaps and adapt to specific students

Version: v2.0 Hybrid
Author: IvyLevel Platform Team
Date: 2025-11-12
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import TYPE_CHECKING, Dict, List, Optional, Any, Set
from enum import Enum
import json

# Import database model with TYPE_CHECKING to avoid circular imports
if TYPE_CHECKING:
    from backend.v2.primitives.intelligence_type import IntelligenceType


# =============================================================================
# FACT MANAGEMENT
# =============================================================================

@dataclass
class Fact:
    """
    Individual fact about a student.

    Facts are the atomic unit of student intelligence. They are extracted from
    conversations and stored in memory for quick access.

    Attributes:
        category: Broad category (e.g., 'academics', 'extracurriculars')
        key: Specific fact key (e.g., 'gpa', 'sat_score')
        value: Fact value (stored as string, parsed as needed)
        confidence: Confidence score 0-1
        source: Where fact came from (e.g., 'assessment_phase_1')
        timestamp: When fact was recorded
    """
    category: str
    key: str
    value: Any
    confidence: float = 1.0
    source: str = "unknown"
    timestamp: datetime = field(default_factory=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        """Convert fact to dictionary for serialization."""
        return {
            "category": self.category,
            "key": self.key,
            "value": self.value,
            "confidence": self.confidence,
            "source": self.source,
            "timestamp": self.timestamp.isoformat()
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Fact':
        """Create fact from dictionary."""
        timestamp = data.get('timestamp')
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)

        return cls(
            category=data['category'],
            key=data['key'],
            value=data['value'],
            confidence=data.get('confidence', 1.0),
            source=data.get('source', 'unknown'),
            timestamp=timestamp or datetime.utcnow()
        )


class FactStore:
    """
    In-memory store for student facts.

    This is a lightweight, session-scoped store that holds facts extracted
    during a conversation. Facts are organized by category for fast lookup.

    Usage:
        store = FactStore()
        store.add_fact(Fact(category='academics', key='gpa', value='3.8'))
        gpa = store.get_fact('academics', 'gpa')
        all_academic_facts = store.get_category_facts('academics')
    """

    def __init__(self):
        self._facts: Dict[str, Dict[str, Fact]] = {}
        self._fact_history: List[Fact] = []

    def add_fact(self, fact: Fact) -> None:
        """Add or update a fact in the store."""
        if fact.category not in self._facts:
            self._facts[fact.category] = {}

        self._facts[fact.category][fact.key] = fact
        self._fact_history.append(fact)

    def get_fact(self, category: str, key: str) -> Optional[Fact]:
        """Get a specific fact by category and key."""
        return self._facts.get(category, {}).get(key)

    def get_category_facts(self, category: str) -> List[Fact]:
        """Get all facts for a specific category."""
        return list(self._facts.get(category, {}).values())

    def get_all_facts(self) -> List[Fact]:
        """Get all facts across all categories."""
        all_facts = []
        for category_facts in self._facts.values():
            all_facts.extend(category_facts.values())
        return all_facts

    def has_fact(self, category: str, key: str) -> bool:
        """Check if a specific fact exists."""
        return category in self._facts and key in self._facts[category]

    def get_fact_count(self) -> int:
        """Get total number of unique facts."""
        return sum(len(category_facts) for category_facts in self._facts.values())

    def get_category_count(self) -> int:
        """Get number of fact categories."""
        return len(self._facts)

    def to_dict(self) -> Dict[str, Any]:
        """Convert fact store to dictionary for serialization."""
        return {
            "facts": {
                category: {key: fact.to_dict() for key, fact in facts.items()}
                for category, facts in self._facts.items()
            },
            "fact_count": self.get_fact_count(),
            "category_count": self.get_category_count()
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'FactStore':
        """Create fact store from dictionary."""
        store = cls()
        facts_data = data.get('facts', {})

        for category, category_facts in facts_data.items():
            for key, fact_data in category_facts.items():
                fact = Fact.from_dict(fact_data)
                store.add_fact(fact)

        return store


# =============================================================================
# INTELLIGENCE TYPES
# =============================================================================

class BaseIntelligenceType(ABC):
    """
    Abstract base class for all intelligence types.

    Intelligence types are executable implementations of coaching frameworks,
    tactics, and techniques. They combine:
    - Database intelligence data (frameworks, tactics, techniques from v10)
    - Python execution code (deterministic process() methods)
    - LLM augmentation (Claude API for adaptation and gap-filling)

    Hybrid Pattern:
        intelligence_data = registry.get_type('TYPE-080')  # Load from DB
        intelligence = TYPE_080_FourPhaseAssessmentFlow(intelligence_data)  # Instantiate
        result = intelligence.process(query)  # Execute

    Attributes:
        type_id: Unique identifier (e.g., 'TYPE-080')
        name: Human-readable name
        intelligence_data: Optional database model with rich coaching data
    """

    def __init__(
        self,
        type_id: str,
        name: str,
        intelligence_data: Optional['IntelligenceType'] = None
    ):
        """
        Initialize intelligence type.

        Args:
            type_id: Unique identifier (e.g., 'TYPE-080')
            name: Human-readable name
            intelligence_data: Optional database model with coaching frameworks
        """
        self.type_id = type_id
        self.name = name
        self.intelligence_data = intelligence_data

        # If intelligence_data provided, sync metadata
        if intelligence_data:
            self.type_id = intelligence_data.type_id
            self.name = intelligence_data.name

    @abstractmethod
    def process(self, query: 'AgentQuery') -> 'IntelligenceResult':
        """
        Process a query using this intelligence type.

        This is the core execution method. Subclasses implement specific
        logic for their intelligence type.

        Args:
            query: Agent query with context and student data

        Returns:
            IntelligenceResult with recommendations and facts
        """
        pass

    def get_frameworks(self) -> List[Dict[str, Any]]:
        """Get frameworks from database intelligence data."""
        if not self.intelligence_data or not self.intelligence_data.frameworks:
            return []
        return self.intelligence_data.frameworks

    def get_tactics(self) -> List[Dict[str, Any]]:
        """Get tactics from database intelligence data."""
        if not self.intelligence_data or not self.intelligence_data.tactics:
            return []
        return self.intelligence_data.tactics

    def get_techniques(self) -> List[Dict[str, Any]]:
        """Get techniques from database intelligence data."""
        if not self.intelligence_data or not self.intelligence_data.techniques:
            return []
        return self.intelligence_data.techniques

    def get_metadata(self) -> Dict[str, Any]:
        """Get metadata about this intelligence type."""
        base_metadata = {
            "type_id": self.type_id,
            "name": self.name,
            "has_database_intelligence": self.intelligence_data is not None
        }

        if self.intelligence_data:
            base_metadata.update({
                "coaching_fidelity_score": self.intelligence_data.coaching_fidelity_score,
                "source_data": self.intelligence_data.source_data,
                "framework_count": len(self.intelligence_data.frameworks or []),
                "tactic_count": len(self.intelligence_data.tactics or []),
                "technique_count": len(self.intelligence_data.techniques or [])
            })

        return base_metadata


# =============================================================================
# AGENTS
# =============================================================================

@dataclass
class AgentQuery:
    """
    Query from user to agent.

    This encapsulates everything an intelligence type needs to process
    a user query: the message, student context, and fact store.

    Attributes:
        message: User's message
        student_id: Student identifier
        fact_store: Current session's fact store
        context: Additional context (e.g., conversation history)
    """
    message: str
    student_id: str
    fact_store: FactStore
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class IntelligenceResult:
    """
    Result from intelligence processing.

    This is what intelligence types return after processing a query.
    It includes the response, extracted facts, and metadata.

    Attributes:
        response: Natural language response to user
        facts: List of facts extracted from interaction
        metadata: Additional metadata (e.g., phase, confidence)
        suggestions: Optional suggestions for next steps
    """
    response: str
    facts: List[Fact] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    suggestions: List[str] = field(default_factory=list)


class BaseAgent(ABC):
    """
    Abstract base class for all agents.

    Agents are the user-facing interface for intelligence. They:
    - Manage conversation state
    - Coordinate multiple intelligence types
    - Extract facts from conversations
    - Provide natural language responses

    Example agents:
    - AssessmentAgent: Uses TYPE-080 for 4-phase assessment
    - StrategyAgent: Uses TYPE-001 through TYPE-007 for strategic planning
    - ExecutionAgent: Uses TYPE-008 through TYPE-013 for execution tracking

    Attributes:
        agent_name: Human-readable agent name
        student_id: Student this agent is serving
        fact_store: Session fact store
        conversation_history: List of messages
    """

    def __init__(self, agent_name: str, student_id: str):
        """
        Initialize agent.

        Args:
            agent_name: Human-readable agent name
            student_id: Student identifier
        """
        self.agent_name = agent_name
        self.student_id = student_id
        self.fact_store = FactStore()
        self.conversation_history: List[Dict[str, str]] = []

    @abstractmethod
    def chat(self, message: str) -> str:
        """
        Handle a chat message from the user.

        This is the main entry point for agent interaction.
        Subclasses implement specific chat logic.

        Args:
            message: User's message

        Returns:
            Agent's response
        """
        pass

    def add_to_history(self, role: str, content: str) -> None:
        """Add a message to conversation history."""
        self.conversation_history.append({
            "role": role,
            "content": content
        })

    def get_conversation_context(self) -> str:
        """Get conversation context as formatted string."""
        if not self.conversation_history:
            return "No previous conversation."

        context_parts = []
        for msg in self.conversation_history[-10:]:  # Last 10 messages
            role = msg['role'].upper()
            content = msg['content']
            context_parts.append(f"{role}: {content}")

        return "\n".join(context_parts)

    def get_facts_summary(self) -> str:
        """Get summary of known facts."""
        facts = self.fact_store.get_all_facts()
        if not facts:
            return "No facts known yet."

        summary_parts = []
        for fact in facts:
            summary_parts.append(f"- {fact.category}/{fact.key}: {fact.value}")

        return "\n".join(summary_parts)
