"""TYPE-027: Award Recommendation Engine

Generates personalized award recommendations based on student profile,
strategic value, win probability, and gap coverage.
"""

from typing import Any, Dict, List
from backend.intelligence.types.base import BaseIntelligenceType


class AwardRecommendationEngine(BaseIntelligenceType):
    """Award Recommendation Engine - generates personalized award recommendations"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-027",
            name="Award Recommendation Engine",
            description="Generates personalized award recommendations based on student profile"
        )

        # Scoring weights for recommendations
        self.scoring_weights = {
            "profile_fit": 0.25,
            "strategic_value": 0.20,
            "win_probability": 0.20,
            "gap_coverage": 0.15,
            "time_efficiency": 0.10,
            "alignment": 0.10
        }

        # Recommendation levels
        self.recommendation_levels = {
            "must_apply": 0.85,
            "highly_recommended": 0.70,
            "consider": 0.55,
            "maybe": 0.40
        }

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate personalized award recommendations"""
        available_awards = context.get("available_awards", [])
        student_profile = context.get("student_profile", {})
        filters = context.get("filters", {})

        # Filter awards based on criteria
        filtered_awards = self._filter_awards(available_awards, filters, student_profile)

        # Score each award
        scored_awards = []
        for award in filtered_awards:
            score_breakdown = self._score_award(award, student_profile)
            final_score = score_breakdown["final_score"]
            recommendation_level = self._get_recommendation_level(final_score)

            scored_awards.append({
                "award": award,
                "recommendation_score": final_score,
                "recommendation_level": recommendation_level,
                "score_breakdown": score_breakdown,
                "rationale": self._generate_rationale(award, score_breakdown, student_profile),
                "application_tips": self._generate_application_tips(award, student_profile),
                "timeline": self._generate_timeline(award, student_profile),
                "prerequisites": self._check_prerequisites(award, student_profile)
            })

        # Sort by score
        scored_awards.sort(key=lambda x: x["recommendation_score"], reverse=True)

        # Categorize recommendations
        recommendations_by_level = self._categorize_by_level(scored_awards)

        # Identify quick wins and reach opportunities
        quick_wins = self._identify_quick_wins(scored_awards)
        reach_opportunities = self._identify_reach_opportunities(scored_awards)

        # Generate personalization notes
        personalization_notes = self._generate_personalization_notes(student_profile, scored_awards)

        return {
            "triggered": True,
            "data": {
                "recommendations": scored_awards,
                "recommendations_by_level": recommendations_by_level,
                "quick_wins": quick_wins,
                "reach_opportunities": reach_opportunities,
                "personalization_notes": personalization_notes,
                "category_breakdown": self._get_category_breakdown(scored_awards),
                "total_recommended": len(scored_awards),
                "filters_applied": filters
            }
        }

    def _filter_awards(self, awards: List[Dict], filters: Dict, profile: Dict) -> List[Dict]:
        """Filter awards based on criteria"""
        filtered = awards

        # Min prestige filter
        if "min_prestige" in filters:
            filtered = [a for a in filtered if a.get("prestige_score", 0) >= filters["min_prestige"]]

        # Max hours filter
        if "max_hours" in filters:
            filtered = [a for a in filtered if a.get("hours_required", 0) <= filters["max_hours"]]

        # Category filter
        if "categories" in filters:
            filtered = [a for a in filtered if a.get("category") in filters["categories"]]

        # Grade-appropriate filter
        if filters.get("grade_appropriate", False):
            student_grade = profile.get("grade", 11)
            filtered = [a for a in filtered if self._is_grade_appropriate(a, student_grade)]

        return filtered

    def _is_grade_appropriate(self, award: Dict, grade: int) -> bool:
        """Check if award is appropriate for student's grade"""
        # Most awards are appropriate for grades 10-12
        # Some may have specific requirements
        award_min_grade = award.get("min_grade", 9)
        award_max_grade = award.get("max_grade", 12)
        return award_min_grade <= grade <= award_max_grade

    def _score_award(self, award: Dict, profile: Dict) -> Dict[str, float]:
        """Score an award for the student"""
        scores = {}

        # Profile fit (interests, category alignment)
        scores["profile_fit"] = self._calculate_profile_fit(award, profile)

        # Strategic value (prestige, impact potential)
        scores["strategic_value"] = self._calculate_strategic_value(award, profile)

        # Win probability (student competitiveness)
        scores["win_probability"] = self._calculate_win_probability(award, profile)

        # Gap coverage (how well it fills profile gaps)
        scores["gap_coverage"] = self._calculate_gap_coverage(award, profile)

        # Time efficiency (ROI based on hours required)
        scores["time_efficiency"] = self._calculate_time_efficiency(award, profile)

        # Alignment (with goals and interests)
        scores["alignment"] = self._calculate_alignment(award, profile)

        # Calculate weighted final score
        final_score = sum(
            scores[factor] * self.scoring_weights[factor]
            for factor in self.scoring_weights
        )

        return {
            **scores,
            "final_score": final_score
        }

    def _calculate_profile_fit(self, award: Dict, profile: Dict) -> float:
        """Calculate how well award fits student profile"""
        score = 0.5  # Base score

        # Interest alignment
        student_interests = profile.get("interests", [])
        award_category = award.get("category", "")
        if award_category in student_interests:
            score += 0.3

        # Current awards alignment
        current_categories = [a.get("category") for a in profile.get("current_awards", [])]
        if award_category in current_categories:
            score += 0.1  # Some alignment with existing portfolio

        # Target school alignment
        if profile.get("target_schools"):
            # Higher prestige awards fit better for top schools
            if award.get("prestige_score", 0) >= 0.70:
                score += 0.1

        return min(score, 1.0)

    def _calculate_strategic_value(self, award: Dict, profile: Dict) -> float:
        """Calculate strategic value of award"""
        prestige = award.get("prestige_score", 0.5)

        # Higher prestige = higher strategic value
        strategic_value = prestige

        # Bonus for awards that complement existing portfolio
        current_categories = [a.get("category") for a in profile.get("current_awards", [])]
        award_category = award.get("category", "")

        # Diversity bonus
        if award_category not in current_categories:
            strategic_value = min(strategic_value + 0.1, 1.0)

        return strategic_value

    def _calculate_win_probability(self, award: Dict, profile: Dict) -> float:
        """Calculate probability of winning award"""
        # Base probability from award prestige (inverse relationship)
        prestige = award.get("prestige_score", 0.5)
        base_probability = 1.0 - prestige * 0.5  # High prestige = lower base probability

        # Adjust based on student strength
        gpa = profile.get("gpa", 3.5)
        if gpa >= 3.9:
            base_probability += 0.2
        elif gpa >= 3.7:
            base_probability += 0.1

        # Adjust based on profile alignment
        student_interests = profile.get("interests", [])
        award_category = award.get("category", "")
        if award_category in student_interests:
            base_probability += 0.1

        return min(base_probability, 1.0)

    def _calculate_gap_coverage(self, award: Dict, profile: Dict) -> float:
        """Calculate how well award covers profile gaps"""
        gaps = profile.get("gaps", [])
        if not gaps:
            return 0.5

        award_category = award.get("category", "")

        # Check if award addresses any gaps
        gap_score = 0.3  # Base score

        for gap in gaps:
            gap_dimension = gap.get("dimension", "")
            if "award" in gap_dimension.lower() or gap_dimension == award_category:
                gap_priority = gap.get("priority", "P3")
                if gap_priority == "P1":
                    gap_score += 0.4
                elif gap_priority == "P2":
                    gap_score += 0.3
                else:
                    gap_score += 0.2

        return min(gap_score, 1.0)

    def _calculate_time_efficiency(self, award: Dict, profile: Dict) -> float:
        """Calculate time efficiency (ROI)"""
        hours_required = award.get("hours_required", 100)
        prestige = award.get("prestige_score", 0.5)

        # ROI = prestige / (hours / 100)
        # Normalize to 0-1 scale
        if hours_required == 0:
            return 0.5

        roi = prestige / (hours_required / 100)
        # Normalize: ROI of 1.0 or higher is excellent (score 1.0)
        return min(roi, 1.0)

    def _calculate_alignment(self, award: Dict, profile: Dict) -> float:
        """Calculate alignment with student goals"""
        student_interests = profile.get("interests", [])
        award_category = award.get("category", "")

        if award_category in student_interests:
            return 1.0
        else:
            return 0.4

    def _get_recommendation_level(self, score: float) -> str:
        """Get recommendation level based on score"""
        if score >= self.recommendation_levels["must_apply"]:
            return "must_apply"
        elif score >= self.recommendation_levels["highly_recommended"]:
            return "highly_recommended"
        elif score >= self.recommendation_levels["consider"]:
            return "consider"
        elif score >= self.recommendation_levels["maybe"]:
            return "maybe"
        else:
            return "skip"

    def _generate_rationale(self, award: Dict, score_breakdown: Dict, profile: Dict) -> str:
        """Generate explanation for recommendation"""
        rationale_parts = []

        # Highlight strongest factors
        top_factors = sorted(
            [(k, v) for k, v in score_breakdown.items() if k != "final_score"],
            key=lambda x: x[1],
            reverse=True
        )[:2]

        for factor, score in top_factors:
            if score >= 0.7:
                if factor == "profile_fit":
                    rationale_parts.append("Strong match with your profile")
                elif factor == "strategic_value":
                    rationale_parts.append("High strategic value for college apps")
                elif factor == "win_probability":
                    rationale_parts.append("Good chance of winning")
                elif factor == "gap_coverage":
                    rationale_parts.append("Addresses key profile gaps")
                elif factor == "time_efficiency":
                    rationale_parts.append("Excellent time investment")
                elif factor == "alignment":
                    rationale_parts.append("Aligns with your interests")

        if not rationale_parts:
            rationale_parts.append("Decent overall fit")

        return ". ".join(rationale_parts) + "."

    def _generate_application_tips(self, award: Dict, profile: Dict) -> List[str]:
        """Generate application tips"""
        tips = []

        award_category = award.get("category", "")

        # Category-specific tips
        if award_category == "science":
            tips.append("Highlight your research methodology and findings")
            tips.append("Emphasize real-world applications of your work")
        elif award_category == "writing":
            tips.append("Submit your strongest, most polished piece")
            tips.append("Choose work that showcases your unique voice")
        elif award_category == "leadership":
            tips.append("Quantify your impact on the organization")
            tips.append("Show how you've developed others")
        elif award_category == "community":
            tips.append("Demonstrate sustained commitment over time")
            tips.append("Show measurable community impact")
        else:
            tips.append("Align your application with award criteria")
            tips.append("Provide concrete examples and evidence")

        # Prestige-based tips
        if award.get("prestige_score", 0) >= 0.80:
            tips.append("Get strong recommendations from recognized experts")

        return tips

    def _generate_timeline(self, award: Dict, profile: Dict) -> Dict[str, Any]:
        """Generate application timeline"""
        hours_required = award.get("hours_required", 80)
        student_grade = profile.get("grade", 11)

        # Estimate weeks needed
        weekly_hours = profile.get("available_hours_weekly", 15)
        weeks_needed = max(4, int(hours_required / weekly_hours)) if weekly_hours > 0 else 8

        # Suggest start date based on grade
        if student_grade == 9:
            start_timing = "Summer before 10th grade or Fall of 10th grade"
        elif student_grade == 10:
            start_timing = "This summer or Fall of 11th grade"
        elif student_grade == 11:
            start_timing = "ASAP - complete before college app season"
        else:
            start_timing = "Consider if time allows before applications"

        return {
            "estimated_weeks": weeks_needed,
            "recommended_start": start_timing,
            "hours_per_week": min(weekly_hours, hours_required / 4)  # Spread over at least 4 weeks
        }

    def _check_prerequisites(self, award: Dict, profile: Dict) -> Dict[str, Any]:
        """Check if student meets prerequisites"""
        prerequisites_met = []
        prerequisites_missing = []

        # GPA requirements
        required_gpa = award.get("min_gpa", 0)
        student_gpa = profile.get("gpa", 0)
        if required_gpa > 0:
            if student_gpa >= required_gpa:
                prerequisites_met.append(f"GPA requirement ({required_gpa})")
            else:
                prerequisites_missing.append(f"GPA requirement ({required_gpa}, you have {student_gpa})")

        # Grade requirements
        required_grade = award.get("min_grade", 0)
        student_grade = profile.get("grade", 12)
        if required_grade > 0:
            if student_grade >= required_grade:
                prerequisites_met.append(f"Grade level ({required_grade}+)")
            else:
                prerequisites_missing.append(f"Grade level ({required_grade}+, you are in {student_grade})")

        # If no specific prerequisites, all met
        if not prerequisites_met and not prerequisites_missing:
            prerequisites_met.append("No specific prerequisites")

        return {
            "all_met": len(prerequisites_missing) == 0,
            "met": prerequisites_met,
            "missing": prerequisites_missing
        }

    def _categorize_by_level(self, scored_awards: List[Dict]) -> Dict[str, List[Dict]]:
        """Categorize awards by recommendation level"""
        by_level = {
            "must_apply": [],
            "highly_recommended": [],
            "consider": [],
            "maybe": [],
            "skip": []
        }

        for item in scored_awards:
            level = item["recommendation_level"]
            by_level[level].append(item)

        return by_level

    def _identify_quick_wins(self, scored_awards: List[Dict]) -> List[Dict]:
        """Identify quick win opportunities"""
        quick_wins = []

        for item in scored_awards:
            award = item["award"]
            hours = award.get("hours_required", 100)
            win_prob = item["score_breakdown"].get("win_probability", 0)
            strategic_value = item["score_breakdown"].get("strategic_value", 0)

            # Quick win: Low hours + high win probability + decent value
            if hours <= 60 and win_prob >= 0.60 and strategic_value >= 0.50:
                quick_wins.append({
                    "award": award,
                    "hours_required": hours,
                    "win_probability": win_prob,
                    "strategic_value": strategic_value,
                    "reason": "Low time investment with good win probability"
                })

        return quick_wins

    def _identify_reach_opportunities(self, scored_awards: List[Dict]) -> List[Dict]:
        """Identify reach opportunities"""
        reach_opportunities = []

        for item in scored_awards:
            award = item["award"]
            prestige = award.get("prestige_score", 0)
            win_prob = item["score_breakdown"].get("win_probability", 0)

            # Reach: High prestige but lower win probability
            if prestige >= 0.80 and win_prob < 0.60:
                reach_opportunities.append({
                    "award": award,
                    "prestige_score": prestige,
                    "win_probability": win_prob,
                    "reason": "High-prestige stretch opportunity"
                })

        return reach_opportunities

    def _generate_personalization_notes(self, profile: Dict, scored_awards: List[Dict]) -> List[str]:
        """Generate personalized notes based on profile"""
        notes = []

        gpa = profile.get("gpa", 0)
        grade = profile.get("grade", 11)
        interests = profile.get("interests", [])

        # GPA-based notes
        if gpa >= 3.9:
            notes.append("Your strong GPA makes you competitive for high-prestige awards")
        elif gpa >= 3.7:
            notes.append("Focus on awards where your achievements beyond GPA stand out")

        # Grade-based notes
        if grade <= 10:
            notes.append("You have time to build a strong award portfolio - start now")
        elif grade == 11:
            notes.append("This is a critical year for award applications - prioritize wisely")
        else:
            notes.append("Focus on quick-win awards that can be completed before applications")

        # Interest-based notes
        if len(interests) >= 3:
            notes.append("Your diverse interests allow for a well-rounded award portfolio")
        elif len(interests) == 1:
            notes.append("Consider developing a spike in your area of interest")

        # Award count notes
        current_award_count = len(profile.get("current_awards", []))
        if current_award_count == 0:
            notes.append("Start with 2-3 quick wins to build momentum")
        elif current_award_count < 3:
            notes.append("Aim for 4-6 quality awards total")
        else:
            notes.append("Consider prestige over quantity at this point")

        return notes

    def _get_category_breakdown(self, scored_awards: List[Dict]) -> Dict[str, int]:
        """Get breakdown of recommendations by category"""
        breakdown = {}

        for item in scored_awards:
            category = item["award"].get("category", "other")
            breakdown[category] = breakdown.get(category, 0) + 1

        return breakdown
