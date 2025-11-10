"""TYPE-026: Award Portfolio Builder

Builds optimized award portfolios for students.
"""

from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType


class AwardPortfolioBuilder(BaseIntelligenceType):
    """TYPE-026: Award Portfolio Builder

    Optimizes award selection and portfolio composition.
    """

    def __init__(self):
        super().__init__(
            type_code="TYPE-026",
            name="Award Portfolio Builder",
            description="Builds optimized award portfolios for students"
        )

        # Portfolio composition targets
        self.portfolio_targets = {
            "elite": {
                "total_awards": (8, 10),
                "reach_count": (2, 3),
                "target_count": (4, 5),
                "safety_count": (2, 2),
                "avg_prestige_min": 0.70,
                "weekly_hours": (20, 25)
            },
            "competitive": {
                "total_awards": (6, 8),
                "reach_count": (1, 2),
                "target_count": (3, 4),
                "safety_count": (2, 2),
                "avg_prestige_min": 0.55,
                "weekly_hours": (15, 20)
            },
            "solid": {
                "total_awards": (4, 6),
                "reach_count": (1, 1),
                "target_count": (2, 3),
                "safety_count": (1, 2),
                "avg_prestige_min": 0.40,
                "weekly_hours": (10, 15)
            },
            "developing": {
                "total_awards": (2, 4),
                "reach_count": (0, 1),
                "target_count": (1, 2),
                "safety_count": (1, 1),
                "avg_prestige_min": 0.30,
                "weekly_hours": (8, 12)
            }
        }

        # Portfolio quality weights
        self.quality_weights = {
            "prestige": 0.30,
            "impact": 0.25,
            "balance": 0.20,
            "feasibility": 0.15,
            "diversification": 0.10
        }

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Build optimized award portfolio

        Args:
            context: {
                "available_awards": List[Dict],
                "student_profile": Dict,
                "optimization_strategy": str,
                "target_portfolio_type": str,
                "constraints": Dict,
                "student_id": str
            }

        Returns:
            {
                "triggered": bool,
                "data": {
                    "recommended_portfolio": List[Dict],
                    "portfolio_composition": Dict,
                    "portfolio_metrics": Dict,
                    "reach_target_safety_distribution": Dict,
                    "timeline_feasibility": Dict,
                    "alternative_portfolios": List[Dict],
                    "awards_to_drop": List[Dict],
                    "awards_to_add": List[Dict],
                    "optimization_report": Dict
                }
            }
        """

        available_awards = context.get("available_awards", [])
        student_profile = context.get("student_profile", {})
        optimization_strategy = context.get("optimization_strategy", "balanced")
        target_portfolio_type = context.get("target_portfolio_type", "competitive")
        constraints = context.get("constraints", {})

        # Get portfolio targets
        portfolio_targets = self.portfolio_targets.get(
            target_portfolio_type,
            self.portfolio_targets["competitive"]
        )

        # Score all available awards
        scored_awards = self._score_awards(
            available_awards,
            student_profile,
            optimization_strategy
        )

        # Build optimal portfolio
        recommended_portfolio = self._build_optimal_portfolio(
            scored_awards,
            portfolio_targets,
            student_profile,
            constraints,
            optimization_strategy
        )

        # Analyze portfolio composition
        portfolio_composition = self._analyze_portfolio_composition(
            recommended_portfolio,
            portfolio_targets
        )

        # Calculate portfolio metrics
        portfolio_metrics = self._calculate_portfolio_metrics(
            recommended_portfolio,
            student_profile
        )

        # Analyze reach/target/safety distribution
        rts_distribution = self._analyze_reach_target_safety(
            recommended_portfolio,
            portfolio_targets
        )

        # Assess timeline feasibility
        timeline_feasibility = self._assess_timeline_feasibility(
            recommended_portfolio,
            student_profile,
            constraints
        )

        # Generate alternative portfolios
        alternative_portfolios = self._generate_alternatives(
            scored_awards,
            portfolio_targets,
            student_profile,
            constraints,
            recommended_portfolio
        )

        # Identify awards to drop/add
        current_awards = student_profile.get("current_awards", [])
        awards_to_drop = self._identify_awards_to_drop(
            current_awards,
            recommended_portfolio,
            portfolio_targets
        )

        awards_to_add = self._identify_awards_to_add(
            recommended_portfolio,
            current_awards
        )

        # Generate optimization report
        optimization_report = self._generate_optimization_report(
            recommended_portfolio,
            portfolio_metrics,
            timeline_feasibility,
            optimization_strategy
        )

        return {
            "triggered": True,
            "data": {
                "recommended_portfolio": recommended_portfolio,
                "portfolio_composition": portfolio_composition,
                "portfolio_metrics": portfolio_metrics,
                "reach_target_safety_distribution": rts_distribution,
                "timeline_feasibility": timeline_feasibility,
                "alternative_portfolios": alternative_portfolios,
                "awards_to_drop": awards_to_drop,
                "awards_to_add": awards_to_add,
                "optimization_report": optimization_report
            }
        }

    def _score_awards(
        self,
        available_awards: List[Dict],
        student_profile: Dict,
        optimization_strategy: str
    ) -> List[Dict]:
        """Score each available award based on strategy"""

        scored = []
        gaps = student_profile.get("gaps", [])
        interests = student_profile.get("interests", [])
        current_awards = student_profile.get("current_awards", [])

        for award in available_awards:
            prestige = award.get("prestige_score", 0.5)
            hours = award.get("hours_required", 50)
            category = award.get("category", "")

            # Calculate alignment with interests
            interest_match = any(
                interest.lower() in category.lower()
                for interest in interests
            )
            alignment_score = 1.0 if interest_match else 0.5

            # Calculate gap closing value
            gap_score = self._calculate_gap_value(award, gaps)

            # Calculate diversification value
            category_count = sum(
                1 for a in current_awards
                if a.get("category", "") == category
            )
            diversification_score = 1.0 if category_count == 0 else 0.6 if category_count == 1 else 0.3

            # Calculate ROI
            roi = prestige / (hours / 50) if hours > 0 else prestige
            roi_score = min(1.0, roi)

            # Calculate strategy-specific score
            if optimization_strategy == "prestige_first":
                strategy_score = (
                    prestige * 0.70 +
                    alignment_score * 0.20 +
                    roi_score * 0.10
                )
            elif optimization_strategy == "efficiency_first":
                strategy_score = (
                    roi_score * 0.50 +
                    prestige * 0.30 +
                    alignment_score * 0.20
                )
            elif optimization_strategy == "gap_closing":
                strategy_score = (
                    gap_score * 0.50 +
                    prestige * 0.30 +
                    alignment_score * 0.20
                )
            elif optimization_strategy == "spike_building":
                strategy_score = (
                    alignment_score * 0.40 +
                    prestige * 0.35 +
                    (1.0 - diversification_score) * 0.25
                )
            else:  # balanced
                strategy_score = (
                    prestige * 0.30 +
                    alignment_score * 0.25 +
                    gap_score * 0.20 +
                    roi_score * 0.15 +
                    diversification_score * 0.10
                )

            scored.append({
                **award,
                "strategy_score": round(strategy_score, 2),
                "prestige_score": prestige,
                "alignment_score": alignment_score,
                "gap_score": gap_score,
                "roi_score": roi_score,
                "diversification_score": diversification_score
            })

        scored.sort(key=lambda x: x["strategy_score"], reverse=True)
        return scored

    def _calculate_gap_value(self, award: Dict, gaps: List[Dict]) -> float:
        """Calculate how well award addresses gaps"""

        category = award.get("category", "").lower()

        category_to_dimension = {
            "science": "academic",
            "math": "academic",
            "research": "academic",
            "writing": "academic",
            "leadership": "extracurriculars",
            "service": "extracurriculars",
            "community": "extracurriculars"
        }

        dimension = None
        for cat_key, dim in category_to_dimension.items():
            if cat_key in category:
                dimension = dim
                break

        if not dimension:
            dimension = "awards"

        relevant_gaps = [g for g in gaps if g.get("dimension", "") == dimension]

        if not relevant_gaps:
            return 0.3

        priorities = {"P0": 1.0, "P1": 0.7, "P2": 0.4}
        max_priority = max(
            priorities.get(g.get("priority", "P2"), 0.3)
            for g in relevant_gaps
        )

        return max_priority

    def _build_optimal_portfolio(
        self,
        scored_awards: List[Dict],
        targets: Dict,
        student_profile: Dict,
        constraints: Dict,
        optimization_strategy: str
    ) -> List[Dict]:
        """Build optimal portfolio using greedy algorithm"""

        portfolio = []

        min_awards, max_awards = targets["total_awards"]
        reach_min, reach_max = targets["reach_count"]
        target_min, target_max = targets["target_count"]
        safety_min, safety_max = targets["safety_count"]
        weekly_hours_min, weekly_hours_max = targets["weekly_hours"]

        reach_count = 0
        target_count = 0
        safety_count = 0
        total_hours = 0

        for award in scored_awards:
            if len(portfolio) >= max_awards:
                break

            prestige = award.get("prestige_score", 0.5)
            if prestige >= 0.80:
                tier = "reach"
            elif prestige >= 0.55:
                tier = "target"
            else:
                tier = "safety"

            if tier == "reach" and reach_count >= reach_max:
                continue
            if tier == "target" and target_count >= target_max:
                continue
            if tier == "safety" and safety_count >= safety_max:
                continue

            hours = award.get("hours_required", 50)
            if total_hours + hours > weekly_hours_max * 52:
                continue

            portfolio.append({
                **award,
                "tier": tier
            })

            if tier == "reach":
                reach_count += 1
            elif tier == "target":
                target_count += 1
            else:
                safety_count += 1

            total_hours += hours

        # Ensure minimum requirements
        while len(portfolio) < min_awards and len(portfolio) < len(scored_awards):
            for award in scored_awards:
                if award not in portfolio:
                    hours = award.get("hours_required", 50)
                    if total_hours + hours <= weekly_hours_max * 52:
                        prestige = award.get("prestige_score", 0.5)
                        tier = "reach" if prestige >= 0.80 else "target" if prestige >= 0.55 else "safety"

                        portfolio.append({
                            **award,
                            "tier": tier
                        })
                        total_hours += hours

                        if len(portfolio) >= min_awards:
                            break

        return portfolio

    def _analyze_portfolio_composition(
        self,
        portfolio: List[Dict],
        targets: Dict
    ) -> Dict:
        """Analyze portfolio composition"""

        reach_count = sum(1 for a in portfolio if a.get("tier") == "reach")
        target_count = sum(1 for a in portfolio if a.get("tier") == "target")
        safety_count = sum(1 for a in portfolio if a.get("tier") == "safety")

        categories = {}
        for award in portfolio:
            cat = award.get("category", "other")
            categories[cat] = categories.get(cat, 0) + 1

        total_hours = sum(a.get("hours_required", 0) for a in portfolio)

        return {
            "total_awards": len(portfolio),
            "reach_count": reach_count,
            "target_count": target_count,
            "safety_count": safety_count,
            "categories": categories,
            "category_count": len(categories),
            "total_hours_required": total_hours,
            "weekly_hours_avg": round(total_hours / 52, 1) if total_hours > 0 else 0
        }

    def _calculate_portfolio_metrics(
        self,
        portfolio: List[Dict],
        student_profile: Dict
    ) -> Dict:
        """Calculate portfolio quality metrics"""

        if not portfolio:
            return {
                "prestige_score": 0.0,
                "impact_score": 0.0,
                "balance_score": 0.0,
                "feasibility_score": 0.0,
                "diversification_score": 0.0,
                "overall_score": 0.0,
                "quality_rating": "Needs Improvement"
            }

        # 1. Prestige score
        prestige_scores = [a.get("prestige_score", 0.5) for a in portfolio]
        prestige_score = sum(prestige_scores) / len(prestige_scores)

        # 2. Impact score
        impact_scores = [
            (a.get("prestige_score", 0.5) * 0.5 +
             a.get("gap_score", 0.3) * 0.3 +
             a.get("alignment_score", 0.5) * 0.2)
            for a in portfolio
        ]
        impact_score = sum(impact_scores) / len(impact_scores)

        # 3. Balance score
        reach_count = sum(1 for a in portfolio if a.get("tier") == "reach")
        target_count = sum(1 for a in portfolio if a.get("tier") == "target")
        safety_count = sum(1 for a in portfolio if a.get("tier") == "safety")
        total = len(portfolio)

        reach_ratio = reach_count / total
        target_ratio = target_count / total
        safety_ratio = safety_count / total

        reach_deviation = abs(reach_ratio - 0.20)
        target_deviation = abs(target_ratio - 0.60)
        safety_deviation = abs(safety_ratio - 0.20)

        balance_score = 1.0 - (reach_deviation + target_deviation + safety_deviation) / 3
        balance_score = max(0.0, balance_score)

        # 4. Feasibility score
        available_hours = student_profile.get("available_hours_weekly", 20)
        total_hours = sum(a.get("hours_required", 0) for a in portfolio)
        weekly_hours = total_hours / 52

        if weekly_hours <= available_hours * 0.8:
            feasibility_score = 1.0
        elif weekly_hours <= available_hours:
            feasibility_score = 0.8
        elif weekly_hours <= available_hours * 1.2:
            feasibility_score = 0.5
        else:
            feasibility_score = 0.2

        # 5. Diversification score
        categories = set(a.get("category", "") for a in portfolio)
        category_count = len(categories)

        if category_count >= 4:
            diversification_score = 1.0
        elif category_count == 3:
            diversification_score = 0.8
        elif category_count == 2:
            diversification_score = 0.6
        else:
            diversification_score = 0.3

        # Overall score
        overall_score = (
            prestige_score * self.quality_weights["prestige"] +
            impact_score * self.quality_weights["impact"] +
            balance_score * self.quality_weights["balance"] +
            feasibility_score * self.quality_weights["feasibility"] +
            diversification_score * self.quality_weights["diversification"]
        )

        return {
            "prestige_score": round(prestige_score, 2),
            "impact_score": round(impact_score, 2),
            "balance_score": round(balance_score, 2),
            "feasibility_score": round(feasibility_score, 2),
            "diversification_score": round(diversification_score, 2),
            "overall_score": round(overall_score, 2),
            "quality_rating": self._get_quality_rating(overall_score)
        }

    def _get_quality_rating(self, overall_score: float) -> str:
        """Get quality rating from overall score"""
        if overall_score >= 0.85:
            return "Excellent"
        elif overall_score >= 0.70:
            return "Strong"
        elif overall_score >= 0.55:
            return "Good"
        elif overall_score >= 0.40:
            return "Fair"
        else:
            return "Needs Improvement"

    def _analyze_reach_target_safety(
        self,
        portfolio: List[Dict],
        targets: Dict
    ) -> Dict:
        """Analyze reach/target/safety distribution"""

        reach_awards = [a for a in portfolio if a.get("tier") == "reach"]
        target_awards = [a for a in portfolio if a.get("tier") == "target"]
        safety_awards = [a for a in portfolio if a.get("tier") == "safety"]

        reach_min, reach_max = targets["reach_count"]
        target_min, target_max = targets["target_count"]
        safety_min, safety_max = targets["safety_count"]

        return {
            "reach": {
                "count": len(reach_awards),
                "target_range": (reach_min, reach_max),
                "meets_target": reach_min <= len(reach_awards) <= reach_max,
                "awards": [a.get("name", "") for a in reach_awards]
            },
            "target": {
                "count": len(target_awards),
                "target_range": (target_min, target_max),
                "meets_target": target_min <= len(target_awards) <= target_max,
                "awards": [a.get("name", "") for a in target_awards]
            },
            "safety": {
                "count": len(safety_awards),
                "target_range": (safety_min, safety_max),
                "meets_target": safety_min <= len(safety_awards) <= safety_max,
                "awards": [a.get("name", "") for a in safety_awards]
            },
            "distribution_quality": "Balanced" if all([
                reach_min <= len(reach_awards) <= reach_max,
                target_min <= len(target_awards) <= target_max,
                safety_min <= len(safety_awards) <= safety_max
            ]) else "Needs Adjustment"
        }

    def _assess_timeline_feasibility(
        self,
        portfolio: List[Dict],
        student_profile: Dict,
        constraints: Dict
    ) -> Dict:
        """Assess if portfolio timeline is feasible"""

        available_hours = student_profile.get("available_hours_weekly", 20)
        total_hours = sum(a.get("hours_required", 0) for a in portfolio)
        weekly_hours = total_hours / 52

        utilization = weekly_hours / available_hours if available_hours > 0 else 999

        if utilization <= 0.70:
            feasibility = "Highly Feasible"
            risk_level = "Low"
        elif utilization <= 0.90:
            feasibility = "Feasible"
            risk_level = "Low"
        elif utilization <= 1.10:
            feasibility = "Challenging but Manageable"
            risk_level = "Medium"
        elif utilization <= 1.30:
            feasibility = "High Risk"
            risk_level = "High"
        else:
            feasibility = "Not Feasible"
            risk_level = "Critical"

        return {
            "total_hours_required": total_hours,
            "weekly_hours_required": round(weekly_hours, 1),
            "available_hours_weekly": available_hours,
            "utilization": round(utilization, 2),
            "feasibility": feasibility,
            "risk_level": risk_level
        }

    def _generate_alternatives(
        self,
        scored_awards: List[Dict],
        targets: Dict,
        student_profile: Dict,
        constraints: Dict,
        primary_portfolio: List[Dict]
    ) -> List[Dict]:
        """Generate alternative portfolio options"""

        alternatives = []

        # Alternative 1: Prestige-maximizing
        prestige_portfolio = self._build_optimal_portfolio(
            scored_awards,
            targets,
            student_profile,
            constraints,
            "prestige_first"
        )

        if prestige_portfolio != primary_portfolio:
            metrics = self._calculate_portfolio_metrics(prestige_portfolio, student_profile)
            alternatives.append({
                "name": "Prestige-Maximizing",
                "description": "Focuses on highest-prestige awards",
                "portfolio": prestige_portfolio,
                "metrics": metrics
            })

        # Alternative 2: Time-efficient
        efficiency_portfolio = self._build_optimal_portfolio(
            scored_awards,
            targets,
            student_profile,
            constraints,
            "efficiency_first"
        )

        if efficiency_portfolio != primary_portfolio:
            metrics = self._calculate_portfolio_metrics(efficiency_portfolio, student_profile)
            alternatives.append({
                "name": "Time-Efficient",
                "description": "Maximizes value per hour invested",
                "portfolio": efficiency_portfolio,
                "metrics": metrics
            })

        return alternatives[:2]

    def _identify_awards_to_drop(
        self,
        current_awards: List[Dict],
        recommended_portfolio: List[Dict],
        targets: Dict
    ) -> List[Dict]:
        """Identify awards from current portfolio to drop"""

        drops = []
        recommended_names = set(a.get("name", "") for a in recommended_portfolio)

        for award in current_awards:
            award_name = award.get("name", "")
            if award_name not in recommended_names:
                prestige = award.get("prestige_score", 0.5)
                drops.append({
                    "award_name": award_name,
                    "reason": "Low prestige - not in optimal portfolio" if prestige < 0.50 else "Not optimal fit for strategy",
                    "prestige_score": prestige
                })

        return drops

    def _identify_awards_to_add(
        self,
        recommended_portfolio: List[Dict],
        current_awards: List[Dict]
    ) -> List[Dict]:
        """Identify awards to add to portfolio"""

        adds = []
        current_names = set(a.get("name", "") for a in current_awards)

        for award in recommended_portfolio:
            award_name = award.get("name", "")
            if award_name not in current_names:
                adds.append({
                    "award_name": award_name,
                    "category": award.get("category", ""),
                    "prestige_score": award.get("prestige_score", 0.5),
                    "hours_required": award.get("hours_required", 50),
                    "tier": award.get("tier", ""),
                    "priority": "High" if award.get("tier") == "reach" else "Medium" if award.get("tier") == "target" else "Low"
                })

        return adds

    def _generate_optimization_report(
        self,
        portfolio: List[Dict],
        metrics: Dict,
        feasibility: Dict,
        strategy: str
    ) -> Dict:
        """Generate optimization report"""

        return {
            "strategy_used": strategy,
            "portfolio_size": len(portfolio),
            "overall_quality": metrics.get("quality_rating", "Unknown"),
            "prestige_level": "High" if metrics["prestige_score"] >= 0.70 else "Moderate" if metrics["prestige_score"] >= 0.50 else "Developing",
            "timeline_risk": feasibility["risk_level"],
            "key_strengths": self._identify_portfolio_strengths(portfolio, metrics),
            "areas_for_improvement": self._identify_portfolio_weaknesses(portfolio, metrics, feasibility)
        }

    def _identify_portfolio_strengths(
        self,
        portfolio: List[Dict],
        metrics: Dict
    ) -> List[str]:
        """Identify portfolio strengths"""
        strengths = []

        if metrics["prestige_score"] >= 0.70:
            strengths.append("Strong overall prestige")

        if metrics["balance_score"] >= 0.80:
            strengths.append("Well-balanced reach/target/safety distribution")

        if metrics["diversification_score"] >= 0.80:
            strengths.append("Good category diversification")

        if metrics["feasibility_score"] >= 0.80:
            strengths.append("Sustainable time commitment")

        if not strengths:
            strengths.append("Solid foundation for improvement")

        return strengths

    def _identify_portfolio_weaknesses(
        self,
        portfolio: List[Dict],
        metrics: Dict,
        feasibility: Dict
    ) -> List[str]:
        """Identify areas for improvement"""
        weaknesses = []

        if metrics["prestige_score"] < 0.50:
            weaknesses.append("Average prestige could be higher")

        if metrics["balance_score"] < 0.60:
            weaknesses.append("Reach/target/safety distribution needs adjustment")

        if metrics["diversification_score"] < 0.60:
            weaknesses.append("Limited category diversity")

        if feasibility["utilization"] > 1.10:
            weaknesses.append("Time commitment may be unsustainable")

        if not weaknesses:
            weaknesses.append("Minor optimizations possible")

        return weaknesses
