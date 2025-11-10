"""TYPE-015: EC Timeline Management

Manages EC activity timelines, milestones, and progression.
"""

from typing import Any, Dict, List
from backend.intelligence.types.base import BaseIntelligenceType
import logging
from datetime import datetime, timedelta

intelligence_logger = logging.getLogger('intelligence')


class ECTimelineManagement(BaseIntelligenceType):
    """EC Timeline Management - manages activity lifecycle and progression"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-015",
            name="EC Timeline Management",
            description="Manages EC activity timelines and progression"
        )

        # Activity lifecycle stages
        self.lifecycle_stages = [
            "discovery",
            "onboarding",
            "active_participation",
            "leadership_transition",
            "mastery",
            "succession_planning"
        ]

        # Time horizon mapping
        self.time_horizons = {
            "immediate": 3,      # months
            "short_term": 6,
            "medium_term": 12,
            "long_term": 24
        }

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Manage EC timeline"""
        ec_activity = context.get("ec_activity", {})
        current_date = context.get("current_date", datetime.now())
        student_grade = context.get("student_grade", 9)
        college_deadlines = context.get("college_deadlines", [])

        intelligence_logger.info(f"EC Timeline Management - Activity: {ec_activity.get('name')}")

        # Determine current lifecycle stage
        current_stage = self._determine_lifecycle_stage(ec_activity)

        # Calculate time invested
        time_invested = self._calculate_time_invested(ec_activity)

        # Project future milestones
        future_milestones = self._project_milestones(
            ec_activity,
            current_stage,
            current_date,
            student_grade
        )

        # Identify critical deadlines
        critical_deadlines = self._identify_critical_deadlines(
            ec_activity,
            college_deadlines,
            current_date
        )

        # Calculate progression rate
        progression_rate = self._calculate_progression_rate(
            ec_activity,
            time_invested
        )

        # Generate timeline recommendations
        recommendations = self._generate_timeline_recommendations(
            current_stage,
            progression_rate,
            student_grade,
            future_milestones
        )

        # Assess readiness for next stage
        next_stage_readiness = self._assess_next_stage_readiness(
            current_stage,
            ec_activity,
            time_invested
        )

        # Create timeline visualization data
        timeline_data = self._create_timeline_data(
            ec_activity,
            current_stage,
            future_milestones,
            critical_deadlines
        )

        return {
            "triggered": True,
            "data": {
                "activity_name": ec_activity.get("name"),
                "current_lifecycle_stage": current_stage,
                "time_invested": time_invested,
                "future_milestones": future_milestones,
                "critical_deadlines": critical_deadlines,
                "progression_rate": progression_rate,
                "recommendations": recommendations,
                "next_stage_readiness": next_stage_readiness,
                "timeline_data": timeline_data
            }
        }

    def _determine_lifecycle_stage(self, ec_activity: Dict) -> str:
        """Determine current lifecycle stage"""
        duration_months = ec_activity.get("duration_months", 0)
        has_leadership = ec_activity.get("leadership_role", False)
        is_founder = ec_activity.get("founded_organization", False)
        training_successors = ec_activity.get("trained_successors", False)

        # Succession planning stage
        if training_successors or duration_months >= 36:
            return "succession_planning"

        # Mastery stage
        if has_leadership and duration_months >= 24:
            return "mastery"

        # Leadership transition
        if has_leadership or duration_months >= 18:
            return "leadership_transition"

        # Active participation
        if duration_months >= 6:
            return "active_participation"

        # Onboarding
        if duration_months >= 1:
            return "onboarding"

        # Discovery
        return "discovery"

    def _calculate_time_invested(self, ec_activity: Dict) -> Dict:
        """Calculate total time invested"""
        duration_months = ec_activity.get("duration_months", 0)
        hours_per_week = ec_activity.get("time_commitment_hours", 0)

        total_weeks = duration_months * 4
        total_hours = total_weeks * hours_per_week

        return {
            "duration_months": duration_months,
            "hours_per_week": hours_per_week,
            "total_hours": round(total_hours, 1),
            "total_weeks": total_weeks
        }

    def _project_milestones(
        self,
        ec_activity: Dict,
        current_stage: str,
        current_date: datetime,
        student_grade: int
    ) -> List[Dict]:
        """Project future milestones"""
        milestones = []

        # Stage-specific milestones
        if current_stage == "discovery":
            milestones.append({
                "milestone": "Complete onboarding",
                "target_date": self._add_months(current_date, 1),
                "type": "stage_transition",
                "priority": "high"
            })
        elif current_stage == "onboarding":
            milestones.append({
                "milestone": "Become active contributor",
                "target_date": self._add_months(current_date, 3),
                "type": "stage_transition",
                "priority": "high"
            })
        elif current_stage == "active_participation":
            milestones.append({
                "milestone": "Pursue leadership opportunity",
                "target_date": self._add_months(current_date, 6),
                "type": "stage_transition",
                "priority": "medium"
            })
        elif current_stage == "leadership_transition":
            milestones.append({
                "milestone": "Establish leadership impact",
                "target_date": self._add_months(current_date, 6),
                "type": "stage_transition",
                "priority": "high"
            })

        # Grade-specific milestones
        if student_grade == 11:
            milestones.append({
                "milestone": "Document achievements for applications",
                "target_date": self._add_months(current_date, 6),
                "type": "application_prep",
                "priority": "high"
            })
        elif student_grade == 12:
            milestones.append({
                "milestone": "Finalize EC descriptions",
                "target_date": self._add_months(current_date, 3),
                "type": "application_prep",
                "priority": "critical"
            })

        # Activity-specific milestones
        if ec_activity.get("competition_based"):
            milestones.append({
                "milestone": "Prepare for next competition",
                "target_date": self._add_months(current_date, 4),
                "type": "activity_specific",
                "priority": "medium"
            })

        return sorted(milestones, key=lambda x: x["target_date"])

    def _identify_critical_deadlines(
        self,
        ec_activity: Dict,
        college_deadlines: List[Dict],
        current_date: datetime
    ) -> List[Dict]:
        """Identify critical deadlines"""
        deadlines = []

        # College application deadlines
        for deadline in college_deadlines:
            deadlines.append({
                "deadline": "College applications due",
                "date": deadline.get("date"),
                "days_remaining": (deadline.get("date") - current_date).days,
                "type": "college_deadline",
                "importance": "critical"
            })

        # Activity-specific deadlines
        if ec_activity.get("competition_dates"):
            for comp_date in ec_activity["competition_dates"]:
                deadlines.append({
                    "deadline": "Competition",
                    "date": comp_date,
                    "days_remaining": (comp_date - current_date).days,
                    "type": "competition",
                    "importance": "high"
                })

        # Leadership transitions
        if ec_activity.get("leadership_election_date"):
            deadlines.append({
                "deadline": "Leadership elections",
                "date": ec_activity["leadership_election_date"],
                "days_remaining": (ec_activity["leadership_election_date"] - current_date).days,
                "type": "leadership",
                "importance": "high"
            })

        return sorted(deadlines, key=lambda x: x["date"])

    def _calculate_progression_rate(
        self,
        ec_activity: Dict,
        time_invested: Dict
    ) -> Dict:
        """Calculate progression rate"""
        duration_months = time_invested["duration_months"]
        has_leadership = ec_activity.get("leadership_role", False)
        achievements = len(ec_activity.get("achievements", []))

        # Expected progression
        expected_milestones = max(1, duration_months // 6)
        actual_milestones = achievements + (1 if has_leadership else 0)

        rate = actual_milestones / expected_milestones if expected_milestones > 0 else 0

        if rate >= 1.5:
            pace = "accelerated"
        elif rate >= 1.0:
            pace = "on_track"
        elif rate >= 0.7:
            pace = "moderate"
        else:
            pace = "slow"

        return {
            "rate": round(rate, 2),
            "pace": pace,
            "expected_milestones": expected_milestones,
            "actual_milestones": actual_milestones
        }

    def _generate_timeline_recommendations(
        self,
        current_stage: str,
        progression_rate: Dict,
        student_grade: int,
        milestones: List[Dict]
    ) -> List[str]:
        """Generate timeline recommendations"""
        recommendations = []

        # Stage-specific recommendations
        if current_stage == "discovery":
            recommendations.append("Commit to regular participation schedule")
        elif current_stage == "onboarding":
            recommendations.append("Set goals for first significant contribution")
        elif current_stage == "active_participation":
            recommendations.append("Identify leadership opportunities for next year")
        elif current_stage == "leadership_transition":
            recommendations.append("Document leadership impact and outcomes")

        # Progression-based recommendations
        if progression_rate["pace"] == "slow":
            recommendations.append("Increase involvement to achieve greater impact")
        elif progression_rate["pace"] == "accelerated":
            recommendations.append("Maintain momentum and document achievements")

        # Grade-specific recommendations
        if student_grade >= 11:
            recommendations.append("Begin documenting achievements for applications")
        if student_grade == 12:
            recommendations.append("Finalize EC descriptions and impact statements")

        return recommendations

    def _assess_next_stage_readiness(
        self,
        current_stage: str,
        ec_activity: Dict,
        time_invested: Dict
    ) -> Dict:
        """Assess readiness for next stage"""
        stage_index = self.lifecycle_stages.index(current_stage)

        if stage_index >= len(self.lifecycle_stages) - 1:
            return {
                "ready": True,
                "next_stage": "complete",
                "readiness_score": 1.0,
                "requirements_met": []
            }

        next_stage = self.lifecycle_stages[stage_index + 1]

        # Stage-specific requirements
        requirements_met = []
        total_requirements = 0

        if next_stage == "onboarding":
            total_requirements = 2
            if time_invested["duration_months"] >= 1:
                requirements_met.append("Time commitment established")
            if ec_activity.get("time_commitment_hours", 0) >= 2:
                requirements_met.append("Regular participation")

        elif next_stage == "active_participation":
            total_requirements = 3
            if time_invested["duration_months"] >= 3:
                requirements_met.append("Sufficient duration")
            if ec_activity.get("achievements", []):
                requirements_met.append("Initial contributions made")
            if time_invested["hours_per_week"] >= 4:
                requirements_met.append("Adequate time commitment")

        elif next_stage == "leadership_transition":
            total_requirements = 3
            if time_invested["duration_months"] >= 12:
                requirements_met.append("Long-term commitment")
            if ec_activity.get("achievements", []):
                requirements_met.append("Track record established")
            if ec_activity.get("skills_developed", []):
                requirements_met.append("Skills developed")

        readiness_score = len(requirements_met) / total_requirements if total_requirements > 0 else 0

        return {
            "ready": readiness_score >= 0.7,
            "next_stage": next_stage,
            "readiness_score": round(readiness_score, 2),
            "requirements_met": requirements_met
        }

    def _create_timeline_data(
        self,
        ec_activity: Dict,
        current_stage: str,
        milestones: List[Dict],
        deadlines: List[Dict]
    ) -> Dict:
        """Create timeline visualization data"""
        return {
            "activity_name": ec_activity.get("name"),
            "current_stage": current_stage,
            "total_stages": len(self.lifecycle_stages),
            "stage_progress": self.lifecycle_stages.index(current_stage) + 1,
            "upcoming_milestones": len(milestones),
            "critical_deadlines": len([d for d in deadlines if d.get("importance") == "critical"])
        }

    def _add_months(self, date: datetime, months: int) -> datetime:
        """Add months to a date"""
        month = date.month - 1 + months
        year = date.year + month // 12
        month = month % 12 + 1
        day = min(date.day, [31, 29 if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1])
        return datetime(year, month, day)
