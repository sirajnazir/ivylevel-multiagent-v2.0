"""TYPE-029: Program Application Strategy

Develops strategic approach for program applications.
"""

from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType
import time
from datetime import datetime, timedelta
from backend.utils.logger import intelligence_logger


class ProgramApplicationStrategy(BaseIntelligenceType):
    """TYPE-029: Program Application Strategy"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-029",
            name="Program Application Strategy",
            description="Develops program application strategy"
        )

        # Strategy parameters
        self.portfolio_size_targets = {
            "focused": (3, 5),
            "balanced": (5, 7),
            "broad": (6, 8)
        }

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Develop application strategy"""
        start_time = time.time()

        student_profile = input_data.get("student_profile", {})
        discovered_programs = input_data.get("discovered_programs", [])
        application_capacity = input_data.get("application_capacity", 6)
        available_time_hours = input_data.get("available_time_hours", 40)
        strategy_preference = input_data.get("strategy_preference", "balanced")
        student_id = input_data.get("student_id", "unknown")

        # Build recommended portfolio
        recommended_portfolio = self._build_application_portfolio(
            discovered_programs,
            student_profile,
            application_capacity,
            strategy_preference
        )

        # Create priority ranking
        priority_ranking = self._create_priority_ranking(
            recommended_portfolio,
            student_profile
        )

        # Generate application timeline
        application_timeline = self._generate_application_timeline(
            recommended_portfolio,
            student_profile
        )

        # Calculate resource allocation
        resource_allocation = self._calculate_resource_allocation(
            recommended_portfolio,
            available_time_hours
        )

        # Develop essay strategy
        essay_strategy = self._develop_essay_strategy(
            recommended_portfolio,
            student_profile
        )

        # Create recommendation strategy
        recommendation_strategy = self._create_recommendation_strategy(
            recommended_portfolio,
            student_profile
        )

        # Develop financial aid strategy
        financial_aid_strategy = self._develop_financial_aid_strategy(
            recommended_portfolio,
            student_profile
        )

        # Assess risks
        risk_assessment = self._assess_application_risks(
            recommended_portfolio,
            student_profile,
            strategy_preference
        )

        # Calculate success probability
        success_probability = self._calculate_success_probability(
            recommended_portfolio,
            student_profile
        )

        result = {
            "triggered": True,
            "data": {
                "recommended_portfolio": recommended_portfolio,
                "priority_ranking": priority_ranking,
                "application_timeline": application_timeline,
                "resource_allocation": resource_allocation,
                "essay_strategy": essay_strategy,
                "recommendation_strategy": recommendation_strategy,
                "financial_aid_strategy": financial_aid_strategy,
                "risk_assessment": risk_assessment,
                "success_probability": success_probability,
                "execution_time": time.time() - start_time
            }
        }

        # Log strategy
        intelligence_logger.log_intelligence_execution(
            type_code=self.type_code,
            input_data={
                "programs_considered": len(discovered_programs),
                "portfolio_size": len(recommended_portfolio),
                "strategy": strategy_preference
            },
            output_data=result["data"],
            execution_time=time.time() - start_time,
            student_id=student_id
        )

        return result

    def _build_application_portfolio(
        self,
        discovered_programs: List[Dict],
        student_profile: Dict,
        capacity: int,
        strategy: str
    ) -> List[Dict]:
        """Build optimal application portfolio"""

        ivyscore = student_profile.get("ivyscore", 0.5)

        # Determine tier distribution based on strategy
        if strategy == "aggressive":
            reach_ratio = 0.50
            target_ratio = 0.30
            safety_ratio = 0.20
        elif strategy == "conservative":
            reach_ratio = 0.20
            target_ratio = 0.30
            safety_ratio = 0.50
        else:  # balanced, focused, broad
            reach_ratio = 0.33
            target_ratio = 0.34
            safety_ratio = 0.33

        # Calculate target counts
        reach_count = max(1, int(capacity * reach_ratio))
        target_count = max(1, int(capacity * target_ratio))
        safety_count = max(1, int(capacity * safety_ratio))

        # Categorize programs
        reach_programs = []
        target_programs = []
        safety_programs = []

        for program in discovered_programs:
            selectivity_fit = program.get("scoring_breakdown", {}).get("selectivity_fit", 0.5)
            tier = program.get("selectivity_tier", "accessible")

            if tier in ["elite", "highly_selective"] and selectivity_fit < 0.70:
                reach_programs.append(program)
            elif 0.70 <= selectivity_fit <= 0.95:
                target_programs.append(program)
            else:
                safety_programs.append(program)

        # Select programs for portfolio
        portfolio = []

        # Add reach programs
        portfolio.extend(reach_programs[:reach_count])

        # Add target programs
        portfolio.extend(target_programs[:target_count])

        # Add safety programs
        portfolio.extend(safety_programs[:safety_count])

        # Sort by overall score
        portfolio.sort(key=lambda x: x.get("overall_score", 0), reverse=True)

        return portfolio[:capacity]

    def _create_priority_ranking(
        self,
        portfolio: List[Dict],
        student_profile: Dict
    ) -> Dict[str, List[Dict]]:
        """Create priority ranking for applications"""

        must_apply = []
        should_apply = []
        consider_apply = []

        for program in portfolio:
            # Calculate priority score
            strategic_value = program.get("scoring_breakdown", {}).get("strategic_value", 0.5)
            selectivity_fit = program.get("scoring_breakdown", {}).get("selectivity_fit", 0.5)
            overall_score = program.get("overall_score", 0.5)

            priority_score = (
                strategic_value * 0.40 +
                selectivity_fit * 0.30 +
                overall_score * 0.30
            )

            program_info = {
                "program_id": program.get("program_id", ""),
                "program_name": program.get("program_name", ""),
                "priority_score": round(priority_score, 2),
                "rationale": self._generate_priority_rationale(program, priority_score)
            }

            # Determine priority tier
            if priority_score >= 0.80:
                must_apply.append(program_info)
            elif priority_score >= 0.65:
                should_apply.append(program_info)
            else:
                consider_apply.append(program_info)

        # Sort each list by priority score
        must_apply.sort(key=lambda x: -x["priority_score"])
        should_apply.sort(key=lambda x: -x["priority_score"])
        consider_apply.sort(key=lambda x: -x["priority_score"])

        return {
            "must_apply": must_apply,
            "should_apply": should_apply,
            "consider_apply": consider_apply
        }

    def _generate_priority_rationale(self, program: Dict, priority_score: float) -> str:
        """Generate rationale for priority"""

        if priority_score >= 0.80:
            return "Highest strategic value and strong fit - prioritize this application"
        elif priority_score >= 0.65:
            return "Strong option with good alignment - solid application effort"
        else:
            return "Good backup option - apply if time permits"

    def _generate_application_timeline(
        self,
        portfolio: List[Dict],
        student_profile: Dict
    ) -> Dict:
        """Generate application timeline"""

        # Create timeline phases
        must_apply = [p for p in portfolio if p.get("priority") == "must_apply"]
        should_apply = [p for p in portfolio if p.get("priority") == "should_apply"]

        phases = {
            "immediate_2_weeks": {
                "focus": "Start highest priority applications",
                "programs": [p["program_name"] for p in must_apply[:2]],
                "actions": [
                    "Review application requirements",
                    "Draft essays",
                    "Request recommendations"
                ]
            },
            "weeks_2_4": {
                "focus": "Complete priority applications",
                "programs": [p["program_name"] for p in must_apply[2:] if len(must_apply) > 2],
                "actions": [
                    "Finalize essays",
                    "Submit applications",
                    "Follow up on recommendations"
                ]
            },
            "weeks_4_8": {
                "focus": "Complete secondary applications",
                "programs": [p["program_name"] for p in should_apply],
                "actions": [
                    "Adapt essays from priority apps",
                    "Submit remaining applications",
                    "Complete financial aid forms"
                ]
            }
        }

        return {
            "phases": phases,
            "total_timeline": "8 weeks recommended",
            "deadline_management": "Submit priority applications first, work backwards from deadlines"
        }

    def _calculate_resource_allocation(
        self,
        portfolio: List[Dict],
        available_hours: int
    ) -> Dict:
        """Calculate resource allocation across applications"""

        # Estimate hours per application by priority
        must_apply = [p for p in portfolio if p.get("priority") == "must_apply"]
        should_apply = [p for p in portfolio if p.get("priority") == "should_apply"]
        consider_apply = [p for p in portfolio if p.get("priority") == "consider_apply"]

        # Allocate hours
        hours_per_must = 8
        hours_per_should = 5
        hours_per_consider = 3

        total_needed = (
            len(must_apply) * hours_per_must +
            len(should_apply) * hours_per_should +
            len(consider_apply) * hours_per_consider
        )

        return {
            "total_hours_available": available_hours,
            "total_hours_needed": total_needed,
            "allocation_by_priority": {
                "must_apply": f"{hours_per_must} hours per application",
                "should_apply": f"{hours_per_should} hours per application",
                "consider_apply": f"{hours_per_consider} hours per application"
            },
            "feasibility": "feasible" if total_needed <= available_hours else "tight",
            "recommendation": self._generate_allocation_recommendation(
                total_needed,
                available_hours,
                len(portfolio)
            )
        }

    def _generate_allocation_recommendation(
        self,
        needed: int,
        available: int,
        portfolio_size: int
    ) -> str:
        """Generate allocation recommendation"""

        if needed <= available * 0.8:
            return "Time budget is comfortable - allocate generously to priority applications"
        elif needed <= available:
            return "Time budget is tight but manageable - stay disciplined with timeline"
        else:
            return f"Time budget is insufficient - consider reducing portfolio to {int(available / 5)} programs"

    def _develop_essay_strategy(
        self,
        portfolio: List[Dict],
        student_profile: Dict
    ) -> Dict:
        """Develop essay strategy"""

        # Identify common essay themes
        categories = set(p.get("category", "") for p in portfolio)

        # Recommend core essays
        core_essays = []

        if "research" in categories:
            core_essays.append({
                "theme": "Research Interest",
                "purpose": "Explain passion for research",
                "adaptable_to": [p["program_name"] for p in portfolio if p.get("category") == "research"]
            })

        if "leadership" in categories:
            core_essays.append({
                "theme": "Leadership Experience",
                "purpose": "Demonstrate leadership capabilities",
                "adaptable_to": [p["program_name"] for p in portfolio if p.get("category") == "leadership"]
            })

        # Generic core essay
        core_essays.append({
            "theme": "Academic Passion",
            "purpose": "Show intellectual curiosity and goals",
            "adaptable_to": [p["program_name"] for p in portfolio]
        })

        return {
            "core_essays": core_essays,
            "strategy": "Write 2-3 core essays, adapt for each application",
            "customization_level": {
                "must_apply": "High - substantially customize for each program",
                "should_apply": "Medium - adapt core essays with specific details",
                "consider_apply": "Low - minimal customization acceptable"
            }
        }

    def _create_recommendation_strategy(
        self,
        portfolio: List[Dict],
        student_profile: Dict
    ) -> Dict:
        """Create recommendation strategy"""

        # Identify recommender types needed
        recommender_types = set()

        for program in portfolio:
            requirements = program.get("admission_requirements", [])
            for req in requirements:
                if "teacher" in req.lower():
                    recommender_types.add("teacher")
                elif "counselor" in req.lower():
                    recommender_types.add("counselor")
                elif "mentor" in req.lower():
                    recommender_types.add("mentor")

        return {
            "recommenders_needed": list(recommender_types),
            "recommended_approach": {
                "teacher": "Choose teacher in subject area related to programs",
                "counselor": "School counselor for overall academic performance",
                "mentor": "Research mentor or EC advisor who knows your work"
            },
            "timeline": "Request recommendations 3-4 weeks before first deadline",
            "tips": [
                "Provide recommenders with resume and program details",
                "Give at least 3 weeks notice",
                "Follow up politely 1 week before deadline"
            ]
        }

    def _develop_financial_aid_strategy(
        self,
        portfolio: List[Dict],
        student_profile: Dict
    ) -> Dict:
        """Develop financial aid strategy"""

        budget = student_profile.get("budget", 5000)

        # Identify programs with aid
        programs_with_aid = [
            p for p in portfolio
            if p.get("financial_aid_available", False)
        ]

        # Calculate total cost
        total_cost = sum(p.get("cost", 0) for p in portfolio)
        cost_with_aid = sum(
            p.get("cost", 0) * 0.5
            for p in programs_with_aid
        )

        return {
            "programs_with_aid": len(programs_with_aid),
            "total_portfolio_cost": total_cost,
            "estimated_cost_with_aid": round(cost_with_aid, 0),
            "budget": budget,
            "aid_strategy": self._generate_aid_strategy(
                len(programs_with_aid),
                total_cost,
                budget
            ),
            "action_items": [
                "Apply for aid at all eligible programs",
                "Submit FAFSA/CSS Profile if required",
                "Look for external scholarships",
                "Negotiate aid offers if multiple acceptances"
            ]
        }

    def _generate_aid_strategy(
        self,
        programs_with_aid: int,
        total_cost: int,
        budget: int
    ) -> str:
        """Generate financial aid strategy"""

        if total_cost <= budget:
            return "Portfolio is affordable - apply for aid to reduce costs further"
        elif programs_with_aid >= 3:
            return "Multiple aid opportunities - prioritize programs with strong aid"
        else:
            return "Limited aid available - focus on affordable programs or increase budget"

    def _assess_application_risks(
        self,
        portfolio: List[Dict],
        student_profile: Dict,
        strategy: str
    ) -> Dict:
        """Assess application risks"""

        risks = []

        # Portfolio size risk
        if len(portfolio) > 8:
            risks.append({
                "risk": "Too many applications - quality may suffer",
                "severity": "High",
                "mitigation": "Reduce portfolio to 6-7 programs"
            })
        elif len(portfolio) < 3:
            risks.append({
                "risk": "Too few applications - limited options",
                "severity": "Medium",
                "mitigation": "Add 1-2 safety programs"
            })

        # Tier distribution risk
        reach_count = sum(
            1 for p in portfolio
            if p.get("selectivity_tier") in ["elite", "highly_selective"]
        )

        if reach_count > len(portfolio) * 0.6:
            risks.append({
                "risk": "Too reach-heavy - low acceptance probability",
                "severity": "High",
                "mitigation": "Add more target and safety programs"
            })

        # Financial risk
        total_cost = sum(p.get("cost", 0) for p in portfolio)
        budget = student_profile.get("budget", 5000)

        if total_cost > budget * 2:
            risks.append({
                "risk": "Portfolio significantly exceeds budget",
                "severity": "High",
                "mitigation": "Focus on programs with financial aid"
            })

        # Time risk
        if len(portfolio) > 6 and student_profile.get("grade", 10) >= 11:
            risks.append({
                "risk": "Many applications during busy junior/senior year",
                "severity": "Medium",
                "mitigation": "Start early and use core essay strategy"
            })

        return {
            "risks": risks,
            "overall_risk_level": "High" if any(r["severity"] == "High" for r in risks) else "Moderate",
            "risk_mitigation_plan": "Address high-severity risks before proceeding"
        }

    def _calculate_success_probability(
        self,
        portfolio: List[Dict],
        student_profile: Dict
    ) -> Dict:
        """Calculate success probability"""

        ivyscore = student_profile.get("ivyscore", 0.5)

        # Estimate acceptance probability for each tier
        reach_programs = [
            p for p in portfolio
            if p.get("selectivity_tier") in ["elite", "highly_selective"]
        ]
        target_programs = [
            p for p in portfolio
            if p.get("selectivity_tier") == "selective"
        ]
        safety_programs = [
            p for p in portfolio
            if p.get("selectivity_tier") in ["accessible", "open"]
        ]

        # Calculate probabilities based on IvyScore
        if ivyscore >= 0.85:
            reach_prob = 0.30
            target_prob = 0.70
            safety_prob = 0.95
        elif ivyscore >= 0.70:
            reach_prob = 0.15
            target_prob = 0.60
            safety_prob = 0.90
        elif ivyscore >= 0.55:
            reach_prob = 0.05
            target_prob = 0.40
            safety_prob = 0.80
        else:
            reach_prob = 0.02
            target_prob = 0.25
            safety_prob = 0.70

        # Calculate expected acceptances
        expected_reach_acceptances = len(reach_programs) * reach_prob
        expected_target_acceptances = len(target_programs) * target_prob
        expected_safety_acceptances = len(safety_programs) * safety_prob

        total_expected = (
            expected_reach_acceptances +
            expected_target_acceptances +
            expected_safety_acceptances
        )

        # Calculate probability of at least one acceptance
        prob_no_acceptances = (
            (1 - reach_prob) ** len(reach_programs) *
            (1 - target_prob) ** len(target_programs) *
            (1 - safety_prob) ** len(safety_programs)
        ) if portfolio else 1.0

        prob_at_least_one = 1 - prob_no_acceptances

        return {
            "expected_total_acceptances": round(total_expected, 1),
            "probability_at_least_one": round(prob_at_least_one * 100, 1),
            "by_tier": {
                "reach": {
                    "count": len(reach_programs),
                    "acceptance_rate": f"{reach_prob * 100:.0f}%",
                    "expected_acceptances": round(expected_reach_acceptances, 1)
                },
                "target": {
                    "count": len(target_programs),
                    "acceptance_rate": f"{target_prob * 100:.0f}%",
                    "expected_acceptances": round(expected_target_acceptances, 1)
                },
                "safety": {
                    "count": len(safety_programs),
                    "acceptance_rate": f"{safety_prob * 100:.0f}%",
                    "expected_acceptances": round(expected_safety_acceptances, 1)
                }
            },
            "confidence_level": self._determine_confidence_level(prob_at_least_one)
        }

    def _determine_confidence_level(self, probability: float) -> str:
        """Determine confidence level"""

        if probability >= 0.95:
            return "Very High - highly likely to get accepted somewhere"
        elif probability >= 0.85:
            return "High - good chance of multiple acceptances"
        elif probability >= 0.70:
            return "Moderate - should get at least one acceptance"
        else:
            return "Low - add more safety programs"
