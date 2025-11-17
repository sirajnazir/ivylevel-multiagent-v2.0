"""
TYPE-083: Potential Indicator Extraction Intelligence

Purpose: Detect hidden strengths, untapped opportunities, and latent potential
signals that aren't immediately obvious from facts.

Framework: Signal Detection + Pattern Recognition
- Hidden Strengths: Capabilities mentioned in passing but not showcased
- Untapped Opportunities: Natural extensions of current activities
- Latent Potential: Signals of future growth (curiosity, self-direction, etc.)

Core Algorithm:
1. Scan facts for potential indicators (keywords, patterns, anomalies)
2. Identify underutilized strengths (high skill, low application)
3. Detect opportunity gaps (interests without matching activities)
4. Surface latent potential signals (growth mindset, initiative markers)
5. Generate activation recommendations

Intelligence Extraction: W001-W008 initial assessment sessions
(Jenny's ability to spot untapped potential and hidden strengths)

Created: 2025-11-14
Version: v2.0 Python Migration
Fidelity: 90% (from TypeScript TYPE-083)
"""

import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Any, Optional

from intelligence.types.base_intelligence_type import (
    BaseIntelligenceType,
    IntelligenceInput,
    IntelligenceOutput,
    IntelligenceTypeMetadata,
    IntelligenceCategory,
)

logger = logging.getLogger(__name__)


# ============================================================================
# TYPES & ENUMS
# ============================================================================

class IndicatorType(str, Enum):
    """Types of potential indicators"""
    HIDDEN_STRENGTH = "hidden_strength"
    UNTAPPED_OPPORTUNITY = "untapped_opportunity"
    LATENT_POTENTIAL = "latent_potential"


@dataclass
class PotentialIndicator:
    """Individual potential indicator"""
    indicator_type: IndicatorType
    title: str
    evidence: List[str]
    activation_potential: float  # 0-10 (how much this could add if activated)
    activation_actions: List[str]
    estimated_weeks_to_activate: int


@dataclass
class PotentialIndicatorResult:
    """Complete potential indicator extraction result"""
    student_id: str
    total_indicators: int
    hidden_strengths: List[PotentialIndicator]
    untapped_opportunities: List[PotentialIndicator]
    latent_potential_signals: List[PotentialIndicator]
    highest_potential_activations: List[PotentialIndicator]
    potential_ivyscore_boost: float  # If all top indicators activated
    next_actions: List[str]


# ============================================================================
# TYPE-083: POTENTIAL INDICATOR EXTRACTION INTELLIGENCE
# ============================================================================

