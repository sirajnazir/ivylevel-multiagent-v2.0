"""TYPE-004: Decision Intelligence

Helps students make strategic decisions using multi-criteria analysis.

Common Decision Types:
1. Program Selection: Which summer program to attend?
2. Activity Prioritization: Which activities to focus on?
3. Competition Choice: Which competitions to enter?
4. Application Strategy: ED vs EA vs RD?
5. Test Strategy: Retake SAT/ACT or focus elsewhere?
6. Time Allocation: Invest more in academics vs ECs?
7. Leadership Opportunities: Accept specific role?
8. Course Selection: Take additional AP or maintain GPA?

Decision Framework:
- Gather: Collect decision options and constraints
- Evaluate: Score each option across criteria
- Analyze: Consider trade-offs and opportunity costs
- Recommend: Provide data-driven recommendation
- Review: Track outcome quality to improve future decisions

Criteria Weights (customizable per decision type):
- Impact on gaps: How much does this close priority gaps? (30%)
- Alignment with strengths: Does this leverage existing strengths? (20%)
- Effort required: Time and energy investment needed (15%)
- Risk/uncertainty: Chance of failure or wasted effort (10%)
- Timeline fit: Does this fit in current schedule? (15%)
- School tier relevance: Does this matter for target schools? (10%)
"""

from typing import Dict, Any, List, Tuple
from backend.intelligence.types.base import BaseIntelligenceType
import time
from backend.utils.logger import intelligence_logger

