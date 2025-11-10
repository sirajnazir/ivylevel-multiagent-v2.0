"""TYPE-003: Gap Closing Orchestrator

Orchestrates gap-closing activities across multiple specialist agents.

Core Responsibilities:
1. Receive prioritized gaps (P0/P1/P2) from TYPE-086 and deviations from TYPE-002
2. Delegate gap-closing tasks to specialist agents:
   - Awards Agent (TYPE-017, TYPE-022-027) for competition/award gaps
   - ECs Agent (TYPE-013-017, TYPE-019) for activity gaps
   - Programs Agent (TYPE-028-030) for summer program gaps
   - Scholarships Agent (TYPE-031-033) for funding gaps
3. Create coordinated multi-agent action plans
4. Track gap-closing progress and detect stalled gaps
5. Adjust strategies when progress is insufficient
6. Balance workload to prevent student burnout

Gap Closing Strategies:
- Sequential: One gap at a time (for critical gaps)
- Parallel: Multiple gaps simultaneously (when feasible)
- Cascade: Closing one gap enables another (e.g., skill → award)
- Opportunistic: Take advantage of unexpected opportunities

Progress Tracking:
- Gap status: not_started, in_progress, blocked, completed, abandoned
- Progress percentage: 0-100% completion
- Velocity: Rate of progress (points per week)
- Blockers: Obstacles preventing completion
"""

from typing import Dict, Any, List, Tuple
from backend.intelligence.types.base import BaseIntelligenceType
import time
from backend.utils.logger import intelligence_logger
from datetime import datetime, timedelta

