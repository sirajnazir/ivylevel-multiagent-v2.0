"""TYPE-032: Scholarship Application Strategy

Develops strategic approach for scholarship applications.
"""

from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType
import time
from datetime import datetime, timedelta
from backend.utils.logger import intelligence_logger


class ScholarshipApplicationStrategy(BaseIntelligenceType):
    """TYPE-032: Scholarship Application Strategy"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-032",
            name="Scholarship Application Strategy",
            description="Develops scholarship application strategy"
        )

        # Strategy parameters
        self.portfolio_targets = {
            "aggressive": (15, 25),
            "balanced": (10, 15),
            "focused": (5, 10)
        }

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Develop scholarship application strategy"""
        start_time = time.time()

        student_profile = input_data.get("student_profile", {})
        discovered_scholarships = input_data.get("discovered_scholarships", [])
        application_capacity = input_data.get("application_capacity", 10)
        available_time_hours = input_data.get("available_time_hours", 30)
        strategy_preference = input_data.get("strategy_preference", "balanced")
        student_id = input_data.get("student_id", "unknown")

        # Build recommended portfolio
        recommended_portfolio = self._build_application_portfolio(
            discovered_scholarships,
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

        # Calculate effort allocation
        effort_allocation = self._calculate_effort_allocation(
            recommended_portfolio,
            available_time_hours
        )

        # Develop essay strategy
        essay_strategy = self._develop_essay_strategy(
            recommended_portfolio,
            student_profile
        )

        # Perform ROI analysis
        roi_analysis = self._analyze_roi(
            recommended_portfolio,
            student_profile
        )

        # Project success rate
        success_projection = self._project_success_rate(
            recommended_portfolio,
            student_profile
        )

        # Create tracking plan
        tracking_plan = self._create_tracking_plan(
            recommended_portfolio,
            student_profile
        )

        result = {
            "triggered": True,
            "data": {
                "recommended_portfolio": recommended_portfolio,
                "priority_ranking": priority_ranking,
                "application_timeline": application_timeline,
                "effort_allocation": effort_allocation,
                "essay_strategy": essay_strategy,
                "roi_analysis": roi_analysis,
                "success_projection": success_projection,
                "tracking_plan": tracking_plan,
                "execution_time": time.time() - start_time
            }
        }

        # Log strategy
        intelligence_logger.log_intelligence_execution(
            type_code=self.type_code,
            input_data={
                "scholarships_considered": len(discovered_scholarships),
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
        discovered_scholarships: List[Dict],
        student_profile: Dict,
        capacity: int,
        strategy: str
    ) -> List[Dict]:
        """Build optimal application portfolio"""

        # Determine tier distribution based on strategy
        if strategy == "aggressive":
            reach_ratio = 0.40
            target_ratio = 0.40
            safety_ratio = 0.20
        elif strategy == "focused":
            reach_ratio = 0.25
            target_ratio = 0.35
            safety_ratio = 0.40
        else:  # balanced
            reach_ratio = 0.33
            target_ratio = 0.37
            safety_ratio = 0.30

        # Calculate target counts
        reach_count = max(1, int(capacity * reach_ratio))
        target_count = max(1, int(capacity * target_ratio))
        safety_count = max(1, int(capacity * safety_ratio))

        # Categorize scholarships
        reach_scholarships = []
        target_scholarships = []
        safety_scholarships = []

        for scholarship in discovered_scholarships:
            match_score = scholarship.get("match_score", 0.5)
            competitiveness = scholarship.get("competitiveness", "medium")

            if competitiveness in ["high", "very_high"] and match_score < 0.75:
                reach_scholarships.append(scholarship)
            elif 0.70 <= match_score <= 0.95:
                target_scholarships.append(scholarship)
            else:
                safety_scholarships.append(scholarship)

        # Select scholarships for portfolio
        portfolio = []

        # Add reach scholarships
        portfolio.extend(reach_scholarships[:reach_count])

        # Add target scholarships
        portfolio.extend(target_scholarships[:target_count])

        # Add safety scholarships
        portfolio.extend(safety_scholarships[:safety_count])

        # Sort by overall score
        portfolio.sort(key=lambda x: x.get("overall_score", 0), reverse=True)

        return portfolio[:capacity]

    def _create_priority_ranking(
        self,
        portfolio: List[Dict],
        student_profile: Dict
    ) -> Dict[str, List[Dict]]:
        """Create priority ranking for applications"""

        priority_1 = []
        priority_2 = []
        priority_3 = []

        for scholarship in portfolio:
            # Calculate ROI score
            award_amount = scholarship.get("award_amount", 0)
            match_score = scholarship.get("match_score", 0.5)
            ease_of_application = scholarship.get("ease_of_application", 0.5)

            roi_score = (
                (award_amount / 10000) * 0.40 +  # Normalize award amount
                match_score * 0.35 +
                ease_of_application * 0.25
            )

            scholarship_info = {
                "scholarship_id": scholarship.get("scholarship_id", ""),
                "scholarship_name": scholarship.get("scholarship_name", ""),
                "award_amount": award_amount,
                "roi_score": round(roi_score, 2),
                "rationale": self._generate_priority_rationale(scholarship, roi_score)
            }

            # Determine priority tier
            if roi_score >= 0.75:
                priority_1.append(scholarship_info)
            elif roi_score >= 0.55:
                priority_2.append(scholarship_info)
            else:
                priority_3.append(scholarship_info)

        # Sort each list by ROI score
        priority_1.sort(key=lambda x: -x["roi_score"])
        priority_2.sort(key=lambda x: -x["roi_score"])
        priority_3.sort(key=lambda x: -x["roi_score"])

        return {
            "priority_1_must": priority_1,
            "priority_2_should": priority_2,
            "priority_3_consider": priority_3
        }

    def _generate_priority_rationale(self, scholarship: Dict, roi_score: float) -> str:
        """Generate rationale for priority"""

        if roi_score >= 0.75:
            return "High award value and strong match - prioritize this application"
        elif roi_score >= 0.55:
            return "Good award and reasonable effort - solid application candidate"
        else:
            return "Backup option - apply if time permits"

    def _generate_application_timeline(
        self,
        portfolio: List[Dict],
        student_profile: Dict
    ) -> Dict:
        """Generate application timeline"""

        # Create timeline phases
        priority_1 = [s for s in portfolio if s.get("priority") == "priority_1"]
        priority_2 = [s for s in portfolio if s.get("priority") == "priority_2"]

        phases = {
            "immediate_2_weeks": {
                "focus": "Start highest ROI scholarships",
                "scholarship_count": len(priority_1[:3]),
                "scholarships": [s["scholarship_name"] for s in priority_1[:3]],
                "actions": [
                    "Research scholarship requirements",
                    "Prepare essay drafts",
                    "Gather supporting documents",
                    "Start application forms"
                ]
            },
            "weeks_2_4": {
                "focus": "Complete priority scholarships",
                "scholarship_count": len(priority_1[3:]),
                "scholarships": [s["scholarship_name"] for s in priority_1[3:]],
                "actions": [
                    "Finalize essays",
                    "Submit priority applications",
                    "Verify receipt confirmations"
                ]
            },
            "ongoing": {
                "focus": "Secondary scholarships and recurring opportunities",
                "scholarship_count": len(priority_2),
                "scholarships": [s["scholarship_name"] for s in priority_2[:5]],
                "actions": [
                    "Adapt essays from completed applications",
                    "Submit secondary scholarship applications",
                    "Track application deadlines"
                ]
            }
        }

        return {
            "phases": phases,
            "total_timeline": "4-8 weeks for full portfolio",
            "deadline_management": "Work backwards from earliest deadlines, batch similar essays"
        }

    def _calculate_effort_allocation(
        self,
        portfolio: List[Dict],
        available_hours: int
    ) -> Dict:
        """Calculate effort allocation across applications"""

        # Estimate hours per scholarship by priority
        priority_1 = [s for s in portfolio if s.get("priority") == "priority_1"]
        priority_2 = [s for s in portfolio if s.get("priority") == "priority_2"]
        priority_3 = [s for s in portfolio if s.get("priority") == "priority_3"]

        # Allocate hours
        hours_per_priority_1 = 4
        hours_per_priority_2 = 2.5
        hours_per_priority_3 = 1.5

        total_needed = (
            len(priority_1) * hours_per_priority_1 +
            len(priority_2) * hours_per_priority_2 +
            len(priority_3) * hours_per_priority_3
        )

        return {
            "total_hours_available": available_hours,
            "total_hours_needed": round(total_needed, 1),
            "allocation_by_priority": {
                "priority_1": f"{hours_per_priority_1} hours per application",
                "priority_2": f"{hours_per_priority_2} hours per application",
                "priority_3": f"{hours_per_priority_3} hours per application"
            },
            "feasibility": "feasible" if total_needed <= available_hours else "tight",
            "recommendation": self._generate_effort_recommendation(
                total_needed,
                available_hours,
                len(portfolio)
            )
        }

    def _generate_effort_recommendation(
        self,
        needed: float,
        available: float,
        portfolio_size: int
    ) -> str:
        """Generate effort recommendation"""

        if needed <= available * 0.75:
            return "Time budget is comfortable - spend extra effort on personalization"
        elif needed <= available:
            return "Time budget is tight but manageable - focus on priority scholarships"
        else:
            return f"Time budget is insufficient - consider reducing portfolio to {int(available / 3)} scholarships"

    def _develop_essay_strategy(
        self,
        portfolio: List[Dict],
        student_profile: Dict
    ) -> Dict:
        """Develop essay strategy"""

        # Identify common essay prompts
        essay_types = set()
        for scholarship in portfolio:
            requirements = scholarship.get("requirements", {})
            if requirements.get("essay_required"):
                essay_types.add(requirements.get("essay_prompt_type", "general"))

        # Recommend core essays
        core_essays = []

        if any(e in essay_types for e in ["leadership", "achievement"]):
            core_essays.append({
                "theme": "Leadership and Impact",
                "purpose": "Demonstrate leadership capabilities and positive impact",
                "word_count": 500,
                "adaptable": True
            })

        if any(e in essay_types for e in ["goals", "future_plans"]):
            core_essays.append({
                "theme": "Educational Goals",
                "purpose": "Articulate academic goals and aspirations",
                "word_count": 400,
                "adaptable": True
            })

        core_essays.append({
            "theme": "General Personal Statement",
            "purpose": "Overview of background and values",
            "word_count": 600,
            "adaptable": True
        })

        return {
            "core_essays": core_essays,
            "strategy": "Create 2-3 core essays, customize scholarship-specific prompts",
            "reuse_strategy": {
                "priority_1": "Highly customized for each scholarship",
                "priority_2": "Adapted from core essays with specific details",
                "priority_3": "Minimal customization with core essay framework"
            },
            "tip": "Start with most important scholarships to establish voice"
        }

    def _analyze_roi(
        self,
        portfolio: List[Dict],
        student_profile: Dict
    ) -> Dict:
        """Analyze return on investment"""

        roi_breakdown = []
        total_potential_awards = 0
        total_effort_hours = 0

        for scholarship in portfolio:
            award_amount = scholarship.get("award_amount", 0)
            ease_of_application = scholarship.get("ease_of_application", 0.5)
            estimated_hours = 4 / (ease_of_application + 0.5)  # Easier = less time

            roi_per_hour = award_amount / estimated_hours if estimated_hours > 0 else 0

            roi_breakdown.append({
                "scholarship_name": scholarship.get("scholarship_name", ""),
                "award_amount": award_amount,
                "estimated_effort_hours": round(estimated_hours, 1),
                "roi_per_hour": round(roi_per_hour, 2),
                "roi_rank": 0  # Will be filled after sorting
            })

            total_potential_awards += award_amount
            total_effort_hours += estimated_hours

        # Rank by ROI per hour
        roi_breakdown.sort(key=lambda x: -x["roi_per_hour"])
        for idx, item in enumerate(roi_breakdown):
            item["roi_rank"] = idx + 1

        return {
            "total_potential_awards": total_potential_awards,
            "total_estimated_effort": round(total_effort_hours, 1),
            "average_roi_per_hour": round(total_potential_awards / total_effort_hours, 2) if total_effort_hours > 0 else 0,
            "roi_breakdown": roi_breakdown,
            "recommendation": f"Focus on top {int(len(roi_breakdown) * 0.4)} scholarships by ROI per hour"
        }

    def _project_success_rate(
        self,
        portfolio: List[Dict],
        student_profile: Dict
    ) -> Dict:
        """Project success rate"""

        match_scores = [s.get("match_score", 0.5) for s in portfolio]
        avg_match = sum(match_scores) / len(match_scores) if match_scores else 0.5

        # Calculate expected awards based on match quality
        if avg_match >= 0.85:
            success_probability = 0.60
        elif avg_match >= 0.70:
            success_probability = 0.40
        elif avg_match >= 0.55:
            success_probability = 0.25
        else:
            success_probability = 0.10

        # Expected wins
        expected_awards = len(portfolio) * success_probability

        # Probability of at least one award
        prob_no_awards = (1 - success_probability) ** len(portfolio) if portfolio else 1.0
        prob_at_least_one = 1 - prob_no_awards

        # Estimate total value
        avg_award = sum(s.get("award_amount", 0) for s in portfolio) / len(portfolio) if portfolio else 0
        expected_total = expected_awards * avg_award

        return {
            "average_match_score": round(avg_match, 2),
            "estimated_success_rate": f"{success_probability * 100:.0f}%",
            "expected_scholarship_wins": round(expected_awards, 1),
            "probability_at_least_one_award": f"{prob_at_least_one * 100:.1f}%",
            "expected_total_award_value": round(expected_total, 0),
            "confidence_level": self._determine_success_confidence(prob_at_least_one),
            "recommendation": "This portfolio has strong potential for scholarship success"
        }

    def _determine_success_confidence(self, probability: float) -> str:
        """Determine confidence level"""

        if probability >= 0.95:
            return "Very High - highly likely to receive at least one award"
        elif probability >= 0.85:
            return "High - strong chance of multiple awards"
        elif probability >= 0.70:
            return "Moderate - should receive at least one award"
        else:
            return "Lower - add more accessible scholarships"

    def _create_tracking_plan(
        self,
        portfolio: List[Dict],
        student_profile: Dict
    ) -> Dict:
        """Create tracking plan"""

        tracking_items = []
        for scholarship in portfolio:
            tracking_items.append({
                "scholarship_name": scholarship.get("scholarship_name", ""),
                "deadline": scholarship.get("deadline", ""),
                "status": "not_started",
                "milestones": [
                    {"task": "Research requirements", "status": "pending"},
                    {"task": "Prepare essays", "status": "pending"},
                    {"task": "Gather documents", "status": "pending"},
                    {"task": "Submit application", "status": "pending"},
                    {"task": "Confirm receipt", "status": "pending"}
                ]
            })

        return {
            "tracking_items": tracking_items,
            "check_in_frequency": "Weekly review of progress",
            "key_metrics": [
                "Applications submitted vs target",
                "Average essay quality improvement",
                "Documents completed",
                "Deadline compliance rate"
            ],
            "success_indicators": [
                "All priority_1 scholarships submitted",
                "At least 70% of portfolio submitted",
                "At least 1 award received"
            ]
        }