class DecisionIntelligence(BaseIntelligenceType):
    """TYPE-004: Decision Intelligence"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-004",
            name="Decision Intelligence",
            description="Strategic decision-making using multi-criteria analysis"
        )

        # Decision type templates with default criteria weights
        self.decision_templates = {
            "program_selection": {
                "name": "Summer Program Selection",
                "criteria_weights": {
                    "gap_impact": 0.30,
                    "prestige": 0.25,
                    "alignment": 0.20,
                    "acceptance_probability": 0.15,
                    "cost": 0.10
                }
            },
            "activity_prioritization": {
                "name": "Activity Prioritization",
                "criteria_weights": {
                    "gap_impact": 0.30,
                    "leadership_potential": 0.25,
                    "time_efficiency": 0.20,
                    "passion_alignment": 0.15,
                    "recognition_potential": 0.10
                }
            },
            "competition_choice": {
                "name": "Competition Selection",
                "criteria_weights": {
                    "gap_impact": 0.30,
                    "win_probability": 0.25,
                    "prestige": 0.20,
                    "effort_required": 0.15,
                    "timeline_fit": 0.10
                }
            },
            "application_strategy": {
                "name": "Application Strategy (ED/EA/RD)",
                "criteria_weights": {
                    "acceptance_probability": 0.35,
                    "fit_quality": 0.25,
                    "financial_aid_impact": 0.20,
                    "timeline_pressure": 0.10,
                    "flexibility": 0.10
                }
            },
            "test_strategy": {
                "name": "Test Retake Decision",
                "criteria_weights": {
                    "gap_impact": 0.30,
                    "improvement_probability": 0.30,
                    "opportunity_cost": 0.20,
                    "timeline_fit": 0.15,
                    "stress_level": 0.05
                }
            },
            "time_allocation": {
                "name": "Time Allocation Decision",
                "criteria_weights": {
                    "gap_impact": 0.35,
                    "sustainability": 0.25,
                    "short_term_benefit": 0.20,
                    "long_term_benefit": 0.20
                }
            }
        }

        # Confidence thresholds for recommendations
        self.confidence_thresholds = {
            "very_high": 0.85,    # Clear winner
            "high": 0.70,         # Strong recommendation
            "medium": 0.55,       # Leaning towards
            "low": 0.40,          # Unclear
            "very_low": 0.0       # Too close to call
        }

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze decision and provide recommendation

        Input:
            - decision_type: str - Type of decision (program_selection, etc.)
            - decision_question: str - The specific question
            - options: List[Dict] - Available options to choose from
                [
                    {
                        name: str,
                        description: str,
                        attributes: Dict (varies by decision type)
                    }
                ]
            - context: Dict - Student's current context
                {
                    gaps: List[Dict],
                    strengths: List[str],
                    timeline: Dict,
                    target_schools: List[str],
                    current_workload: Dict
                }
            - constraints: Dict - Any constraints
                {
                    budget: int,
                    time_available: int,
                    prerequisite_met: bool
                }
            - student_id: str

        Output:
            - triggered: bool
            - data: {
                recommendation: {
                    top_choice: Dict,
                    confidence: float (0.0-1.0),
                    confidence_level: str,
                    reasoning: str
                },
                option_analysis: List[Dict] - Scored analysis of each option,
                trade_off_analysis: Dict - Key trade-offs explained,
                decision_framework: {
                    criteria_used: Dict[criterion, weight],
                    scoring_method: str
                },
                alternative_scenarios: List[Dict] - What if analysis,
                risks: List[Dict] - Potential risks of top choice,
                follow_up_actions: List[str] - What to do after deciding
            }
        """
        start_time = time.time()

        decision_type = input_data.get("decision_type", "general")
        decision_question = input_data.get("decision_question", "")
        options = input_data.get("options", [])
        context = input_data.get("context", {})
        constraints = input_data.get("constraints", {})
        student_id = input_data.get("student_id", "unknown")

        # Get decision template
        template = self.decision_templates.get(
            decision_type,
            self.decision_templates["activity_prioritization"]  # Default
        )

        # Evaluate each option
        option_analysis = []
        for option in options:
            scored_option = self._evaluate_option(
                option,
                template["criteria_weights"],
                context,
                constraints
            )
            option_analysis.append(scored_option)

        # Sort by total score
        option_analysis.sort(key=lambda x: x["total_score"], reverse=True)

        # Identify top choice
        top_choice = option_analysis[0] if option_analysis else None

        # Calculate confidence
        confidence, confidence_level = self._calculate_confidence(option_analysis)

        # Generate reasoning
        reasoning = self._generate_reasoning(
            top_choice,
            option_analysis,
            template,
            confidence_level
        )

        # Analyze trade-offs
        trade_off_analysis = self._analyze_trade_offs(
            option_analysis,
            template["criteria_weights"]
        )

        # Generate alternative scenarios
        alternative_scenarios = self._generate_alternatives(
            option_analysis,
            context
        )

        # Identify risks
        risks = self._identify_risks(top_choice, context) if top_choice else []

        # Generate follow-up actions
        follow_up_actions = self._generate_follow_up_actions(
            top_choice,
            decision_type
        ) if top_choice else []

        result = {
            "triggered": True,
            "data": {
                "recommendation": {
                    "top_choice": top_choice,
                    "confidence": round(confidence, 2),
                    "confidence_level": confidence_level,
                    "reasoning": reasoning
                },
                "option_analysis": option_analysis,
                "trade_off_analysis": trade_off_analysis,
                "decision_framework": {
                    "criteria_used": template["criteria_weights"],
                    "scoring_method": "weighted_sum",
                    "decision_type": template["name"]
                },
                "alternative_scenarios": alternative_scenarios,
                "risks": risks,
                "follow_up_actions": follow_up_actions,
                "execution_time": time.time() - start_time
            }
        }

        # Log decision
        intelligence_logger.log_intelligence_execution(
            type_code=self.type_code,
            input_data={
                "decision_type": decision_type,
                "option_count": len(options),
                "confidence": confidence
            },
            output_data=result["data"],
            execution_time=time.time() - start_time,
            student_id=student_id
        )

        return result

    def _evaluate_option(
        self,
        option: Dict[str, Any],
        criteria_weights: Dict[str, float],
        context: Dict[str, Any],
        constraints: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Evaluate a single option across all criteria"""

        option_name = option.get("name", "Unknown Option")
        attributes = option.get("attributes", {})

        # Score each criterion (0.0-1.0)
        criterion_scores = {}

        for criterion, weight in criteria_weights.items():
            score = self._score_criterion(
                criterion,
                attributes,
                context,
                constraints
            )
            criterion_scores[criterion] = round(score, 2)

        # Calculate weighted total score
        total_score = sum(
            score * criteria_weights[criterion]
            for criterion, score in criterion_scores.items()
        )

        return {
            "name": option_name,
            "description": option.get("description", ""),
            "attributes": attributes,
            "criterion_scores": criterion_scores,
            "total_score": round(total_score, 2),
            "strengths": self._identify_option_strengths(criterion_scores),
            "weaknesses": self._identify_option_weaknesses(criterion_scores)
        }

    def _score_criterion(
        self,
        criterion: str,
        attributes: Dict[str, Any],
        context: Dict[str, Any],
        constraints: Dict[str, Any]
    ) -> float:
        """Score a specific criterion (returns 0.0-1.0)"""

        # Gap impact - how much does this close priority gaps?
        if criterion == "gap_impact":
            return self._score_gap_impact(attributes, context.get("gaps", []))

        # Prestige - how prestigious is this?
        elif criterion == "prestige":
            prestige_level = attributes.get("prestige_level", "medium")
            prestige_map = {"low": 0.3, "medium": 0.6, "high": 0.85, "very_high": 1.0}
            return prestige_map.get(prestige_level, 0.5)

        # Alignment with strengths
        elif criterion == "alignment":
            return self._score_alignment(attributes, context.get("strengths", []))

        # Acceptance/win probability
        elif criterion in ["acceptance_probability", "win_probability"]:
            probability = attributes.get("probability", 0.5)
            return probability  # Already 0.0-1.0

        # Cost (inverse - lower cost = higher score)
        elif criterion == "cost":
            cost = attributes.get("cost", 5000)
            budget = constraints.get("budget", 10000)
            if cost <= budget * 0.25:
                return 1.0
            elif cost <= budget * 0.50:
                return 0.75
            elif cost <= budget * 0.75:
                return 0.50
            elif cost <= budget:
                return 0.25
            else:
                return 0.0  # Over budget

        # Leadership potential
        elif criterion == "leadership_potential":
            potential = attributes.get("leadership_potential", "medium")
            potential_map = {"low": 0.3, "medium": 0.6, "high": 0.85, "very_high": 1.0}
            return potential_map.get(potential, 0.5)

        # Time efficiency (inverse of time required)
        elif criterion == "time_efficiency":
            time_required = attributes.get("hours_per_week", 10)
            if time_required <= 5:
                return 1.0
            elif time_required <= 10:
                return 0.75
            elif time_required <= 15:
                return 0.50
            else:
                return 0.25

        # Passion alignment
        elif criterion == "passion_alignment":
            interests = context.get("strengths", [])
            option_area = attributes.get("area", "")
            if any(interest.lower() in option_area.lower() for interest in interests):
                return 1.0
            return 0.4

        # Recognition potential
        elif criterion == "recognition_potential":
            potential = attributes.get("recognition_potential", "medium")
            potential_map = {"low": 0.3, "medium": 0.6, "high": 0.85, "very_high": 1.0}
            return potential_map.get(potential, 0.5)

        # Effort required (inverse)
        elif criterion == "effort_required":
            effort = attributes.get("effort_level", "medium")
            effort_map = {"low": 1.0, "medium": 0.65, "high": 0.35, "very_high": 0.1}
            return effort_map.get(effort, 0.5)

        # Timeline fit
        elif criterion == "timeline_fit":
            return self._score_timeline_fit(attributes, context.get("timeline", {}))

        # Opportunity cost (inverse)
        elif criterion == "opportunity_cost":
            cost_level = attributes.get("opportunity_cost", "medium")
            cost_map = {"low": 1.0, "medium": 0.6, "high": 0.3}
            return cost_map.get(cost_level, 0.5)

        # Fit quality (for schools)
        elif criterion == "fit_quality":
            fit = attributes.get("fit_score", 0.5)
            return fit

        # Financial aid impact
        elif criterion == "financial_aid_impact":
            impact = attributes.get("financial_aid_impact", "neutral")
            impact_map = {"negative": 0.2, "neutral": 0.5, "positive": 0.8, "very_positive": 1.0}
            return impact_map.get(impact, 0.5)

        # Timeline pressure
        elif criterion == "timeline_pressure":
            pressure = attributes.get("timeline_pressure", "medium")
            pressure_map = {"low": 1.0, "medium": 0.6, "high": 0.3}
            return pressure_map.get(pressure, 0.5)

        # Flexibility
        elif criterion == "flexibility":
            flexible = attributes.get("flexible", True)
            return 1.0 if flexible else 0.3

        # Improvement probability
        elif criterion == "improvement_probability":
            prob = attributes.get("improvement_probability", 0.5)
            return prob

        # Stress level (inverse)
        elif criterion == "stress_level":
            stress = attributes.get("stress_level", "medium")
            stress_map = {"low": 1.0, "medium": 0.6, "high": 0.3, "very_high": 0.1}
            return stress_map.get(stress, 0.5)

        # Sustainability
        elif criterion == "sustainability":
            sustainable = attributes.get("sustainable", True)
            return 1.0 if sustainable else 0.3

        # Benefits (short/long term)
        elif criterion in ["short_term_benefit", "long_term_benefit"]:
            benefit = attributes.get(criterion, "medium")
            benefit_map = {"low": 0.3, "medium": 0.6, "high": 0.85, "very_high": 1.0}
            return benefit_map.get(benefit, 0.5)

        # Default
        return 0.5

    def _score_gap_impact(
        self,
        attributes: Dict[str, Any],
        gaps: List[Dict]
    ) -> float:
        """Score how much this option closes priority gaps"""

        if not gaps:
            return 0.5  # No gaps to close

        # Get option's relevant dimensions
        option_dimensions = attributes.get("addresses_dimensions", [])

        # Check if option addresses P0 gaps
        p0_gaps = [g for g in gaps if g.get("priority") == "P0"]
        p0_match = any(
            any(dim in g.get("dimension", "") for dim in option_dimensions)
            for g in p0_gaps
        )

        if p0_match:
            return 1.0

        # Check P1 gaps
        p1_gaps = [g for g in gaps if g.get("priority") == "P1"]
        p1_match = any(
            any(dim in g.get("dimension", "") for dim in option_dimensions)
            for g in p1_gaps
        )

        if p1_match:
            return 0.7

        # Check P2 gaps
        p2_gaps = [g for g in gaps if g.get("priority") == "P2"]
        p2_match = any(
            any(dim in g.get("dimension", "") for dim in option_dimensions)
            for g in p2_gaps
        )

        if p2_match:
            return 0.4

        return 0.2  # Doesn't address gaps

    def _score_alignment(
        self,
        attributes: Dict[str, Any],
        strengths: List[str]
    ) -> float:
        """Score alignment with existing strengths"""

        if not strengths:
            return 0.5

        option_area = attributes.get("area", "").lower()
        option_skills = attributes.get("skills_required", [])

        # Check direct matches
        direct_matches = sum(
            1 for strength in strengths
            if strength.lower() in option_area or
               any(strength.lower() in skill.lower() for skill in option_skills)
        )

        if direct_matches >= 2:
            return 1.0
        elif direct_matches == 1:
            return 0.7
        else:
            return 0.3

    def _score_timeline_fit(
        self,
        attributes: Dict[str, Any],
        timeline: Dict[str, Any]
    ) -> float:
        """Score how well option fits in timeline"""

        weeks_available = timeline.get("weeks_remaining", 52)
        weeks_required = attributes.get("weeks_required", 8)

        if weeks_required <= weeks_available * 0.3:
            return 1.0  # Plenty of time
        elif weeks_required <= weeks_available * 0.5:
            return 0.8  # Good fit
        elif weeks_required <= weeks_available * 0.7:
            return 0.6  # Tight but doable
        elif weeks_required <= weeks_available:
            return 0.3  # Very tight
        else:
            return 0.0  # Not enough time

    def _identify_option_strengths(
        self,
        criterion_scores: Dict[str, float]
    ) -> List[str]:
        """Identify top 3 strengths of this option"""

        # Sort criteria by score
        sorted_criteria = sorted(
            criterion_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )

        # Get top 3 with score >= 0.7
        strengths = []
        for criterion, score in sorted_criteria[:3]:
            if score >= 0.7:
                strengths.append(f"{criterion.replace('_', ' ').title()}: {score:.1f}/1.0")

        return strengths

    def _identify_option_weaknesses(
        self,
        criterion_scores: Dict[str, float]
    ) -> List[str]:
        """Identify weaknesses of this option"""

        # Get criteria with score < 0.5
        weaknesses = []
        for criterion, score in criterion_scores.items():
            if score < 0.5:
                weaknesses.append(f"{criterion.replace('_', ' ').title()}: {score:.1f}/1.0")

        return weaknesses[:3]  # Top 3 weaknesses

    def _calculate_confidence(
        self,
        option_analysis: List[Dict]
    ) -> Tuple[float, str]:
        """Calculate confidence in recommendation"""

        if len(option_analysis) < 2:
            return 0.5, "low"  # Need options to compare

        # Get top 2 scores
        top_score = option_analysis[0]["total_score"]
        second_score = option_analysis[1]["total_score"]

        # Calculate separation
        separation = top_score - second_score

        # Normalize to 0-1 confidence
        # Separation of 0.3+ = very high confidence
        # Separation of 0.15-0.3 = high confidence
        # Separation of 0.08-0.15 = medium confidence
        # Separation < 0.08 = low confidence

        if separation >= 0.30:
            confidence = 0.90
            level = "very_high"
        elif separation >= 0.15:
            confidence = 0.75
            level = "high"
        elif separation >= 0.08:
            confidence = 0.60
            level = "medium"
        else:
            confidence = 0.40
            level = "low"

        return confidence, level

    def _generate_reasoning(
        self,
        top_choice: Dict,
        all_options: List[Dict],
        template: Dict,
        confidence_level: str
    ) -> str:
        """Generate explanation for recommendation"""

        if not top_choice:
            return "Insufficient options to make recommendation."

        name = top_choice["name"]
        score = top_choice["total_score"]

        # Start with confidence statement
        if confidence_level == "very_high":
            reasoning = f"**Strong recommendation for {name}** (confidence: very high)\n\n"
        elif confidence_level == "high":
            reasoning = f"**Recommended: {name}** (confidence: high)\n\n"
        elif confidence_level == "medium":
            reasoning = f"**Leaning towards {name}** (confidence: medium)\n\n"
        else:
            reasoning = f"**Close decision, slight edge to {name}** (confidence: low)\n\n"

        # Add strengths
        reasoning += f"**Key Strengths:**\n"
        for strength in top_choice["strengths"][:3]:
            reasoning += f"- {strength}\n"

        # Add weaknesses if any
        if top_choice["weaknesses"]:
            reasoning += f"\n**Considerations:**\n"
            for weakness in top_choice["weaknesses"][:2]:
                reasoning += f"- {weakness}\n"

        # Compare to next best if close
        if len(all_options) > 1:
            second = all_options[1]
            gap = top_choice["total_score"] - second["total_score"]

            if gap < 0.15:
                reasoning += f"\n**Note:** {second['name']} is a close alternative (score difference: {gap:.2f})"

        return reasoning

    def _analyze_trade_offs(
        self,
        option_analysis: List[Dict],
        criteria_weights: Dict[str, float]
    ) -> Dict[str, Any]:
        """Analyze key trade-offs between top options"""

        if len(option_analysis) < 2:
            return {"trade_offs": []}

        top_two = option_analysis[:2]

        trade_offs = []

        # Find criteria where options differ significantly
        for criterion in criteria_weights.keys():
            score1 = top_two[0]["criterion_scores"].get(criterion, 0.5)
            score2 = top_two[1]["criterion_scores"].get(criterion, 0.5)

            diff = abs(score1 - score2)

            if diff >= 0.2:  # Significant difference
                trade_offs.append({
                    "criterion": criterion.replace("_", " ").title(),
                    f"{top_two[0]['name']}_score": score1,
                    f"{top_two[1]['name']}_score": score2,
                    "advantage": top_two[0]["name"] if score1 > score2 else top_two[1]["name"]
                })

        return {
            "trade_offs": sorted(trade_offs, key=lambda t: abs(
                t[f"{top_two[0]['name']}_score"] - t[f"{top_two[1]['name']}_score"]
            ), reverse=True)[:3]  # Top 3 trade-offs
        }

    def _generate_alternatives(
        self,
        option_analysis: List[Dict],
        context: Dict[str, Any]
    ) -> List[Dict]:
        """Generate alternative scenarios (what-if analysis)"""

        alternatives = []

        if len(option_analysis) >= 2:
            # Scenario 1: If budget were unlimited
            alternatives.append({
                "scenario": "If budget were unlimited",
                "impact": "Cost-constrained options become more attractive",
                "recommendation": "Consider high-cost, high-prestige options"
            })

            # Scenario 2: If timeline were extended
            alternatives.append({
                "scenario": "If timeline were extended by 6 months",
                "impact": "Time-intensive options become feasible",
                "recommendation": "Consider options with higher long-term benefit"
            })

        return alternatives[:2]  # Limit to 2 scenarios

    def _identify_risks(
        self,
        top_choice: Dict,
        context: Dict[str, Any]
    ) -> List[Dict]:
        """Identify potential risks of top choice"""

        risks = []

        # Check for low scores in critical criteria
        scores = top_choice["criterion_scores"]

        if scores.get("acceptance_probability", 1.0) < 0.5:
            risks.append({
                "risk": "Low acceptance probability",
                "severity": "high",
                "mitigation": "Have backup options ready"
            })

        if scores.get("timeline_fit", 1.0) < 0.4:
            risks.append({
                "risk": "Timeline pressure",
                "severity": "medium",
                "mitigation": "Start immediately, build buffer time"
            })

        if scores.get("cost", 1.0) < 0.3:
            risks.append({
                "risk": "Budget constraints",
                "severity": "medium",
                "mitigation": "Explore financial aid or scholarships"
            })

        return risks

    def _generate_follow_up_actions(
        self,
        top_choice: Dict,
        decision_type: str
    ) -> List[str]:
        """Generate follow-up actions after decision"""

        actions = []

        if decision_type == "program_selection":
            actions = [
                f"Submit application to {top_choice['name']} by deadline",
                "Prepare application materials (essays, recommendations)",
                "Research program thoroughly to prepare for interview",
                "Identify backup program options"
            ]

        elif decision_type == "activity_prioritization":
            actions = [
                f"Allocate time commitment to {top_choice['name']}",
                "Set specific goals for this activity",
                "Identify leadership opportunities within activity",
                "Schedule check-in in 4 weeks to assess progress"
            ]

        elif decision_type == "competition_choice":
            actions = [
                f"Register for {top_choice['name']} competition",
                "Create preparation timeline",
                "Gather required materials/portfolio",
                "Practice/prepare for 2-4 weeks before submission"
            ]

        elif decision_type == "test_strategy":
            if "retake" in top_choice["name"].lower():
                actions = [
                    "Schedule test date (allow 8-12 weeks for prep)",
                    "Take diagnostic test to identify weak areas",
                    "Create focused study plan",
                    "Schedule weekly practice tests"
                ]
            else:
                actions = [
                    "Reallocate test prep time to other priorities",
                    "Focus on strengthening other profile areas",
                    "Consider submitting test-optional"
                ]

        else:
            actions = [
                "Create implementation plan",
                "Set milestones and check-ins",
                "Communicate decision to relevant parties"
            ]

        return actions[:4]  # Top 4 actions