class TYPE083_PotentialIndicatorExtraction(BaseIntelligenceType):
    """
    Potential Indicator Extraction Intelligence Type

    Detects hidden strengths, untapped opportunities, and latent potential
    signals that aren't immediately obvious from student facts.

    Detection Categories:
    1. Hidden Strengths: Skills mentioned but not showcased in activities
    2. Untapped Opportunities: Interests without matching activities
    3. Latent Potential: Growth mindset signals (self-taught, initiative, etc.)

    Strength Keywords:
    - coding, programming, research, writing, design, leadership
    - public speaking, teaching, organizing, creative, analytical

    Growth Signals:
    - curious, self-taught, independent, initiative, proactive
    - founded, created, built, taught myself, explored
    """

    # Keywords for detecting hidden strengths
    STRENGTH_KEYWORDS = [
        "coding", "programming", "research", "writing", "design", "leadership",
        "public speaking", "teaching", "organizing", "creative", "analytical",
        "math", "science", "art", "music", "engineering", "entrepreneurship",
    ]

    # Signals of growth mindset and latent potential
    GROWTH_SIGNALS = [
        "curious", "self-taught", "independent", "initiative", "proactive",
        "founded", "created", "built", "taught myself", "explored", "learned on my own",
        "started", "organized", "passion", "love learning",
    ]

    def __init__(self):
        metadata = IntelligenceTypeMetadata(
            type_id="TYPE-083",
            name="Potential Indicator Extraction",
            category=IntelligenceCategory.ASSESSMENT,
            description="Detects hidden strengths, untapped opportunities, and latent potential signals",
            fidelity=0.90,
            source_sessions=["W001", "W002", "W003", "W004", "W005", "W006", "W007", "W008"]
        )
        super().__init__(metadata)
        self.logger = logging.getLogger(f"intelligence.types.{self.metadata.type_id.lower()}")

    async def execute(self, input: IntelligenceInput) -> IntelligenceOutput:
        """
        Execute potential indicator extraction

        Args:
            input: IntelligenceInput with student_id, query, facts, context

        Returns:
            IntelligenceOutput with potential indicators
        """
        self.logger.info(f"[TYPE-083] Extracting potential indicators for student {input.student_id}")

        # Detect hidden strengths
        hidden_strengths = self._detect_hidden_strengths(input.facts)

        # Identify untapped opportunities
        untapped_opportunities = self._identify_untapped_opportunities(input.facts)

        # Surface latent potential signals
        latent_potential_signals = self._surface_latent_potential(input.facts)

        all_indicators = hidden_strengths + untapped_opportunities + latent_potential_signals

        # Sort by activation potential (descending) and take top 5
        highest_potential_activations = sorted(
            all_indicators,
            key=lambda ind: ind.activation_potential,
            reverse=True
        )[:5]

        # Calculate potential IvyScore boost
        potential_boost = sum(ind.activation_potential for ind in highest_potential_activations)

        # Generate next actions
        next_actions = self._generate_next_actions(highest_potential_activations)

        result = PotentialIndicatorResult(
            student_id=input.student_id,
            total_indicators=len(all_indicators),
            hidden_strengths=hidden_strengths,
            untapped_opportunities=untapped_opportunities,
            latent_potential_signals=latent_potential_signals,
            highest_potential_activations=highest_potential_activations,
            potential_ivyscore_boost=potential_boost,
            next_actions=next_actions,
        )

        self.logger.info(
            f"[TYPE-083] Found {len(all_indicators)} potential indicators "
            f"(Hidden: {len(hidden_strengths)}, Opportunities: {len(untapped_opportunities)}, "
            f"Potential: {len(latent_potential_signals)}, Boost potential: +{potential_boost:.1f})"
        )

        return IntelligenceOutput(
            confidence=0.75,
            insights=[
                f"Total potential indicators: {len(all_indicators)}",
                f"Hidden strengths: {len(hidden_strengths)}",
                f"Untapped opportunities: {len(untapped_opportunities)}",
                f"Potential IvyScore boost: +{potential_boost:.1f} points",
            ],
            recommendations=next_actions,
            metadata={
                "type_id": "TYPE-083",
                "total_indicators": len(all_indicators),
                "potential_boost": potential_boost,
                "result": result,
            }
        )

    # =========================================================================
    # DETECTION METHODS
    # =========================================================================

    def _detect_hidden_strengths(self, facts: Dict[str, Any]) -> List[PotentialIndicator]:
        """Detect skills mentioned but not showcased in activities"""
        strengths = []

        # Scan for skill keywords
        for keyword in self.STRENGTH_KEYWORDS:
            # Check if skill is mentioned in facts
            mentions = [
                (key, value) for key, value in facts.items()
                if keyword.lower() in str(value).lower()
            ]

            if mentions:
                # Check if strength is applied (activity with same keyword)
                applied_in_activity = any(
                    "activity" in key.lower() and keyword.lower() in str(value).lower()
                    for key, value in facts.items()
                )

                if not applied_in_activity:
                    evidence_str = f"Mentioned: {mentions[0][0]}={str(mentions[0][1])[:100]}"
                    strengths.append(PotentialIndicator(
                        indicator_type=IndicatorType.HIDDEN_STRENGTH,
                        title=f"{keyword.capitalize()} skill mentioned but not showcased",
                        evidence=[evidence_str],
                        activation_potential=7.0,
                        activation_actions=[
                            f"Create project showcasing {keyword}",
                            f"Join activity using {keyword}",
                            f"Enter competition in {keyword}",
                        ],
                        estimated_weeks_to_activate=8,
                    ))

        return strengths

    def _identify_untapped_opportunities(self, facts: Dict[str, Any]) -> List[PotentialIndicator]:
        """Identify interests without matching activities"""
        opportunities = []

        # Check for interests without matching activities
        interest_facts = [
            (key, value) for key, value in facts.items()
            if any(term in key.lower() for term in ["interest", "passion", "goal"])
        ]

        for key, value in interest_facts:
            value_str = str(value).lower()

            # Check for CS interest without CS activities
            if any(term in value_str for term in ["cs", "computer science", "programming", "coding"]):
                has_cs_activity = any(
                    "activity" in k.lower() and any(term in str(v).lower() for term in ["computer", "coding", "cs"])
                    for k, v in facts.items()
                )

                if not has_cs_activity:
                    opportunities.append(PotentialIndicator(
                        indicator_type=IndicatorType.UNTAPPED_OPPORTUNITY,
                        title="CS interest without matching activities",
                        evidence=["Mentioned CS interest", "No CS-related activities"],
                        activation_potential=8.0,
                        activation_actions=[
                            "Join CS club or coding team",
                            "Start personal coding project",
                            "Enter hackathon or CS competition",
                        ],
                        estimated_weeks_to_activate=4,
                    ))

        # Generic opportunity: If <5 activities, opportunity to add
        activity_count = sum(
            1 for key in facts.keys()
            if any(term in key.lower() for term in ["activity", "club", "sport", "extracurricular"])
        )

        if activity_count < 5:
            opportunities.append(PotentialIndicator(
                indicator_type=IndicatorType.UNTAPPED_OPPORTUNITY,
                title="Room for additional strategic activities",
                evidence=[f"Only {activity_count} activities (target: 5-7)"],
                activation_potential=6.0,
                activation_actions=[
                    "Identify 2-3 aligned activities to add",
                    "Focus on depth over breadth",
                    "Ensure activities support narrative",
                ],
                estimated_weeks_to_activate=12,
            ))

        return opportunities

    def _surface_latent_potential(self, facts: Dict[str, Any]) -> List[PotentialIndicator]:
        """Surface growth mindset and initiative signals"""
        signals = []

        # Scan for growth mindset signals
        for signal in self.GROWTH_SIGNALS:
            mentions = [
                (key, value) for key, value in facts.items()
                if signal.lower() in str(value).lower()
            ]

            if mentions:
                evidence_str = f"Evidence: {mentions[0][0]}={str(mentions[0][1])[:100]}"
                signals.append(PotentialIndicator(
                    indicator_type=IndicatorType.LATENT_POTENTIAL,
                    title=f"Growth signal: {signal}",
                    evidence=[evidence_str],
                    activation_potential=5.0,
                    activation_actions=[
                        "Amplify self-directed initiative",
                        "Document learning journey",
                        "Showcase independent projects",
                    ],
                    estimated_weeks_to_activate=6,
                ))

        return signals

    # =========================================================================
    # NEXT ACTIONS GENERATION
    # =========================================================================

    def _generate_next_actions(self, highest_potential_activations: List[PotentialIndicator]) -> List[str]:
        """Generate prioritized next actions based on potential indicators"""
        actions = []

        if highest_potential_activations:
            top = highest_potential_activations[0]
            actions.append(f"🚀 Top Activation: {top.title} (+{top.activation_potential:.0f} points potential)")
            if top.activation_actions:
                actions.append(f"Action: {top.activation_actions[0]}")

        # Quick activations (<8 weeks)
        quick_activations = [
            ind for ind in highest_potential_activations
            if ind.estimated_weeks_to_activate <= 8
        ]

        if quick_activations:
            actions.append(f"⚡ {len(quick_activations)} quick activations possible (<8 weeks)")

        return actions
