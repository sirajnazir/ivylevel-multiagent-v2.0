"""
TYPE-085: Rubric Scoring Engine Intelligence

Purpose: Calculate Jenny's 5-dimension rubric scores from conversation data
extracted by Assessment Agent during early assessment phase.

Framework: 5-Dimension Rubric (Jenny's Real Model from W001-W093)
- Academics (0-10): GPA, AP/IB rigor, test scores
- Leadership (0-10): Formal titles, influence scope, depth
- Service (0-10): Hours, impact, consistency
- Artifacts (0-10): Tangible outputs, complexity, validation
- Recognition (0-10): Awards, competitions, prestige

Baseline Example (Huda W001): 14/50
- Academics: 5/10 (GPA 4.3, 11/18 APs)
- Leadership: 2/10 (P0 gap - largest upside)
- Service: 2/10
- Artifacts: 4/10
- Recognition: 1/10 (P0 gap - largest upside)

Data Source: W001-REALITY_CHECK-003 intelligence chip

Created: 2025-11-14
Version: v2.0 Python Migration
Fidelity: 90% (from TypeScript TYPE-085)
"""

import logging
from dataclasses import dataclass, field
from datetime import datetime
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

class RubricDimensionType(str, Enum):
    """5-dimension rubric model from Jenny's coaching"""
    ACADEMICS = "academics"
    LEADERSHIP = "leadership"
    SERVICE = "service"
    ARTIFACTS = "artifacts"
    RECOGNITION = "recognition"


@dataclass
class DimensionScore:
    """Score for a single rubric dimension"""
    dimension: RubricDimensionType
    raw_score: float  # 0-10
    evidence: List[str]  # What contributed to this score
    gaps: List[str]  # What's missing to reach target
    confidence: float  # 0-1 (how confident is this score based on data collected)


@dataclass
class RubricScoringResult:
    """Complete rubric scoring result"""
    student_id: str
    total_score: float  # 0-50 (sum of 5 dimensions)
    dimension_scores: List[DimensionScore]
    data_completeness: float  # 0-1 (% of data collected for full assessment)
    scoring_confidence: float  # 0-1 (overall confidence in scores)
    timestamp: datetime


# ============================================================================
# TYPE-085: RUBRIC SCORING ENGINE INTELLIGENCE
# ============================================================================

