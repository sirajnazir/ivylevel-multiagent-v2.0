"""TYPE-014: EC Impact Assessment

Assesses multi-dimensional impact of extracurricular activities.
"""

from typing import Any, Dict, List
from backend.intelligence.types.base import BaseIntelligenceType
import logging

intelligence_logger = logging.getLogger('intelligence')


class ECImpactAssessment(BaseIntelligenceType):
    """EC Impact Assessment - evaluates EC impact across multiple dimensions"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-014",
            name="EC Impact Assessment",
            description="Assesses multi-dimensional impact of extracurricular activities"
        )

        # Impact dimensions and weights
        self.impact_dimensions = {
            "leadership": 0.20,
            "community_impact": 0.20,
            "personal_growth": 0.15,
            "scope_scale": 0.15,
            "sustainability": 0.15,
            "innovation": 0.15
        }

        # Impact levels
        self.impact_levels = {
            "exceptional": 0.90,
            "strong": 0.75,
            "moderate": 0.60,
            "limited": 0.40,
            "minimal": 0.20
        }

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Assess EC impact"""
        ec_activity = context.get("ec_activity", {})
        student_context = context.get("student_context", {})

        intelligence_logger.info(f"EC Impact Assessment - Activity: {ec_activity.get('name')}")

        # Assess each dimension
        leadership_score = self._assess_leadership(ec_activity)
        community_impact_score = self._assess_community_impact(ec_activity)
        growth_score = self._assess_personal_growth(ec_activity, student_context)
        scope_score = self._assess_scope_scale(ec_activity)
        sustainability_score = self._assess_sustainability(ec_activity)
        innovation_score = self._assess_innovation(ec_activity)

        # Calculate overall impact score
        overall_impact = self._calculate_overall_impact(
            leadership_score,
            community_impact_score,
            growth_score,
            scope_score,
            sustainability_score,
            innovation_score
        )

        # Determine impact level
        impact_level = self._determine_impact_level(overall_impact)

        # Identify strengths
        strengths = self._identify_strengths({
            "leadership": leadership_score,
            "community_impact": community_impact_score,
            "personal_growth": growth_score,
            "scope_scale": scope_score,
            "sustainability": sustainability_score,
            "innovation": innovation_score
        })

        # Identify growth opportunities
        growth_opportunities = self._identify_growth_opportunities({
            "leadership": leadership_score,
            "community_impact": community_impact_score,
            "personal_growth": growth_score,
            "scope_scale": scope_score,
            "sustainability": sustainability_score,
            "innovation": innovation_score
        })

        # Generate impact narrative
        impact_narrative = self._generate_impact_narrative(
            ec_activity,
            impact_level,
            strengths
        )

        return {
            "triggered": True,
            "data": {
                "activity_name": ec_activity.get("name"),
                "overall_impact_score": overall_impact,
                "impact_level": impact_level,
                "dimension_scores": {
                    "leadership": leadership_score,
                    "community_impact": community_impact_score,
                    "personal_growth": growth_score,
                    "scope_scale": scope_score,
                    "sustainability": sustainability_score,
                    "innovation": innovation_score
                },
                "strengths": strengths,
                "growth_opportunities": growth_opportunities,
                "impact_narrative": impact_narrative
            }
        }

    def _assess_leadership(self, ec_activity: Dict) -> float:
        """Assess leadership dimension"""
        score = 0.0

        # Has leadership role?
        if ec_activity.get("leadership_role"):
            score += 0.4

        # Leadership title/position
        role = ec_activity.get("role", "").lower()
        if any(title in role for title in ["president", "founder", "captain", "director"]):
            score += 0.3
        elif any(title in role for title in ["vice", "treasurer", "secretary", "lead"]):
            score += 0.2

        # Team size led
        team_size = ec_activity.get("team_size_led", 0)
        if team_size >= 20:
            score += 0.2
        elif team_size >= 10:
            score += 0.15
        elif team_size >= 5:
            score += 0.1

        # Leadership outcomes
        outcomes = ec_activity.get("outcomes", [])
        leadership_outcomes = [
            o for o in outcomes
            if any(word in o.lower() for word in ["led", "organized", "managed", "directed"])
        ]
        if leadership_outcomes:
            score += min(0.2, len(leadership_outcomes) * 0.1)

        return min(1.0, round(score, 2))

    def _assess_community_impact(self, ec_activity: Dict) -> float:
        """Assess community impact dimension"""
        score = 0.0

        # People impacted
        people_impacted = ec_activity.get("people_impacted", 0)
        if people_impacted >= 500:
            score += 0.4
        elif people_impacted >= 100:
            score += 0.3
        elif people_impacted >= 50:
            score += 0.2
        elif people_impacted >= 10:
            score += 0.1

        # Community service hours
        service_hours = ec_activity.get("service_hours", 0)
        if service_hours >= 200:
            score += 0.3
        elif service_hours >= 100:
            score += 0.2
        elif service_hours >= 50:
            score += 0.1

        # Measurable outcomes
        outcomes = ec_activity.get("outcomes", [])
        if any(char.isdigit() for outcome in outcomes for char in outcome):
            score += 0.2  # Has quantified impact

        # Community recognition
        if ec_activity.get("recognition", []):
            score += 0.1

        return min(1.0, round(score, 2))

    def _assess_personal_growth(self, ec_activity: Dict, student_context: Dict) -> float:
        """Assess personal growth dimension"""
        score = 0.0

        # Skills developed
        skills = ec_activity.get("skills_developed", [])
        score += min(0.3, len(skills) * 0.1)

        # Time commitment (shows dedication)
        time_commitment = ec_activity.get("time_commitment_hours", 0)
        if time_commitment >= 10:
            score += 0.2
        elif time_commitment >= 5:
            score += 0.15
        elif time_commitment >= 3:
            score += 0.1

        # Duration (years)
        duration_years = ec_activity.get("duration_years", 0)
        if duration_years >= 3:
            score += 0.3
        elif duration_years >= 2:
            score += 0.2
        elif duration_years >= 1:
            score += 0.1

        # Challenges overcome
        if ec_activity.get("challenges_overcome", []):
            score += 0.2

        return min(1.0, round(score, 2))

    def _assess_scope_scale(self, ec_activity: Dict) -> float:
        """Assess scope and scale dimension"""
        score = 0.0

        # Geographic reach
        reach = ec_activity.get("geographic_reach", "local").lower()
        if reach == "international":
            score += 0.4
        elif reach == "national":
            score += 0.3
        elif reach == "regional":
            score += 0.2
        elif reach == "local":
            score += 0.1

        # Organizational scope
        if ec_activity.get("founded_organization"):
            score += 0.3
        elif ec_activity.get("expanded_program"):
            score += 0.2

        # Budget managed
        budget = ec_activity.get("budget_managed", 0)
        if budget >= 10000:
            score += 0.2
        elif budget >= 5000:
            score += 0.15
        elif budget >= 1000:
            score += 0.1

        # Partnerships/collaborations
        partnerships = ec_activity.get("partnerships", [])
        if len(partnerships) >= 3:
            score += 0.2
        elif len(partnerships) >= 1:
            score += 0.1

        return min(1.0, round(score, 2))

    def _assess_sustainability(self, ec_activity: Dict) -> float:
        """Assess sustainability dimension"""
        score = 0.0

        # Long-term impact
        if ec_activity.get("ongoing_impact", False):
            score += 0.4

        # Succession planning
        if ec_activity.get("trained_successors", False):
            score += 0.2

        # Institutionalized
        if ec_activity.get("institutionalized", False):
            score += 0.3

        # Documentation/resources created
        if ec_activity.get("resources_created", []):
            score += 0.1

        return min(1.0, round(score, 2))

    def _assess_innovation(self, ec_activity: Dict) -> float:
        """Assess innovation dimension"""
        score = 0.5  # Base score

        # Novel approach
        if ec_activity.get("novel_approach", False):
            score += 0.2

        # First of its kind
        if ec_activity.get("first_of_kind", False):
            score += 0.3

        # Creative problem solving
        description = ec_activity.get("description", "").lower()
        innovation_keywords = ["innovative", "created", "developed", "designed", "pioneered"]
        if any(keyword in description for keyword in innovation_keywords):
            score += 0.1

        # Awards for innovation
        awards = ec_activity.get("awards", [])
        if awards:
            score += 0.1

        return min(1.0, round(score, 2))

    def _calculate_overall_impact(
        self,
        leadership: float,
        community: float,
        growth: float,
        scope: float,
        sustainability: float,
        innovation: float
    ) -> float:
        """Calculate weighted overall impact score"""
        overall = (
            leadership * self.impact_dimensions["leadership"] +
            community * self.impact_dimensions["community_impact"] +
            growth * self.impact_dimensions["personal_growth"] +
            scope * self.impact_dimensions["scope_scale"] +
            sustainability * self.impact_dimensions["sustainability"] +
            innovation * self.impact_dimensions["innovation"]
        )
        return round(overall, 2)

    def _determine_impact_level(self, score: float) -> str:
        """Determine impact level from score"""
        if score >= self.impact_levels["exceptional"]:
            return "exceptional"
        elif score >= self.impact_levels["strong"]:
            return "strong"
        elif score >= self.impact_levels["moderate"]:
            return "moderate"
        elif score >= self.impact_levels["limited"]:
            return "limited"
        else:
            return "minimal"

    def _identify_strengths(self, dimension_scores: Dict[str, float]) -> List[str]:
        """Identify strength areas"""
        strengths = []

        for dimension, score in dimension_scores.items():
            if score >= 0.8:
                strengths.append(f"Exceptional {dimension.replace('_', ' ')}")
            elif score >= 0.6:
                strengths.append(f"Strong {dimension.replace('_', ' ')}")

        return strengths

    def _identify_growth_opportunities(self, dimension_scores: Dict[str, float]) -> List[str]:
        """Identify areas for growth"""
        opportunities = []

        for dimension, score in dimension_scores.items():
            if score < 0.5:
                opportunities.append(f"Develop {dimension.replace('_', ' ')}")

        return opportunities

    def _generate_impact_narrative(
        self,
        ec_activity: Dict,
        impact_level: str,
        strengths: List[str]
    ) -> str:
        """Generate impact narrative"""
        name = ec_activity.get("name", "Activity")

        if impact_level == "exceptional":
            narrative = f"{name} demonstrates exceptional impact with {', '.join(strengths[:2]) if strengths else 'outstanding achievements'}."
        elif impact_level == "strong":
            narrative = f"{name} shows strong impact with notable {', '.join(strengths[:2]) if strengths else 'accomplishments'}."
        elif impact_level == "moderate":
            narrative = f"{name} has moderate impact with solid contributions."
        else:
            narrative = f"{name} shows developing impact with room for growth."

        return narrative
