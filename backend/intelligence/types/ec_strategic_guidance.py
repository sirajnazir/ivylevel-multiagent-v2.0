"""TYPE-018: EC Strategic Guidance

Provides strategic guidance for EC development and optimization.
"""

from typing import Any, Dict, List
from backend.intelligence.types.base import BaseIntelligenceType
import logging

intelligence_logger = logging.getLogger('intelligence')


class ECStrategicGuidance(BaseIntelligenceType):
    """EC Strategic Guidance - provides strategic EC development guidance"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-018",
            name="EC Strategic Guidance",
            description="Provides strategic guidance for EC development"
        )

        # Strategy types
        self.strategy_types = {
            "depth_over_breadth": "Focus on deep involvement in fewer activities",
            "leadership_development": "Prioritize leadership opportunities",
            "spike_creation": "Develop one standout activity",
            "balanced_portfolio": "Build well-rounded diverse portfolio",
            "gap_filling": "Address specific portfolio gaps",
            "competitive_positioning": "Optimize for target colleges"
        }

        # Development stages
        self.development_stages = {
            "foundation": "9th-10th grade - Build foundation",
            "growth": "10th-11th grade - Develop leadership",
            "optimization": "11th-12th grade - Optimize and document"
        }

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Provide strategic EC guidance"""
        current_ecs = context.get("current_ecs", [])
        student_profile = context.get("student_profile", {})
        student_grade = context.get("student_grade", 9)
        target_colleges = context.get("target_colleges", [])
        time_available = context.get("time_available_hours", 10)
        goals = context.get("goals", [])

        intelligence_logger.info(f"EC Strategic Guidance - Grade {student_grade}")

        # Determine development stage
        development_stage = self._determine_development_stage(student_grade)

        # Analyze current strategy alignment
        current_strategy = self._analyze_current_strategy(current_ecs)

        # Recommend optimal strategy
        recommended_strategy = self._recommend_strategy(
            current_ecs,
            student_profile,
            student_grade,
            target_colleges,
            goals
        )

        # Generate action plan
        action_plan = self._generate_action_plan(
            current_ecs,
            recommended_strategy,
            development_stage,
            time_available
        )

        # Identify priority actions
        priority_actions = self._identify_priority_actions(
            action_plan,
            student_grade,
            time_available
        )

        # Calculate ROI for potential activities
        roi_analysis = self._calculate_activity_roi(
            current_ecs,
            recommended_strategy,
            student_grade
        )

        # Generate timeline guidance
        timeline_guidance = self._generate_timeline_guidance(
            development_stage,
            student_grade,
            recommended_strategy
        )

        # Assess risk factors
        risk_assessment = self._assess_risks(
            current_ecs,
            recommended_strategy,
            time_available
        )

        # Generate strategic recommendations
        strategic_recommendations = self._generate_strategic_recommendations(
            current_strategy,
            recommended_strategy,
            priority_actions,
            risk_assessment
        )

        return {
            "triggered": True,
            "data": {
                "development_stage": development_stage,
                "current_strategy": current_strategy,
                "recommended_strategy": recommended_strategy,
                "action_plan": action_plan,
                "priority_actions": priority_actions,
                "roi_analysis": roi_analysis,
                "timeline_guidance": timeline_guidance,
                "risk_assessment": risk_assessment,
                "strategic_recommendations": strategic_recommendations
            }
        }

    def _determine_development_stage(self, grade: int) -> str:
        """Determine current development stage"""
        if grade <= 10:
            return "foundation"
        elif grade == 11:
            return "growth"
        else:
            return "optimization"

    def _analyze_current_strategy(self, ecs: List[Dict]) -> Dict:
        """Analyze current EC strategy"""
        if not ecs:
            return {
                "type": "none",
                "description": "No current strategy - portfolio is empty"
            }

        # Check for depth strategy
        high_commitment = [ec for ec in ecs if ec.get("time_commitment_hours", 0) >= 8]
        if len(high_commitment) >= 2 and len(ecs) <= 5:
            strategy_type = "depth_over_breadth"
            description = "Focusing on deep involvement in select activities"

        # Check for leadership strategy
        elif sum(1 for ec in ecs if ec.get("leadership_role")) >= 2:
            strategy_type = "leadership_development"
            description = "Prioritizing leadership positions"

        # Check for spike
        elif any(ec.get("impact_score", 0) >= 0.85 for ec in ecs):
            strategy_type = "spike_creation"
            description = "Developing standout spike activity"

        # Check for balanced
        elif len(ecs) >= 6 and len(set(ec.get("category") for ec in ecs)) >= 4:
            strategy_type = "balanced_portfolio"
            description = "Building well-rounded diverse portfolio"

        else:
            strategy_type = "emerging"
            description = "Strategy still developing"

        return {
            "type": strategy_type,
            "description": description,
            "activity_count": len(ecs),
            "leadership_count": sum(1 for ec in ecs if ec.get("leadership_role")),
            "avg_time_commitment": sum(ec.get("time_commitment_hours", 0) for ec in ecs) / len(ecs) if ecs else 0
        }

    def _recommend_strategy(
        self,
        ecs: List[Dict],
        student_profile: Dict,
        grade: int,
        target_colleges: List[str],
        goals: List[str]
    ) -> Dict:
        """Recommend optimal EC strategy"""
        # Factors influencing strategy
        has_spike = any(ec.get("impact_score", 0) >= 0.85 for ec in ecs)
        leadership_count = sum(1 for ec in ecs if ec.get("leadership_role"))
        category_count = len(set(ec.get("category") for ec in ecs if ec.get("category")))

        # Highly selective colleges prefer spike + depth
        is_highly_selective = any(
            college.lower() in ["harvard", "mit", "stanford", "yale", "princeton"]
            for college in target_colleges
        )

        if grade <= 10:
            # Foundation stage - build diverse base
            recommended = "balanced_portfolio"
            rationale = "Build foundation with diverse activities to explore interests"

        elif grade == 11:
            if is_highly_selective and not has_spike:
                recommended = "spike_creation"
                rationale = "Develop distinctive spike for highly selective colleges"
            elif leadership_count < 2:
                recommended = "leadership_development"
                rationale = "Establish leadership positions before senior year"
            else:
                recommended = "depth_over_breadth"
                rationale = "Deepen impact in existing activities"

        else:  # Grade 12
            if not has_spike and is_highly_selective:
                recommended = "spike_creation"
                rationale = "Focus on strengthening standout activity"
            else:
                recommended = "optimization"
                rationale = "Optimize and document existing activities"

        return {
            "strategy": recommended,
            "rationale": rationale,
            "alignment_with_goals": 0.8,  # Simplified
            "expected_impact": "high" if recommended in ["spike_creation", "leadership_development"] else "medium"
        }

    def _generate_action_plan(
        self,
        ecs: List[Dict],
        strategy: Dict,
        stage: str,
        time_available: int
    ) -> List[Dict]:
        """Generate strategic action plan"""
        actions = []

        strategy_type = strategy["strategy"]

        if strategy_type == "spike_creation":
            actions.extend([
                {
                    "action": "Identify highest-potential activity",
                    "timeline": "immediate",
                    "time_required_hours": 2,
                    "impact": "critical"
                },
                {
                    "action": "Increase time commitment to spike activity",
                    "timeline": "short_term",
                    "time_required_hours": 5,
                    "impact": "high"
                },
                {
                    "action": "Pursue leadership in spike activity",
                    "timeline": "medium_term",
                    "time_required_hours": 8,
                    "impact": "high"
                }
            ])

        elif strategy_type == "leadership_development":
            actions.extend([
                {
                    "action": "Identify leadership opportunities in current ECs",
                    "timeline": "immediate",
                    "time_required_hours": 1,
                    "impact": "high"
                },
                {
                    "action": "Build relationships with current leaders",
                    "timeline": "short_term",
                    "time_required_hours": 3,
                    "impact": "medium"
                },
                {
                    "action": "Run for leadership position",
                    "timeline": "medium_term",
                    "time_required_hours": 6,
                    "impact": "critical"
                }
            ])

        elif strategy_type == "balanced_portfolio":
            actions.extend([
                {
                    "action": "Join 1-2 new activities in different categories",
                    "timeline": "short_term",
                    "time_required_hours": 4,
                    "impact": "medium"
                },
                {
                    "action": "Establish consistent participation schedule",
                    "timeline": "immediate",
                    "time_required_hours": 2,
                    "impact": "high"
                }
            ])

        elif strategy_type == "depth_over_breadth":
            actions.extend([
                {
                    "action": "Reduce time in low-impact activities",
                    "timeline": "immediate",
                    "time_required_hours": 0,
                    "impact": "medium"
                },
                {
                    "action": "Increase commitment to top 2-3 activities",
                    "timeline": "short_term",
                    "time_required_hours": 6,
                    "impact": "high"
                }
            ])

        return actions

    def _identify_priority_actions(
        self,
        action_plan: List[Dict],
        grade: int,
        time_available: int
    ) -> List[Dict]:
        """Identify highest priority actions"""
        # Filter actions by time available
        feasible = [a for a in action_plan if a["time_required_hours"] <= time_available]

        # Sort by impact and timeline
        priority_map = {"critical": 3, "high": 2, "medium": 1, "low": 0}
        timeline_map = {"immediate": 3, "short_term": 2, "medium_term": 1, "long_term": 0}

        for action in feasible:
            action["priority_score"] = (
                priority_map.get(action["impact"], 0) * 2 +
                timeline_map.get(action["timeline"], 0)
            )

        feasible.sort(key=lambda x: x["priority_score"], reverse=True)

        return feasible[:5]  # Top 5 priorities

    def _calculate_activity_roi(
        self,
        ecs: List[Dict],
        strategy: Dict,
        grade: int
    ) -> Dict:
        """Calculate ROI for potential activities"""
        # Time until college applications
        time_remaining_months = (12 - grade) * 12

        roi_scores = {}

        # Existing activities
        for ec in ecs:
            time_invested = ec.get("duration_months", 0) * ec.get("time_commitment_hours", 0) * 4
            impact = ec.get("impact_score", 0.5)

            # ROI = impact / time invested (normalized)
            roi = (impact * 100) / max(1, time_invested)

            roi_scores[ec["name"]] = {
                "roi": round(roi, 2),
                "recommendation": "continue" if roi > 0.5 else "consider_reducing",
                "impact": impact,
                "time_invested_hours": time_invested
            }

        return {
            "activity_roi": roi_scores,
            "high_roi_activities": [name for name, data in roi_scores.items() if data["roi"] > 0.7],
            "low_roi_activities": [name for name, data in roi_scores.items() if data["roi"] < 0.3]
        }

    def _generate_timeline_guidance(
        self,
        stage: str,
        grade: int,
        strategy: Dict
    ) -> Dict:
        """Generate timeline-based guidance"""
        if stage == "foundation":
            guidance = {
                "focus": "Explore and establish foundation",
                "key_milestones": [
                    "Join 3-5 activities",
                    "Explore different interests",
                    "Build consistency"
                ],
                "timeline": "Now through end of 10th grade"
            }
        elif stage == "growth":
            guidance = {
                "focus": "Develop leadership and deepen impact",
                "key_milestones": [
                    "Secure 1-2 leadership positions",
                    "Create measurable impact",
                    "Develop spike activity"
                ],
                "timeline": "11th grade academic year"
            }
        else:  # optimization
            guidance = {
                "focus": "Optimize and document achievements",
                "key_milestones": [
                    "Document all achievements",
                    "Strengthen spike activity",
                    "Prepare EC descriptions for applications"
                ],
                "timeline": "Summer before and fall of 12th grade"
            }

        return guidance

    def _assess_risks(
        self,
        ecs: List[Dict],
        strategy: Dict,
        time_available: int
    ) -> Dict:
        """Assess strategic risks"""
        risks = []

        # Overcommitment risk
        total_time = sum(ec.get("time_commitment_hours", 0) for ec in ecs)
        if total_time > time_available:
            risks.append({
                "risk": "Overcommitment",
                "severity": "high",
                "mitigation": "Reduce involvement in lower-impact activities"
            })

        # Lack of focus risk
        if len(ecs) > 10:
            risks.append({
                "risk": "Too many activities - lack of depth",
                "severity": "medium",
                "mitigation": "Focus on fewer activities with deeper involvement"
            })

        # No leadership risk
        if not any(ec.get("leadership_role") for ec in ecs):
            risks.append({
                "risk": "No leadership positions",
                "severity": "high",
                "mitigation": "Pursue leadership opportunities in current activities"
            })

        # No spike risk
        if not any(ec.get("impact_score", 0) >= 0.8 for ec in ecs):
            risks.append({
                "risk": "No standout spike activity",
                "severity": "medium",
                "mitigation": "Develop one activity into distinctive achievement"
            })

        return {
            "risks": risks,
            "risk_count": len(risks),
            "overall_risk_level": "high" if any(r["severity"] == "high" for r in risks) else "medium"
        }

    def _generate_strategic_recommendations(
        self,
        current_strategy: Dict,
        recommended_strategy: Dict,
        priority_actions: List[Dict],
        risk_assessment: Dict
    ) -> List[str]:
        """Generate comprehensive strategic recommendations"""
        recommendations = []

        # Strategy alignment
        if current_strategy["type"] != recommended_strategy["strategy"]:
            recommendations.append(
                f"Shift strategy from {current_strategy['type']} to {recommended_strategy['strategy']}"
            )

        # Priority actions
        if priority_actions:
            top_action = priority_actions[0]
            recommendations.append(
                f"Immediate priority: {top_action['action']}"
            )

        # Risk mitigation
        high_risks = [r for r in risk_assessment["risks"] if r["severity"] == "high"]
        for risk in high_risks[:2]:  # Top 2 high risks
            recommendations.append(f"Address risk: {risk['mitigation']}")

        # Strategic guidance
        recommendations.append(recommended_strategy["rationale"])

        return recommendations
