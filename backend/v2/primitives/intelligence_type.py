"""
IntelligenceType - Represents a single intelligence type with 5-level hierarchy

Each intelligence type has:
- Level 1: Identity (type_id, name, category, domain)
- Level 2: Framework (mental model)
- Level 3: Tactics (executable procedures)
- Level 4: Techniques (atomic actions)
- Level 5: Chips (knowledge artifacts)

This class provides a clean interface to process queries using this intelligence.
"""

import logging
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from datetime import datetime

from .types import AgentQuery, FactSet, IntelligenceResult

logger = logging.getLogger(__name__)


@dataclass
class Framework:
    """Level 2: Framework (Mental Model)"""
    framework_id: str
    name: str
    description: str
    data: Dict[str, Any]  # Core principle, mental model, dimensions


@dataclass
class Tactic:
    """Level 3: Tactic (Executable Procedure)"""
    name: str
    when: str  # When to use this tactic
    expected_outcome: str
    process: List[str]


@dataclass
class Technique:
    """Level 4: Technique (Atomic Action)"""
    name: str
    input: str
    process: str
    output: str


class IntelligenceType:
    """
    Represents a single intelligence type with complete 5-level hierarchy

    This is the core unit of coaching intelligence in v2.0.

    Usage:
        # Load from database via registry
        intelligence = await registry.get('TYPE-020')

        # Process query
        result = await intelligence.process(query, facts)

        # Check results
        if result.activated:
            print(result.recommendations)
    """

    def __init__(
        self,
        # Level 1: Identity
        type_id: str,
        name: str,
        category: str,  # 'UNIVERSAL' or 'DOMAIN_SPECIFIC'
        domain: Optional[str],  # e.g., 'assessment', 'gameplan'
        version: str,

        # Level 2: Framework
        framework: Framework,

        # Level 3: Tactics
        tactics: List[Tactic],

        # Level 4: Techniques
        techniques: List[Technique],

        # Level 5: Chips
        chip_ids: List[str],

        # Meta
        metrics: Dict[str, Any],
        triggers: Dict[str, Any],
        provenance: Dict[str, Any],
        archetype_adaptations: Dict[str, Any],

        # Status
        status: str = 'active'
    ):
        """Initialize intelligence type from database row"""
        # Level 1
        self.type_id = type_id
        self.name = name
        self.category = category
        self.domain = domain
        self.version = version

        # Level 2
        self.framework = framework

        # Level 3
        self.tactics = tactics

        # Level 4
        self.techniques = techniques

        # Level 5
        self.chip_ids = chip_ids

        # Meta
        self.metrics = metrics or {}
        self.triggers = triggers or {}
        self.provenance = provenance or {}
        self.archetype_adaptations = archetype_adaptations or {}

        # Status
        self.status = status

        self.logger = logging.getLogger(f'ivylevel.intelligence.{type_id}')

    # =========================================================================
    # MAIN PROCESSING METHOD
    # =========================================================================

    async def process(
        self,
        query: AgentQuery,
        facts: FactSet
    ) -> IntelligenceResult:
        """
        Process a query through this intelligence type

        Args:
            query: The incoming query
            facts: Available facts

        Returns:
            IntelligenceResult with recommendations and metadata
        """
        start_time = datetime.now()

        # Check if this intelligence type should activate
        should_activate = self._check_activation(query, facts)

        if not should_activate:
            return IntelligenceResult(
                type_id=self.type_id,
                activated=False,
                execution_time_ms=0.0
            )

        # Apply framework
        framework_insights = self._apply_framework(query, facts)

        # Execute tactics
        tactics_used = self._execute_tactics(query, facts)

        # Apply techniques
        techniques_executed = self._apply_techniques(query, facts)

        # Retrieve framework chips
        chips_retrieved = self._retrieve_chips(query, facts)

        # Generate recommendations
        recommendations = self._generate_recommendations(
            framework_insights,
            tactics_used,
            techniques_executed,
            chips_retrieved
        )

        # Calculate execution time
        execution_time = (datetime.now() - start_time).total_seconds() * 1000

        return IntelligenceResult(
            type_id=self.type_id,
            activated=True,
            framework_applied=self.framework.framework_id,
            tactics_used=[t.name for t in tactics_used],
            techniques_executed=[t.name for t in techniques_executed],
            chips_retrieved=chips_retrieved,
            recommendations=recommendations,
            adaptations_applied=[],
            confidence=0.8,  # TODO: Calculate based on facts quality
            evidence=[f.fact_id for f in facts.facts],
            execution_time_ms=execution_time
        )

    # =========================================================================
    # INTERNAL PROCESSING METHODS
    # =========================================================================

    def _check_activation(self, query: AgentQuery, facts: FactSet) -> bool:
        """
        Check if this intelligence type should activate

        Checks trigger conditions to see if this type is relevant
        """
        # If no triggers defined, always activate
        if not self.triggers:
            return True

        activation_patterns = self.triggers.get('activation_patterns', [])
        if not activation_patterns:
            return True

        # Check if query matches any activation pattern
        query_lower = query.message.lower()
        for pattern in activation_patterns:
            if isinstance(pattern, str) and pattern.lower() in query_lower:
                return True

        return True  # Default to True for now

    def _apply_framework(self, query: AgentQuery, facts: FactSet) -> Dict[str, Any]:
        """Apply the framework mental model to understand the situation"""
        return {
            'framework_id': self.framework.framework_id,
            'framework_name': self.framework.name,
            'insights': []
        }

    def _execute_tactics(self, query: AgentQuery, facts: FactSet) -> List[Tactic]:
        """Determine which tactics to use"""
        # For now, return all tactics
        # In production, would check 'when' conditions
        return self.tactics[:3] if len(self.tactics) > 3 else self.tactics

    def _apply_techniques(self, query: AgentQuery, facts: FactSet) -> List[Technique]:
        """Apply relevant techniques"""
        # For now, return all techniques
        return self.techniques[:5] if len(self.techniques) > 5 else self.techniques

    def _retrieve_chips(self, query: AgentQuery, facts: FactSet) -> List[str]:
        """Retrieve relevant framework chips"""
        # For now, return first 3 chip IDs
        return self.chip_ids[:3] if len(self.chip_ids) > 3 else self.chip_ids

    def _generate_recommendations(
        self,
        framework_insights: Dict[str, Any],
        tactics_used: List[Tactic],
        techniques_executed: List[Technique],
        chips_retrieved: List[str]
    ) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []

        # Add framework-level recommendation
        if framework_insights:
            recommendations.append(
                f"Apply {framework_insights['framework_name']} framework"
            )

        # Add tactic recommendations
        for tactic in tactics_used[:2]:
            recommendations.append(f"Use {tactic.name} tactic")

        return recommendations

    # =========================================================================
    # SERIALIZATION
    # =========================================================================

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            'type_id': self.type_id,
            'name': self.name,
            'category': self.category,
            'domain': self.domain,
            'version': self.version,
            'framework': {
                'framework_id': self.framework.framework_id,
                'name': self.framework.name,
                'description': self.framework.description,
                'data': self.framework.data
            },
            'tactics_count': len(self.tactics),
            'techniques_count': len(self.techniques),
            'chips_count': len(self.chip_ids),
            'status': self.status
        }

    @classmethod
    def from_db_row(cls, row: Dict[str, Any]) -> 'IntelligenceType':
        """
        Create IntelligenceType from database row

        Args:
            row: Row from intelligence_type_registry table

        Returns:
            IntelligenceType instance
        """
        import json

        # Parse framework - JSONB comes as string from asyncpg, need to parse
        framework_data = row.get('framework_data')
        if isinstance(framework_data, str):
            framework_data = json.loads(framework_data)

        framework = Framework(
            framework_id=row['framework_id'],
            name=row['framework_name'],
            description=row.get('framework_description', ''),
            data=framework_data or {}
        )

        # Parse tactics (from JSONB) - asyncpg returns JSONB as strings
        tactics_data = row.get('tactics', [])
        if isinstance(tactics_data, str):
            tactics_data = json.loads(tactics_data)

        tactics = [
            Tactic(
                name=t.get('name', ''),
                when=t.get('when', ''),
                expected_outcome=t.get('expected_outcome', ''),
                process=t.get('process', [])
            )
            for t in (tactics_data or [])
        ]

        # Parse techniques (from JSONB) - asyncpg returns JSONB as strings
        techniques_data = row.get('techniques', [])
        if isinstance(techniques_data, str):
            techniques_data = json.loads(techniques_data)

        techniques = [
            Technique(
                name=t.get('name', ''),
                input=t.get('input', ''),
                process=t.get('process', ''),
                output=t.get('output', '')
            )
            for t in (techniques_data or [])
        ]

        # Parse other JSONB fields
        metrics = row.get('metrics', {})
        if isinstance(metrics, str):
            metrics = json.loads(metrics)

        triggers = row.get('triggers', {})
        if isinstance(triggers, str):
            triggers = json.loads(triggers)

        provenance = row.get('provenance', {})
        if isinstance(provenance, str):
            provenance = json.loads(provenance)

        archetype_adaptations = row.get('archetype_adaptations', {})
        if isinstance(archetype_adaptations, str):
            archetype_adaptations = json.loads(archetype_adaptations)

        return cls(
            type_id=row['type_id'],
            name=row['name'],
            category=row['category'],
            domain=row.get('domain'),
            version=row.get('version', '1.0.0'),
            framework=framework,
            tactics=tactics,
            techniques=techniques,
            chip_ids=row.get('chip_ids', []),
            metrics=metrics or {},
            triggers=triggers or {},
            provenance=provenance or {},
            archetype_adaptations=archetype_adaptations or {},
            status=row.get('status', 'active')
        )

    def __repr__(self) -> str:
        return f'<IntelligenceType {self.type_id}: {self.name}>'
