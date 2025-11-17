"""
IntelligenceType - Port of v10's proven intelligence structure

This is v10's exact 5-level hierarchy adapted to Python:
- Level 1: Identity (type_id, name, category)
- Level 2: Framework (mental model)
- Level 3: Tactics (high-level approaches)
- Level 4: Techniques (specific methods)
- Level 5: Chips (micro-examples)

Source: services/agent-framework/src/intelligence/types/BaseIntelligenceType.ts
"""

from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


# ============================================================================
# ENUMS (from v10)
# ============================================================================

class IntelligenceCategory(str, Enum):
    """Intelligence type category"""
    UNIVERSAL = "UNIVERSAL"              # All agents inherit
    DOMAIN_SPECIFIC = "DOMAIN_SPECIFIC"  # Specific to one agent


# ============================================================================
# 5-LEVEL HIERARCHY MODELS (from v10)
# ============================================================================

class Framework(BaseModel):
    """
    Level 2: Mental Model

    The high-level conceptual framework that drives this intelligence.
    Example: "9-Dimension Weighted Rubric" for IvyScore
    """
    name: str = Field(..., description="Framework name")
    description: str = Field(..., description="What this framework does")
    mental_model: str = Field(..., description="The mental model/analogy")


class Tactic(BaseModel):
    """
    Level 3: High-Level Approach

    Specific tactics/approaches within the framework.
    Example: "Dimension Scoring" for IvyScore
    """
    name: str = Field(..., description="Tactic name")
    description: str = Field(..., description="What this tactic does")
    steps: List[str] = Field(default_factory=list, description="Steps to execute")


class SuccessMetrics(BaseModel):
    """Success criteria and validation for this intelligence type"""
    success_criteria: List[str] = Field(default_factory=list)
    validation: str = Field(..., description="How to validate effectiveness")


class Triggers(BaseModel):
    """When to activate this intelligence type"""
    conditions: List[str] = Field(
        default_factory=list,
        description="Trigger keywords/conditions"
    )


class IntelligenceComponents(BaseModel):
    """
    Complete 5-level hierarchy (from v10)

    This structure is used by all 46 intelligence types in v10.
    """
    framework: Framework                    # Level 2: Mental model
    tactics: List[Tactic]                  # Level 3: Approaches
    techniques: List[str]                  # Level 4: Specific methods
    chips: List[str]                       # Level 5: Micro-examples (references)
    metrics: SuccessMetrics               # Success validation
    triggers: Triggers                    # Activation conditions


# ============================================================================
# INTELLIGENCE TYPE (Main Model)
# ============================================================================