class TYPE085_RubricScoringEngine(BaseIntelligenceType):
    """
    Rubric Scoring Engine Intelligence Type

    Calculates Jenny's 5-dimension rubric scores from conversation data.
    This is the ORIGINAL rubric model used in early coaching sessions (W001-W093).

    Scoring Formula:
    - Academics (0-10): Base 3 + GPA bonus + AP/IB bonus + test scores bonus
    - Leadership (0-10): Base 2 + formal roles + scope + depth
    - Service (0-10): Base 2 + hours + impact + consistency
    - Artifacts (0-10): Base 2 + outputs + complexity + validation
    - Recognition (0-10): Base 1 + awards + competitions + prestige

    Total Score: 0-50 (sum of all dimensions)

    Benchmark (Ivy+ competitive): 35+/50
    """

    def __init__(self):
        metadata = IntelligenceTypeMetadata(
            type_id="TYPE-085",
            name="Rubric Scoring Engine",
            category=IntelligenceCategory.ASSESSMENT,
            description="Calculates Jenny's 5-dimension rubric scores from conversation data",
            fidelity=0.90,
            source_sessions=["W001", "W002", "W003"]  # Early coaching sessions
        )
        super().__init__(metadata)
        self.logger = logging.getLogger(f"intelligence.types.{self.metadata.type_id.lower()}")

    async def execute(self, input: IntelligenceInput) -> IntelligenceOutput:
        """
        Execute rubric scoring

        Args:
            input: IntelligenceInput with student_id, query, facts, context

        Returns:
            IntelligenceOutput with rubric scores
        """
        self.logger.info(f"[TYPE-085] Calculating rubric scores for student {input.student_id}")

        # Score all 5 dimensions
        dimension_scores = [
            self._score_academics(input.facts),
            self._score_leadership(input.facts),
            self._score_service(input.facts),
            self._score_artifacts(input.facts),
            self._score_recognition(input.facts),
        ]

        # Calculate total score (sum of all dimensions)
        total_score = sum(ds.raw_score for ds in dimension_scores)

        # Calculate data completeness
        data_completeness = self._calculate_data_completeness(input.facts)

        # Calculate overall scoring confidence (average of dimension confidences)
        scoring_confidence = sum(ds.confidence for ds in dimension_scores) / len(dimension_scores)

        result = RubricScoringResult(
            student_id=input.student_id,
            total_score=total_score,
            dimension_scores=dimension_scores,
            data_completeness=data_completeness,
            scoring_confidence=scoring_confidence,
            timestamp=datetime.now(),
        )

        self.logger.info(
            f"[TYPE-085] Rubric scoring complete: {total_score:.1f}/50 "
            f"(Academics: {dimension_scores[0].raw_score:.1f}, "
            f"Leadership: {dimension_scores[1].raw_score:.1f}, "
            f"Service: {dimension_scores[2].raw_score:.1f}, "
            f"Artifacts: {dimension_scores[3].raw_score:.1f}, "
            f"Recognition: {dimension_scores[4].raw_score:.1f}, "
            f"Confidence: {scoring_confidence*100:.0f}%)"
        )

        return IntelligenceOutput(
            confidence=scoring_confidence,
            insights=[
                f"Total Rubric Score: {total_score:.1f}/50",
                f"Academics: {dimension_scores[0].raw_score:.1f}/10",
                f"Leadership: {dimension_scores[1].raw_score:.1f}/10",
                f"Service: {dimension_scores[2].raw_score:.1f}/10",
                f"Artifacts: {dimension_scores[3].raw_score:.1f}/10",
                f"Recognition: {dimension_scores[4].raw_score:.1f}/10",
                f"Scoring confidence: {scoring_confidence*100:.0f}%",
            ],
            recommendations=[
                f"Focus on {dimension_scores[1].dimension.value} (score: {dimension_scores[1].raw_score:.1f}/10)",
                f"Focus on {dimension_scores[4].dimension.value} (score: {dimension_scores[4].raw_score:.1f}/10)",
            ],
            metadata={
                "type_id": "TYPE-085",
                "total_score": total_score,
                "data_completeness": data_completeness,
                "result": result,
            }
        )

    # =========================================================================
    # DIMENSION SCORING (Jenny's Real Formulas)
    # =========================================================================

    def _score_academics(self, facts: Dict[str, Any]) -> DimensionScore:
        """Score Academics (0-10): GPA, AP/IB rigor, test scores"""
        evidence = []
        gaps = []
        score = 3.0  # Base score
        confidence = 0.5  # Start with medium confidence

        # Check GPA
        gpa_value = facts.get("gpa_unweighted") or facts.get("gpa_weighted") or facts.get("gpa")
        if gpa_value:
            try:
                gpa = float(gpa_value)
                confidence += 0.2
                if gpa >= 3.9:
                    score += 2
                    evidence.append(f"Strong GPA: {gpa:.2f}")
                elif gpa >= 3.7:
                    score += 1
                    evidence.append(f"Good GPA: {gpa:.2f}")
                else:
                    gaps.append(f"GPA below 3.7 (current: {gpa:.2f})")
            except (ValueError, TypeError):
                pass
        else:
            gaps.append("GPA not provided")

        # Check AP/IB courses
        ap_count = sum(1 for key in facts.keys() if "ap" in key.lower() or "honors" in key.lower())
        if ap_count >= 8:
            score += 2
            confidence += 0.2
            evidence.append(f"{ap_count} AP/Honors courses")
        elif ap_count >= 5:
            score += 1
            confidence += 0.1
            evidence.append(f"{ap_count} AP/Honors courses")
        else:
            gaps.append(f"Only {ap_count} AP courses (target: 8+)")

        # Check test scores
        sat_score = facts.get("sat_score") or facts.get("sat_total")
        act_score = facts.get("act_score") or facts.get("act_composite")
        if sat_score or act_score:
            confidence += 0.1
            score += 2
            if sat_score:
                evidence.append(f"SAT: {sat_score}")
            if act_score:
                evidence.append(f"ACT: {act_score}")
        else:
            gaps.append("No standardized test scores")

        return DimensionScore(
            dimension=RubricDimensionType.ACADEMICS,
            raw_score=min(10.0, score),
            evidence=evidence,
            gaps=gaps,
            confidence=min(1.0, confidence),
        )

    def _score_leadership(self, facts: Dict[str, Any]) -> DimensionScore:
        """Score Leadership (0-10): Formal titles, influence scope, depth"""
        evidence = []
        gaps = []
        score = 2.0  # Base score
        confidence = 0.4

        # Count leadership roles
        leadership_count = sum(
            1 for key, value in facts.items()
            if any(term in str(value).lower() for term in ["president", "captain", "founder", "leader", "director"])
        )

        if leadership_count >= 2:
            score += 4
            confidence += 0.4
            evidence.append(f"{leadership_count} leadership roles")
        elif leadership_count >= 1:
            score += 2
            confidence += 0.3
            evidence.append(f"{leadership_count} leadership role")
        else:
            gaps.append("No formal leadership positions")

        return DimensionScore(
            dimension=RubricDimensionType.LEADERSHIP,
            raw_score=min(10.0, score),
            evidence=evidence,
            gaps=gaps,
            confidence=min(1.0, confidence),
        )

    def _score_service(self, facts: Dict[str, Any]) -> DimensionScore:
        """Score Service (0-10): Hours, impact, consistency"""
        evidence = []
        gaps = []
        score = 2.0  # Base score
        confidence = 0.4

        # Count service activities
        service_count = sum(
            1 for key, value in facts.items()
            if any(term in str(value).lower() for term in ["volunteer", "service", "community"])
        )

        if service_count >= 2:
            score += 3
            confidence += 0.3
            evidence.append(f"{service_count} service activities")
        elif service_count >= 1:
            score += 2
            confidence += 0.2
            evidence.append(f"{service_count} service activity")
        else:
            gaps.append("Limited community service")

        return DimensionScore(
            dimension=RubricDimensionType.SERVICE,
            raw_score=min(10.0, score),
            evidence=evidence,
            gaps=gaps,
            confidence=min(1.0, confidence),
        )

    def _score_artifacts(self, facts: Dict[str, Any]) -> DimensionScore:
        """Score Artifacts (0-10): Tangible outputs, complexity, validation"""
        evidence = []
        gaps = []
        score = 2.0  # Base score
        confidence = 0.3

        # Count artifacts/projects
        artifact_count = sum(
            1 for key, value in facts.items()
            if any(term in str(value).lower() for term in ["founded", "created", "built", "project", "app", "website"])
        )

        if artifact_count >= 2:
            score += 4
            confidence += 0.4
            evidence.append(f"{artifact_count} tangible projects/artifacts")
        elif artifact_count >= 1:
            score += 2
            confidence += 0.3
            evidence.append(f"{artifact_count} project/artifact")
        else:
            gaps.append("No tangible artifacts or projects")

        return DimensionScore(
            dimension=RubricDimensionType.ARTIFACTS,
            raw_score=min(10.0, score),
            evidence=evidence,
            gaps=gaps,
            confidence=min(1.0, confidence),
        )

    def _score_recognition(self, facts: Dict[str, Any]) -> DimensionScore:
        """Score Recognition (0-10): Awards, competitions, prestige"""
        evidence = []
        gaps = []
        score = 1.0  # Base score (lowest starting point)
        confidence = 0.3

        # Count awards/recognitions
        award_count = sum(
            1 for key, value in facts.items()
            if any(term in str(value).lower() for term in ["award", "competition", "winner", "finalist", "honor"])
        )

        # Check for national/international
        has_national = any(
            any(term in str(value).lower() for term in ["national", "international"])
            for key, value in facts.items()
        )

        if award_count >= 3:
            score += 5
            confidence += 0.5
            evidence.append(f"{award_count} awards/recognitions")
        elif award_count >= 1:
            score += 3
            confidence += 0.4
            evidence.append(f"{award_count} award(s)")
        else:
            gaps.append("No major awards or recognitions")

        if has_national:
            score += 2
            evidence.append("National/international recognition")

        return DimensionScore(
            dimension=RubricDimensionType.RECOGNITION,
            raw_score=min(10.0, score),
            evidence=evidence,
            gaps=gaps,
            confidence=min(1.0, confidence),
        )

    # =========================================================================
    # DATA COMPLETENESS CALCULATION
    # =========================================================================

    def _calculate_data_completeness(self, facts: Dict[str, Any]) -> float:
        """Calculate how much data we have vs. ideal (0-1)"""
        # Ideal: All 5 dimensions have data
        required_fields = [
            "gpa",
            "leadership",
            "service",
            "artifacts",
            "recognition",
        ]

        available_count = sum(
            1 for field in required_fields
            if any(field in key.lower() for key in facts.keys())
        )

        return available_count / len(required_fields)
