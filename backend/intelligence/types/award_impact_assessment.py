"""TYPE-025: Award Impact Assessment

Assesses the impact of awards on college admissions profiles.
"""

from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType


class AwardImpactAssessment(BaseIntelligenceType):
    """TYPE-025: Award Impact Assessment

    Evaluates how awards impact college admissions competitiveness.
    """

    def __init__(self):
        super().__init__(
            type_code="TYPE-025",
            name="Award Impact Assessment",
            description="Assesses impact of awards on college admissions profiles"
        )

        # Award tier definitions
        self.award_tiers = {
            "tier_1_transformative": {
                "prestige_score": 1.0,
                "admissions_boost_min": 40,
                "admissions_boost_max": 50,
                "recognition_level": "National/International"
            },
            "tier_2_exceptional": {
                "prestige_score": 0.85,
                "admissions_boost_min": 25,
                "admissions_boost_max": 35,
                "recognition_level": "National"
            },
            "tier_3_strong": {
                "prestige_score": 0.65,
                "admissions_boost_min": 15,
                "admissions_boost_max": 25,
                "recognition_level": "State/Regional"
            },
            "tier_4_notable": {
                "prestige_score": 0.45,
                "admissions_boost_min": 5,
                "admissions_boost_max": 15,
                "recognition_level": "County/Local"
            },
            "tier_5_participation": {
                "prestige_score": 0.25,
                "admissions_boost_min": 0,
                "admissions_boost_max": 5,
                "recognition_level": "Participation"
            }
        }

        # Impact calculation weights
        self.impact_weights = {
            "prestige": 0.30,
            "narrative_value": 0.20,
            "gap_closing": 0.20,
            "strategic_fit": 0.15,
            "diversification": 0.10,
            "roi": 0.05
        }

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Assess award impact on college admissions

        Args:
            context: {
                "award": Dict - Award details,
                "student_profile": Dict - Student's current profile,
                "context": Dict - Additional context,
                "student_id": str
            }

        Returns:
            {
                "triggered": bool,
                "data": {
                    "overall_impact_rating": str,
                    "impact_score": float,
                    "prestige_analysis": Dict,
                    "admissions_boost": Dict,
                    "narrative_value_analysis": Dict,
                    "gap_closing_analysis": Dict,
                    "portfolio_positioning": Dict,
                    "roi_analysis": Dict,
                    "peer_comparison": Dict,
                    "strategic_recommendations": List[Dict],
                    "leverage_strategies": List[str],
                    "impact_summary": str
                }
            }
        """

        award = context.get("award", {})
        student_profile = context.get("student_profile", {})
        ctx = context.get("context", {})

        # Determine award tier
        award_tier_info = self._determine_award_tier(award, ctx)

        # Analyze prestige
        prestige_analysis = self._analyze_prestige(
            award,
            award_tier_info,
            student_profile
        )

        # Calculate admissions boost
        admissions_boost = self._calculate_admissions_boost(
            award_tier_info,
            student_profile,
            ctx
        )

        # Analyze narrative value
        narrative_value_analysis = self._analyze_narrative_value(
            award,
            student_profile,
            prestige_analysis
        )

        # Analyze gap closing
        gap_closing_analysis = self._analyze_gap_closing(
            award,
            student_profile
        )

        # Analyze portfolio positioning
        portfolio_positioning = self._analyze_portfolio_positioning(
            award,
            student_profile,
            prestige_analysis
        )

        # Calculate ROI
        roi_analysis = self._calculate_roi(
            award,
            prestige_analysis,
            admissions_boost
        )

        # Compare to peers
        peer_comparison = self._compare_to_peers(
            award,
            award_tier_info,
            ctx
        )

        # Calculate overall impact
        impact_score = self._calculate_overall_impact(
            prestige_analysis,
            narrative_value_analysis,
            gap_closing_analysis,
            portfolio_positioning,
            roi_analysis
        )

        # Determine impact rating
        overall_impact_rating = self._determine_impact_rating(
            impact_score,
            award_tier_info
        )

        # Generate recommendations
        strategic_recommendations = self._generate_strategic_recommendations(
            award,
            prestige_analysis,
            gap_closing_analysis,
            portfolio_positioning,
            student_profile
        )

        # Generate leverage strategies
        leverage_strategies = self._generate_leverage_strategies(
            award,
            award_tier_info,
            student_profile
        )

        # Generate summary
        impact_summary = self._generate_impact_summary(
            award,
            overall_impact_rating,
            admissions_boost,
            prestige_analysis
        )

        return {
            "triggered": True,
            "data": {
                "overall_impact_rating": overall_impact_rating,
                "impact_score": impact_score,
                "prestige_analysis": prestige_analysis,
                "admissions_boost": admissions_boost,
                "narrative_value_analysis": narrative_value_analysis,
                "gap_closing_analysis": gap_closing_analysis,
                "portfolio_positioning": portfolio_positioning,
                "roi_analysis": roi_analysis,
                "peer_comparison": peer_comparison,
                "strategic_recommendations": strategic_recommendations,
                "leverage_strategies": leverage_strategies,
                "impact_summary": impact_summary
            }
        }

    def _determine_award_tier(self, award: Dict, context: Dict) -> Dict:
        """Determine which tier this award belongs to"""

        if "prestige_tier" in award:
            tier_key = award["prestige_tier"]
            if tier_key in self.award_tiers:
                return self.award_tiers[tier_key]

        recognition_level = award.get("recognition_level", "").lower()
        placement = award.get("placement", "participant").lower()
        category = award.get("category", "").lower()

        # Tier 1 indicators
        if any(kw in recognition_level for kw in ["international", "presidential", "intel"]):
            return self.award_tiers["tier_1_transformative"]

        if "winner" in placement and "national" in recognition_level:
            if any(kw in category for kw in ["science", "math", "research"]):
                return self.award_tiers["tier_1_transformative"]

        # Tier 2 indicators
        if "finalist" in placement and "national" in recognition_level:
            return self.award_tiers["tier_2_exceptional"]

        if "winner" in placement and "national" in recognition_level:
            return self.award_tiers["tier_2_exceptional"]

        # Tier 3 indicators
        if "winner" in placement and ("state" in recognition_level or "regional" in recognition_level):
            return self.award_tiers["tier_3_strong"]

        # Tier 4 indicators
        if "winner" in placement and ("county" in recognition_level or "local" in recognition_level):
            return self.award_tiers["tier_4_notable"]

        if "school" in recognition_level:
            return self.award_tiers["tier_4_notable"]

        # Default to Tier 5
        return self.award_tiers["tier_5_participation"]

    def _analyze_prestige(
        self,
        award: Dict,
        tier_info: Dict,
        student_profile: Dict
    ) -> Dict:
        """Analyze award prestige"""

        prestige_score = tier_info["prestige_score"]
        recognition_level = tier_info["recognition_level"]

        # Adjust for competitive context
        target_schools = student_profile.get("target_schools", [])
        if "ivy" in " ".join(target_schools).lower() or "stanford" in " ".join(target_schools).lower():
            if prestige_score < 0.65:
                adjusted_score = prestige_score * 0.8
            else:
                adjusted_score = prestige_score
        else:
            adjusted_score = prestige_score

        return {
            "prestige_score": round(prestige_score, 2),
            "adjusted_prestige_score": round(adjusted_score, 2),
            "recognition_level": recognition_level,
            "tier": self._get_tier_name(tier_info),
            "interpretation": self._interpret_prestige(adjusted_score)
        }

    def _get_tier_name(self, tier_info: Dict) -> str:
        """Get tier name from tier info"""
        for tier_name, info in self.award_tiers.items():
            if info == tier_info:
                return tier_name.replace("_", " ").title()
        return "Unknown Tier"

    def _interpret_prestige(self, score: float) -> str:
        """Interpret prestige score"""
        if score >= 0.85:
            return "Exceptional - among top awards nationally"
        elif score >= 0.65:
            return "Strong - competitive state/regional recognition"
        elif score >= 0.45:
            return "Notable - helpful local recognition"
        else:
            return "Minimal - limited competitive advantage"

    def _calculate_admissions_boost(
        self,
        tier_info: Dict,
        student_profile: Dict,
        context: Dict
    ) -> Dict:
        """Calculate estimated admissions boost"""

        base_boost_min = tier_info["admissions_boost_min"]
        base_boost_max = tier_info["admissions_boost_max"]
        avg_boost = (base_boost_min + base_boost_max) / 2

        # Adjust based on student context
        gpa = student_profile.get("gpa", 3.5)
        test_scores = student_profile.get("test_scores", {})

        if gpa >= 3.9 and test_scores.get("sat", 0) >= 1500:
            boost_multiplier = 1.2
        elif gpa >= 3.7 and test_scores.get("sat", 0) >= 1400:
            boost_multiplier = 1.0
        else:
            boost_multiplier = 0.8

        adjusted_boost = avg_boost * boost_multiplier

        # Calculate absolute probability change
        target_school_tier = context.get("target_school_tier", "selective")

        base_rates = {
            "most_selective": 5,
            "highly_selective": 15,
            "selective": 30,
            "moderately_selective": 50
        }

        base_rate = base_rates.get(target_school_tier, 30)
        absolute_increase = (base_rate * adjusted_boost) / 100
        new_rate = base_rate + absolute_increase

        return {
            "percentage_boost": round(adjusted_boost, 1),
            "base_acceptance_rate": base_rate,
            "boosted_acceptance_rate": round(new_rate, 1),
            "absolute_increase": round(absolute_increase, 1),
            "explanation": f"Increases odds by approximately {adjusted_boost:.0f}% relative to baseline"
        }

    def _analyze_narrative_value(
        self,
        award: Dict,
        student_profile: Dict,
        prestige_analysis: Dict
    ) -> Dict:
        """Analyze narrative and story value"""

        category = award.get("category", "")
        interests = student_profile.get("interests", [])
        current_awards = student_profile.get("current_awards", [])

        # Calculate uniqueness
        similar_awards = sum(
            1 for a in current_awards
            if a.get("category", "") == category
        )

        if similar_awards == 0:
            uniqueness_score = 1.0
            uniqueness_level = "First in category - highly distinctive"
        elif similar_awards == 1:
            uniqueness_score = 0.7
            uniqueness_level = "Second in category - reinforces spike"
        else:
            uniqueness_score = 0.4
            uniqueness_level = "Multiple in category - diminishing returns"

        # Calculate alignment with interests
        alignment_matches = sum(
            1 for interest in interests
            if interest.lower() in category.lower()
        )
        alignment_score = min(1.0, alignment_matches * 0.5)

        # Calculate story potential
        prestige_score = prestige_analysis["adjusted_prestige_score"]
        narrative_score = (
            prestige_score * 0.4 +
            uniqueness_score * 0.4 +
            alignment_score * 0.2
        )

        return {
            "narrative_score": round(narrative_score, 2),
            "uniqueness_score": round(uniqueness_score, 2),
            "uniqueness_level": uniqueness_level,
            "alignment_score": round(alignment_score, 2),
            "story_potential": self._interpret_narrative_score(narrative_score)
        }

    def _interpret_narrative_score(self, score: float) -> str:
        """Interpret narrative score"""
        if score >= 0.75:
            return "Excellent - compelling story element"
        elif score >= 0.60:
            return "Strong - good differentiation"
        elif score >= 0.45:
            return "Moderate - supports existing narrative"
        else:
            return "Limited - minimal story value"

    def _analyze_gap_closing(
        self,
        award: Dict,
        student_profile: Dict
    ) -> Dict:
        """Analyze how effectively award closes profile gaps"""

        gaps = student_profile.get("gaps", [])
        category = award.get("category", "")

        # Map award categories to gap dimensions
        category_to_dimension = {
            "science": "academic",
            "math": "academic",
            "research": "academic",
            "writing": "academic",
            "leadership": "extracurriculars",
            "service": "extracurriculars",
            "community": "extracurriculars",
            "competition": "awards",
            "arts": "extracurriculars"
        }

        addressed_dimension = None
        for cat_key, dimension in category_to_dimension.items():
            if cat_key in category.lower():
                addressed_dimension = dimension
                break

        if not addressed_dimension:
            addressed_dimension = "awards"

        # Check if this addresses a gap
        relevant_gaps = [g for g in gaps if g.get("dimension", "") == addressed_dimension]

        if relevant_gaps:
            priorities = {"P0": 3, "P1": 2, "P2": 1}
            relevant_gaps.sort(
                key=lambda g: priorities.get(g.get("priority", "P2"), 0),
                reverse=True
            )

            highest_gap = relevant_gaps[0]
            gap_priority = highest_gap.get("priority", "P2")

            if gap_priority == "P0":
                effectiveness_score = 1.0
                effectiveness_level = "Critical - addresses P0 gap"
            elif gap_priority == "P1":
                effectiveness_score = 0.7
                effectiveness_level = "High - addresses P1 gap"
            else:
                effectiveness_score = 0.4
                effectiveness_level = "Moderate - addresses P2 gap"
        else:
            effectiveness_score = 0.2
            effectiveness_level = "Low - no gaps in this area"

        return {
            "gap_closing_score": round(effectiveness_score, 2),
            "effectiveness_level": effectiveness_level,
            "addressed_dimension": addressed_dimension,
            "relevant_gaps": len(relevant_gaps),
            "highest_priority_addressed": relevant_gaps[0].get("priority", "None") if relevant_gaps else "None"
        }

    def _analyze_portfolio_positioning(
        self,
        award: Dict,
        student_profile: Dict,
        prestige_analysis: Dict
    ) -> Dict:
        """Analyze how award positions student's portfolio"""

        current_awards = student_profile.get("current_awards", [])
        category = award.get("category", "")

        # Count awards by category
        category_counts = {}
        for existing_award in current_awards:
            cat = existing_award.get("category", "other")
            category_counts[cat] = category_counts.get(cat, 0) + 1

        # Determine if this adds breadth or depth
        if category not in category_counts or category_counts[category] == 0:
            portfolio_contribution = "breadth"
            contribution_score = 0.8
            interpretation = "Adds breadth - diversifies portfolio"
        elif category_counts[category] == 1:
            portfolio_contribution = "depth"
            contribution_score = 0.9
            interpretation = "Adds depth - reinforces spike"
        else:
            portfolio_contribution = "redundancy"
            contribution_score = 0.4
            interpretation = "Redundant - diminishing marginal value"

        prestige_score = prestige_analysis["adjusted_prestige_score"]

        if prestige_score >= 0.85:
            portfolio_boost = "Major boost - elevates entire portfolio"
        elif prestige_score >= 0.65:
            portfolio_boost = "Significant boost - strengthens portfolio"
        elif prestige_score >= 0.45:
            portfolio_boost = "Moderate boost - solid addition"
        else:
            portfolio_boost = "Minimal boost - minor enhancement"

        return {
            "contribution_score": round(contribution_score, 2),
            "portfolio_contribution": portfolio_contribution,
            "interpretation": interpretation,
            "portfolio_boost": portfolio_boost,
            "category_depth": category_counts.get(category, 0) + 1,
            "total_award_count": len(current_awards) + 1
        }

    def _calculate_roi(
        self,
        award: Dict,
        prestige_analysis: Dict,
        admissions_boost: Dict
    ) -> Dict:
        """Calculate return on investment"""

        hours_invested = award.get("hours_invested", 50)
        prestige_score = prestige_analysis["adjusted_prestige_score"]
        boost_percentage = admissions_boost["percentage_boost"]

        value_score = prestige_score * (boost_percentage / 50)

        if hours_invested > 0:
            efficiency = value_score / (hours_invested / 50)
            efficiency = min(1.0, efficiency)
        else:
            efficiency = 0.5

        if efficiency >= 0.80:
            roi_rating = "Excellent"
        elif efficiency >= 0.60:
            roi_rating = "Good"
        elif efficiency >= 0.40:
            roi_rating = "Fair"
        else:
            roi_rating = "Poor"

        return {
            "roi_score": round(efficiency, 2),
            "roi_rating": roi_rating,
            "hours_invested": hours_invested,
            "efficiency": round(efficiency, 2)
        }

    def _compare_to_peers(
        self,
        award: Dict,
        tier_info: Dict,
        context: Dict
    ) -> Dict:
        """Compare award to typical peer awards"""

        prestige_score = tier_info["prestige_score"]
        peer_awards = context.get("peer_awards", [])

        if peer_awards:
            peer_prestige_scores = [
                self._determine_award_tier(pa, {})["prestige_score"]
                for pa in peer_awards
            ]
            avg_peer_prestige = sum(peer_prestige_scores) / len(peer_prestige_scores)

            if prestige_score >= avg_peer_prestige + 0.20:
                competitiveness = "Significantly above peers"
                advantage = "Major competitive advantage"
            elif prestige_score >= avg_peer_prestige + 0.10:
                competitiveness = "Above peers"
                advantage = "Competitive advantage"
            elif prestige_score >= avg_peer_prestige - 0.10:
                competitiveness = "Similar to peers"
                advantage = "Maintains competitiveness"
            else:
                competitiveness = "Below peer average"
                advantage = "Limited competitive value"
        else:
            if prestige_score >= 0.85:
                competitiveness = "Top 1-2% of applicants"
                advantage = "Exceptional - rare among peers"
            elif prestige_score >= 0.65:
                competitiveness = "Top 10-15% of applicants"
                advantage = "Strong - above typical applicant"
            elif prestige_score >= 0.45:
                competitiveness = "Top 30-40% of applicants"
                advantage = "Good - competitive but common"
            else:
                competitiveness = "Typical applicant level"
                advantage = "Standard - many peers have similar"

        return {
            "competitiveness_level": competitiveness,
            "competitive_advantage": advantage,
            "prestige_percentile": self._calculate_prestige_percentile(prestige_score)
        }

    def _calculate_prestige_percentile(self, prestige_score: float) -> int:
        """Calculate approximate percentile"""
        if prestige_score >= 0.95:
            return 99
        elif prestige_score >= 0.85:
            return 95
        elif prestige_score >= 0.75:
            return 90
        elif prestige_score >= 0.65:
            return 80
        elif prestige_score >= 0.55:
            return 70
        elif prestige_score >= 0.45:
            return 60
        else:
            return 50

    def _calculate_overall_impact(
        self,
        prestige_analysis: Dict,
        narrative_value_analysis: Dict,
        gap_closing_analysis: Dict,
        portfolio_positioning: Dict,
        roi_analysis: Dict
    ) -> float:
        """Calculate weighted overall impact score"""

        impact_score = (
            prestige_analysis["adjusted_prestige_score"] * self.impact_weights["prestige"] +
            narrative_value_analysis["narrative_score"] * self.impact_weights["narrative_value"] +
            gap_closing_analysis["gap_closing_score"] * self.impact_weights["gap_closing"] +
            0.75 * self.impact_weights["strategic_fit"] +
            portfolio_positioning["contribution_score"] * self.impact_weights["diversification"] +
            roi_analysis["roi_score"] * self.impact_weights["roi"]
        )

        return round(impact_score, 2)

    def _determine_impact_rating(
        self,
        impact_score: float,
        tier_info: Dict
    ) -> str:
        """Determine overall impact rating"""

        if impact_score >= 0.85 or tier_info["prestige_score"] >= 0.95:
            return "transformative"
        elif impact_score >= 0.70 or tier_info["prestige_score"] >= 0.80:
            return "exceptional"
        elif impact_score >= 0.55 or tier_info["prestige_score"] >= 0.60:
            return "strong"
        elif impact_score >= 0.40:
            return "notable"
        else:
            return "minimal"

    def _generate_strategic_recommendations(
        self,
        award: Dict,
        prestige_analysis: Dict,
        gap_closing_analysis: Dict,
        portfolio_positioning: Dict,
        student_profile: Dict
    ) -> List[Dict]:
        """Generate strategic recommendations"""

        recommendations = []

        prestige_score = prestige_analysis["adjusted_prestige_score"]
        gap_score = gap_closing_analysis["gap_closing_score"]
        contribution = portfolio_positioning["portfolio_contribution"]

        if prestige_score >= 0.85:
            recommendations.append({
                "priority": "high",
                "category": "Application Strategy",
                "recommendation": "Feature this award prominently in all applications"
            })

        if gap_score >= 0.7:
            recommendations.append({
                "priority": "high",
                "category": "Profile Development",
                "recommendation": "Pursue additional opportunities in this category"
            })

        if contribution == "depth" and prestige_score >= 0.65:
            recommendations.append({
                "priority": "medium",
                "category": "Spike Building",
                "recommendation": "Continue building depth in this category"
            })

        return recommendations

    def _generate_leverage_strategies(
        self,
        award: Dict,
        tier_info: Dict,
        student_profile: Dict
    ) -> List[str]:
        """Generate strategies to maximize award impact"""

        strategies = []
        prestige_score = tier_info["prestige_score"]

        if prestige_score >= 0.85:
            strategies.extend([
                "Mention in Common App honors section - list first",
                "Reference in personal statement if central to story",
                "Update recommenders so they can reference"
            ])
        elif prestige_score >= 0.65:
            strategies.extend([
                "List prominently in honors section",
                "Reference in supplemental essays when relevant"
            ])
        else:
            strategies.extend([
                "Include in activities/honors list"
            ])

        return strategies

    def _generate_impact_summary(
        self,
        award: Dict,
        overall_rating: str,
        admissions_boost: Dict,
        prestige_analysis: Dict
    ) -> str:
        """Generate overall impact summary"""

        award_name = award.get("name", "Award")
        boost = admissions_boost["percentage_boost"]
        tier = prestige_analysis["tier"]

        rating_descriptions = {
            "transformative": f"{award_name} is a transformative achievement. This {tier} award provides an estimated {boost:.0f}% boost to admissions odds.",
            "exceptional": f"{award_name} is an exceptional achievement. This {tier} award provides an estimated {boost:.0f}% boost to admissions odds.",
            "strong": f"{award_name} is a strong achievement. This {tier} award provides an estimated {boost:.0f}% boost to admissions odds.",
            "notable": f"{award_name} is a notable achievement. This {tier} award provides an estimated {boost:.0f}% boost to admissions odds.",
            "minimal": f"{award_name} has minimal impact on admissions competitiveness."
        }

        return rating_descriptions.get(overall_rating, "Award impact assessed.")
