"""
TYPE-030: Program Impact Assessment

Assesses the impact and value of completed or in-progress summer programs
and academic opportunities. Evaluates across multiple dimensions and provides
comprehensive impact analysis for college applications.
"""

from typing import Dict, Any, List
import logging
from backend.intelligence.types.base import BaseIntelligenceType

intelligence_logger = logging.getLogger('intelligence')


class ProgramImpactAssessment(BaseIntelligenceType):
    """Assesses program impact across multiple dimensions"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-030",
            name="Program Impact Assessment",
            description="Assesses impact and value of completed/in-progress programs"
        )

        # Impact dimension weights
        self.impact_weights = {
            "academic_impact": 0.25,
            "admissions_impact": 0.25,
            "network_impact": 0.15,
            "career_impact": 0.15,
            "personal_impact": 0.12,
            "financial_roi": 0.08
        }

        # Impact level thresholds
        self.impact_levels = {
            "transformative": 0.85,
            "significant": 0.70,
            "moderate": 0.55,
            "limited": 0.40,
            "minimal": 0.0
        }

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Assess program impact

        Args:
            input_data: {
                "program_experience": {
                    "program_name": str,
                    "program_category": str,
                    "selectivity_tier": str,
                    "completion_status": str,  # completed, in_progress, upcoming
                    "duration_weeks": int,
                    "cost": float,
                    "financial_aid_received": float,

                    # Academic outcomes
                    "skills_learned": list[str],
                    "subjects_explored": list[str],
                    "academic_achievements": list[str],
                    "grades_if_applicable": str,
                    "college_credit_earned": int,

                    # Research/project outcomes
                    "research_conducted": bool,
                    "projects_completed": list[str],
                    "publications_presentations": list[str],

                    # Leadership/impact
                    "leadership_roles": list[str],
                    "people_impacted": int,
                    "community_outcomes": list[str],

                    # Network
                    "mentors_gained": list[str],
                    "peer_connections": int,
                    "institutional_connections": list[str],

                    # Recognition
                    "awards_recognition": list[str],
                    "recommendations_received": int,

                    # Personal growth
                    "challenges_overcome": list[str],
                    "personal_insights": list[str],
                    "career_clarity_gained": bool,
                    "confidence_growth": str  # low, medium, high
                },
                "student_context": {
                    "target_schools": list[str],
                    "intended_major": str,
                    "career_interests": list[str],
                    "academic_profile": dict,
                    "other_activities": list[dict]
                },
                "assessment_timing": str,  # pre, during, post, long_term
                "student_id": str
            }

        Returns:
            {
                "triggered": bool,
                "data": {
                    "overall_impact_score": float,
                    "impact_level": str,
                    "dimension_scores": {
                        "academic_impact": float,
                        "admissions_impact": float,
                        "network_impact": float,
                        "career_impact": float,
                        "personal_impact": float,
                        "financial_roi": float
                    },
                    "dimension_details": {
                        "academic_impact": {...},
                        "admissions_impact": {...},
                        "network_impact": {...},
                        "career_impact": {...},
                        "personal_impact": {...},
                        "financial_roi": {...}
                    },
                    "admissions_value": {
                        "narrative_strength": str,
                        "uniqueness_factor": float,
                        "spike_contribution": str,
                        "essay_potential": str,
                        "recommendation_value": str
                    },
                    "roi_analysis": {
                        "total_investment": float,
                        "tangible_returns": list[str],
                        "intangible_returns": list[str],
                        "roi_assessment": str
                    },
                    "strengths": list[str],
                    "growth_areas": list[str],
                    "recommendations": list[str],
                    "impact_narrative": str
                }
            }
        """
        try:
            program_experience = input_data["program_experience"]
            student_context = input_data.get("student_context", {})
            assessment_timing = input_data.get("assessment_timing", "post")

            intelligence_logger.info(
                f"Assessing impact for program: {program_experience.get('program_name')} "
                f"(timing: {assessment_timing})"
            )

            # Calculate dimension scores
            dimension_scores = self._calculate_dimension_scores(
                program_experience,
                student_context,
                assessment_timing
            )

            # Calculate overall impact
            overall_impact_score = sum(
                score * self.impact_weights[dimension]
                for dimension, score in dimension_scores.items()
            )

            # Determine impact level
            impact_level = self._determine_impact_level(overall_impact_score)

            # Generate detailed dimension analysis
            dimension_details = self._generate_dimension_details(
                program_experience,
                student_context,
                dimension_scores
            )

            # Assess admissions value
            admissions_value = self._assess_admissions_value(
                program_experience,
                student_context,
                dimension_scores
            )

            # Calculate ROI
            roi_analysis = self._calculate_roi(
                program_experience,
                dimension_scores,
                overall_impact_score
            )

            # Identify strengths and growth areas
            strengths = self._identify_strengths(
                dimension_scores,
                dimension_details
            )
            growth_areas = self._identify_growth_areas(
                dimension_scores,
                dimension_details,
                assessment_timing
            )

            # Generate recommendations
            recommendations = self._generate_recommendations(
                program_experience,
                dimension_scores,
                growth_areas,
                assessment_timing
            )

            # Create impact narrative
            impact_narrative = self._create_impact_narrative(
                program_experience,
                dimension_scores,
                overall_impact_score,
                impact_level
            )

            return {
                "triggered": True,
                "data": {
                    "overall_impact_score": round(overall_impact_score, 3),
                    "impact_level": impact_level,
                    "dimension_scores": {k: round(v, 3) for k, v in dimension_scores.items()},
                    "dimension_details": dimension_details,
                    "admissions_value": admissions_value,
                    "roi_analysis": roi_analysis,
                    "strengths": strengths,
                    "growth_areas": growth_areas,
                    "recommendations": recommendations,
                    "impact_narrative": impact_narrative
                }
            }

        except Exception as e:
            intelligence_logger.error(f"Error in Program Impact Assessment: {str(e)}")
            return {"triggered": False, "error": str(e)}

    def _calculate_dimension_scores(
        self,
        program_experience: Dict[str, Any],
        student_context: Dict[str, Any],
        assessment_timing: str
    ) -> Dict[str, float]:
        """Calculate impact scores for each dimension"""

        scores = {}

        # Academic Impact
        scores["academic_impact"] = self._calculate_academic_impact(
            program_experience,
            student_context
        )

        # Admissions Impact
        scores["admissions_impact"] = self._calculate_admissions_impact(
            program_experience,
            student_context
        )

        # Network Impact
        scores["network_impact"] = self._calculate_network_impact(
            program_experience
        )

        # Career Impact
        scores["career_impact"] = self._calculate_career_impact(
            program_experience,
            student_context
        )

        # Personal Impact
        scores["personal_impact"] = self._calculate_personal_impact(
            program_experience
        )

        # Financial ROI
        scores["financial_roi"] = self._calculate_financial_roi(
            program_experience
        )

        return scores

    def _calculate_academic_impact(
        self,
        program_experience: Dict[str, Any],
        student_context: Dict[str, Any]
    ) -> float:
        """Calculate academic impact dimension"""

        score = 0.0

        # Skills learned
        skills_learned = program_experience.get("skills_learned", [])
        if len(skills_learned) >= 5:
            score += 0.25
        elif len(skills_learned) >= 3:
            score += 0.15
        elif len(skills_learned) >= 1:
            score += 0.08

        # Academic achievements
        achievements = program_experience.get("academic_achievements", [])
        if achievements:
            score += min(0.20, len(achievements) * 0.10)

        # College credit
        college_credit = program_experience.get("college_credit_earned", 0)
        if college_credit >= 6:
            score += 0.15
        elif college_credit >= 3:
            score += 0.10
        elif college_credit > 0:
            score += 0.05

        # Research/publications
        if program_experience.get("research_conducted", False):
            score += 0.15

        publications = program_experience.get("publications_presentations", [])
        if publications:
            score += min(0.20, len(publications) * 0.10)

        # Subject alignment with intended major
        intended_major = student_context.get("intended_major", "")
        subjects_explored = program_experience.get("subjects_explored", [])
        if intended_major and subjects_explored:
            if any(intended_major.lower() in subj.lower() for subj in subjects_explored):
                score += 0.10

        return min(1.0, score)

    def _calculate_admissions_impact(
        self,
        program_experience: Dict[str, Any],
        student_context: Dict[str, Any]
    ) -> float:
        """Calculate admissions impact dimension"""

        score = 0.0

        # Program selectivity
        selectivity_tier = program_experience.get("selectivity_tier", "accessible")
        selectivity_scores = {
            "elite": 0.30,
            "highly_selective": 0.25,
            "selective": 0.18,
            "accessible": 0.10,
            "open": 0.05
        }
        score += selectivity_scores.get(selectivity_tier, 0.10)

        # Awards and recognition
        awards = program_experience.get("awards_recognition", [])
        if awards:
            score += min(0.25, len(awards) * 0.12)

        # Leadership roles
        leadership_roles = program_experience.get("leadership_roles", [])
        if leadership_roles:
            score += min(0.20, len(leadership_roles) * 0.10)

        # Recommendations received
        recommendations = program_experience.get("recommendations_received", 0)
        if recommendations >= 2:
            score += 0.15
        elif recommendations == 1:
            score += 0.10

        # Uniqueness/novelty
        if program_experience.get("research_conducted", False):
            score += 0.10

        publications = program_experience.get("publications_presentations", [])
        if publications:
            score += 0.10

        # Community impact (adds narrative strength)
        people_impacted = program_experience.get("people_impacted", 0)
        if people_impacted >= 100:
            score += 0.15
        elif people_impacted >= 50:
            score += 0.10
        elif people_impacted >= 10:
            score += 0.05

        return min(1.0, score)

    def _calculate_network_impact(
        self,
        program_experience: Dict[str, Any]
    ) -> float:
        """Calculate network impact dimension"""

        score = 0.0

        # Mentors gained
        mentors = program_experience.get("mentors_gained", [])
        if len(mentors) >= 3:
            score += 0.35
        elif len(mentors) >= 2:
            score += 0.25
        elif len(mentors) >= 1:
            score += 0.15

        # Peer connections
        peer_connections = program_experience.get("peer_connections", 0)
        if peer_connections >= 20:
            score += 0.25
        elif peer_connections >= 10:
            score += 0.18
        elif peer_connections >= 5:
            score += 0.10

        # Institutional connections
        institutions = program_experience.get("institutional_connections", [])
        if len(institutions) >= 3:
            score += 0.30
        elif len(institutions) >= 2:
            score += 0.20
        elif len(institutions) >= 1:
            score += 0.12

        # Recommendations received (network proxy)
        recommendations = program_experience.get("recommendations_received", 0)
        if recommendations >= 1:
            score += 0.10

        return min(1.0, score)

    def _calculate_career_impact(
        self,
        program_experience: Dict[str, Any],
        student_context: Dict[str, Any]
    ) -> float:
        """Calculate career impact dimension"""

        score = 0.0

        # Career clarity gained
        if program_experience.get("career_clarity_gained", False):
            score += 0.25

        # Skills relevant to career interests
        skills_learned = program_experience.get("skills_learned", [])
        career_interests = student_context.get("career_interests", [])
        if skills_learned and career_interests:
            score += 0.20

        # Professional network
        mentors = program_experience.get("mentors_gained", [])
        if mentors:
            score += 0.15

        institutions = program_experience.get("institutional_connections", [])
        if institutions:
            score += 0.15

        # Research/projects (career exploration)
        if program_experience.get("research_conducted", False):
            score += 0.15

        projects = program_experience.get("projects_completed", [])
        if projects:
            score += min(0.20, len(projects) * 0.10)

        return min(1.0, score)

    def _calculate_personal_impact(
        self,
        program_experience: Dict[str, Any]
    ) -> float:
        """Calculate personal impact dimension"""

        score = 0.0

        # Challenges overcome
        challenges = program_experience.get("challenges_overcome", [])
        if len(challenges) >= 3:
            score += 0.25
        elif len(challenges) >= 2:
            score += 0.18
        elif len(challenges) >= 1:
            score += 0.10

        # Personal insights
        insights = program_experience.get("personal_insights", [])
        if len(insights) >= 3:
            score += 0.20
        elif len(insights) >= 2:
            score += 0.15
        elif len(insights) >= 1:
            score += 0.08

        # Confidence growth
        confidence_growth = program_experience.get("confidence_growth", "low")
        confidence_scores = {
            "high": 0.30,
            "medium": 0.20,
            "low": 0.10
        }
        score += confidence_scores.get(confidence_growth, 0.10)

        # Duration (longer = more growth)
        duration_weeks = program_experience.get("duration_weeks", 0)
        if duration_weeks >= 8:
            score += 0.15
        elif duration_weeks >= 6:
            score += 0.10
        elif duration_weeks >= 4:
            score += 0.05

        # Leadership experience
        leadership_roles = program_experience.get("leadership_roles", [])
        if leadership_roles:
            score += 0.10

        return min(1.0, score)

    def _calculate_financial_roi(
        self,
        program_experience: Dict[str, Any]
    ) -> float:
        """Calculate financial ROI dimension"""

        cost = program_experience.get("cost", 0)
        financial_aid = program_experience.get("financial_aid_received", 0)
        net_cost = cost - financial_aid

        score = 0.0

        # Free or paid program (higher ROI for paid programs if value delivered)
        if net_cost == 0:
            score += 0.30  # Free is good ROI

        # Financial aid received
        if financial_aid > 0:
            aid_percentage = financial_aid / cost if cost > 0 else 0
            if aid_percentage >= 0.75:
                score += 0.25
            elif aid_percentage >= 0.50:
                score += 0.18
            elif aid_percentage >= 0.25:
                score += 0.10

        # College credit (tangible value)
        college_credit = program_experience.get("college_credit_earned", 0)
        if college_credit > 0:
            # Estimate $1500 per credit hour value
            credit_value = college_credit * 1500
            if net_cost > 0:
                credit_roi = credit_value / net_cost
                if credit_roi >= 1.5:
                    score += 0.25
                elif credit_roi >= 1.0:
                    score += 0.18
                elif credit_roi >= 0.5:
                    score += 0.10
            else:
                score += 0.25  # Free college credit is excellent ROI

        # Career/network value (harder to quantify but valuable)
        if program_experience.get("mentors_gained", []):
            score += 0.12

        if program_experience.get("career_clarity_gained", False):
            score += 0.10

        # Publications/research (portfolio value)
        if program_experience.get("publications_presentations", []):
            score += 0.10

        return min(1.0, score)

    def _determine_impact_level(self, overall_score: float) -> str:
        """Determine impact level from overall score"""

        for level, threshold in sorted(
            self.impact_levels.items(),
            key=lambda x: x[1],
            reverse=True
        ):
            if overall_score >= threshold:
                return level

        return "minimal"

    def _generate_dimension_details(
        self,
        program_experience: Dict[str, Any],
        student_context: Dict[str, Any],
        dimension_scores: Dict[str, float]
    ) -> Dict[str, Dict[str, Any]]:
        """Generate detailed breakdown for each dimension"""

        details = {}

        # Academic Impact Details
        details["academic_impact"] = {
            "score": dimension_scores["academic_impact"],
            "skills_learned": program_experience.get("skills_learned", []),
            "subjects_explored": program_experience.get("subjects_explored", []),
            "academic_achievements": program_experience.get("academic_achievements", []),
            "college_credit_earned": program_experience.get("college_credit_earned", 0),
            "research_conducted": program_experience.get("research_conducted", False),
            "publications_presentations": program_experience.get("publications_presentations", [])
        }

        # Admissions Impact Details
        details["admissions_impact"] = {
            "score": dimension_scores["admissions_impact"],
            "selectivity_tier": program_experience.get("selectivity_tier", ""),
            "awards_recognition": program_experience.get("awards_recognition", []),
            "leadership_roles": program_experience.get("leadership_roles", []),
            "recommendations_received": program_experience.get("recommendations_received", 0),
            "people_impacted": program_experience.get("people_impacted", 0)
        }

        # Network Impact Details
        details["network_impact"] = {
            "score": dimension_scores["network_impact"],
            "mentors_gained": program_experience.get("mentors_gained", []),
            "peer_connections": program_experience.get("peer_connections", 0),
            "institutional_connections": program_experience.get("institutional_connections", [])
        }

        # Career Impact Details
        details["career_impact"] = {
            "score": dimension_scores["career_impact"],
            "career_clarity_gained": program_experience.get("career_clarity_gained", False),
            "skills_learned": program_experience.get("skills_learned", []),
            "projects_completed": program_experience.get("projects_completed", []),
            "professional_network": len(program_experience.get("mentors_gained", []))
        }

        # Personal Impact Details
        details["personal_impact"] = {
            "score": dimension_scores["personal_impact"],
            "challenges_overcome": program_experience.get("challenges_overcome", []),
            "personal_insights": program_experience.get("personal_insights", []),
            "confidence_growth": program_experience.get("confidence_growth", ""),
            "duration_weeks": program_experience.get("duration_weeks", 0)
        }

        # Financial ROI Details
        cost = program_experience.get("cost", 0)
        financial_aid = program_experience.get("financial_aid_received", 0)
        details["financial_roi"] = {
            "score": dimension_scores["financial_roi"],
            "total_cost": cost,
            "financial_aid_received": financial_aid,
            "net_cost": cost - financial_aid,
            "college_credit_earned": program_experience.get("college_credit_earned", 0),
            "estimated_credit_value": program_experience.get("college_credit_earned", 0) * 1500
        }

        return details

    def _assess_admissions_value(
        self,
        program_experience: Dict[str, Any],
        student_context: Dict[str, Any],
        dimension_scores: Dict[str, float]
    ) -> Dict[str, Any]:
        """Assess value for college admissions"""

        # Narrative strength
        narrative_strength = "strong"
        if dimension_scores["admissions_impact"] >= 0.80:
            narrative_strength = "exceptional"
        elif dimension_scores["admissions_impact"] >= 0.65:
            narrative_strength = "strong"
        elif dimension_scores["admissions_impact"] >= 0.50:
            narrative_strength = "moderate"
        else:
            narrative_strength = "limited"

        # Uniqueness factor
        uniqueness_factor = 0.5
        if program_experience.get("publications_presentations", []):
            uniqueness_factor += 0.20
        if program_experience.get("research_conducted", False):
            uniqueness_factor += 0.15
        if program_experience.get("founded_organization", False):
            uniqueness_factor += 0.15
        selectivity_tier = program_experience.get("selectivity_tier", "accessible")
        if selectivity_tier in ["elite", "highly_selective"]:
            uniqueness_factor += 0.10
        uniqueness_factor = min(1.0, uniqueness_factor)

        # Spike contribution
        spike_contribution = "moderate"
        intended_major = student_context.get("intended_major", "")
        subjects_explored = program_experience.get("subjects_explored", [])
        if intended_major and subjects_explored:
            if any(intended_major.lower() in subj.lower() for subj in subjects_explored):
                if dimension_scores["academic_impact"] >= 0.75:
                    spike_contribution = "strong"

        # Essay potential
        essay_potential = "good"
        challenges = program_experience.get("challenges_overcome", [])
        insights = program_experience.get("personal_insights", [])
        if (len(challenges) >= 2 and len(insights) >= 2) or \
           dimension_scores["personal_impact"] >= 0.75:
            essay_potential = "excellent"
        elif len(challenges) >= 1 or len(insights) >= 1:
            essay_potential = "good"
        else:
            essay_potential = "limited"

        # Recommendation value
        recommendation_value = "none"
        recommendations_received = program_experience.get("recommendations_received", 0)
        if recommendations_received >= 2:
            recommendation_value = "strong"
        elif recommendations_received == 1:
            recommendation_value = "moderate"

        return {
            "narrative_strength": narrative_strength,
            "uniqueness_factor": round(uniqueness_factor, 3),
            "spike_contribution": spike_contribution,
            "essay_potential": essay_potential,
            "recommendation_value": recommendation_value
        }

    def _calculate_roi(
        self,
        program_experience: Dict[str, Any],
        dimension_scores: Dict[str, float],
        overall_impact_score: float
    ) -> Dict[str, Any]:
        """Calculate comprehensive ROI analysis"""

        cost = program_experience.get("cost", 0)
        financial_aid = program_experience.get("financial_aid_received", 0)
        total_investment = cost - financial_aid

        # Tangible returns
        tangible_returns = []

        college_credit = program_experience.get("college_credit_earned", 0)
        if college_credit > 0:
            tangible_returns.append(
                f"{college_credit} college credits (est. ${college_credit * 1500} value)"
            )

        if program_experience.get("publications_presentations", []):
            tangible_returns.append(
                f"{len(program_experience['publications_presentations'])} publication(s)/presentation(s)"
            )

        if program_experience.get("awards_recognition", []):
            tangible_returns.append(
                f"{len(program_experience['awards_recognition'])} award(s)/recognition(s)"
            )

        recommendations_received = program_experience.get("recommendations_received", 0)
        if recommendations_received > 0:
            tangible_returns.append(f"{recommendations_received} letter(s) of recommendation")

        # Intangible returns
        intangible_returns = []

        if program_experience.get("skills_learned", []):
            intangible_returns.append(
                f"{len(program_experience['skills_learned'])} new skills acquired"
            )

        if program_experience.get("mentors_gained", []):
            intangible_returns.append(
                f"{len(program_experience['mentors_gained'])} mentor relationship(s)"
            )

        if program_experience.get("career_clarity_gained", False):
            intangible_returns.append("Improved career clarity and direction")

        if dimension_scores["personal_impact"] >= 0.65:
            intangible_returns.append("Significant personal growth and confidence")

        # ROI assessment
        roi_assessment = "fair"
        if total_investment == 0:
            roi_assessment = "excellent"
        elif overall_impact_score >= 0.80:
            roi_assessment = "excellent"
        elif overall_impact_score >= 0.65:
            roi_assessment = "good"
        elif overall_impact_score >= 0.50:
            roi_assessment = "fair"
        else:
            roi_assessment = "limited"

        return {
            "total_investment": total_investment,
            "tangible_returns": tangible_returns,
            "intangible_returns": intangible_returns,
            "roi_assessment": roi_assessment
        }

    def _identify_strengths(
        self,
        dimension_scores: Dict[str, float],
        dimension_details: Dict[str, Dict[str, Any]]
    ) -> List[str]:
        """Identify key strengths from the program experience"""

        strengths = []

        # Top performing dimensions
        for dimension, score in sorted(
            dimension_scores.items(),
            key=lambda x: x[1],
            reverse=True
        ):
            if score >= 0.70:
                dimension_name = dimension.replace("_", " ").title()
                strengths.append(f"Strong {dimension_name} (score: {score:.2f})")

        # Specific achievements
        academic_details = dimension_details.get("academic_impact", {})
        if academic_details.get("college_credit_earned", 0) >= 3:
            strengths.append(
                f"Earned {academic_details['college_credit_earned']} college credits"
            )

        if academic_details.get("publications_presentations", []):
            strengths.append("Created publishable research/presentations")

        admissions_details = dimension_details.get("admissions_impact", {})
        if admissions_details.get("selectivity_tier") in ["elite", "highly_selective"]:
            strengths.append("Participated in highly selective program")

        if admissions_details.get("awards_recognition", []):
            strengths.append("Received awards or recognition")

        network_details = dimension_details.get("network_impact", {})
        if len(network_details.get("mentors_gained", [])) >= 2:
            strengths.append("Built strong mentor relationships")

        return strengths[:5]  # Top 5 strengths

    def _identify_growth_areas(
        self,
        dimension_scores: Dict[str, float],
        dimension_details: Dict[str, Dict[str, Any]],
        assessment_timing: str
    ) -> List[str]:
        """Identify areas for growth or improvement"""

        growth_areas = []

        # Low performing dimensions (only if assessment is during or pre)
        if assessment_timing in ["pre", "during"]:
            for dimension, score in dimension_scores.items():
                if score < 0.50:
                    dimension_name = dimension.replace("_", " ").title()
                    growth_areas.append(
                        f"Opportunity to strengthen {dimension_name}"
                    )

        # Specific opportunities
        network_details = dimension_details.get("network_impact", {})
        if len(network_details.get("mentors_gained", [])) == 0:
            growth_areas.append("Seek out mentor relationships")

        career_details = dimension_details.get("career_impact", {})
        if not career_details.get("career_clarity_gained", False):
            growth_areas.append("Explore career implications further")

        academic_details = dimension_details.get("academic_impact", {})
        if not academic_details.get("publications_presentations", []):
            if assessment_timing in ["pre", "during"]:
                growth_areas.append("Consider creating a presentation or publication")

        return growth_areas[:3]  # Top 3 growth areas

    def _generate_recommendations(
        self,
        program_experience: Dict[str, Any],
        dimension_scores: Dict[str, float],
        growth_areas: List[str],
        assessment_timing: str
    ) -> List[str]:
        """Generate actionable recommendations"""

        recommendations = []

        if assessment_timing == "pre":
            recommendations.append(
                "Set clear goals for academic learning and skill development"
            )
            recommendations.append(
                "Identify potential mentors and plan to build those relationships"
            )
            recommendations.append(
                "Keep a journal to track insights and challenges for future essays"
            )

        elif assessment_timing == "during":
            if dimension_scores["network_impact"] < 0.60:
                recommendations.append(
                    "Actively engage with instructors and peers to build network"
                )

            if dimension_scores["academic_impact"] < 0.60:
                recommendations.append(
                    "Seek additional learning opportunities or research projects"
                )

            recommendations.append(
                "Document your achievements and experiences regularly"
            )

        elif assessment_timing == "post":
            recommendations.append(
                "Request letters of recommendation while experience is fresh"
            )

            if dimension_scores["admissions_impact"] >= 0.65:
                recommendations.append(
                    "Feature this experience prominently in college applications"
                )

            recommendations.append(
                "Reflect on and articulate key learnings for essays"
            )

            if program_experience.get("mentors_gained", []):
                recommendations.append(
                    "Maintain relationships with mentors for ongoing guidance"
                )

        return recommendations

    def _create_impact_narrative(
        self,
        program_experience: Dict[str, Any],
        dimension_scores: Dict[str, float],
        overall_impact_score: float,
        impact_level: str
    ) -> str:
        """Create a narrative summary of program impact"""

        program_name = program_experience.get("program_name", "the program")

        # Opening
        narrative = f"Your experience with {program_name} demonstrates {impact_level} impact "
        narrative += f"(overall score: {overall_impact_score:.2f}). "

        # Top dimensions
        top_dimensions = sorted(
            dimension_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )[:2]

        top_dim_names = [dim.replace("_", " ") for dim, score in top_dimensions]
        narrative += f"The program excelled particularly in {top_dim_names[0]} "
        narrative += f"({top_dimensions[0][1]:.2f}) and {top_dim_names[1]} "
        narrative += f"({top_dimensions[1][1]:.2f}). "

        # Key outcomes
        if program_experience.get("skills_learned", []):
            skills_count = len(program_experience["skills_learned"])
            narrative += f"You developed {skills_count} new skills, "

        if program_experience.get("college_credit_earned", 0) > 0:
            credits = program_experience["college_credit_earned"]
            narrative += f"earned {credits} college credits, "

        if program_experience.get("publications_presentations", []):
            pubs_count = len(program_experience["publications_presentations"])
            narrative += f"created {pubs_count} publication(s)/presentation(s), "

        if program_experience.get("mentors_gained", []):
            mentors_count = len(program_experience["mentors_gained"])
            narrative += f"and built relationships with {mentors_count} mentor(s). "

        # Admissions value
        if dimension_scores["admissions_impact"] >= 0.70:
            narrative += "This experience will significantly strengthen your college applications "
            narrative += "and provide compelling material for essays and interviews."
        elif dimension_scores["admissions_impact"] >= 0.55:
            narrative += "This experience will add value to your college applications "
            narrative += "and contribute to your overall profile."

        return narrative
