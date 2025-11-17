"""
TYPE-082: Gap Analysis Matrix Intelligence

Purpose: Identify gaps across Academic, EC, Awards, and Narrative dimensions
with priority categorization and gap-closing action recommendations.

Framework: 4-Category Gap Analysis (Academics, ECs, Awards, Narrative)
- Gap Size = Target Score - Current Score
- Gap Priority = Gap Size × Dimension Weight × Urgency
- Categories: P0 (critical), P1 (high), P2 (medium), P3 (low)

Core Algorithm:
1. Compare current state vs ideal rubric benchmarks
2. Calculate gap sizes per dimension
3. Prioritize gaps by urgency and impact
4. Generate gap-closing actions
5. Estimate time/effort required

Intelligence Extraction: W001-W008 initial assessment sessions
(Jenny's systematic gap identification approach)

Created: 2025-11-14
Version: v2.0 Python Migration
Fidelity: 95% (from TypeScript TYPE-082)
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

class GapCategory(str, Enum):
    """The 4 gap categories"""
    ACADEMIC = "academic"
    EC = "ec"
    AWARDS = "awards"
    NARRATIVE = "narrative"


class GapPriority(str, Enum):
    """Gap priority levels"""
    P0 = "P0"  # Critical - immediate action required
    P1 = "P1"  # High - important, near-term
    P2 = "P2"  # Medium - important, mid-term
    P3 = "P3"  # Low - nice to have


@dataclass
class Gap:
    """Individual gap identified"""
    category: GapCategory
    gap_title: str
    current_state: str
    target_state: str
    gap_size: float  # 0-10
    priority: GapPriority
    closing_actions: List[str]
    estimated_weeks: int
    impact_on_ivyscore: float  # Points boost if closed


@dataclass
class GapAnalysisResult:
    """Complete gap analysis result"""
    student_id: str
    total_gaps: int
    p0_gaps: List[Gap]
    p1_gaps: List[Gap]
    p2_gaps: List[Gap]
    overall_gap_score: float  # 0-100 (lower = more gaps)
    quick_wins: List[Gap]  # High impact, low effort
    long_term_gaps: List[Gap]  # High impact, high effort
    next_actions: List[str]


# ============================================================================
# TYPE-082: GAP ANALYSIS MATRIX INTELLIGENCE
# ============================================================================

class TYPE082_GapAnalysisMatrix(BaseIntelligenceType):
    """
    Gap Analysis Matrix Intelligence Type

    Identifies gaps across Academic, EC, Awards, Narrative dimensions with
    priority categorization and actionable recommendations.

    Gap Calculation:
    - Gap Size = Target State - Current State (0-10 scale)
    - Gap Priority = Gap Size × Dimension Weight × Urgency Factor
    - Priority Levels: P0 (critical), P1 (high), P2 (medium), P3 (low)

    Ideal Benchmarks (for top-tier colleges):
    - Academic: GPA 3.9+, 8+ AP courses, 1500+ SAT
    - EC: 5+ activities, 2+ leadership roles, 3+ years depth
    - Awards: 1+ national, 3+ regional, 5+ school
    - Narrative: 9/10 identity clarity, 8/10 coherence, 9/10 authenticity
    """

    # Ideal benchmarks for top-tier college competitiveness
    IDEAL_BENCHMARKS = {
        "academic": {
            "gpa": 3.9,
            "ap_courses": 8,
            "test_score_sat": 1500,
            "test_score_act": 34,
        },
        "ec": {
            "activities": 5,
            "leadership_roles": 2,
            "depth_years": 3,
        },
        "awards": {
            "national": 1,
            "regional": 3,
            "school": 5,
        },
        "narrative": {
            "identity_clarity": 9.0,
            "story_coherence": 8.0,
            "authenticity": 9.0,
        },
    }

    def __init__(self):
        metadata = IntelligenceTypeMetadata(
            type_id="TYPE-082",
            name="Gap Analysis Matrix",
            category=IntelligenceCategory.ASSESSMENT,
            description="Identifies gaps across Academic, EC, Awards, Narrative dimensions with priority categorization",
            fidelity=0.95,
            source_sessions=["W001", "W002", "W003", "W004", "W005", "W006", "W007", "W008"]
        )
        super().__init__(metadata)
        self.logger = logging.getLogger(f"intelligence.types.{self.metadata.type_id.lower()}")

    async def execute(self, input: IntelligenceInput) -> IntelligenceOutput:
        """
        Execute gap analysis

        Args:
            input: IntelligenceInput with student_id, query, facts, context

        Returns:
            IntelligenceOutput with gap analysis results
        """
        self.logger.info(f"[TYPE-082] Analyzing gaps for student {input.student_id}")

        # Identify gaps across all categories
        academic_gaps = self._identify_academic_gaps(input.facts)
        ec_gaps = self._identify_ec_gaps(input.facts)
        awards_gaps = self._identify_awards_gaps(input.facts)
        narrative_gaps = self._identify_narrative_gaps(input.facts)

        all_gaps = academic_gaps + ec_gaps + awards_gaps + narrative_gaps

        # Categorize by priority
        p0_gaps = [g for g in all_gaps if g.priority == GapPriority.P0]
        p1_gaps = [g for g in all_gaps if g.priority == GapPriority.P1]
        p2_gaps = [g for g in all_gaps if g.priority == GapPriority.P2]

        # Identify quick wins (high impact, <8 weeks)
        quick_wins = [g for g in all_gaps if g.impact_on_ivyscore >= 5 and g.estimated_weeks <= 8]

        # Identify long-term gaps (>20 weeks)
        long_term_gaps = [g for g in all_gaps if g.estimated_weeks > 20]

        # Calculate overall gap score (0-100, lower = more gaps)
        total_gap_size = sum(g.gap_size for g in all_gaps)
        overall_gap_score = max(0, 100 - (total_gap_size * 2))

        # Generate next actions
        next_actions = self._generate_next_actions(p0_gaps, quick_wins)

        result = GapAnalysisResult(
            student_id=input.student_id,
            total_gaps=len(all_gaps),
            p0_gaps=p0_gaps,
            p1_gaps=p1_gaps,
            p2_gaps=p2_gaps,
            overall_gap_score=overall_gap_score,
            quick_wins=quick_wins,
            long_term_gaps=long_term_gaps,
            next_actions=next_actions,
        )

        self.logger.info(
            f"[TYPE-082] Gap analysis complete: {len(all_gaps)} total gaps "
            f"(P0: {len(p0_gaps)}, P1: {len(p1_gaps)}, P2: {len(p2_gaps)}, "
            f"Quick wins: {len(quick_wins)})"
        )

        return IntelligenceOutput(
            confidence=0.85,
            insights=[
                f"Total gaps identified: {len(all_gaps)}",
                f"Critical gaps (P0): {len(p0_gaps)}",
                f"Quick wins available: {len(quick_wins)} (high impact, <8 weeks)",
                f"Overall gap score: {overall_gap_score:.0f}/100",
            ],
            recommendations=next_actions,
            metadata={
                "type_id": "TYPE-082",
                "total_gaps": len(all_gaps),
                "gaps": [self._gap_to_dict(g) for g in all_gaps],
                "p0_gaps": [self._gap_to_dict(g) for g in p0_gaps],
                "p1_gaps": [self._gap_to_dict(g) for g in p1_gaps],
                "p2_gaps": [self._gap_to_dict(g) for g in p2_gaps],
                "quick_wins": [self._gap_to_dict(g) for g in quick_wins],
                "overall_gap_score": overall_gap_score,
                "result": result,
            }
        )

    # =========================================================================
    # HELPER METHODS
    # =========================================================================

    def _gap_to_dict(self, gap: Gap) -> Dict[str, Any]:
        """Convert Gap object to dictionary for API consumption"""
        return {
            "category": gap.category.value,
            "gap_title": gap.gap_title,
            "priority": gap.priority.value,
            "current_state": gap.current_state,
            "target_state": gap.target_state,
            "gap_size": gap.gap_size,
            "impact_on_ivyscore": gap.impact_on_ivyscore,
            "estimated_weeks": gap.estimated_weeks,
            "closing_actions": gap.closing_actions,
        }

    # =========================================================================
    # GAP IDENTIFICATION BY CATEGORY
    # =========================================================================

    def _identify_academic_gaps(self, facts: Dict[str, Any]) -> List[Gap]:
        """Identify academic gaps (GPA, rigor, test scores)"""
        gaps = []

        # GPA gap
        gpa_value = facts.get("gpa_unweighted") or facts.get("gpa_weighted") or facts.get("gpa")
        if gpa_value:
            try:
                gpa = float(gpa_value)
                target_gpa = self.IDEAL_BENCHMARKS["academic"]["gpa"]
                if gpa < target_gpa:
                    gap_size = (target_gpa - gpa) * 10  # Scale to 0-10
                    gaps.append(Gap(
                        category=GapCategory.ACADEMIC,
                        gap_title="GPA below target",
                        current_state=f"GPA: {gpa:.2f}",
                        target_state=f"GPA: {target_gpa}+",
                        gap_size=gap_size,
                        priority=GapPriority.P0 if gap_size > 3 else GapPriority.P1,
                        closing_actions=[
                            "Focus on core subjects",
                            "Seek tutoring if needed",
                            "Maintain upward trend",
                        ],
                        estimated_weeks=52,
                        impact_on_ivyscore=8.0,
                    ))
            except (ValueError, TypeError):
                pass
        else:
            # No GPA data - critical gap
            gaps.append(Gap(
                category=GapCategory.ACADEMIC,
                gap_title="GPA not provided",
                current_state="No GPA data",
                target_state="GPA: 3.9+",
                gap_size=10.0,
                priority=GapPriority.P0,
                closing_actions=["Provide current GPA"],
                estimated_weeks=0,
                impact_on_ivyscore=0.0,
            ))

        # AP/rigor gap
        ap_count = sum(1 for key in facts.keys() if "ap" in key.lower() or "honors" in key.lower())
        target_ap = self.IDEAL_BENCHMARKS["academic"]["ap_courses"]
        if ap_count < 5:
            gaps.append(Gap(
                category=GapCategory.ACADEMIC,
                gap_title="Limited course rigor",
                current_state=f"{ap_count} AP courses",
                target_state=f"{target_ap}+ AP courses",
                gap_size=6.0,
                priority=GapPriority.P1,
                closing_actions=[
                    "Enroll in AP courses next year",
                    "Consider dual enrollment",
                    "Take summer courses",
                ],
                estimated_weeks=40,
                impact_on_ivyscore=6.0,
            ))

        # Test scores gap
        sat_score = facts.get("sat_score") or facts.get("sat_total")
        act_score = facts.get("act_score") or facts.get("act_composite")
        if not sat_score and not act_score:
            gaps.append(Gap(
                category=GapCategory.ACADEMIC,
                gap_title="No standardized test scores",
                current_state="No SAT/ACT scores",
                target_state="SAT 1500+ or ACT 34+",
                gap_size=5.0,
                priority=GapPriority.P1,
                closing_actions=[
                    "Register for SAT/ACT",
                    "Complete practice tests",
                    "Consider test prep",
                ],
                estimated_weeks=12,
                impact_on_ivyscore=5.0,
            ))

        return gaps

    def _identify_ec_gaps(self, facts: Dict[str, Any]) -> List[Gap]:
        """Identify extracurricular gaps (activities, leadership, depth)"""
        gaps = []

        # Count activities
        activity_count = sum(
            1 for key in facts.keys()
            if any(term in key.lower() for term in ["activity", "club", "sport", "extracurricular"])
        )

        target_activities = self.IDEAL_BENCHMARKS["ec"]["activities"]
        if activity_count < 3:
            gaps.append(Gap(
                category=GapCategory.EC,
                gap_title="Insufficient extracurricular activities",
                current_state=f"{activity_count} activities",
                target_state=f"{target_activities}+ activities with depth",
                gap_size=7.0,
                priority=GapPriority.P0,
                closing_actions=[
                    "Join 2-3 aligned clubs",
                    "Seek leadership roles",
                    "Build consistent involvement",
                ],
                estimated_weeks=24,
                impact_on_ivyscore=7.0,
            ))

        # Count leadership roles
        leadership_count = sum(
            1 for key, value in facts.items()
            if any(term in str(value).lower() for term in ["president", "captain", "founder", "leader"])
        )

        target_leadership = self.IDEAL_BENCHMARKS["ec"]["leadership_roles"]
        if leadership_count == 0:
            gaps.append(Gap(
                category=GapCategory.EC,
                gap_title="No leadership positions",
                current_state="0 leadership roles",
                target_state=f"{target_leadership}+ leadership roles",
                gap_size=8.0,
                priority=GapPriority.P0,
                closing_actions=[
                    "Run for club leadership",
                    "Found new initiative",
                    "Take captain role in sport/activity",
                ],
                estimated_weeks=16,
                impact_on_ivyscore=8.0,
            ))

        return gaps

    def _identify_awards_gaps(self, facts: Dict[str, Any]) -> List[Gap]:
        """Identify awards/recognition gaps"""
        gaps = []

        # Count awards
        award_count = sum(
            1 for key, value in facts.items()
            if any(term in str(value).lower() for term in ["award", "competition", "winner", "finalist"])
        )

        if award_count < 2:
            gaps.append(Gap(
                category=GapCategory.AWARDS,
                gap_title="Limited recognition/awards",
                current_state=f"{award_count} awards",
                target_state="3+ awards (at least 1 regional+)",
                gap_size=8.0,
                priority=GapPriority.P1,
                closing_actions=[
                    "Apply to NCWIT, Scholastic, etc.",
                    "Enter subject competitions",
                    "Submit to science fairs",
                ],
                estimated_weeks=12,
                impact_on_ivyscore=9.0,
            ))

        return gaps

    def _identify_narrative_gaps(self, facts: Dict[str, Any]) -> List[Gap]:
        """Identify narrative/identity gaps"""
        gaps = []

        # Count narrative facts
        narrative_count = sum(
            1 for key in facts.keys()
            if any(term in key.lower() for term in ["identity", "passion", "narrative", "story", "interest"])
        )

        if narrative_count < 2:
            gaps.append(Gap(
                category=GapCategory.NARRATIVE,
                gap_title="Identity/narrative unclear",
                current_state="Limited self-awareness",
                target_state="Clear identity thread + authentic voice",
                gap_size=7.0,
                priority=GapPriority.P1,
                closing_actions=[
                    "Complete discovery phase",
                    "Define identity keywords",
                    "Craft narrative thread",
                ],
                estimated_weeks=8,
                impact_on_ivyscore=7.0,
            ))

        return gaps

    # =========================================================================
    # NEXT ACTIONS GENERATION
    # =========================================================================

    def _generate_next_actions(self, p0_gaps: List[Gap], quick_wins: List[Gap]) -> List[str]:
        """Generate prioritized next actions based on gaps"""
        actions = []

        if p0_gaps:
            actions.append(f"🎯 Address {len(p0_gaps)} critical gaps (P0) immediately")
            if p0_gaps[0].closing_actions:
                actions.append(f"Start: {p0_gaps[0].gap_title} → {p0_gaps[0].closing_actions[0]}")

        if quick_wins:
            actions.append(f"⚡ {len(quick_wins)} quick wins available (high impact, <8 weeks)")
            if quick_wins[0].closing_actions:
                actions.append(f"Quick win: {quick_wins[0].gap_title} → {quick_wins[0].closing_actions[0]}")

        return actions
