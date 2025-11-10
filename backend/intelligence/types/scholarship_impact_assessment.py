"""
TYPE-033: Scholarship Impact Assessment

Evaluates the impact and significance of scholarship awards across multiple
dimensions including financial, academic, career, recognition, stress, and
network dimensions. Provides comprehensive analysis for student planning.
"""

from typing import Dict, Any, List
import logging
from backend.intelligence.types.base import BaseIntelligenceType

intelligence_logger = logging.getLogger('intelligence')


class ScholarshipImpactAssessment(BaseIntelligenceType):
    """Assesses scholarship impact across multiple dimensions"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-033",
            name="Scholarship Impact Assessment",
            description="Evaluates impact and significance of scholarship awards"
        )

        # Dimension weights
        self.dimension_weights = {
            "financial_impact": 0.30,
            "academic_impact": 0.25,
            "career_impact": 0.20,
            "recognition_impact": 0.10,
            "stress_reduction": 0.10,
            "network_impact": 0.05
        }

        # Impact level thresholds
        self.impact_levels = {
            "life_changing": 0.85,
            "significant": 0.70,
            "meaningful": 0.55,
            "helpful": 0.40,
            "minimal": 0.0
        }

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Assess scholarship impact

        Args:
            input_data: {
                "scholarship_award": {
                    "scholarship_name": str,
                    "award_amount": float,
                    "renewable_years": int,
                    "coverage_type": str,  # tuition, room_board, supplies, books, all
                    "merit_based": bool,
                    "need_based": bool,
                    "restrictions": list[str],
                    "requirements": list[str]
                },
                "student_context": {
                    "current_financial_aid": float,
                    "total_education_cost": float,
                    "family_efc": float,
                    "current_debt_projected": float,
                    "career_earnings_potential": float,
                    "target_schools": list[str],
                    "intended_major": str
                },
                "assessment_timing": str  # pre-award, post-award, retrospective
            }

        Returns:
            {
                "triggered": bool,
                "data": {
                    "overall_impact_score": float,
                    "impact_level": str,
                    "dimension_scores": {...},
                    "financial_analysis": {...},
                    "opportunity_analysis": {...},
                    "long_term_value": {...},
                    "recognition_value": {...},
                    "recommendations": [...],
                    "success_indicators": [...]
                }
            }
        """
        try:
            scholarship_award = input_data["scholarship_award"]
            student_context = input_data.get("student_context", {})
            assessment_timing = input_data.get("assessment_timing", "post-award")

            intelligence_logger.info(
                f"Assessing impact for scholarship: {scholarship_award.get('scholarship_name')} "
                f"(amount: ${scholarship_award.get('award_amount')}, timing: {assessment_timing})"
            )

            # Calculate dimension scores
            dimension_scores = self._calculate_dimension_scores(
                scholarship_award,
                student_context,
                assessment_timing
            )

            # Calculate overall impact
            overall_impact_score = sum(
                score * self.dimension_weights[dimension]
                for dimension, score in dimension_scores.items()
            )

            # Determine impact level
            impact_level = self._determine_impact_level(overall_impact_score)

            # Generate detailed analyses
            financial_analysis = self._analyze_financial_impact(
                scholarship_award,
                student_context
            )

            opportunity_analysis = self._analyze_opportunities(
                scholarship_award,
                student_context,
                dimension_scores
            )

            long_term_value = self._analyze_long_term_value(
                scholarship_award,
                student_context,
                financial_analysis
            )

            recognition_value = self._analyze_recognition_value(
                scholarship_award,
                student_context
            )

            # Generate recommendations
            recommendations = self._generate_recommendations(
                scholarship_award,
                student_context,
                dimension_scores,
                assessment_timing
            )

            # Identify success indicators
            success_indicators = self._identify_success_indicators(
                scholarship_award,
                student_context,
                dimension_scores
            )

            return {
                "triggered": True,
                "data": {
                    "overall_impact_score": round(overall_impact_score, 3),
                    "impact_level": impact_level,
                    "dimension_scores": {k: round(v, 3) for k, v in dimension_scores.items()},
                    "financial_analysis": financial_analysis,
                    "opportunity_analysis": opportunity_analysis,
                    "long_term_value": long_term_value,
                    "recognition_value": recognition_value,
                    "recommendations": recommendations,
                    "success_indicators": success_indicators
                }
            }

        except Exception as e:
            intelligence_logger.error(f"Error in Scholarship Impact Assessment: {str(e)}")
            return {"triggered": False, "error": str(e)}

    def _calculate_dimension_scores(
        self,
        scholarship_award: Dict[str, Any],
        student_context: Dict[str, Any],
        assessment_timing: str
    ) -> Dict[str, float]:
        """Calculate impact scores for each dimension"""

        scores = {}

        # Financial Impact
        scores["financial_impact"] = self._calculate_financial_impact(
            scholarship_award,
            student_context
        )

        # Academic Impact
        scores["academic_impact"] = self._calculate_academic_impact(
            scholarship_award,
            student_context
        )

        # Career Impact
        scores["career_impact"] = self._calculate_career_impact(
            scholarship_award,
            student_context
        )

        # Recognition Impact
        scores["recognition_impact"] = self._calculate_recognition_impact(
            scholarship_award
        )

        # Stress Reduction
        scores["stress_reduction"] = self._calculate_stress_reduction(
            scholarship_award,
            student_context
        )

        # Network Impact
        scores["network_impact"] = self._calculate_network_impact(
            scholarship_award
        )

        return scores

    def _calculate_financial_impact(
        self,
        scholarship_award: Dict[str, Any],
        student_context: Dict[str, Any]
    ) -> float:
        """Calculate financial impact dimension"""

        score = 0.0
        award_amount = scholarship_award.get("award_amount", 0)
        total_cost = student_context.get("total_education_cost", 1)
        renewable_years = scholarship_award.get("renewable_years", 1)

        # Base score on coverage percentage
        total_award_value = award_amount * renewable_years
        coverage_percentage = (total_award_value / total_cost) if total_cost > 0 else 0

        if coverage_percentage >= 0.75:
            score += 0.40
        elif coverage_percentage >= 0.50:
            score += 0.30
        elif coverage_percentage >= 0.25:
            score += 0.20
        elif coverage_percentage >= 0.10:
            score += 0.10

        # Bonus for full tuition coverage
        if scholarship_award.get("coverage_type") == "all":
            score += 0.20

        # Consider family EFC
        family_efc = student_context.get("family_efc", 0)
        if family_efc > 0 and award_amount > family_efc:
            score += 0.15

        # Renewable scholarship bonus
        if renewable_years >= 4:
            score += 0.15
        elif renewable_years >= 2:
            score += 0.08

        return min(1.0, score)

    def _calculate_academic_impact(
        self,
        scholarship_award: Dict[str, Any],
        student_context: Dict[str, Any]
    ) -> float:
        """Calculate academic impact dimension"""

        score = 0.0

        # Merit-based scholarship indicates academic achievement
        if scholarship_award.get("merit_based", False):
            score += 0.30

        # Check requirements
        requirements = scholarship_award.get("requirements", [])
        if requirements:
            score += min(0.15, len(requirements) * 0.08)

        # No restrictions score bonus
        restrictions = scholarship_award.get("restrictions", [])
        if not restrictions:
            score += 0.15
        else:
            # Fewer restrictions = more flexibility
            if len(restrictions) <= 2:
                score += 0.10

        # Intended major alignment (if major is required)
        intended_major = student_context.get("intended_major", "")
        if intended_major and scholarship_award.get("major_specific", False):
            score += 0.15

        return min(1.0, score)

    def _calculate_career_impact(
        self,
        scholarship_award: Dict[str, Any],
        student_context: Dict[str, Any]
    ) -> float:
        """Calculate career impact dimension"""

        score = 0.0

        # Scholarship that enables career-focused education
        award_amount = scholarship_award.get("award_amount", 0)
        earnings_potential = student_context.get("career_earnings_potential", 0)

        # Higher award = more career focus ability
        if award_amount >= 10000:
            score += 0.20
        elif award_amount >= 5000:
            score += 0.12

        # Enable debt-free or low-debt graduation
        current_debt = student_context.get("current_debt_projected", 0)
        total_cost = student_context.get("total_education_cost", 1)
        renewable_years = scholarship_award.get("renewable_years", 1)
        total_award = award_amount * renewable_years

        if current_debt > 0:
            debt_reduction = total_award / current_debt
            if debt_reduction >= 0.5:
                score += 0.20
            elif debt_reduction >= 0.25:
                score += 0.10

        # Earnings potential leverage
        if earnings_potential > 0 and award_amount > 0:
            if (award_amount * renewable_years) >= (earnings_potential * 0.05):
                score += 0.15

        return min(1.0, score)

    def _calculate_recognition_impact(
        self,
        scholarship_award: Dict[str, Any]
    ) -> float:
        """Calculate recognition impact dimension"""

        score = 0.0

        # Competitive/selective scholarship bonus
        scholarship_name = scholarship_award.get("scholarship_name", "")

        if scholarship_award.get("merit_based", False):
            score += 0.25

        # National or prestigious scholarships
        prestigious_keywords = ["national", "distinguished", "excellence", "honor", "presidential"]
        if any(keyword.lower() in scholarship_name.lower() for keyword in prestigious_keywords):
            score += 0.30

        # Award amount as proxy for selectivity
        award_amount = scholarship_award.get("award_amount", 0)
        if award_amount >= 20000:
            score += 0.20
        elif award_amount >= 10000:
            score += 0.12

        # Need-based reduces recognition slightly
        if scholarship_award.get("need_based", False):
            score += 0.15

        return min(1.0, score)

    def _calculate_stress_reduction(
        self,
        scholarship_award: Dict[str, Any],
        student_context: Dict[str, Any]
    ) -> float:
        """Calculate stress reduction dimension"""

        score = 0.0
        award_amount = scholarship_award.get("award_amount", 0)
        total_cost = student_context.get("total_education_cost", 1)
        current_debt = student_context.get("current_debt_projected", 0)

        # Significant financial relief
        if award_amount >= (total_cost * 0.25):
            score += 0.35
        elif award_amount >= (total_cost * 0.10):
            score += 0.20

        # Reduces projected debt
        if current_debt > 0 and award_amount > 0:
            if award_amount >= (current_debt * 0.5):
                score += 0.30
            elif award_amount >= (current_debt * 0.25):
                score += 0.20

        # Renewable = peace of mind
        if scholarship_award.get("renewable_years", 1) >= 2:
            score += 0.15

        return min(1.0, score)

    def _calculate_network_impact(
        self,
        scholarship_award: Dict[str, Any]
    ) -> float:
        """Calculate network impact dimension"""

        score = 0.0

        # Prestigious scholarships often include networking
        scholarship_name = scholarship_award.get("scholarship_name", "")
        network_keywords = ["fellowship", "honor", "presidential", "distinguished"]

        if any(keyword.lower() in scholarship_name.lower() for keyword in network_keywords):
            score += 0.40

        # Merit-based often includes network
        if scholarship_award.get("merit_based", False):
            score += 0.20

        # Higher awards often include networking opportunities
        award_amount = scholarship_award.get("award_amount", 0)
        if award_amount >= 15000:
            score += 0.25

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

    def _analyze_financial_impact(
        self,
        scholarship_award: Dict[str, Any],
        student_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze financial impact in detail"""

        award_amount = scholarship_award.get("award_amount", 0)
        renewable_years = scholarship_award.get("renewable_years", 1)
        total_cost = student_context.get("total_education_cost", 1)
        current_debt = student_context.get("current_debt_projected", 0)

        total_award = award_amount * renewable_years
        coverage_percentage = (total_award / total_cost * 100) if total_cost > 0 else 0

        # Estimate interest saved (5% average loan interest)
        interest_rate = 0.05
        debt_prevented = total_award
        interest_saved = debt_prevented * interest_rate * (renewable_years / 2)

        return {
            "total_scholarship_value": round(total_award, 2),
            "coverage_percentage": round(coverage_percentage, 1),
            "debt_prevented": round(debt_prevented, 2),
            "interest_saved": round(interest_saved, 2),
            "remaining_funding_gap": round(max(0, total_cost - total_award), 2),
            "debt_reduction_percentage": round(
                (total_award / current_debt * 100) if current_debt > 0 else 0, 1
            )
        }

    def _analyze_opportunities(
        self,
        scholarship_award: Dict[str, Any],
        student_context: Dict[str, Any],
        dimension_scores: Dict[str, float]
    ) -> Dict[str, Any]:
        """Analyze opportunities enabled by scholarship"""

        opportunities = []

        # Study abroad opportunity
        award_amount = scholarship_award.get("award_amount", 0)
        if award_amount >= 5000:
            opportunities.append("May enable study abroad or exchange programs")

        # Research opportunity
        if dimension_scores["academic_impact"] >= 0.60:
            opportunities.append("Can focus on research and academic pursuits")

        # Internship opportunity
        if award_amount >= 3000:
            opportunities.append("Can pursue unpaid internships in field")

        # Leadership roles
        if scholarship_award.get("merit_based", False):
            opportunities.append("Position for leadership roles and honors")

        # No work requirement
        if not any("work" in r.lower() for r in scholarship_award.get("requirements", [])):
            opportunities.append("No work requirement allows focus on academics")

        return {
            "opportunities": opportunities,
            "enables_focus_on_academics": dimension_scores["academic_impact"] >= 0.60,
            "enables_career_exploration": dimension_scores["career_impact"] >= 0.50,
            "enables_networking": dimension_scores["network_impact"] >= 0.40
        }

    def _analyze_long_term_value(
        self,
        scholarship_award: Dict[str, Any],
        student_context: Dict[str, Any],
        financial_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze long-term value of scholarship"""

        interest_saved = financial_analysis["interest_saved"]
        total_award = financial_analysis["total_scholarship_value"]
        earnings_potential = student_context.get("career_earnings_potential", 0)

        # Calculate lifetime value
        lifetime_value = total_award + interest_saved

        # Career impact multiplier
        career_multiplier = 1.0
        if earnings_potential > 50000:
            career_multiplier = 1.5
        elif earnings_potential > 75000:
            career_multiplier = 2.0

        lifetime_impact = lifetime_value * career_multiplier

        return {
            "total_financial_value": round(lifetime_value, 2),
            "debt_free_graduation_possible": financial_analysis["remaining_funding_gap"] <= 5000,
            "projected_lifetime_impact": round(lifetime_impact, 2),
            "earning_power_increase": "significant" if earnings_potential > 60000 else "moderate"
        }

    def _analyze_recognition_value(
        self,
        scholarship_award: Dict[str, Any],
        student_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze recognition value of scholarship"""

        scholarship_name = scholarship_award.get("scholarship_name", "")
        is_merit_based = scholarship_award.get("merit_based", False)
        is_national = "national" in scholarship_name.lower()

        admissions_value = "moderate"
        if is_merit_based and is_national:
            admissions_value = "high"
        elif is_merit_based:
            admissions_value = "moderate"
        else:
            admissions_value = "low"

        return {
            "admissions_value": admissions_value,
            "merit_based": is_merit_based,
            "is_national_recognition": is_national,
            "essay_potential": "Strong merit-based award demonstrates achievement" if is_merit_based else "Less relevant for essays",
            "resume_value": "Significant" if is_merit_based or is_national else "Minimal"
        }

    def _generate_recommendations(
        self,
        scholarship_award: Dict[str, Any],
        student_context: Dict[str, Any],
        dimension_scores: Dict[str, float],
        assessment_timing: str
    ) -> List[str]:
        """Generate actionable recommendations"""

        recommendations = []

        if assessment_timing == "pre-award":
            recommendations.append("Apply for this scholarship - strong financial impact potential")
            recommendations.append("Understand all requirements and restrictions before applying")
            recommendations.append("Prepare documentation early to support strong application")

        elif assessment_timing == "post-award":
            if dimension_scores["academic_impact"] >= 0.60:
                recommendations.append("Maintain strong academic performance to keep scholarship")

            if dimension_scores["career_impact"] >= 0.60:
                recommendations.append("Use freed financial resources to pursue internships")

            if not any("work" in r.lower() for r in scholarship_award.get("requirements", [])):
                recommendations.append("Consider volunteering or research instead of work")

            recommendations.append("Build relationships with scholarship organization")

        recommendations.append("Monitor scholarship requirements yearly")
        recommendations.append("Document achievement using this scholarship for future applications")

        return recommendations

    def _identify_success_indicators(
        self,
        scholarship_award: Dict[str, Any],
        student_context: Dict[str, Any],
        dimension_scores: Dict[str, float]
    ) -> List[str]:
        """Identify indicators of successful scholarship utilization"""

        indicators = []

        # Financial success indicator
        if dimension_scores["financial_impact"] >= 0.70:
            indicators.append("Significant financial burden reduction achieved")

        # Academic success indicator
        if dimension_scores["academic_impact"] >= 0.70:
            indicators.append("Ability to focus on rigorous academic coursework")

        # Career success indicator
        if dimension_scores["career_impact"] >= 0.70:
            indicators.append("Freedom to pursue internships and career exploration")

        # Stress reduction
        if dimension_scores["stress_reduction"] >= 0.70:
            indicators.append("Substantial reduction in financial stress")

        # Recognition
        if dimension_scores["recognition_impact"] >= 0.70:
            indicators.append("Award demonstrates significant achievement or merit")

        # Network
        if dimension_scores["network_impact"] >= 0.70:
            indicators.append("Access to scholarship-affiliated network and mentors")

        return indicators
