"""
TYPE-031: Scholarship Discovery

Discovers scholarship opportunities matching student profiles.
"""

from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType
import logging

intelligence_logger = logging.getLogger('intelligence')


class ScholarshipDiscovery(BaseIntelligenceType):
    """Discovers scholarship opportunities for students"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-031",
            name="Scholarship Discovery",
            description="Discovers scholarship opportunities for students"
        )

        self.scoring_weights = {
            "eligibility_match": 0.30,
            "award_value": 0.25,
            "win_probability": 0.20,
            "application_effort": 0.15,
            "strategic_fit": 0.10
        }

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Discover scholarships for student"""

        student_profile = input_data.get("student_profile", {})
        scholarship_database = input_data.get("scholarship_database", [])
        discovery_focus = input_data.get("discovery_focus", "all")
        max_recommendations = input_data.get("max_recommendations", 15)

        intelligence_logger.info(
            f"Scholarship Discovery - Focus: {discovery_focus}, "
            f"Database size: {len(scholarship_database)}"
        )

        # Score all scholarships
        scored_scholarships = self._score_scholarships(
            scholarship_database,
            student_profile,
            discovery_focus
        )

        # Generate recommendations
        recommended_scholarships = self._generate_recommendations(
            scored_scholarships,
            student_profile,
            max_recommendations
        )

        # Create discovery summary
        discovery_summary = self._create_discovery_summary(recommended_scholarships)

        # Analyze by category
        category_breakdown = self._analyze_by_category(recommended_scholarships)

        # Calculate total potential value
        total_potential_value = self._calculate_total_potential_value(recommended_scholarships)

        # Generate strategic insights
        strategic_insights = self._generate_strategic_insights(
            recommended_scholarships,
            student_profile
        )

        # Identify quick wins, high value, best fit
        quick_wins = self._identify_quick_wins(recommended_scholarships)
        high_value = self._identify_high_value(recommended_scholarships)
        best_fit = self._identify_best_fit(recommended_scholarships)

        # Generate application timeline
        application_timeline = self._generate_application_timeline(recommended_scholarships)

        return {
            "triggered": True,
            "data": {
                "recommended_scholarships": recommended_scholarships,
                "discovery_summary": discovery_summary,
                "category_breakdown": category_breakdown,
                "total_potential_value": total_potential_value,
                "strategic_insights": strategic_insights,
                "quick_wins": quick_wins,
                "high_value": high_value,
                "best_fit": best_fit,
                "application_timeline": application_timeline
            }
        }

    def _score_scholarships(
        self,
        scholarships: List[Dict],
        student_profile: Dict,
        discovery_focus: str
    ) -> List[Dict]:
        """Score each scholarship for this student"""

        scored = []

        for scholarship in scholarships:
            eligibility_match = self._calculate_eligibility_match(scholarship, student_profile)

            # Skip if not eligible
            if eligibility_match < 0.5:
                continue

            award_value = self._calculate_award_value(scholarship)
            win_probability = self._calculate_win_probability(scholarship, student_profile)
            application_effort = self._calculate_application_effort(scholarship)
            strategic_fit = self._calculate_strategic_fit(scholarship, student_profile)

            # Calculate overall score based on focus
            if discovery_focus == "high_value":
                overall_score = (
                    award_value * 0.50 +
                    win_probability * 0.30 +
                    eligibility_match * 0.20
                )
            elif discovery_focus == "easy_win":
                overall_score = (
                    win_probability * 0.40 +
                    application_effort * 0.30 +
                    eligibility_match * 0.30
                )
            elif discovery_focus == "need_based":
                if scholarship.get("category") == "need_based":
                    overall_score = (
                        eligibility_match * 0.40 +
                        award_value * 0.35 +
                        win_probability * 0.25
                    )
                else:
                    continue
            elif discovery_focus == "merit":
                if scholarship.get("category") == "academic_merit":
                    overall_score = (
                        eligibility_match * 0.35 +
                        award_value * 0.35 +
                        win_probability * 0.30
                    )
                else:
                    continue
            else:  # "all"
                overall_score = (
                    eligibility_match * self.scoring_weights["eligibility_match"] +
                    award_value * self.scoring_weights["award_value"] +
                    win_probability * self.scoring_weights["win_probability"] +
                    application_effort * self.scoring_weights["application_effort"] +
                    strategic_fit * self.scoring_weights["strategic_fit"]
                )

            scored.append({
                **scholarship,
                "overall_score": round(overall_score, 2),
                "scoring_breakdown": {
                    "eligibility_match": round(eligibility_match, 2),
                    "award_value": round(award_value, 2),
                    "win_probability": round(win_probability, 2),
                    "application_effort": round(application_effort, 2),
                    "strategic_fit": round(strategic_fit, 2)
                }
            })

        scored.sort(key=lambda x: x["overall_score"], reverse=True)
        return scored

    def _calculate_eligibility_match(self, scholarship: Dict, student_profile: Dict) -> float:
        """Calculate eligibility match score"""

        score = 1.0
        requirements = scholarship.get("eligibility_requirements", {})

        # GPA requirement
        min_gpa = requirements.get("min_gpa", 0)
        student_gpa = student_profile.get("gpa", 0)
        if min_gpa > 0 and student_gpa < min_gpa:
            return 0.0

        # Test score requirement
        min_sat = requirements.get("min_sat", 0)
        student_sat = student_profile.get("test_scores", {}).get("sat", 0)
        if min_sat > 0 and student_sat < min_sat:
            return 0.0

        # Demographics
        required_demographics = requirements.get("demographics", {})
        student_demographics = student_profile.get("demographics", {})
        for key, required_value in required_demographics.items():
            if required_value and student_demographics.get(key) != required_value:
                return 0.0

        # Major requirement
        required_major = requirements.get("major")
        intended_major = student_profile.get("intended_major", "")
        if required_major and required_major.lower() not in intended_major.lower():
            score -= 0.3

        # Geographic requirement
        required_location = requirements.get("geographic_location")
        student_location = student_profile.get("geographic_location", "")
        if required_location and required_location.lower() not in student_location.lower():
            score -= 0.2

        # Service hours
        min_service = requirements.get("min_service_hours", 0)
        student_service = student_profile.get("service_hours", 0)
        if min_service > 0 and student_service < min_service:
            score -= 0.2

        return max(0.5, score)

    def _calculate_award_value(self, scholarship: Dict) -> float:
        """Calculate award value score"""

        amount = scholarship.get("award_amount", 0)
        renewable = scholarship.get("renewable", False)
        renewable_years = scholarship.get("renewable_years", 1) if renewable else 1

        total_value = amount * renewable_years

        if total_value >= 20000:
            return 1.0
        elif total_value >= 10000:
            return 0.8
        elif total_value >= 5000:
            return 0.6
        elif total_value >= 2000:
            return 0.4
        elif total_value >= 500:
            return 0.2
        else:
            return 0.1

    def _calculate_win_probability(self, scholarship: Dict, student_profile: Dict) -> float:
        """Calculate probability of winning"""

        competition_level = scholarship.get("competition_level", "moderate")

        base_probs = {
            "low": 0.80,
            "moderate": 0.50,
            "high": 0.20,
            "very_high": 0.05
        }

        base_prob = base_probs.get(competition_level, 0.50)

        # Adjust for student strength
        gpa = student_profile.get("gpa", 3.0)

        if gpa >= 3.8:
            base_prob = min(1.0, base_prob * 1.3)
        elif gpa >= 3.5:
            base_prob = min(1.0, base_prob * 1.1)
        elif gpa < 3.0:
            base_prob = base_prob * 0.8

        # Category adjustments
        category = scholarship.get("category", "")

        if category == "academic_merit" and gpa >= 3.7:
            base_prob = min(1.0, base_prob * 1.2)

        if category == "community_service":
            service_hours = student_profile.get("service_hours", 0)
            if service_hours >= 200:
                base_prob = min(1.0, base_prob * 1.3)
            elif service_hours >= 100:
                base_prob = min(1.0, base_prob * 1.1)

        return base_prob

    def _calculate_application_effort(self, scholarship: Dict) -> float:
        """Calculate application effort score (higher = easier)"""

        requirements = scholarship.get("application_requirements", {})

        needs_essay = requirements.get("essay", False)
        essay_count = requirements.get("essay_count", 1) if needs_essay else 0
        needs_recommendations = requirements.get("recommendations", False)
        rec_count = requirements.get("recommendation_count", 1) if needs_recommendations else 0
        needs_portfolio = requirements.get("portfolio", False)
        needs_interview = requirements.get("interview", False)

        effort_score = 1.0

        if essay_count >= 3:
            effort_score -= 0.40
        elif essay_count >= 2:
            effort_score -= 0.25
        elif essay_count >= 1:
            effort_score -= 0.15

        if rec_count >= 2:
            effort_score -= 0.20
        elif rec_count >= 1:
            effort_score -= 0.10

        if needs_portfolio:
            effort_score -= 0.15

        if needs_interview:
            effort_score -= 0.10

        return max(0.1, effort_score)

    def _calculate_strategic_fit(self, scholarship: Dict, student_profile: Dict) -> float:
        """Calculate strategic fit with student goals"""

        score = 0.5

        scholarship_major = scholarship.get("major_focus", "")
        intended_major = student_profile.get("intended_major", "")

        if scholarship_major and intended_major:
            if scholarship_major.lower() in intended_major.lower():
                score += 0.30

        target_schools = student_profile.get("target_schools", [])
        if any("ivy" in school.lower() or "stanford" in school.lower()
               for school in target_schools):
            if scholarship.get("award_amount", 0) >= 10000:
                score += 0.20

        return min(1.0, score)

    def _generate_recommendations(
        self,
        scored_scholarships: List[Dict],
        student_profile: Dict,
        max_recommendations: int
    ) -> List[Dict]:
        """Generate top N recommendations"""

        recommendations = []

        for scholarship in scored_scholarships[:max_recommendations]:
            total_value = scholarship.get("award_amount", 0) * (
                scholarship.get("renewable_years", 1) if scholarship.get("renewable", False) else 1
            )

            recommendation = {
                "scholarship_name": scholarship.get("name", ""),
                "category": scholarship.get("category", ""),
                "award_amount": scholarship.get("award_amount", 0),
                "renewable": scholarship.get("renewable", False),
                "renewable_years": scholarship.get("renewable_years", 1),
                "total_value": total_value,
                "competition_level": scholarship.get("competition_level", ""),
                "overall_score": scholarship["overall_score"],
                "scoring_breakdown": scholarship["scoring_breakdown"],
                "deadline": scholarship.get("deadline", ""),
                "application_requirements": scholarship.get("application_requirements", {}),
                "why_recommended": self._generate_recommendation_rationale(scholarship)
            }

            recommendations.append(recommendation)

        return recommendations

    def _generate_recommendation_rationale(self, scholarship: Dict) -> str:
        """Generate rationale for recommendation"""

        scores = scholarship.get("scoring_breakdown", {})
        max_factor = max(scores.items(), key=lambda x: x[1])
        factor_name, factor_score = max_factor

        if factor_name == "eligibility_match" and factor_score >= 0.9:
            return "Perfect eligibility match - you meet all requirements"
        elif factor_name == "award_value" and factor_score >= 0.8:
            return f"High-value scholarship (${scholarship.get('award_amount', 0):,})"
        elif factor_name == "win_probability" and factor_score >= 0.7:
            return "Strong chance of winning based on your profile"
        elif factor_name == "application_effort" and factor_score >= 0.8:
            return "Quick application with good return on effort"
        else:
            return "Well-rounded fit for your profile"

    def _create_discovery_summary(self, recommendations: List[Dict]) -> Dict:
        """Create discovery summary"""

        if not recommendations:
            return {
                "total_scholarships": 0,
                "average_score": 0.0,
                "top_category": None,
                "renewable_scholarships": 0,
                "high_value_scholarships": 0,
                "low_competition_scholarships": 0
            }

        avg_score = sum(r["overall_score"] for r in recommendations) / len(recommendations)

        categories = [r["category"] for r in recommendations]
        top_category = max(set(categories), key=categories.count) if categories else None

        renewable_count = sum(1 for r in recommendations if r["renewable"])
        high_value_count = sum(1 for r in recommendations if r["award_amount"] >= 5000)
        low_competition_count = sum(
            1 for r in recommendations
            if r["competition_level"] == "low"
        )

        return {
            "total_scholarships": len(recommendations),
            "average_score": round(avg_score, 2),
            "top_category": top_category,
            "renewable_scholarships": renewable_count,
            "high_value_scholarships": high_value_count,
            "low_competition_scholarships": low_competition_count
        }

    def _analyze_by_category(self, recommendations: List[Dict]) -> Dict:
        """Analyze recommendations by category"""

        category_data = {}

        for rec in recommendations:
            category = rec["category"]
            if category not in category_data:
                category_data[category] = {
                    "count": 0,
                    "total_value": 0,
                    "scholarships": []
                }

            category_data[category]["count"] += 1
            category_data[category]["total_value"] += rec["award_amount"]
            category_data[category]["scholarships"].append(rec["scholarship_name"])

        return category_data

    def _calculate_total_potential_value(self, recommendations: List[Dict]) -> int:
        """Calculate total potential scholarship value"""

        total = sum(r["total_value"] for r in recommendations)
        return total

    def _generate_strategic_insights(
        self,
        recommendations: List[Dict],
        student_profile: Dict
    ) -> List[str]:
        """Generate strategic insights"""

        insights = []

        total_value = sum(r["total_value"] for r in recommendations)
        if total_value >= 50000:
            insights.append(f"Total potential value: ${total_value:,} - significant financial impact")
        elif total_value >= 20000:
            insights.append(f"Total potential value: ${total_value:,} - solid financial support")

        categories = set(r["category"] for r in recommendations)
        if len(categories) >= 4:
            insights.append(f"Diverse opportunities across {len(categories)} categories")

        easy_scholarships = sum(
            1 for r in recommendations
            if r["scoring_breakdown"]["application_effort"] >= 0.7
        )
        if easy_scholarships >= 3:
            insights.append(f"{easy_scholarships} scholarships require minimal effort - quick wins")

        renewable_count = sum(1 for r in recommendations if r["renewable"])
        if renewable_count >= 3:
            insights.append(f"{renewable_count} renewable scholarships - multi-year value")

        return insights

    def _identify_quick_wins(self, recommendations: List[Dict]) -> List[Dict]:
        """Identify quick win scholarships"""

        quick_wins = []

        for rec in recommendations:
            effort = rec["scoring_breakdown"]["application_effort"]
            win_prob = rec["scoring_breakdown"]["win_probability"]

            if effort >= 0.7 and win_prob >= 0.5:
                quick_wins.append({
                    "scholarship_name": rec["scholarship_name"],
                    "award_amount": rec["award_amount"],
                    "application_effort": "Low",
                    "win_probability": "Good",
                    "rationale": "Easy application with solid chance of winning"
                })

        return quick_wins[:3]

    def _identify_high_value(self, recommendations: List[Dict]) -> List[Dict]:
        """Identify high-value scholarships"""

        high_value = []

        for rec in recommendations:
            if rec["award_amount"] >= 5000:
                high_value.append({
                    "scholarship_name": rec["scholarship_name"],
                    "award_amount": rec["award_amount"],
                    "renewable": rec["renewable"],
                    "total_value": rec["total_value"],
                    "rationale": f"${rec['total_value']:,} total value"
                })

        high_value.sort(key=lambda x: x["total_value"], reverse=True)
        return high_value[:5]

    def _identify_best_fit(self, recommendations: List[Dict]) -> List[Dict]:
        """Identify best fit scholarships"""

        best_fit = []

        for rec in recommendations[:5]:
            best_fit.append({
                "scholarship_name": rec["scholarship_name"],
                "overall_score": rec["overall_score"],
                "award_amount": rec["award_amount"],
                "why_best_fit": rec["why_recommended"]
            })

        return best_fit

    def _generate_application_timeline(self, recommendations: List[Dict]) -> Dict:
        """Generate application timeline"""

        immediate = []
        near_term = []
        later = []

        for rec in recommendations:
            deadline = rec.get("deadline", "")
            if "month" in deadline.lower() or "week" in deadline.lower():
                immediate.append(rec["scholarship_name"])
            elif deadline:
                near_term.append(rec["scholarship_name"])
            else:
                later.append(rec["scholarship_name"])

        return {
            "immediate_applications": {
                "timeframe": "Next 4 weeks",
                "scholarships": immediate[:3],
                "priority": "High"
            },
            "near_term_applications": {
                "timeframe": "Next 2-3 months",
                "scholarships": near_term[:4],
                "priority": "Medium"
            },
            "later_applications": {
                "timeframe": "3+ months",
                "scholarships": later[:3],
                "priority": "Plan ahead"
            }
        }
