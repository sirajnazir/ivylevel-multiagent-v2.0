"""TYPE-028: Program Discovery

Discovers summer programs, research opportunities, and academic enrichment.
"""

from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType
import time
from backend.utils.logger import intelligence_logger


class ProgramDiscovery(BaseIntelligenceType):
    """TYPE-028: Program Discovery"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-028",
            name="Program Discovery",
            description="Discovers summer programs and academic opportunities"
        )

        # Program categories
        self.program_categories = [
            "research",
            "academic_enrichment",
            "leadership",
            "career_exploration",
            "pre_college",
            "competition_prep",
            "service",
            "arts"
        ]

        # Discovery scoring weights
        self.scoring_weights = {
            "interest_alignment": 0.25,
            "strategic_value": 0.25,
            "selectivity_fit": 0.20,
            "financial_feasibility": 0.15,
            "timeline_fit": 0.10,
            "growth_potential": 0.05
        }

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Discover programs for student"""
        start_time = time.time()

        student_profile = input_data.get("student_profile", {})
        program_database = input_data.get("program_database", [])
        discovery_focus = input_data.get("discovery_focus", "all")
        max_recommendations = input_data.get("max_recommendations", 12)
        student_id = input_data.get("student_id", "unknown")

        # Score all programs
        scored_programs = self._score_programs(
            program_database,
            student_profile,
            discovery_focus
        )

        # Generate recommendations
        recommended_programs = self._generate_recommendations(
            scored_programs,
            student_profile,
            max_recommendations
        )

        # Create discovery summary
        discovery_summary = self._create_discovery_summary(
            recommended_programs,
            student_profile
        )

        # Analyze by category
        category_breakdown = self._analyze_by_category(
            recommended_programs
        )

        # Analyze tier distribution
        tier_distribution = self._analyze_tier_distribution(
            recommended_programs
        )

        # Generate strategic insights
        strategic_insights = self._generate_strategic_insights(
            recommended_programs,
            student_profile
        )

        # Categorize by selectivity
        reach_programs = self._identify_reach_programs(
            recommended_programs,
            student_profile
        )

        target_programs = self._identify_target_programs(
            recommended_programs,
            student_profile
        )

        safety_programs = self._identify_safety_programs(
            recommended_programs,
            student_profile
        )

        # Financial summary
        financial_summary = self._create_financial_summary(
            recommended_programs,
            student_profile
        )

        result = {
            "triggered": True,
            "data": {
                "recommended_programs": recommended_programs,
                "discovery_summary": discovery_summary,
                "category_breakdown": category_breakdown,
                "tier_distribution": tier_distribution,
                "strategic_insights": strategic_insights,
                "reach_programs": reach_programs,
                "target_programs": target_programs,
                "safety_programs": safety_programs,
                "financial_summary": financial_summary,
                "execution_time": time.time() - start_time
            }
        }

        # Log discovery
        intelligence_logger.log_intelligence_execution(
            type_code=self.type_code,
            input_data={
                "programs_considered": len(program_database),
                "recommendations_generated": len(recommended_programs),
                "discovery_focus": discovery_focus
            },
            output_data=result["data"],
            execution_time=time.time() - start_time,
            student_id=student_id
        )

        return result

    def _score_programs(
        self,
        programs: List[Dict],
        student_profile: Dict,
        discovery_focus: str
    ) -> List[Dict]:
        """Score each program for this student"""

        scored = []

        for program in programs:
            # Calculate scoring factors
            interest_alignment = self._calculate_interest_alignment(program, student_profile)
            strategic_value = self._calculate_strategic_value(program, student_profile)
            selectivity_fit = self._calculate_selectivity_fit(program, student_profile)
            financial_feasibility = self._calculate_financial_feasibility(program, student_profile)
            timeline_fit = self._calculate_timeline_fit(program, student_profile)
            growth_potential = self._calculate_growth_potential(program, student_profile)

            # Calculate overall score based on discovery focus
            if discovery_focus == "research":
                overall_score = (
                    interest_alignment * 0.30 +
                    strategic_value * 0.30 +
                    selectivity_fit * 0.20 +
                    growth_potential * 0.20
                ) if program.get("category") == "research" else 0
            elif discovery_focus == "competitive":
                overall_score = (
                    strategic_value * 0.40 +
                    selectivity_fit * 0.30 +
                    interest_alignment * 0.20 +
                    growth_potential * 0.10
                ) if program.get("selectivity_tier") in ["elite", "highly_selective"] else 0
            elif discovery_focus == "affordable":
                overall_score = (
                    financial_feasibility * 0.40 +
                    interest_alignment * 0.25 +
                    strategic_value * 0.20 +
                    timeline_fit * 0.15
                )
            elif discovery_focus == "local":
                local_match = program.get("location_type") in ["commuter", "local"]
                overall_score = (
                    interest_alignment * 0.30 +
                    financial_feasibility * 0.30 +
                    strategic_value * 0.20 +
                    timeline_fit * 0.20
                ) if local_match else 0
            else:  # "all"
                overall_score = (
                    interest_alignment * self.scoring_weights["interest_alignment"] +
                    strategic_value * self.scoring_weights["strategic_value"] +
                    selectivity_fit * self.scoring_weights["selectivity_fit"] +
                    financial_feasibility * self.scoring_weights["financial_feasibility"] +
                    timeline_fit * self.scoring_weights["timeline_fit"] +
                    growth_potential * self.scoring_weights["growth_potential"]
                )

            if overall_score > 0:  # Only include if scored above 0
                scored.append({
                    **program,
                    "overall_score": round(overall_score, 2),
                    "scoring_breakdown": {
                        "interest_alignment": round(interest_alignment, 2),
                        "strategic_value": round(strategic_value, 2),
                        "selectivity_fit": round(selectivity_fit, 2),
                        "financial_feasibility": round(financial_feasibility, 2),
                        "timeline_fit": round(timeline_fit, 2),
                        "growth_potential": round(growth_potential, 2)
                    }
                })

        # Sort by overall score
        scored.sort(key=lambda x: x["overall_score"], reverse=True)

        return scored

    def _calculate_interest_alignment(
        self,
        program: Dict,
        student_profile: Dict
    ) -> float:
        """Calculate interest alignment score"""

        student_interests = [i.lower() for i in student_profile.get("interests", [])]
        student_strengths = [s.lower() for s in student_profile.get("academic_strengths", [])]

        program_subjects = [s.lower() for s in program.get("subjects", [])]
        program_keywords = [k.lower() for k in program.get("keywords", [])]

        if not student_interests and not student_strengths:
            return 0.5  # Neutral if no preferences

        score = 0.3  # Base

        # Check interest matches
        interest_matches = sum(
            1 for interest in student_interests
            if any(interest in item
                   for item in program_subjects + program_keywords)
        )

        if interest_matches >= 2:
            score += 0.40
        elif interest_matches >= 1:
            score += 0.25

        # Check strength matches
        strength_matches = sum(
            1 for strength in student_strengths
            if any(strength in item
                   for item in program_subjects + program_keywords)
        )

        if strength_matches >= 1:
            score += 0.20

        return min(1.0, score)

    def _calculate_strategic_value(
        self,
        program: Dict,
        student_profile: Dict
    ) -> float:
        """Calculate strategic value for college admissions"""

        selectivity_tier = program.get("selectivity_tier", "accessible")
        prestige_value = program.get("prestige_value", 0.5)
        college_credit = program.get("college_credit", False)

        # Adjust for target schools
        target_schools = student_profile.get("target_schools", [])
        targeting_top_schools = any(
            school.lower() in ["harvard", "stanford", "mit", "yale", "princeton"]
            for school in target_schools
        )

        if targeting_top_schools:
            # Top schools value highly selective programs
            tier_values = {
                "elite": 1.0,
                "highly_selective": 0.85,
                "selective": 0.65,
                "accessible": 0.45,
                "open": 0.25
            }
            strategic_value = tier_values.get(selectivity_tier, 0.5)
            strategic_value = (strategic_value * 0.60 + prestige_value * 0.40)
        else:
            # Other schools value good programs and credit
            strategic_value = prestige_value * 0.70
            if college_credit:
                strategic_value += 0.30

        return min(1.0, strategic_value)

    def _calculate_selectivity_fit(
        self,
        program: Dict,
        student_profile: Dict
    ) -> float:
        """Calculate selectivity fit score"""

        program_selectivity = program.get("selectivity_tier", "accessible")
        ivyscore = student_profile.get("ivyscore", 0.5)
        grade = student_profile.get("grade", 10)

        # Map IvyScore to appropriate program tiers
        if ivyscore >= 0.85:
            tier_fits = {
                "elite": 1.0,
                "highly_selective": 0.90,
                "selective": 0.70,
                "accessible": 0.50,
                "open": 0.30
            }
        elif ivyscore >= 0.70:
            tier_fits = {
                "elite": 0.70,
                "highly_selective": 1.0,
                "selective": 0.90,
                "accessible": 0.60,
                "open": 0.40
            }
        elif ivyscore >= 0.55:
            tier_fits = {
                "elite": 0.40,
                "highly_selective": 0.70,
                "selective": 1.0,
                "accessible": 0.80,
                "open": 0.50
            }
        else:
            tier_fits = {
                "elite": 0.20,
                "highly_selective": 0.40,
                "selective": 0.70,
                "accessible": 1.0,
                "open": 0.80
            }

        # Adjust for grade (younger students may target less selective)
        fit_score = tier_fits.get(program_selectivity, 0.5)

        if grade <= 9:
            # Freshmen: be more conservative
            if program_selectivity in ["elite", "highly_selective"]:
                fit_score *= 0.8

        return fit_score

    def _calculate_financial_feasibility(
        self,
        program: Dict,
        student_profile: Dict
    ) -> float:
        """Calculate financial feasibility score"""

        program_cost = program.get("cost", 0)
        student_budget = student_profile.get("budget", 5000)
        financial_aid_available = program.get("financial_aid_available", False)

        if program_cost == 0:
            return 1.0  # Free program

        if program_cost <= student_budget * 0.5:
            return 1.0  # Well within budget
        elif program_cost <= student_budget:
            return 0.8  # Within budget
        elif program_cost <= student_budget * 1.5 and financial_aid_available:
            return 0.6  # Slightly over but aid available
        elif program_cost <= student_budget * 2 and financial_aid_available:
            return 0.4  # Challenging but possible with aid
        else:
            return 0.2  # Not financially feasible

    def _calculate_timeline_fit(
        self,
        program: Dict,
        student_profile: Dict
    ) -> float:
        """Calculate timeline fit score"""

        program_weeks = program.get("duration_weeks", 4)
        available_weeks = student_profile.get("available_summer_weeks", 10)

        if program_weeks <= available_weeks * 0.5:
            return 1.0  # Plenty of time
        elif program_weeks <= available_weeks * 0.8:
            return 0.8  # Good fit
        elif program_weeks <= available_weeks:
            return 0.6  # Tight but possible
        else:
            return 0.3  # Timeline conflict

    def _calculate_growth_potential(
        self,
        program: Dict,
        student_profile: Dict
    ) -> float:
        """Calculate growth potential score"""

        learning_opportunities = len(program.get("learning_opportunities", []))
        network_value = program.get("network_value", 0.5)
        skill_development = len(program.get("skill_development", []))

        score = 0.4  # Base

        if learning_opportunities >= 3:
            score += 0.20

        if network_value >= 0.7:
            score += 0.20

        if skill_development >= 3:
            score += 0.20

        return min(1.0, score)

    def _generate_recommendations(
        self,
        scored_programs: List[Dict],
        student_profile: Dict,
        max_recommendations: int
    ) -> List[Dict]:
        """Generate top N recommendations"""

        recommendations = []

        for program in scored_programs[:max_recommendations]:
            recommendation = {
                "program_name": program.get("name", ""),
                "category": program.get("category", ""),
                "selectivity_tier": program.get("selectivity_tier", ""),
                "overall_score": program["overall_score"],
                "scoring_breakdown": program["scoring_breakdown"],
                "description": program.get("description", ""),
                "duration_weeks": program.get("duration_weeks", 0),
                "cost": program.get("cost", 0),
                "financial_aid_available": program.get("financial_aid_available", False),
                "location_type": program.get("location_type", ""),
                "college_credit": program.get("college_credit", False),
                "prestige_value": program.get("prestige_value", 0.5),
                "application_deadline": program.get("application_deadline", ""),
                "admission_requirements": program.get("admission_requirements", []),
                "expected_outcomes": program.get("expected_outcomes", []),
                "why_recommended": self._generate_recommendation_rationale(program, student_profile)
            }

            recommendations.append(recommendation)

        return recommendations

    def _generate_recommendation_rationale(
        self,
        program: Dict,
        student_profile: Dict
    ) -> str:
        """Generate rationale for recommendation"""

        scores = program.get("scoring_breakdown", {})

        # Identify strongest factor
        if not scores:
            return "Well-rounded fit for your profile and goals"

        max_factor = max(scores.items(), key=lambda x: x[1])
        factor_name, factor_score = max_factor

        if factor_name == "interest_alignment" and factor_score >= 0.8:
            return "Strong alignment with your interests and strengths"
        elif factor_name == "strategic_value" and factor_score >= 0.8:
            return "High value for college applications to your target schools"
        elif factor_name == "selectivity_fit" and factor_score >= 0.8:
            return "Appropriate selectivity for your profile"
        elif factor_name == "financial_feasibility" and factor_score >= 0.8:
            return "Fits within your budget"
        else:
            return "Well-rounded fit for your profile and goals"

    def _create_discovery_summary(
        self,
        recommendations: List[Dict],
        student_profile: Dict
    ) -> Dict:
        """Create discovery summary"""

        if not recommendations:
            return {
                "total_programs": 0,
                "average_score": 0.0,
                "top_category": None,
                "elite_programs": 0,
                "highly_selective_programs": 0,
                "average_cost": 0,
                "programs_with_aid": 0,
                "programs_with_credit": 0
            }

        avg_score = sum(r["overall_score"] for r in recommendations) / len(recommendations)

        # Find most common category
        categories = [r["category"] for r in recommendations]
        top_category = max(set(categories), key=categories.count) if categories else None

        # Count by selectivity
        elite_count = sum(1 for r in recommendations if r["selectivity_tier"] == "elite")
        highly_selective_count = sum(1 for r in recommendations if r["selectivity_tier"] == "highly_selective")

        # Average cost
        costs = [r["cost"] for r in recommendations if r["cost"] > 0]
        avg_cost = sum(costs) / len(costs) if costs else 0

        return {
            "total_programs": len(recommendations),
            "average_score": round(avg_score, 2),
            "top_category": top_category,
            "elite_programs": elite_count,
            "highly_selective_programs": highly_selective_count,
            "average_cost": round(avg_cost, 0),
            "programs_with_aid": sum(1 for r in recommendations if r["financial_aid_available"]),
            "programs_with_credit": sum(1 for r in recommendations if r["college_credit"])
        }

    def _analyze_by_category(self, recommendations: List[Dict]) -> Dict:
        """Analyze recommendations by category"""

        category_data = {}

        for rec in recommendations:
            category = rec["category"]
            if category not in category_data:
                category_data[category] = {
                    "count": 0,
                    "avg_score": 0,
                    "programs": []
                }

            category_data[category]["count"] += 1
            category_data[category]["programs"].append(rec["program_name"])

        # Calculate average scores
        for category in category_data:
            cat_recs = [r for r in recommendations if r["category"] == category]
            category_data[category]["avg_score"] = round(
                sum(r["overall_score"] for r in cat_recs) / len(cat_recs),
                2
            )

        return category_data

    def _analyze_tier_distribution(self, recommendations: List[Dict]) -> Dict:
        """Analyze tier distribution"""

        tier_counts = {
            "elite": 0,
            "highly_selective": 0,
            "selective": 0,
            "accessible": 0,
            "open": 0
        }

        for rec in recommendations:
            tier = rec.get("selectivity_tier", "accessible")
            tier_counts[tier] = tier_counts.get(tier, 0) + 1

        total = len(recommendations)

        return {
            "counts": tier_counts,
            "percentages": {
                tier: round(count / total * 100, 1) if total > 0 else 0
                for tier, count in tier_counts.items()
            },
            "distribution_quality": self._assess_distribution_quality(tier_counts, total)
        }

    def _assess_distribution_quality(self, tier_counts: Dict, total: int) -> str:
        """Assess quality of tier distribution"""

        if total == 0:
            return "no_programs"

        reach_count = tier_counts.get("elite", 0) + tier_counts.get("highly_selective", 0)
        target_count = tier_counts.get("selective", 0)
        safety_count = tier_counts.get("accessible", 0) + tier_counts.get("open", 0)

        reach_pct = reach_count / total
        target_pct = target_count / total
        safety_pct = safety_count / total

        # Ideal: some reach, mostly target, some safety
        if 0.2 <= reach_pct <= 0.4 and target_pct >= 0.3 and safety_pct >= 0.2:
            return "well_balanced"
        elif reach_pct >= 0.5:
            return "reach_heavy"
        elif safety_pct >= 0.6:
            return "safety_heavy"
        else:
            return "moderate_balance"

    def _generate_strategic_insights(
        self,
        recommendations: List[Dict],
        student_profile: Dict
    ) -> List[str]:
        """Generate strategic insights"""

        insights = []

        if not recommendations:
            return insights

        # Category diversity
        categories = set(r["category"] for r in recommendations)
        if len(categories) >= 4:
            insights.append(f"Diverse portfolio spanning {len(categories)} program types")
        elif len(categories) <= 2:
            insights.append("Consider exploring programs in additional categories")

        # Selectivity spread
        elite_count = sum(1 for r in recommendations if r["selectivity_tier"] == "elite")
        if elite_count >= 2:
            insights.append(f"{elite_count} elite programs identified - strong competitive options")

        # Financial considerations
        affordable_count = sum(
            1 for r in recommendations
            if r["cost"] <= student_profile.get("budget", 5000)
        )
        if affordable_count >= len(recommendations) * 0.7:
            insights.append("Majority of programs are financially feasible")
        elif affordable_count < len(recommendations) * 0.3:
            insights.append("Consider applying for financial aid - many programs offer support")

        # Timeline
        total_weeks = sum(r["duration_weeks"] for r in recommendations)
        available = student_profile.get("available_summer_weeks", 10)
        if total_weeks > available * 2:
            insights.append("Programs require careful timing - select 1-2 to avoid conflicts")

        return insights

    def _identify_reach_programs(
        self,
        recommendations: List[Dict],
        student_profile: Dict
    ) -> List[Dict]:
        """Identify reach programs"""

        ivyscore = student_profile.get("ivyscore", 0.5)

        reach = []

        for rec in recommendations:
            tier = rec["selectivity_tier"]
            selectivity_fit = rec["scoring_breakdown"]["selectivity_fit"]

            # Reach if tier is above student level or fit is moderate
            is_reach = (
                (tier == "elite" and ivyscore < 0.85) or
                (tier == "highly_selective" and ivyscore < 0.70) or
                selectivity_fit < 0.70
            )

            if is_reach and tier in ["elite", "highly_selective"]:
                reach.append({
                    "program_name": rec["program_name"],
                    "selectivity_tier": tier,
                    "admission_challenge": "High - very competitive",
                    "strategic_value": rec["prestige_value"]
                })

        return reach[:3]  # Top 3 reach

    def _identify_target_programs(
        self,
        recommendations: List[Dict],
        student_profile: Dict
    ) -> List[Dict]:
        """Identify target programs"""

        target = []

        for rec in recommendations:
            selectivity_fit = rec["scoring_breakdown"]["selectivity_fit"]

            # Target if good selectivity fit
            if 0.70 <= selectivity_fit <= 0.95:
                target.append({
                    "program_name": rec["program_name"],
                    "selectivity_tier": rec["selectivity_tier"],
                    "admission_likelihood": "Good match",
                    "overall_score": rec["overall_score"]
                })

        return target[:4]  # Top 4 target

    def _identify_safety_programs(
        self,
        recommendations: List[Dict],
        student_profile: Dict
    ) -> List[Dict]:
        """Identify safety programs"""

        safety = []

        for rec in recommendations:
            tier = rec["selectivity_tier"]
            selectivity_fit = rec["scoring_breakdown"]["selectivity_fit"]

            # Safety if accessible tier or very high fit
            if tier in ["accessible", "open"] or selectivity_fit >= 0.95:
                safety.append({
                    "program_name": rec["program_name"],
                    "selectivity_tier": tier,
                    "admission_likelihood": "Likely admission",
                    "cost": rec["cost"]
                })

        return safety[:3]  # Top 3 safety

    def _create_financial_summary(
        self,
        recommendations: List[Dict],
        student_profile: Dict
    ) -> Dict:
        """Create financial summary"""

        if not recommendations:
            return {
                "total_cost_all_programs": 0,
                "student_budget": student_profile.get("budget", 5000),
                "affordable_programs_count": 0,
                "programs_with_aid_count": 0,
                "free_programs_count": 0,
                "average_cost": 0,
                "budget_recommendation": "No programs to evaluate"
            }

        total_cost = sum(r["cost"] for r in recommendations)
        budget = student_profile.get("budget", 5000)

        affordable = [r for r in recommendations if r["cost"] <= budget]
        with_aid = [r for r in recommendations if r["financial_aid_available"]]
        free_programs = [r for r in recommendations if r["cost"] == 0]

        return {
            "total_cost_all_programs": total_cost,
            "student_budget": budget,
            "affordable_programs_count": len(affordable),
            "programs_with_aid_count": len(with_aid),
            "free_programs_count": len(free_programs),
            "average_cost": round(total_cost / len(recommendations), 0) if recommendations else 0,
            "budget_recommendation": self._generate_budget_recommendation(
                affordable,
                with_aid,
                recommendations,
                budget
            )
        }

    def _generate_budget_recommendation(
        self,
        affordable: List[Dict],
        with_aid: List[Dict],
        all_programs: List[Dict],
        budget: int
    ) -> str:
        """Generate budget recommendation"""

        if len(affordable) >= len(all_programs) * 0.7:
            return "Most programs are within budget"
        elif len(with_aid) >= len(all_programs) * 0.5:
            return "Apply for financial aid - many programs offer support"
        elif len(affordable) == 0:
            return "Consider increasing budget or prioritizing programs with financial aid"
        else:
            return "Mix of affordable and stretch programs - prioritize by strategic value"
