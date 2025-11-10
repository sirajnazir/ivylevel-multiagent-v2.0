"""TYPE-086: Gap Priority Analyzer

Analyzes which gaps to address in what order based on:
- Impact: How much does this gap hurt admission chances?
- Urgency: How soon must this be addressed?
- Closability: Can this gap be closed given remaining time?
- Dependencies: Does this gap block other improvements?
- Resource availability: Does student have resources to close this gap?

Outputs a prioritized action plan with P0/P1/P2 classifications.
"""

from typing import Dict, Any, List, Tuple
from backend.intelligence.types.base import BaseIntelligenceType
import time
from backend.utils.logger import intelligence_logger
from datetime import datetime, timedelta

class GapPriorityAnalyzer(BaseIntelligenceType):
    """TYPE-086: Gap Priority Analyzer"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-086",
            name="Gap Priority Analyzer",
            description="Prioritizes gaps with P0/P1/P2 classifications and action plans"
        )

        # Gap impact weights (how much each dimension affects admissions)
        self.impact_weights = {
            "academic": 1.0,      # GPA/test scores - highest impact
            "activities": 0.85,   # ECs - very high impact
            "awards": 0.70,       # Awards/recognition - high impact
            "essays": 0.80,       # Narrative quality - very high impact
            "context": 0.60,      # Background/circumstances - medium impact
            "recommendations": 0.75  # Teacher/counselor recs - high impact
        }

        # Minimum time needed to close gaps (in months)
        self.time_requirements = {
            # Academic gaps
            "gpa_improvement": 6,        # Need at least 1 semester
            "test_score": 3,             # Can study and retake in 3 months
            "course_rigor": 12,          # Need full year to add AP courses

            # Activity gaps
            "leadership_role": 6,        # Need time to earn leadership
            "activity_depth": 12,        # Need sustained engagement
            "new_activity": 9,           # Need 3 quarters to show commitment

            # Awards gaps
            "competition": 6,            # Apply + compete takes 6 months
            "recognition": 9,            # Build portfolio takes time

            # Context gaps (mostly unclosable)
            "demographic": 0,            # Cannot change
            "school_resources": 0,       # Cannot change school
            "family_background": 0       # Cannot change
        }

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Prioritize gaps with P0/P1/P2 classifications

        Input:
            - gaps: List[Dict] - All identified gaps from TYPE-082
            - student_context: Dict - Grade level, months until deadlines, etc.
            - current_profile: Dict - Current strengths/weaknesses
            - target_tier: str - "ivy", "t20", "t50", etc.
            - student_id: str

        Output:
            - triggered: bool
            - data: {
                prioritized_gaps: List[Dict] with priority, urgency, action_plan,
                p0_gaps: List[Dict],  # Critical - must address
                p1_gaps: List[Dict],  # High priority - should address
                p2_gaps: List[Dict],  # Nice to have - if time permits
                unclosable_gaps: List[Dict],  # Cannot fix
                action_timeline: Dict[str, List[str]],  # Month-by-month plan
                blocking_gaps: List[Dict],  # Gaps that block other progress
                quick_wins: List[Dict]  # Gaps closable in < 3 months
            }
        """
        start_time = time.time()

        gaps = input_data.get("gaps", [])
        student_context = input_data.get("student_context", {})
        current_profile = input_data.get("current_profile", {})
        target_tier = input_data.get("target_tier", "t20")
        student_id = input_data.get("student_id", "unknown")

        # Get time context
        current_grade = student_context.get("grade", 11)
        months_remaining = self._calculate_months_remaining(current_grade)

        # Prioritize each gap
        prioritized_gaps = []
        for gap in gaps:
            priority_data = self._analyze_gap_priority(
                gap,
                months_remaining,
                target_tier,
                current_profile
            )

            gap_with_priority = {
                **gap,
                **priority_data
            }
            prioritized_gaps.append(gap_with_priority)

        # Sort by priority score (highest first)
        prioritized_gaps.sort(key=lambda g: g.get("priority_score", 0), reverse=True)

        # Classify into P0/P1/P2
        p0_gaps = [g for g in prioritized_gaps if g.get("priority") == "P0"]
        p1_gaps = [g for g in prioritized_gaps if g.get("priority") == "P1"]
        p2_gaps = [g for g in prioritized_gaps if g.get("priority") == "P2"]
        unclosable_gaps = [g for g in prioritized_gaps if not g.get("closable", True)]

        # Identify blocking gaps (must be fixed before others)
        blocking_gaps = self._identify_blocking_gaps(prioritized_gaps)

        # Identify quick wins (< 3 months)
        quick_wins = [g for g in prioritized_gaps
                     if g.get("time_required_months", 99) <= 3
                     and g.get("closable", False)]

        # Generate action timeline
        action_timeline = self._generate_action_timeline(
            prioritized_gaps,
            months_remaining
        )

        result = {
            "triggered": True,
            "data": {
                "prioritized_gaps": prioritized_gaps,
                "p0_gaps": p0_gaps,
                "p1_gaps": p1_gaps,
                "p2_gaps": p2_gaps,
                "unclosable_gaps": unclosable_gaps,
                "blocking_gaps": blocking_gaps,
                "quick_wins": quick_wins,
                "action_timeline": action_timeline,
                "months_remaining": months_remaining,
                "total_gaps": len(gaps),
                "closable_gaps": len([g for g in prioritized_gaps if g.get("closable", False)]),
                "execution_time": time.time() - start_time
            }
        }

        # Log prioritization
        intelligence_logger.log_intelligence_execution(
            type_code=self.type_code,
            input_data={
                "gap_count": len(gaps),
                "grade": current_grade,
                "months_remaining": months_remaining
            },
            output_data=result["data"],
            execution_time=time.time() - start_time,
            student_id=student_id
        )

        return result

    def _calculate_months_remaining(self, current_grade: int) -> int:
        """Calculate months until college application deadlines"""
        # Application deadlines are typically Nov-Jan of senior year
        if current_grade == 9:  # Freshman
            return 36  # 3 years
        elif current_grade == 10:  # Sophomore
            return 24  # 2 years
        elif current_grade == 11:  # Junior
            return 12  # 1 year
        elif current_grade == 12:  # Senior
            return 3   # Already senior, very limited time
        else:
            return 24  # Default to sophomore

    def _analyze_gap_priority(
        self,
        gap: Dict[str, Any],
        months_remaining: int,
        target_tier: str,
        current_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze a single gap and assign priority"""

        dimension = gap.get("dimension", "unknown")
        severity = gap.get("severity", "medium")
        gap_type = gap.get("gap_type", "unknown")

        # Calculate impact score (0.0-1.0)
        impact = self._calculate_impact(dimension, severity, target_tier)

        # Determine time required
        time_required = self.time_requirements.get(gap_type, 6)

        # Determine if closable
        closable = time_required > 0 and time_required <= months_remaining

        # Calculate urgency (0.0-1.0)
        urgency = self._calculate_urgency(time_required, months_remaining)

        # Check dependencies
        is_blocking = self._is_blocking_gap(gap, current_profile)

        # Calculate overall priority score
        priority_score = self._calculate_priority_score(
            impact, urgency, closable, is_blocking
        )

        # Assign priority classification
        if not closable:
            priority = "UNCLOSABLE"
        elif priority_score >= 0.75 or is_blocking:
            priority = "P0"  # Critical
        elif priority_score >= 0.50:
            priority = "P1"  # High priority
        else:
            priority = "P2"  # Nice to have

        # Generate action plan
        action_plan = self._generate_action_plan(gap, time_required, closable)

        return {
            "priority": priority,
            "priority_score": round(priority_score, 2),
            "impact": round(impact, 2),
            "urgency": round(urgency, 2),
            "closable": closable,
            "time_required_months": time_required,
            "is_blocking": is_blocking,
            "action_plan": action_plan
        }

    def _calculate_impact(
        self,
        dimension: str,
        severity: str,
        target_tier: str
    ) -> float:
        """Calculate impact of gap on admissions (0.0-1.0)"""

        # Base impact from dimension
        base_impact = self.impact_weights.get(dimension, 0.5)

        # Severity multiplier
        severity_multipliers = {
            "critical": 1.0,
            "high": 0.8,
            "medium": 0.6,
            "low": 0.4
        }
        severity_mult = severity_multipliers.get(severity, 0.6)

        # Tier multiplier (higher tiers = gaps matter more)
        tier_multipliers = {
            "ivy": 1.0,
            "t20": 0.9,
            "t50": 0.7,
            "t100": 0.5
        }
        tier_mult = tier_multipliers.get(target_tier, 0.8)

        return base_impact * severity_mult * tier_mult

    def _calculate_urgency(
        self,
        time_required: int,
        months_remaining: int
    ) -> float:
        """Calculate urgency (0.0-1.0) based on time pressure"""

        if time_required == 0:
            return 0.0  # Unclosable = no urgency

        if time_required > months_remaining:
            return 1.0  # Not enough time = max urgency (but unclosable)

        # Urgency increases as deadline approaches
        time_buffer = months_remaining - time_required

        if time_buffer <= 0:
            return 1.0
        elif time_buffer <= 3:
            return 0.9
        elif time_buffer <= 6:
            return 0.7
        elif time_buffer <= 12:
            return 0.5
        else:
            return 0.3

    def _is_blocking_gap(
        self,
        gap: Dict[str, Any],
        current_profile: Dict[str, Any]
    ) -> bool:
        """Determine if gap blocks other progress"""

        gap_type = gap.get("gap_type", "")
        dimension = gap.get("dimension", "")

        # Academic gaps often block other progress
        if dimension == "academic":
            # Low GPA blocks everything
            if "gpa" in gap_type:
                current_gpa = current_profile.get("gpa", 0)
                if current_gpa < 3.5:
                    return True

            # Missing test scores block applications
            if "test_score" in gap_type:
                return True

        # Activity gaps can block awards/leadership
        if dimension == "activities":
            if "leadership" in gap_type:
                # Without leadership, hard to win awards
                return True

        return False

    def _calculate_priority_score(
        self,
        impact: float,
        urgency: float,
        closable: bool,
        is_blocking: bool
    ) -> float:
        """Calculate overall priority score (0.0-1.0)"""

        if not closable:
            return 0.0

        # Weighted combination
        base_score = (impact * 0.6) + (urgency * 0.4)

        # Blocking gaps get +0.2 boost
        if is_blocking:
            base_score = min(1.0, base_score + 0.2)

        return base_score

    def _generate_action_plan(
        self,
        gap: Dict[str, Any],
        time_required: int,
        closable: bool
    ) -> str:
        """Generate specific action plan for gap"""

        if not closable:
            if time_required == 0:
                return "Cannot close - contextual factor (highlight in essays instead)"
            else:
                return f"Cannot close - requires {time_required} months but insufficient time remaining"

        gap_type = gap.get("gap_type", "unknown")
        dimension = gap.get("dimension", "unknown")

        # Generate specific actions based on gap type
        if dimension == "academic":
            if "gpa" in gap_type:
                return f"Focus on raising GPA over next {time_required} months through: (1) targeted tutoring in weak subjects, (2) grade recovery programs, (3) maximize performance in current classes"
            elif "test" in gap_type:
                return f"Prepare for test over {time_required} months: (1) diagnostic test to identify weak areas, (2) targeted prep course or tutor, (3) take test by month {time_required}"
            elif "rigor" in gap_type:
                return f"Add AP/honors courses starting next semester to demonstrate academic challenge-seeking"

        elif dimension == "activities":
            if "leadership" in gap_type:
                return f"Earn leadership position over {time_required} months: (1) demonstrate commitment in current activity, (2) take on increasing responsibility, (3) position self for officer role"
            elif "depth" in gap_type:
                return f"Deepen engagement over {time_required} months: (1) increase time commitment, (2) take on meaningful projects, (3) document impact"

        elif dimension == "awards":
            return f"Apply to 3-5 competitions in next {time_required} months aligned with student's strengths"

        return f"Address gap over {time_required} months through focused effort"

    def _identify_blocking_gaps(
        self,
        prioritized_gaps: List[Dict]
    ) -> List[Dict]:
        """Identify gaps that block other progress"""
        return [g for g in prioritized_gaps if g.get("is_blocking", False)]

    def _generate_action_timeline(
        self,
        prioritized_gaps: List[Dict],
        months_remaining: int
    ) -> Dict[str, List[str]]:
        """Generate month-by-month action timeline"""

        timeline = {}

        # Assign gaps to months based on priority and time required
        current_month = 0

        # First, schedule P0 gaps
        p0_gaps = [g for g in prioritized_gaps if g.get("priority") == "P0" and g.get("closable", False)]
        for gap in p0_gaps:
            time_required = gap.get("time_required_months", 6)
            gap_desc = f"P0: {gap.get('dimension', 'Unknown')} - {gap.get('description', 'No description')}"

            # Schedule across required months
            for month in range(current_month, min(current_month + time_required, months_remaining)):
                month_key = f"Month {month + 1}"
                if month_key not in timeline:
                    timeline[month_key] = []
                timeline[month_key].append(gap_desc)

        # Then P1 gaps if time permits
        p1_gaps = [g for g in prioritized_gaps if g.get("priority") == "P1" and g.get("closable", False)]
        for gap in p1_gaps[:3]:  # Limit to top 3 P1 gaps
            time_required = gap.get("time_required_months", 6)
            gap_desc = f"P1: {gap.get('dimension', 'Unknown')} - {gap.get('description', 'No description')}"

            for month in range(current_month, min(current_month + time_required, months_remaining)):
                month_key = f"Month {month + 1}"
                if month_key not in timeline:
                    timeline[month_key] = []
                timeline[month_key].append(gap_desc)

        return timeline
