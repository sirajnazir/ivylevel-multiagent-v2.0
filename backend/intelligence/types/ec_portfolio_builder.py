"""TYPE-016: EC Portfolio Builder

Builds and optimizes comprehensive EC portfolios.
"""

from typing import Any, Dict, List
from backend.intelligence.types.base import BaseIntelligenceType
import logging

intelligence_logger = logging.getLogger('intelligence')


class ECPortfolioBuilder(BaseIntelligenceType):
    """EC Portfolio Builder - builds optimized EC portfolios"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-016",
            name="EC Portfolio Builder",
            description="Builds and optimizes comprehensive EC portfolios"
        )

        # Portfolio quality metrics
        self.quality_metrics = {
            "depth": 0.25,          # Deep involvement in few activities
            "breadth": 0.15,        # Variety of activity types
            "leadership": 0.25,     # Leadership positions
            "impact": 0.20,         # Measurable impact
            "consistency": 0.15     # Long-term commitment
        }

        # Ideal portfolio targets
        self.portfolio_targets = {
            "total_activities": (5, 10),
            "leadership_positions": (2, 4),
            "categories_covered": (3, 5),
            "avg_duration_months": 18,
            "spike_activity_count": (1, 2)
        }

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Build optimized EC portfolio"""
        current_ecs = context.get("current_ecs", [])
        student_profile = context.get("student_profile", {})
        target_colleges = context.get("target_colleges", [])

        intelligence_logger.info(f"EC Portfolio Builder - Building portfolio for {len(current_ecs)} activities")

        # Analyze current portfolio
        portfolio_analysis = self._analyze_portfolio(current_ecs)

        # Calculate portfolio quality score
        quality_score = self._calculate_quality_score(
            current_ecs,
            portfolio_analysis
        )

        # Identify portfolio composition
        composition = self._analyze_composition(current_ecs)

        # Identify spike activities
        spike_activities = self._identify_spike_activities(current_ecs)

        # Assess portfolio balance
        balance_assessment = self._assess_balance(
            composition,
            spike_activities
        )

        # Compare to targets
        target_comparison = self._compare_to_targets(portfolio_analysis)

        # Identify portfolio gaps
        portfolio_gaps = self._identify_portfolio_gaps(
            current_ecs,
            portfolio_analysis,
            target_comparison
        )

        # Generate optimization recommendations
        optimization_recommendations = self._generate_optimization_recommendations(
            portfolio_analysis,
            portfolio_gaps,
            balance_assessment
        )

        # Assess competitive positioning
        competitive_positioning = self._assess_competitive_positioning(
            quality_score,
            spike_activities,
            target_colleges
        )

        # Create portfolio summary
        portfolio_summary = self._create_portfolio_summary(
            current_ecs,
            quality_score,
            spike_activities
        )

        return {
            "triggered": True,
            "data": {
                "portfolio_quality_score": quality_score,
                "portfolio_analysis": portfolio_analysis,
                "composition": composition,
                "spike_activities": spike_activities,
                "balance_assessment": balance_assessment,
                "target_comparison": target_comparison,
                "portfolio_gaps": portfolio_gaps,
                "optimization_recommendations": optimization_recommendations,
                "competitive_positioning": competitive_positioning,
                "portfolio_summary": portfolio_summary
            }
        }

    def _analyze_portfolio(self, ecs: List[Dict]) -> Dict:
        """Analyze overall portfolio"""
        if not ecs:
            return {
                "total_activities": 0,
                "leadership_count": 0,
                "categories": [],
                "avg_duration_months": 0,
                "total_time_commitment": 0,
                "has_spike": False
            }

        leadership_count = sum(1 for ec in ecs if ec.get("leadership_role", False))
        categories = list(set(ec.get("category") for ec in ecs if ec.get("category")))
        avg_duration = sum(ec.get("duration_months", 0) for ec in ecs) / len(ecs)
        total_time = sum(ec.get("time_commitment_hours", 0) for ec in ecs)

        return {
            "total_activities": len(ecs),
            "leadership_count": leadership_count,
            "categories": categories,
            "category_count": len(categories),
            "avg_duration_months": round(avg_duration, 1),
            "total_time_commitment": total_time,
            "has_spike": any(ec.get("impact_score", 0) >= 0.8 for ec in ecs)
        }

    def _calculate_quality_score(
        self,
        ecs: List[Dict],
        analysis: Dict
    ) -> float:
        """Calculate overall portfolio quality score"""
        if not ecs:
            return 0.0

        # Depth score (avg time per activity)
        avg_time = analysis["total_time_commitment"] / analysis["total_activities"]
        depth_score = min(1.0, avg_time / 10)  # 10+ hours = max score

        # Breadth score (category diversity)
        breadth_score = min(1.0, analysis["category_count"] / 5)

        # Leadership score
        leadership_score = min(1.0, analysis["leadership_count"] / 3)

        # Impact score (avg impact)
        impact_scores = [ec.get("impact_score", 0.5) for ec in ecs]
        impact_score = sum(impact_scores) / len(impact_scores)

        # Consistency score (avg duration)
        consistency_score = min(1.0, analysis["avg_duration_months"] / 24)

        # Weighted total
        quality = (
            depth_score * self.quality_metrics["depth"] +
            breadth_score * self.quality_metrics["breadth"] +
            leadership_score * self.quality_metrics["leadership"] +
            impact_score * self.quality_metrics["impact"] +
            consistency_score * self.quality_metrics["consistency"]
        )

        return round(quality, 2)

    def _analyze_composition(self, ecs: List[Dict]) -> Dict:
        """Analyze portfolio composition"""
        composition = {
            "by_category": {},
            "by_time_commitment": {
                "high": [],  # 8+ hours
                "medium": [],  # 4-8 hours
                "low": []  # <4 hours
            },
            "by_impact": {
                "high": [],  # 0.8+
                "medium": [],  # 0.5-0.8
                "low": []  # <0.5
            }
        }

        for ec in ecs:
            # By category
            category = ec.get("category", "other")
            if category not in composition["by_category"]:
                composition["by_category"][category] = []
            composition["by_category"][category].append(ec["name"])

            # By time commitment
            time = ec.get("time_commitment_hours", 0)
            if time >= 8:
                composition["by_time_commitment"]["high"].append(ec["name"])
            elif time >= 4:
                composition["by_time_commitment"]["medium"].append(ec["name"])
            else:
                composition["by_time_commitment"]["low"].append(ec["name"])

            # By impact
            impact = ec.get("impact_score", 0.5)
            if impact >= 0.8:
                composition["by_impact"]["high"].append(ec["name"])
            elif impact >= 0.5:
                composition["by_impact"]["medium"].append(ec["name"])
            else:
                composition["by_impact"]["low"].append(ec["name"])

        return composition

    def _identify_spike_activities(self, ecs: List[Dict]) -> List[Dict]:
        """Identify spike/standout activities"""
        spikes = []

        for ec in ecs:
            # Criteria for spike activity
            is_spike = (
                ec.get("impact_score", 0) >= 0.8 or
                ec.get("leadership_role", False) and ec.get("duration_months", 0) >= 24 or
                ec.get("national_recognition", False) or
                ec.get("founded_organization", False)
            )

            if is_spike:
                spikes.append({
                    "name": ec.get("name"),
                    "category": ec.get("category"),
                    "impact_score": ec.get("impact_score", 0),
                    "spike_reason": self._determine_spike_reason(ec)
                })

        return spikes

    def _determine_spike_reason(self, ec: Dict) -> str:
        """Determine why activity is a spike"""
        if ec.get("national_recognition"):
            return "National recognition"
        elif ec.get("founded_organization"):
            return "Founded organization"
        elif ec.get("impact_score", 0) >= 0.9:
            return "Exceptional impact"
        elif ec.get("leadership_role") and ec.get("duration_months", 0) >= 24:
            return "Long-term leadership"
        else:
            return "High impact activity"

    def _assess_balance(
        self,
        composition: Dict,
        spike_activities: List[Dict]
    ) -> Dict:
        """Assess portfolio balance"""
        # Check category balance
        categories = composition["by_category"]
        category_balance = "balanced" if len(categories) >= 3 else "concentrated"

        # Check time commitment balance
        time_dist = composition["by_time_commitment"]
        has_depth = len(time_dist["high"]) >= 1
        has_breadth = len(time_dist["low"]) + len(time_dist["medium"]) >= 3

        time_balance = "good" if has_depth and has_breadth else "needs_work"

        # Check spike vs. supporting activities
        has_spike = len(spike_activities) >= 1
        spike_balance = "good" if has_spike else "no_spike"

        return {
            "category_balance": category_balance,
            "time_commitment_balance": time_balance,
            "spike_balance": spike_balance,
            "overall_balance": "strong" if all([
                category_balance == "balanced",
                time_balance == "good",
                has_spike
            ]) else "needs_improvement"
        }

    def _compare_to_targets(self, analysis: Dict) -> Dict:
        """Compare portfolio to ideal targets"""
        comparisons = {}

        # Total activities
        total = analysis["total_activities"]
        target_min, target_max = self.portfolio_targets["total_activities"]
        comparisons["total_activities"] = {
            "current": total,
            "target": f"{target_min}-{target_max}",
            "status": "good" if target_min <= total <= target_max else ("too_few" if total < target_min else "too_many")
        }

        # Leadership positions
        leadership = analysis["leadership_count"]
        lead_min, lead_max = self.portfolio_targets["leadership_positions"]
        comparisons["leadership_positions"] = {
            "current": leadership,
            "target": f"{lead_min}-{lead_max}",
            "status": "good" if lead_min <= leadership <= lead_max else ("needs_more" if leadership < lead_min else "good")
        }

        # Categories
        categories = analysis["category_count"]
        cat_min, cat_max = self.portfolio_targets["categories_covered"]
        comparisons["categories_covered"] = {
            "current": categories,
            "target": f"{cat_min}-{cat_max}",
            "status": "good" if cat_min <= categories <= cat_max else ("needs_more" if categories < cat_min else "good")
        }

        return comparisons

    def _identify_portfolio_gaps(
        self,
        ecs: List[Dict],
        analysis: Dict,
        target_comparison: Dict
    ) -> List[Dict]:
        """Identify gaps in portfolio"""
        gaps = []

        # Check target comparisons
        if target_comparison["total_activities"]["status"] == "too_few":
            gaps.append({
                "type": "quantity",
                "severity": "medium",
                "description": "Portfolio has fewer activities than recommended"
            })

        if target_comparison["leadership_positions"]["status"] == "needs_more":
            gaps.append({
                "type": "leadership",
                "severity": "high",
                "description": "Need more leadership positions"
            })

        if target_comparison["categories_covered"]["status"] == "needs_more":
            gaps.append({
                "type": "diversity",
                "severity": "medium",
                "description": "Portfolio lacks category diversity"
            })

        # Check for spike activity
        if not analysis["has_spike"]:
            gaps.append({
                "type": "spike",
                "severity": "high",
                "description": "No standout spike activity identified"
            })

        # Check consistency
        if analysis["avg_duration_months"] < 12:
            gaps.append({
                "type": "consistency",
                "severity": "medium",
                "description": "Activities lack long-term commitment"
            })

        return gaps

    def _generate_optimization_recommendations(
        self,
        analysis: Dict,
        gaps: List[Dict],
        balance: Dict
    ) -> List[str]:
        """Generate portfolio optimization recommendations"""
        recommendations = []

        # Address gaps
        for gap in gaps:
            if gap["type"] == "leadership":
                recommendations.append("Pursue leadership opportunities in current activities")
            elif gap["type"] == "diversity":
                recommendations.append("Add activities in new categories to broaden portfolio")
            elif gap["type"] == "spike":
                recommendations.append("Deepen involvement in one activity to create a spike")
            elif gap["type"] == "consistency":
                recommendations.append("Commit to activities for longer duration")

        # Balance recommendations
        if balance["overall_balance"] == "needs_improvement":
            if balance["category_balance"] != "balanced":
                recommendations.append("Diversify across more activity categories")
            if balance["time_commitment_balance"] == "needs_work":
                recommendations.append("Balance time between deep commitments and breadth")

        # General recommendations
        if analysis["total_activities"] > 10:
            recommendations.append("Consider focusing on fewer activities for deeper impact")

        return recommendations

    def _assess_competitive_positioning(
        self,
        quality_score: float,
        spike_activities: List[Dict],
        target_colleges: List[str]
    ) -> Dict:
        """Assess competitive positioning"""
        # Determine competitiveness tier
        if quality_score >= 0.80 and len(spike_activities) >= 1:
            tier = "highly_competitive"
            readiness = "ready"
        elif quality_score >= 0.65 and len(spike_activities) >= 1:
            tier = "competitive"
            readiness = "mostly_ready"
        elif quality_score >= 0.50:
            tier = "moderate"
            readiness = "needs_work"
        else:
            tier = "developing"
            readiness = "not_ready"

        return {
            "competitiveness_tier": tier,
            "application_readiness": readiness,
            "quality_score": quality_score,
            "spike_count": len(spike_activities),
            "target_college_fit": "strong" if tier in ["highly_competitive", "competitive"] else "developing"
        }

    def _create_portfolio_summary(
        self,
        ecs: List[Dict],
        quality_score: float,
        spike_activities: List[Dict]
    ) -> Dict:
        """Create portfolio summary"""
        return {
            "total_activities": len(ecs),
            "quality_score": quality_score,
            "spike_count": len(spike_activities),
            "leadership_activities": len([ec for ec in ecs if ec.get("leadership_role")]),
            "avg_time_commitment": round(sum(ec.get("time_commitment_hours", 0) for ec in ecs) / len(ecs), 1) if ecs else 0,
            "categories_represented": len(set(ec.get("category") for ec in ecs if ec.get("category")))
        }
