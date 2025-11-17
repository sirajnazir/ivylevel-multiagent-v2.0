"""
TYPE-081: IvyScore Calculation Intelligence

Purpose: Calculate comprehensive competitiveness score across 9 dimensions
using Jenny's rubric framework with weighted scoring.

Framework: 9-Dimension Rubric (0-10 scale per dimension)
- Academics (weight: 1.5) - GPA, rigor, test scores
- Extracurriculars (weight: 1.2) - Depth, leadership, impact
- Recognition (weight: 1.3) - Awards, competitions, honors
- Leadership (weight: 1.1) - Roles, influence, responsibility
- Community Service (weight: 0.9) - Service hours, impact, consistency
- Personal Initiative (weight: 1.0) - Self-directed projects, entrepreneurship
- Passion/Narrative (weight: 1.4) - Story coherence, authenticity
- Recommendations (weight: 0.8) - Teacher/counselor quality
- Essays (weight: 1.3) - Writing quality, vulnerability, insight

Core Algorithm:
1. Score each of 9 dimensions (0-10 scale)
2. Apply dimension weights
3. Calculate weighted IvyScore (0-100)
4. Determine competitiveness tier (Elite/Strong/Competitive/Developing)
5. Identify score drivers (top strengths) and detractors (gaps)

Intelligence Extraction: W001-W008 initial assessment sessions
(Jenny's systematic rubric evaluation approach)

Created: 2025-11-14
Version: v2.0 Python Migration
Fidelity: 95% (from TypeScript TYPE-081)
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

class RubricDimension(str, Enum):
    """The 9 dimensions of the IvyLevel rubric"""
    ACADEMICS = "academics"
    EXTRACURRICULARS = "extracurriculars"
    RECOGNITION = "recognition"
    LEADERSHIP = "leadership"
    COMMUNITY_SERVICE = "community_service"
    PERSONAL_INITIATIVE = "personal_initiative"
    PASSION_NARRATIVE = "passion_narrative"
    RECOMMENDATIONS = "recommendations"
    ESSAYS = "essays"


class CompetitivenessTier(str, Enum):
    """Competitiveness tier based on IvyScore"""
    ELITE = "Elite"                    # 85+ (Top 1-5%, HYPSM competitive)
    STRONG = "Strong"                  # 75-84 (Top 10-15%, T20 competitive)
    COMPETITIVE = "Competitive"        # 60-74 (Top 30-40%, T50 competitive)
    DEVELOPING = "Developing"          # <60 (needs work)


@dataclass
class DimensionScore:
    """Score for a single rubric dimension"""
    dimension: RubricDimension
    raw_score: float  # 0-10
    weight: float
    weighted_score: float  # raw_score × weight
    percentile: Optional[float] = None  # 0-100 (vs peer group)
    evidence: List[str] = field(default_factory=list)  # What contributed to this score
    gaps: List[str] = field(default_factory=list)  # What's missing


@dataclass
class IvyScoreCalculationResult:
    """Complete IvyScore calculation result"""
    student_id: str
    ivy_score: float  # 0-100 weighted score
    competitiveness_tier: CompetitivenessTier
    dimension_scores: List[DimensionScore]
    top_strengths: List[Dict[str, Any]]  # [{"dimension": str, "score": float, "rationale": str}]
    critical_gaps: List[Dict[str, Any]]  # [{"dimension": str, "score": float, "gap": str}]
    peer_comparison: Dict[str, str]  # {"vs_ivy_admits": str, "vs_grade_level": str}
    score_trajectory: Dict[str, float]  # {"current": float, "potential_max": float, "growth_opportunity": float}
    next_actions: List[str]


# ============================================================================
# TYPE-081: IVYSCORE CALCULATION INTELLIGENCE
# ============================================================================

class TYPE081_IvyScoreCalculation(BaseIntelligenceType):
    """
    IvyScore Calculation Intelligence Type

    Calculates comprehensive competitiveness score across 9 dimensions using
    weighted rubric framework. This is the CROWN JEWEL of the assessment system.

    Dimension Weights (sum to ~10.5 for normalization):
    - Academics: 1.5 (most important)
    - Extracurriculars: 1.2
    - Recognition: 1.3
    - Leadership: 1.1
    - Community Service: 0.9
    - Personal Initiative: 1.0
    - Passion/Narrative: 1.4 (critical for story)
    - Recommendations: 0.8
    - Essays: 1.3

    Competitiveness Tiers:
    - Elite (85+): Top 1-5% (HYPSM competitive)
    - Strong (75-84): Top 10-15% (T20 competitive)
    - Competitive (60-74): Top 30-40% (T50 competitive)
    - Developing (<60): Needs work
    """

    # Dimension weights (sum to ~10.5 for normalization)
    DIMENSION_WEIGHTS: Dict[RubricDimension, float] = {
        RubricDimension.ACADEMICS: 1.5,
        RubricDimension.EXTRACURRICULARS: 1.2,
        RubricDimension.RECOGNITION: 1.3,
        RubricDimension.LEADERSHIP: 1.1,
        RubricDimension.COMMUNITY_SERVICE: 0.9,
        RubricDimension.PERSONAL_INITIATIVE: 1.0,
        RubricDimension.PASSION_NARRATIVE: 1.4,
        RubricDimension.RECOMMENDATIONS: 0.8,
        RubricDimension.ESSAYS: 1.3,
    }

    # Competitiveness tier thresholds
    TIER_THRESHOLDS = {
        CompetitivenessTier.ELITE: 85,
        CompetitivenessTier.STRONG: 75,
        CompetitivenessTier.COMPETITIVE: 60,
        CompetitivenessTier.DEVELOPING: 0,
    }

    def __init__(self):
        metadata = IntelligenceTypeMetadata(
            type_id="TYPE-081",
            name="IvyScore Calculation",
            category=IntelligenceCategory.ASSESSMENT,
            description="Calculates comprehensive competitiveness score across 9 dimensions using weighted rubric framework",
            fidelity=0.95,
            source_sessions=["W001", "W002", "W003", "W004", "W005", "W006", "W007", "W008"]
        )
        super().__init__(metadata)
        self.logger = logging.getLogger(f"intelligence.types.{self.metadata.type_id.lower()}")

    async def execute(self, input: IntelligenceInput) -> IntelligenceOutput:
        """
        Execute IvyScore calculation

        Args:
            input: IntelligenceInput with student_id, query, facts, context

        Returns:
            IntelligenceOutput with IvyScore, tier, dimension scores, strengths, gaps
        """
        self.logger.info(f"[TYPE-081] Calculating IvyScore for student {input.student_id}")

        # Score all 9 dimensions
        dimension_scores = self._score_dimensions(input.facts)

        # Calculate weighted IvyScore
        ivy_score = self._calculate_ivy_score(dimension_scores)

        # Determine competitiveness tier
        competitiveness_tier = self._determine_competitiveness_tier(ivy_score)

        # Identify top strengths and critical gaps
        top_strengths = self._identify_top_strengths(dimension_scores)
        critical_gaps = self._identify_critical_gaps(dimension_scores)

        # Peer comparison (simplified - would use real data)
        peer_comparison = self._calculate_peer_comparison(ivy_score)

        # Score trajectory
        score_trajectory = self._calculate_score_trajectory(dimension_scores, ivy_score)

        # Generate next actions
        next_actions = self._generate_next_actions(critical_gaps, score_trajectory)

        result = IvyScoreCalculationResult(
            student_id=input.student_id,
            ivy_score=ivy_score,
            competitiveness_tier=competitiveness_tier,
            dimension_scores=dimension_scores,
            top_strengths=top_strengths,
            critical_gaps=critical_gaps,
            peer_comparison=peer_comparison,
            score_trajectory=score_trajectory,
            next_actions=next_actions,
        )

        self.logger.info(
            f"[TYPE-081] IvyScore calculated: {ivy_score:.1f}/100 "
            f"(Tier: {competitiveness_tier.value}, "
            f"Strengths: {len(top_strengths)}, "
            f"Gaps: {len(critical_gaps)})"
        )

        return IntelligenceOutput(
            confidence=0.95,
            insights=[
                f"IvyScore: {ivy_score:.1f}/100 ({competitiveness_tier.value})",
                f"Top strengths: {', '.join([s['dimension'] for s in top_strengths[:2]])}",
                f"Critical gaps: {', '.join([g['dimension'] for g in critical_gaps[:2]])}",
            ],
            recommendations=next_actions,
            metadata={
                "type_id": "TYPE-081",
                "ivy_score": ivy_score,
                "competitiveness_tier": competitiveness_tier.value,
                "dimension_scores": [
                    {
                        "dimension": ds.dimension.value,
                        "raw_score": ds.raw_score,
                        "weighted_score": ds.weighted_score,
                    }
                    for ds in dimension_scores
                ],
                "result": result,
            }
        )

    # =========================================================================
    # DIMENSION SCORING
    # =========================================================================

    def _score_dimensions(self, facts: Dict[str, Any]) -> List[DimensionScore]:
        """Score all 9 dimensions"""
        dimensions = [
            RubricDimension.ACADEMICS,
            RubricDimension.EXTRACURRICULARS,
            RubricDimension.RECOGNITION,
            RubricDimension.LEADERSHIP,
            RubricDimension.COMMUNITY_SERVICE,
            RubricDimension.PERSONAL_INITIATIVE,
            RubricDimension.PASSION_NARRATIVE,
            RubricDimension.RECOMMENDATIONS,
            RubricDimension.ESSAYS,
        ]

        return [self._score_dimension(dim, facts) for dim in dimensions]

    def _score_dimension(self, dimension: RubricDimension, facts: Dict[str, Any]) -> DimensionScore:
        """Score individual dimension"""
        evidence: List[str] = []
        gaps: List[str] = []

        # Default middle score
        raw_score = 5.0

        # Score based on dimension
        if dimension == RubricDimension.ACADEMICS:
            raw_score = self._score_academics(facts, evidence, gaps)
        elif dimension == RubricDimension.EXTRACURRICULARS:
            raw_score = self._score_extracurriculars(facts, evidence, gaps)
        elif dimension == RubricDimension.RECOGNITION:
            raw_score = self._score_recognition(facts, evidence, gaps)
        elif dimension == RubricDimension.LEADERSHIP:
            raw_score = self._score_leadership(facts, evidence, gaps)
        elif dimension == RubricDimension.COMMUNITY_SERVICE:
            raw_score = self._score_community_service(facts, evidence, gaps)
        elif dimension == RubricDimension.PERSONAL_INITIATIVE:
            raw_score = self._score_personal_initiative(facts, evidence, gaps)
        elif dimension == RubricDimension.PASSION_NARRATIVE:
            raw_score = self._score_passion_narrative(facts, evidence, gaps)
        elif dimension == RubricDimension.RECOMMENDATIONS:
            raw_score = self._score_recommendations(facts, evidence, gaps)
        elif dimension == RubricDimension.ESSAYS:
            raw_score = self._score_essays(facts, evidence, gaps)

        weight = self.DIMENSION_WEIGHTS[dimension]
        weighted_score = raw_score * weight

        return DimensionScore(
            dimension=dimension,
            raw_score=raw_score,
            weight=weight,
            weighted_score=weighted_score,
            evidence=evidence,
            gaps=gaps,
        )

    def _score_academics(self, facts: Dict[str, Any], evidence: List[str], gaps: List[str]) -> float:
        """Score Academics dimension (GPA, rigor, test scores)"""
        score = 5.0

        # Check for GPA
        gpa_value = facts.get("gpa_unweighted") or facts.get("gpa_weighted") or facts.get("gpa")
        if gpa_value:
            try:
                gpa = float(gpa_value)
                if gpa >= 3.9:
                    score += 2
                    evidence.append(f"Strong GPA: {gpa:.2f}")
                elif gpa >= 3.7:
                    score += 1
                    evidence.append(f"Good GPA: {gpa:.2f}")
                else:
                    gaps.append(f"GPA below 3.7 (current: {gpa:.2f})")
            except (ValueError, TypeError):
                gaps.append("GPA format unclear")
        else:
            gaps.append("GPA not provided")

        # Check for AP/IB courses
        ap_courses = facts.get("ap_courses") or facts.get("honors_courses") or facts.get("course_rigor")
        if ap_courses:
            score += 1
            evidence.append("Taking rigorous courses (AP/Honors)")
        else:
            gaps.append("No AP/Honors courses mentioned")

        # Check for test scores
        sat_score = facts.get("sat_score") or facts.get("sat_total")
        act_score = facts.get("act_score") or facts.get("act_composite")
        if sat_score or act_score:
            score += 1
            if sat_score:
                evidence.append(f"SAT: {sat_score}")
            if act_score:
                evidence.append(f"ACT: {act_score}")
        else:
            gaps.append("No standardized test scores")

        return min(10.0, max(0.0, score))

    def _score_extracurriculars(self, facts: Dict[str, Any], evidence: List[str], gaps: List[str]) -> float:
        """Score Extracurriculars dimension (depth, leadership, impact)"""
        score = 5.0

        # Count activities
        activities = []
        for key, value in facts.items():
            if any(term in key.lower() for term in ["activity", "club", "sport", "extracurricular"]):
                activities.append((key, value))

        activity_count = len(activities)

        if activity_count >= 5:
            score += 2
            evidence.append(f"{activity_count} activities (strong breadth)")
        elif activity_count >= 3:
            score += 1
            evidence.append(f"{activity_count} activities")
        else:
            gaps.append(f"Only {activity_count} activities (need 3-5)")

        # Check for depth/consistency
        deep_commitment = False
        for key, value in facts.items():
            value_str = str(value).lower()
            if any(term in value_str for term in ["years", "founded", "president", "captain"]):
                deep_commitment = True
                break

        if deep_commitment:
            score += 2
            evidence.append("Deep commitment in key activities")
        else:
            gaps.append("Lacks depth/leadership in activities")

        return min(10.0, max(0.0, score))

    def _score_recognition(self, facts: Dict[str, Any], evidence: List[str], gaps: List[str]) -> float:
        """Score Recognition dimension (awards, competitions, honors)"""
        score = 4.0  # Start lower - awards are harder

        # Count awards
        award_count = 0
        national_award = False

        for key, value in facts.items():
            value_str = str(value).lower()
            if any(term in value_str for term in ["award", "competition", "winner", "finalist", "honor"]):
                award_count += 1
                if any(term in value_str for term in ["national", "international"]):
                    national_award = True

        if award_count >= 3:
            score += 3
            evidence.append(f"{award_count} awards/recognitions")
        elif award_count >= 1:
            score += 2
            evidence.append(f"{award_count} awards")
        else:
            gaps.append("No major awards or recognitions")

        if national_award:
            score += 2
            evidence.append("National/international recognition")

        return min(10.0, max(0.0, score))

    def _score_leadership(self, facts: Dict[str, Any], evidence: List[str], gaps: List[str]) -> float:
        """Score Leadership dimension (roles, influence, responsibility)"""
        score = 5.0

        # Count leadership roles
        leadership_count = 0
        for key, value in facts.items():
            value_str = str(value).lower()
            if any(term in value_str for term in ["president", "captain", "founder", "leader", "director"]):
                leadership_count += 1

        if leadership_count >= 2:
            score += 2
            evidence.append(f"{leadership_count} leadership roles")
        elif leadership_count >= 1:
            score += 1
            evidence.append(f"{leadership_count} leadership role")
        else:
            gaps.append("No formal leadership positions")

        return min(10.0, max(0.0, score))

    def _score_community_service(self, facts: Dict[str, Any], evidence: List[str], gaps: List[str]) -> float:
        """Score Community Service dimension (hours, impact, consistency)"""
        score = 5.0

        # Count service activities
        service_count = 0
        for key, value in facts.items():
            value_str = str(value).lower()
            if any(term in value_str for term in ["volunteer", "service", "community"]):
                service_count += 1

        if service_count >= 2:
            score += 2
            evidence.append(f"{service_count} service activities")
        elif service_count >= 1:
            score += 1
            evidence.append(f"{service_count} service activity")
        else:
            gaps.append("Limited community service")

        return min(10.0, max(0.0, score))

    def _score_personal_initiative(self, facts: Dict[str, Any], evidence: List[str], gaps: List[str]) -> float:
        """Score Personal Initiative dimension (self-directed projects, entrepreneurship)"""
        score = 5.0

        # Count initiative facts
        initiative_count = 0
        for key, value in facts.items():
            value_str = str(value).lower()
            if any(term in value_str for term in ["founded", "created", "built", "started"]):
                initiative_count += 1

        if initiative_count >= 2:
            score += 3
            evidence.append("Strong personal initiative (founded/created projects)")
        elif initiative_count >= 1:
            score += 2
            evidence.append("Demonstrated personal initiative")
        else:
            gaps.append("No evidence of self-directed projects")

        return min(10.0, max(0.0, score))

    def _score_passion_narrative(self, facts: Dict[str, Any], evidence: List[str], gaps: List[str]) -> float:
        """Score Passion/Narrative dimension (story coherence, authenticity)"""
        score = 5.0

        # Count narrative facts
        narrative_count = 0
        for key, value in facts.items():
            if any(term in key.lower() for term in ["identity", "passion", "narrative", "story", "interest"]):
                narrative_count += 1

        if narrative_count >= 3:
            score += 2
            evidence.append("Clear identity and narrative thread")
        elif narrative_count >= 1:
            score += 1
            evidence.append("Some narrative elements present")
        else:
            gaps.append("Narrative/identity not yet defined")

        return min(10.0, max(0.0, score))

    def _score_recommendations(self, facts: Dict[str, Any], evidence: List[str], gaps: List[str]) -> float:
        """Score Recommendations dimension (teacher/counselor quality)"""
        # Placeholder - would need teacher relationship data
        score = 6.0
        evidence.append("Recommendations quality to be assessed")
        return score

    def _score_essays(self, facts: Dict[str, Any], evidence: List[str], gaps: List[str]) -> float:
        """Score Essays dimension (writing quality, vulnerability, insight)"""
        # Placeholder - would need essay drafts
        score = 6.0
        evidence.append("Essays quality to be assessed")
        return score

    # =========================================================================
    # SCORE CALCULATION & ANALYSIS
    # =========================================================================

    def _calculate_ivy_score(self, dimension_scores: List[DimensionScore]) -> float:
        """Calculate weighted IvyScore (0-100)"""
        total_weighted_score = sum(ds.weighted_score for ds in dimension_scores)
        max_possible_score = sum(10 * ds.weight for ds in dimension_scores)

        return (total_weighted_score / max_possible_score) * 100

    def _determine_competitiveness_tier(self, ivy_score: float) -> CompetitivenessTier:
        """Determine competitiveness tier based on IvyScore"""
        if ivy_score >= self.TIER_THRESHOLDS[CompetitivenessTier.ELITE]:
            return CompetitivenessTier.ELITE
        elif ivy_score >= self.TIER_THRESHOLDS[CompetitivenessTier.STRONG]:
            return CompetitivenessTier.STRONG
        elif ivy_score >= self.TIER_THRESHOLDS[CompetitivenessTier.COMPETITIVE]:
            return CompetitivenessTier.COMPETITIVE
        else:
            return CompetitivenessTier.DEVELOPING

    def _identify_top_strengths(self, dimension_scores: List[DimensionScore]) -> List[Dict[str, Any]]:
        """Identify top strengths (dimensions with score >= 7)"""
        strengths = [
            {
                "dimension": ds.dimension.value,
                "score": ds.raw_score,
                "rationale": "; ".join(ds.evidence) if ds.evidence else "Strong performance",
            }
            for ds in dimension_scores
            if ds.raw_score >= 7.0
        ]

        # Sort by score descending, take top 3
        strengths.sort(key=lambda x: x["score"], reverse=True)
        return strengths[:3]

    def _identify_critical_gaps(self, dimension_scores: List[DimensionScore]) -> List[Dict[str, Any]]:
        """Identify critical gaps (dimensions with score < 6)"""
        gaps = [
            {
                "dimension": ds.dimension.value,
                "score": ds.raw_score,
                "gap": "; ".join(ds.gaps) if ds.gaps else "Needs improvement",
            }
            for ds in dimension_scores
            if ds.raw_score < 6.0
        ]

        # Sort by score ascending (worst first)
        gaps.sort(key=lambda x: x["score"])
        return gaps

    def _calculate_peer_comparison(self, ivy_score: float) -> Dict[str, str]:
        """Calculate peer comparison (simplified - would use real admission data)"""
        vs_ivy_admits = "Below average"
        vs_grade_level = "Average"

        if ivy_score >= 85:
            vs_ivy_admits = "Competitive"
            vs_grade_level = "Top 5%"
        elif ivy_score >= 75:
            vs_ivy_admits = "Reach but possible"
            vs_grade_level = "Top 15%"

        return {
            "vs_ivy_admits": vs_ivy_admits,
            "vs_grade_level": vs_grade_level,
        }

    def _calculate_score_trajectory(
        self,
        dimension_scores: List[DimensionScore],
        current_score: float
    ) -> Dict[str, float]:
        """Calculate score trajectory (current vs potential max)"""
        # Calculate potential if all dimensions at 8+ (realistic max)
        potential_scores = [
            DimensionScore(
                dimension=ds.dimension,
                raw_score=max(ds.raw_score, 8.0),
                weight=ds.weight,
                weighted_score=max(ds.raw_score, 8.0) * ds.weight,
                evidence=ds.evidence,
                gaps=ds.gaps,
            )
            for ds in dimension_scores
        ]

        potential_max = self._calculate_ivy_score(potential_scores)
        growth_opportunity = potential_max - current_score

        return {
            "current": current_score,
            "potential_max": potential_max,
            "growth_opportunity": growth_opportunity,
        }

    def _generate_next_actions(
        self,
        critical_gaps: List[Dict[str, Any]],
        score_trajectory: Dict[str, float]
    ) -> List[str]:
        """Generate next actions based on gaps and trajectory"""
        actions = []

        if critical_gaps:
            actions.append(f"🎯 PRIORITY: Address {len(critical_gaps)} critical gaps to boost IvyScore")
            top_gap = critical_gaps[0]
            actions.append(f"Start with {top_gap['dimension']}: {top_gap['gap']}")

        growth_opportunity = score_trajectory.get("growth_opportunity", 0)
        if growth_opportunity >= 10:
            actions.append(
                f"📈 Growth potential: +{growth_opportunity:.0f} points possible → "
                f"target {score_trajectory['potential_max']:.0f}"
            )

        return actions