class IntelligenceType(BaseModel):
    """
    Complete Intelligence Type - Port of v10's BaseIntelligenceType

    This is the exact structure used by v10's 46 intelligence types,
    adapted to Python and enhanced with v2.0 features.

    Source: services/agent-framework/src/intelligence/types/BaseIntelligenceType.ts
    """

    # ========================================================================
    # LEVEL 1: Identity (from v10)
    # ========================================================================

    type_id: str = Field(..., description="TYPE-XXX identifier")
    name: str = Field(..., description="Human-readable name")
    category: IntelligenceCategory = Field(..., description="Universal or domain-specific")
    domain: Optional[str] = Field(None, description="Domain if domain-specific")
    description: str = Field(..., description="What this intelligence does")

    # ========================================================================
    # LEVELS 2-5: Complete Hierarchy (from v10)
    # ========================================================================

    components: IntelligenceComponents = Field(
        ...,
        description="Complete 5-level hierarchy"
    )

    # ========================================================================
    # PROVENANCE (NEW in v2.0 - not in v10)
    # ========================================================================

    source_data: List[str] = Field(
        default_factory=list,
        description="Source coaching sessions/transcripts"
    )
    extraction_method: str = Field(
        default="CoachingIntelligenceExtractor",
        description="How this intelligence was extracted"
    )
    coaching_fidelity_score: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="How well this matches Jenny's coaching (0-1)"
    )

    # ========================================================================
    # EXECUTION (from v10)
    # ========================================================================

    confidence_threshold: float = Field(
        default=0.7,
        ge=0.0,
        le=1.0,
        description="Minimum confidence to execute"
    )

    # ========================================================================
    # EFFECTIVENESS TRACKING (NEW in v2.0)
    # ========================================================================

    usage_count: int = Field(default=0, description="Times used")
    success_count: int = Field(default=0, description="Times successful")

    @property
    def effectiveness_score(self) -> float:
        """Calculate effectiveness: success_count / usage_count"""
        if self.usage_count == 0:
            return 0.0
        return self.success_count / self.usage_count

    # ========================================================================
    # METADATA
    # ========================================================================

    version: str = Field(default="1.0.0", description="Type version")
    active: bool = Field(default=True, description="Active in registry")
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    # ========================================================================
    # DATABASE SERIALIZATION
    # ========================================================================

    @classmethod
    def from_db_row(cls, row: Dict[str, Any]) -> 'IntelligenceType':
        """
        Create IntelligenceType from database row

        Database stores components as JSONB, so we need to deserialize.
        """
        import json

        # Parse JSONB fields if they're strings
        components_data = row.get('components')
        if isinstance(components_data, str):
            components_data = json.loads(components_data)

        return cls(
            type_id=row['type_id'],
            name=row['name'],
            category=IntelligenceCategory(row['category']),
            domain=row.get('domain'),
            description=row.get('description', ''),
            components=IntelligenceComponents(**components_data),
            source_data=row.get('source_data', []),
            extraction_method=row.get('extraction_method', 'manual'),
            coaching_fidelity_score=row.get('coaching_fidelity_score', 0.0),
            confidence_threshold=row.get('confidence_threshold', 0.7),
            usage_count=row.get('usage_count', 0),
            success_count=row.get('success_count', 0),
            version=row.get('version', '1.0.0'),
            active=row.get('active', True),
            created_at=row.get('created_at'),
            updated_at=row.get('updated_at')
        )

    def to_db_dict(self) -> Dict[str, Any]:
        """Convert to database-ready dictionary"""
        return {
            'type_id': self.type_id,
            'name': self.name,
            'category': self.category.value,
            'domain': self.domain,
            'description': self.description,
            'components': self.components.dict(),  # Will be stored as JSONB
            'source_data': self.source_data,
            'extraction_method': self.extraction_method,
            'coaching_fidelity_score': self.coaching_fidelity_score,
            'confidence_threshold': self.confidence_threshold,
            'usage_count': self.usage_count,
            'success_count': self.success_count,
            'version': self.version,
            'active': self.active,
        }

    # ========================================================================
    # DISPLAY
    # ========================================================================

    def __str__(self) -> str:
        return f"{self.type_id}: {self.name} ({self.category.value})"

    def __repr__(self) -> str:
        return f"<IntelligenceType {self.type_id}>"

    class Config:
        json_schema_extra = {
            "example": {
                "type_id": "TYPE-081",
                "name": "IvyScore Calculation",
                "category": "DOMAIN_SPECIFIC",
                "domain": "assessment",
                "description": "Calculate comprehensive competitiveness score across 9 dimensions",
                "components": {
                    "framework": {
                        "name": "9-Dimension Weighted Rubric",
                        "description": "Holistic competitiveness scoring",
                        "mental_model": "Not just what you did, but how well across all dimensions"
                    },
                    "tactics": [
                        {
                            "name": "Dimension Scoring",
                            "description": "Score each dimension 0-10",
                            "steps": ["Gather evidence", "Apply rubric", "Document gaps"]
                        }
                    ],
                    "techniques": [
                        "GPA normalization",
                        "Test score percentile",
                        "Activity depth calculation"
                    ],
                    "chips": [
                        "CHIP-081-GPA-MATRIX",
                        "CHIP-081-TEST-PERCENTILE"
                    ],
                    "metrics": {
                        "success_criteria": [
                            "All 9 dimensions scored",
                            "Evidence documented",
                            "Tier assignment accurate"
                        ],
                        "validation": "IvyScore correlates with admission outcomes"
                    },
                    "triggers": {
                        "conditions": ["score", "ivyscore", "competitiveness", "rubric"]
                    }
                },
                "source_data": ["W001-W008_assessment_sessions"],
                "coaching_fidelity_score": 0.92
            }
        }


# ============================================================================
# INTELLIGENCE RESULT (Process Output)
# ============================================================================

class IntelligenceResult(BaseModel):
    """
    Result from executing an intelligence type

    This is what process() returns.
    """
    type_id: str = Field(..., description="Which intelligence type produced this")
    component: str = Field(..., description="Which component was triggered")
    triggered: bool = Field(..., description="Was this intelligence triggered?")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score")
    data: Dict[str, Any] = Field(default_factory=dict, description="Result data")
    reasoning: Optional[str] = Field(None, description="Why this intelligence was used")

    class Config:
        json_schema_extra = {
            "example": {
                "type_id": "TYPE-081",
                "component": "ivyscore_calculation",
                "triggered": True,
                "confidence": 0.9,
                "data": {
                    "ivy_score": 82.5,
                    "competitiveness_tier": "Strong",
                    "dimension_scores": {}
                },
                "reasoning": "Student asked for competitiveness assessment"
            }
        }