class GapClosingOrchestrator(BaseIntelligenceType):
    """TYPE-003: Gap Closing Orchestrator"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-003",
            name="Gap Closing Orchestrator",
            description="Orchestrates gap-closing activities across specialist agents"
        )

        # Agent specializations (which gaps each agent handles)
        self.agent_specializations = {
            "awards_agent": ["awards", "recognition", "competition"],
            "ecs_agent": ["activities", "extracurriculars", "leadership", "engagement"],
            "programs_agent": ["programs", "summer_program", "internship", "research"],
            "scholarships_agent": ["scholarships", "funding", "financial_aid"]
        }

        # Gap closing complexity (how many weeks typically required)
        self.gap_complexity = {
            # Academic gaps
            "gpa_improvement": 12,       # 1 semester minimum
            "test_score": 8,             # 2 months of prep + test
            "course_rigor": 26,          # Next school year

            # Activity gaps
            "leadership_role": 12,       # Build influence over time
            "activity_depth": 16,        # Sustained engagement needed
            "new_activity": 8,           # Join and establish presence
            "ec_hours": 4,               # Increase commitment quickly

            # Awards gaps
            "competition": 8,            # Find + apply + compete
            "award_win": 12,             # Multiple competitions needed
            "recognition": 16,           # Build portfolio over time

            # Programs gaps
            "summer_program": 16,        # Research + apply + attend
            "research_opportunity": 12,  # Find + apply + start

            # Scholarships gaps
            "scholarship_applications": 4,  # Can apply quickly
            "scholarship_wins": 12          # Multiple applications needed
        }

        # Strategy types
        self.strategies = {
            "sequential": "Focus on one gap at a time (for critical gaps)",
            "parallel": "Work on multiple gaps simultaneously (when feasible)",
            "cascade": "Complete prerequisite gaps to enable others",
            "opportunistic": "Seize unexpected opportunities as they arise"
        }

        # Progress velocity thresholds (points per week)
        self.velocity_thresholds = {
            "excellent": 0.15,    # 15% progress per week
            "good": 0.10,         # 10% progress per week
            "adequate": 0.05,     # 5% progress per week
            "slow": 0.02,         # 2% progress per week
            "stalled": 0.0        # No progress
        }

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Orchestrate gap-closing activities

        Input:
            - gaps: List[Dict] - Prioritized gaps from TYPE-086
            - deviations: List[Dict] - Deviations from TYPE-002
            - current_progress: Dict - Current gap-closing progress
                {
                    gap_id: {
                        status: str,
                        progress_percentage: float,
                        weeks_active: int,
                        blockers: List[str]
                    }
                }
            - timeline: Dict - Timeline from TYPE-001
            - student_workload: Dict - Current workload assessment
            - student_id: str

        Output:
            - triggered: bool
            - data: {
                orchestration_plan: {
                    strategy: str,
                    total_gaps: int,
                    active_gaps: int,
                    delegations: Dict[agent_name, List[task]]
                },
                gap_assignments: List[Dict] - Which agent handles each gap,
                action_timeline: Dict[week, List[action]] - Week-by-week plan,
                progress_tracking: {
                    gaps_by_status: Dict[status, count],
                    overall_velocity: float,
                    stalled_gaps: List[Dict],
                    blockers: List[Dict]
                },
                workload_assessment: {
                    current_hours_weekly: int,
                    recommended_hours_weekly: int,
                    overload_risk: str (low/medium/high),
                    adjustments: List[str]
                },
                strategy_adjustments: List[Dict],
                next_review_week: int
            }
        """
        start_time = time.time()

        gaps = input_data.get("gaps", [])
        deviations = input_data.get("deviations", [])
        current_progress = input_data.get("current_progress", {})
        timeline = input_data.get("timeline", {})
        student_workload = input_data.get("student_workload", {})
        student_id = input_data.get("student_id", "unknown")

        current_week = timeline.get("weeks_elapsed", 1)
        weeks_remaining = timeline.get("weeks_remaining", 52)

        # Merge gaps and deviations into unified list
        unified_gaps = self._merge_gaps_and_deviations(gaps, deviations)

        # Filter out unclosable gaps
        closable_gaps = [g for g in unified_gaps if g.get("closable", True)]

        # Determine orchestration strategy
        strategy = self._determine_orchestration_strategy(
            closable_gaps,
            weeks_remaining,
            student_workload
        )

        # Assign gaps to specialist agents
        gap_assignments = self._assign_gaps_to_agents(closable_gaps)

        # Create delegations for each agent
        delegations = self._create_agent_delegations(
            gap_assignments,
            current_week,
            weeks_remaining
        )

        # Generate week-by-week action timeline
        action_timeline = self._generate_action_timeline(
            gap_assignments,
            current_week,
            strategy,
            student_workload
        )

        # Track progress on existing gaps
        progress_tracking = self._track_gap_progress(
            closable_gaps,
            current_progress,
            current_week
        )

        # Assess student workload
        workload_assessment = self._assess_workload(
            action_timeline,
            student_workload,
            timeline.get("current_grade", 11)
        )

        # Identify needed strategy adjustments
        strategy_adjustments = self._identify_strategy_adjustments(
            progress_tracking,
            workload_assessment,
            weeks_remaining
        )

        # Calculate next review week
        next_review_week = current_week + 4  # Review every 4 weeks

        result = {
            "triggered": True,
            "data": {
                "orchestration_plan": {
                    "strategy": strategy,
                    "total_gaps": len(closable_gaps),
                    "active_gaps": len([g for g in closable_gaps if g.get("status") != "completed"]),
                    "delegations": delegations
                },
                "gap_assignments": gap_assignments,
                "action_timeline": action_timeline,
                "progress_tracking": progress_tracking,
                "workload_assessment": workload_assessment,
                "strategy_adjustments": strategy_adjustments,
                "next_review_week": next_review_week,
                "execution_time": time.time() - start_time
            }
        }

        # Log orchestration
        intelligence_logger.log_intelligence_execution(
            type_code=self.type_code,
            input_data={
                "gap_count": len(closable_gaps),
                "week": current_week,
                "strategy": strategy
            },
            output_data=result["data"],
            execution_time=time.time() - start_time,
            student_id=student_id
        )

        return result

    def _merge_gaps_and_deviations(
        self,
        gaps: List[Dict],
        deviations: List[Dict]
    ) -> List[Dict]:
        """Merge gaps from TYPE-086 and deviations from TYPE-002"""

        unified = []

        # Add all gaps
        for gap in gaps:
            unified.append({
                **gap,
                "source": "gap_analysis",
                "status": gap.get("status", "not_started")
            })

        # Add deviations as gaps (if not duplicates)
        for deviation in deviations:
            # Check if this deviation is already a gap
            duplicate = any(
                g.get("dimension") == deviation.get("dimension") and
                g.get("description", "").lower() in deviation.get("notes", "").lower()
                for g in unified
            )

            if not duplicate:
                unified.append({
                    "dimension": deviation["dimension"],
                    "gap_type": f"{deviation['dimension']}_deviation",
                    "description": deviation.get("notes", "State deviation detected"),
                    "priority": "P0" if deviation["severity"] == "critical" else "P1",
                    "severity": deviation["severity"],
                    "closable": True,
                    "source": "state_evaluation",
                    "status": "not_started"
                })

        return unified

    def _determine_orchestration_strategy(
        self,
        gaps: List[Dict],
        weeks_remaining: int,
        student_workload: Dict
    ) -> str:
        """Determine best orchestration strategy"""

        # Count P0 gaps
        p0_count = len([g for g in gaps if g.get("priority") == "P0"])

        # Get current workload
        current_hours = student_workload.get("current_hours_weekly", 20)
        max_capacity = student_workload.get("max_capacity_weekly", 30)

        # Sequential: Focus on one gap at a time
        if p0_count >= 3 or weeks_remaining < 12:
            return "sequential"

        # Cascade: Some gaps enable others
        if self._has_cascade_opportunities(gaps):
            return "cascade"

        # Parallel: Can handle multiple gaps
        if current_hours < max_capacity * 0.7 and p0_count <= 2:
            return "parallel"

        # Opportunistic: Reactive to opportunities
        return "opportunistic"

    def _has_cascade_opportunities(self, gaps: List[Dict]) -> bool:
        """Check if there are cascade opportunities"""

        # Common cascade patterns:
        # 1. Build skill → Enter competition → Win award
        # 2. Join activity → Earn leadership → Demonstrate impact
        # 3. Improve GPA → Apply to programs → Get accepted

        dimensions = set(g.get("dimension") for g in gaps)

        # Check for skill-building → competition pattern
        if "activities" in dimensions and "awards" in dimensions:
            return True

        # Check for GPA → programs pattern
        if "academic" in dimensions and "programs" in dimensions:
            return True

        return False

    def _assign_gaps_to_agents(
        self,
        gaps: List[Dict]
    ) -> List[Dict]:
        """Assign each gap to appropriate specialist agent"""

        assignments = []

        for gap in gaps:
            dimension = gap.get("dimension", "")
            gap_type = gap.get("gap_type", "")

            # Determine which agent should handle this gap
            assigned_agent = None

            for agent, specializations in self.agent_specializations.items():
                if any(spec in dimension or spec in gap_type for spec in specializations):
                    assigned_agent = agent
                    break

            # Default to ECs agent if no specific agent found
            if not assigned_agent:
                assigned_agent = "ecs_agent"

            assignments.append({
                **gap,
                "assigned_agent": assigned_agent,
                "assignment_week": 1,  # Assigned immediately
                "estimated_weeks": self.gap_complexity.get(
                    gap_type,
                    8  # Default 8 weeks if not specified
                )
            })

        return assignments

    def _create_agent_delegations(
        self,
        assignments: List[Dict],
        current_week: int,
        weeks_remaining: int
    ) -> Dict[str, List[Dict]]:
        """Create delegation packages for each specialist agent"""

        delegations = {}

        # Group assignments by agent
        for agent_name in self.agent_specializations.keys():
            agent_gaps = [a for a in assignments if a.get("assigned_agent") == agent_name]

            if not agent_gaps:
                continue

            # Create delegation package
            delegations[agent_name] = {
                "task": f"Close {len(agent_gaps)} gap(s)",
                "gaps": agent_gaps,
                "priority_order": sorted(
                    agent_gaps,
                    key=lambda g: (
                        0 if g.get("priority") == "P0" else
                        1 if g.get("priority") == "P1" else 2
                    )
                ),
                "timeline": {
                    "start_week": current_week,
                    "end_week": current_week + weeks_remaining,
                    "weeks_available": weeks_remaining
                },
                "success_criteria": [
                    f"Close all P0 gaps within {min(8, weeks_remaining)} weeks",
                    "Maintain student engagement above 80%",
                    "Achieve measurable progress on P1 gaps"
                ]
            }

        return delegations

    def _generate_action_timeline(
        self,
        assignments: List[Dict],
        current_week: int,
        strategy: str,
        student_workload: Dict
    ) -> Dict[int, List[Dict]]:
        """Generate week-by-week action timeline"""

        timeline = {}

        # Get workload capacity
        max_hours_weekly = student_workload.get("max_capacity_weekly", 30)
        current_hours_weekly = student_workload.get("current_hours_weekly", 20)
        available_hours = max_hours_weekly - current_hours_weekly

        # Sort assignments by priority
        sorted_assignments = sorted(
            assignments,
            key=lambda a: (
                0 if a.get("priority") == "P0" else
                1 if a.get("priority") == "P1" else 2,
                a.get("estimated_weeks", 8)
            )
        )

        if strategy == "sequential":
            # Focus on one gap at a time
            week_offset = 0
            for assignment in sorted_assignments:
                start_week = current_week + week_offset
                duration = assignment.get("estimated_weeks", 8)

                for i in range(duration):
                    week_num = start_week + i
                    if week_num not in timeline:
                        timeline[week_num] = []

                    timeline[week_num].append({
                        "gap": assignment["description"],
                        "agent": assignment["assigned_agent"],
                        "action": self._get_action_for_week(assignment, i, duration),
                        "hours_required": 3
                    })

                week_offset += duration

        elif strategy == "parallel":
            # Work on multiple gaps simultaneously
            for assignment in sorted_assignments[:3]:  # Max 3 parallel gaps
                start_week = current_week
                duration = assignment.get("estimated_weeks", 8)

                for i in range(duration):
                    week_num = start_week + i
                    if week_num not in timeline:
                        timeline[week_num] = []

                    timeline[week_num].append({
                        "gap": assignment["description"],
                        "agent": assignment["assigned_agent"],
                        "action": self._get_action_for_week(assignment, i, duration),
                        "hours_required": 2  # Less time per gap when parallel
                    })

        else:  # cascade or opportunistic
            # Start with foundational gaps, then build on them
            for assignment in sorted_assignments:
                start_week = current_week + (len(timeline) // 4)  # Stagger starts
                duration = assignment.get("estimated_weeks", 8)

                for i in range(min(duration, 12)):  # First 12 weeks
                    week_num = start_week + i
                    if week_num not in timeline:
                        timeline[week_num] = []

                    timeline[week_num].append({
                        "gap": assignment["description"],
                        "agent": assignment["assigned_agent"],
                        "action": self._get_action_for_week(assignment, i, duration),
                        "hours_required": 2
                    })

        return timeline

    def _get_action_for_week(
        self,
        assignment: Dict,
        week_in_sequence: int,
        total_weeks: int
    ) -> str:
        """Get specific action for this week in the gap-closing sequence"""

        gap_type = assignment.get("gap_type", "")
        dimension = assignment.get("dimension", "")

        # Early phase (first 1/3)
        if week_in_sequence < total_weeks / 3:
            if dimension == "awards":
                return "Research competitions, identify targets"
            elif dimension == "activities":
                return "Initial engagement, build relationships"
            elif dimension == "programs":
                return "Research programs, check eligibility"
            elif dimension == "academic":
                return "Assessment, create study plan"
            else:
                return "Planning and research phase"

        # Middle phase (middle 1/3)
        elif week_in_sequence < (total_weeks * 2 / 3):
            if dimension == "awards":
                return "Prepare application materials, submit"
            elif dimension == "activities":
                return "Active participation, build impact"
            elif dimension == "programs":
                return "Complete applications, prepare materials"
            elif dimension == "academic":
                return "Execute study plan, get tutoring"
            else:
                return "Active execution phase"

        # Late phase (final 1/3)
        else:
            if dimension == "awards":
                return "Competition participation, follow-up"
            elif dimension == "activities":
                return "Leadership opportunities, documentation"
            elif dimension == "programs":
                return "Interview preparation, acceptance decisions"
            elif dimension == "academic":
                return "Assessment, adjust strategies"
            else:
                return "Completion and assessment phase"

    def _track_gap_progress(
        self,
        gaps: List[Dict],
        current_progress: Dict,
        current_week: int
    ) -> Dict[str, Any]:
        """Track progress on all active gaps"""

        # Count gaps by status
        gaps_by_status = {
            "not_started": 0,
            "in_progress": 0,
            "blocked": 0,
            "completed": 0,
            "abandoned": 0
        }

        for gap in gaps:
            gap_id = gap.get("description", "unknown")
            progress_info = current_progress.get(gap_id, {})
            status = progress_info.get("status", "not_started")
            gaps_by_status[status] = gaps_by_status.get(status, 0) + 1

        # Calculate overall velocity
        total_progress = 0
        total_weeks = 0

        for gap_id, progress_info in current_progress.items():
            progress_pct = progress_info.get("progress_percentage", 0)
            weeks_active = progress_info.get("weeks_active", 1)

            total_progress += progress_pct
            total_weeks += weeks_active

        overall_velocity = total_progress / max(total_weeks, 1)

        # Identify stalled gaps (no progress in 2+ weeks)
        stalled_gaps = []
        for gap in gaps:
            gap_id = gap.get("description", "unknown")
            progress_info = current_progress.get(gap_id, {})

            if progress_info.get("status") == "in_progress":
                weeks_active = progress_info.get("weeks_active", 0)
                progress_pct = progress_info.get("progress_percentage", 0)

                if weeks_active >= 2 and progress_pct < 10:
                    stalled_gaps.append({
                        "gap": gap_id,
                        "weeks_stalled": weeks_active,
                        "blockers": progress_info.get("blockers", [])
                    })

        # Collect all blockers
        all_blockers = []
        for progress_info in current_progress.values():
            blockers = progress_info.get("blockers", [])
            all_blockers.extend(blockers)

        return {
            "gaps_by_status": gaps_by_status,
            "overall_velocity": round(overall_velocity, 3),
            "velocity_rating": self._rate_velocity(overall_velocity),
            "stalled_gaps": stalled_gaps,
            "blockers": list(set(all_blockers)),  # Unique blockers
            "completion_rate": gaps_by_status["completed"] / max(len(gaps), 1)
        }

    def _rate_velocity(self, velocity: float) -> str:
        """Rate velocity against thresholds"""
        if velocity >= self.velocity_thresholds["excellent"]:
            return "excellent"
        elif velocity >= self.velocity_thresholds["good"]:
            return "good"
        elif velocity >= self.velocity_thresholds["adequate"]:
            return "adequate"
        elif velocity >= self.velocity_thresholds["slow"]:
            return "slow"
        else:
            return "stalled"

    def _assess_workload(
        self,
        action_timeline: Dict[int, List[Dict]],
        student_workload: Dict,
        current_grade: int
    ) -> Dict[str, Any]:
        """Assess if workload is reasonable"""

        # Calculate hours required per week from timeline
        weekly_hours = {}
        for week, actions in action_timeline.items():
            total_hours = sum(a.get("hours_required", 2) for a in actions)
            weekly_hours[week] = total_hours

        # Get current workload
        current_hours = student_workload.get("current_hours_weekly", 20)
        max_capacity = student_workload.get("max_capacity_weekly", 30)

        # Calculate average additional hours needed
        if weekly_hours:
            avg_additional = sum(weekly_hours.values()) / len(weekly_hours)
        else:
            avg_additional = 0

        projected_total = current_hours + avg_additional

        # Assess overload risk
        if projected_total > max_capacity:
            overload_risk = "high"
        elif projected_total > max_capacity * 0.85:
            overload_risk = "medium"
        else:
            overload_risk = "low"

        # Generate adjustments if needed
        adjustments = []
        if overload_risk == "high":
            adjustments.append("Reduce parallel gaps to 2 maximum")
            adjustments.append("Extend timelines by 2-4 weeks")
            adjustments.append("Consider dropping P2 gaps")
        elif overload_risk == "medium":
            adjustments.append("Monitor weekly hours closely")
            adjustments.append("Build in buffer weeks for recovery")

        return {
            "current_hours_weekly": current_hours,
            "additional_hours_weekly": round(avg_additional, 1),
            "projected_total_hours": round(projected_total, 1),
            "max_capacity_weekly": max_capacity,
            "capacity_utilization": round(projected_total / max_capacity, 2),
            "overload_risk": overload_risk,
            "adjustments": adjustments
        }

    def _identify_strategy_adjustments(
        self,
        progress_tracking: Dict,
        workload_assessment: Dict,
        weeks_remaining: int
    ) -> List[Dict]:
        """Identify needed strategy adjustments"""

        adjustments = []

        # Check velocity
        velocity_rating = progress_tracking.get("velocity_rating", "adequate")
        if velocity_rating in ["slow", "stalled"]:
            adjustments.append({
                "trigger": "Low velocity detected",
                "adjustment": "Increase support: Add tutoring, coaching, or mentorship",
                "urgency": "high"
            })

        # Check stalled gaps
        stalled_gaps = progress_tracking.get("stalled_gaps", [])
        if len(stalled_gaps) >= 2:
            adjustments.append({
                "trigger": f"{len(stalled_gaps)} gaps stalled",
                "adjustment": "Review blockers and consider alternative approaches",
                "urgency": "high"
            })

        # Check workload
        overload_risk = workload_assessment.get("overload_risk", "low")
        if overload_risk == "high":
            adjustments.append({
                "trigger": "Workload too high",
                "adjustment": "Reduce parallel gaps or extend timelines",
                "urgency": "medium"
            })

        # Check timeline pressure
        if weeks_remaining < 12:
            active_gaps = progress_tracking["gaps_by_status"].get("in_progress", 0)
            if active_gaps > 2:
                adjustments.append({
                    "trigger": "Timeline pressure with multiple active gaps",
                    "adjustment": "Focus only on P0 gaps, abandon P2 gaps",
                    "urgency": "critical"
                })

        return adjustments
