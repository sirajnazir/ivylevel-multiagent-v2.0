"""TYPE-081: Ivy Score Calculation

Calculates comprehensive quality score (0.00-10.00) based on:
- Fact count (40% weight)
- Tier distribution (30% weight)
- Category completeness (20% weight)
- Fact confidence (10% weight)

This differs from the original Ivy Score (0-100 for college competitiveness).
This is the ASSESSMENT quality score.
"""

from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType
import time
from backend.utils.logger import intelligence_logger

class IvyScoreCalculation(BaseIntelligenceType):
    """TYPE-081: Assessment Quality Score Calculation"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-081",
            name="Ivy Score Calculation",
            description="Calculates assessment quality score (0.00-10.00)"
        )

        # Tier weights (Tier 1 facts are most valuable)
        self.tier_weights = {
            1: 1.0,   # Core profile facts
            2: 0.85,  # Major activities
            3: 0.70,  # Supporting details
            4: 0.55,  # Interests
            5: 0.40   # Soft facts
        }

        # Category targets (ideal distribution)
        self.category_targets = {
            "profile": 25,      # 24% of 105
            "activities": 30,   # 29% of 105
            "context": 20,      # 19% of 105
            "interests": 15,    # 14% of 105
            "psychology": 15    # 14% of 105
        }

        # Minimum facts per category for completeness
        self.category_minimums = {
            "profile": 8,
            "activities": 10,
            "context": 6,
            "interests": 5,
            "psychology": 5
        }

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate assessment quality score

        Input:
            - facts: List[Dict] - All collected facts
            - target_facts: int - Target fact count (default 105)
            - student_id: str

        Output:
            - triggered: bool
            - data: {
                ivy_score: float (0.00-10.00),
                components: {
                    fact_count_score: float,
                    tier_distribution_score: float,
                    category_completeness_score: float,
                    confidence_score: float
                },
                breakdown: Dict[str, Any],
                recommendations: List[str],
                milestone_reached: str | None
            }
        """
        start_time = time.time()

        facts = input_data.get("facts", [])
        target_facts = input_data.get("target_facts", 105)
        student_id = input_data.get("student_id", "unknown")

        # Calculate each component
        fact_count_score = self._calculate_fact_count_score(facts, target_facts)
        tier_distribution_score = self._calculate_tier_distribution_score(facts)
        category_completeness_score = self._calculate_category_completeness_score(facts)
        confidence_score = self._calculate_confidence_score(facts)

        # Sum of pre-weighted components (total = 10.0)
        # Components are already scaled: 4.0 + 3.0 + 2.0 + 1.0 = 10.0
        ivy_score = (
            fact_count_score +              # Already scaled to 0-4.0 (40% weight)
            tier_distribution_score +       # Already scaled to 0-3.0 (30% weight)
            category_completeness_score +   # Already scaled to 0-2.0 (20% weight)
            confidence_score                # Already scaled to 0-1.0 (10% weight)
        )

        # Round to 2 decimal places
        ivy_score = round(ivy_score, 2)

        # Generate breakdown
        breakdown = self._generate_breakdown(facts, target_facts)

        # Generate recommendations
        recommendations = self._generate_recommendations(
            facts,
            ivy_score,
            breakdown
        )

        # Check milestone
        milestone = self._check_milestone(ivy_score)

        result = {
            "triggered": True,
            "data": {
                "ivy_score": ivy_score,
                "components": {
                    "fact_count_score": round(fact_count_score, 2),
                    "tier_distribution_score": round(tier_distribution_score, 2),
                    "category_completeness_score": round(category_completeness_score, 2),
                    "confidence_score": round(confidence_score, 2)
                },
                "breakdown": breakdown,
                "recommendations": recommendations,
                "milestone_reached": milestone,
                "execution_time": time.time() - start_time
            }
        }

        # Log calculation
        intelligence_logger.log_intelligence_execution(
            type_code=self.type_code,
            input_data={"fact_count": len(facts), "target": target_facts},
            output_data=result["data"],
            execution_time=time.time() - start_time,
            student_id=student_id
        )

        return result

    def _calculate_fact_count_score(self, facts: List[Dict], target: int) -> float:
        """Calculate score based on fact count (0-4.0)"""
        count = len(facts)

        if count >= target:
            return 4.0

        # Linear scale: 0 facts = 0.0, target facts = 4.0
        return (count / target) * 4.0

    def _calculate_tier_distribution_score(self, facts: List[Dict]) -> float:
        """Calculate score based on tier distribution (0-3.0)"""
        if not facts:
            return 0.0

        # Count facts by tier
        tier_counts = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        for fact in facts:
            tier = fact.get("tier", 5)
            if tier in tier_counts:
                tier_counts[tier] += 1

        # Calculate weighted score
        weighted_sum = sum(
            count * self.tier_weights.get(tier, 0.0)
            for tier, count in tier_counts.items()
        )

        # Normalize to 0-3.0 scale
        # Ideal: 105 facts with good tier distribution ≈ 80 weighted points
        max_weighted = 80.0
        score = (weighted_sum / max_weighted) * 3.0

        return min(score, 3.0)  # Cap at 3.0

    def _calculate_category_completeness_score(self, facts: List[Dict]) -> float:
        """Calculate score based on category coverage (0-2.0)"""
        if not facts:
            return 0.0

        # Count facts by category
        category_counts = {
            "profile": 0,
            "activities": 0,
            "context": 0,
            "interests": 0,
            "psychology": 0
        }

        for fact in facts:
            category = fact.get("category", "")
            if category in category_counts:
                category_counts[category] += 1

        # Calculate completeness for each category
        completeness_scores = []
        for category, count in category_counts.items():
            minimum = self.category_minimums.get(category, 5)
            target = self.category_targets.get(category, 20)

            if count >= target:
                completeness_scores.append(1.0)
            elif count >= minimum:
                # Partial credit between minimum and target
                completeness_scores.append(0.5 + ((count - minimum) / (target - minimum)) * 0.5)
            else:
                # Partial credit up to minimum
                completeness_scores.append((count / minimum) * 0.5)

        # Average completeness across categories
        avg_completeness = sum(completeness_scores) / len(completeness_scores)

        return avg_completeness * 2.0  # Scale to 0-2.0

    def _calculate_confidence_score(self, facts: List[Dict]) -> float:
        """Calculate score based on fact confidence (0-1.0)"""
        if not facts:
            return 0.0

        # Average confidence across all facts
        confidences = [fact.get("confidence", 0.0) for fact in facts]
        avg_confidence = sum(confidences) / len(confidences)

        return avg_confidence * 1.0  # Scale to 0-1.0

    def _generate_breakdown(self, facts: List[Dict], target: int) -> Dict[str, Any]:
        """Generate detailed breakdown"""
        # Count by tier
        tier_counts = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        for fact in facts:
            tier = fact.get("tier", 5)
            if tier in tier_counts:
                tier_counts[tier] += 1

        # Count by category
        category_counts = {
            "profile": 0,
            "activities": 0,
            "context": 0,
            "interests": 0,
            "psychology": 0
        }

        for fact in facts:
            category = fact.get("category", "")
            if category in category_counts:
                category_counts[category] += 1

        # Average confidence
        avg_confidence = 0.0
        if facts:
            confidences = [fact.get("confidence", 0.0) for fact in facts]
            avg_confidence = sum(confidences) / len(confidences)

        return {
            "total_facts": len(facts),
            "target_facts": target,
            "completion_percentage": round((len(facts) / target) * 100, 2) if target > 0 else 0,
            "tier_distribution": tier_counts,
            "category_distribution": category_counts,
            "average_confidence": round(avg_confidence, 3)
        }

    def _generate_recommendations(
        self,
        facts: List[Dict],
        score: float,
        breakdown: Dict[str, Any]
    ) -> List[str]:
        """Generate recommendations based on score"""
        recommendations = []

        # Fact count recommendations
        fact_count = breakdown["total_facts"]
        target = breakdown["target_facts"]

        if fact_count < 25:
            recommendations.append("Focus on collecting basic profile facts (GPA, school, interests)")
        elif fact_count < 60:
            recommendations.append("Probe deeper into activities and experiences")
        elif fact_count < 90:
            recommendations.append("Verify and validate existing facts")
        elif fact_count < 105:
            recommendations.append("Fill remaining critical gaps")

        # Category recommendations
        category_counts = breakdown["category_distribution"]

        for category, count in category_counts.items():
            minimum = self.category_minimums.get(category, 5)
            if count < minimum:
                recommendations.append(f"Need more {category} facts (have {count}, need {minimum})")

        # Tier recommendations
        tier_counts = breakdown["tier_distribution"]

        if tier_counts.get(1, 0) < 8:
            recommendations.append("Prioritize Tier 1 facts (GPA, test scores, core profile)")

        # Confidence recommendations
        avg_confidence = breakdown["average_confidence"]

        if avg_confidence < 0.7:
            recommendations.append("Verify facts to increase confidence scores")

        # Overall recommendations
        if score < 5.0:
            recommendations.append("Assessment quality is low - continue gathering facts")
        elif score < 7.0:
            recommendations.append("Assessment progressing - focus on completeness")
        elif score < 8.5:
            recommendations.append("Assessment quality is good - fill remaining gaps")
        else:
            recommendations.append("Assessment quality is excellent - ready for handover soon")

        return recommendations[:5]  # Return top 5 recommendations

    def _check_milestone(self, score: float) -> str | None:
        """Check if a milestone was reached"""
        milestones = {
            3.0: "Baseline Quality Reached",
            5.0: "Fair Quality Reached",
            7.0: "Good Quality Reached",
            8.5: "Excellent Quality Reached (Handover Threshold)",
            9.5: "Outstanding Quality Reached"
        }

        for threshold, message in sorted(milestones.items()):
            # Check if score just crossed this threshold
            # (In real implementation, would compare with previous score)
            if abs(score - threshold) < 0.1:
                return message

        return None
