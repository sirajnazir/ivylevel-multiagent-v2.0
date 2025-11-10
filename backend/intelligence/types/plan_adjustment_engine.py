"""TYPE-007: Plan Adjustment Engine

Dynamically adjusts GamePlan based on detected changes and deviations.

Adjustment Triggers:
1. State Changes (from TYPE-006): Achievements, setbacks, priority shifts
2. Deviations (from TYPE-002): Performance below/above expectations
3. Decisions (from TYPE-004): Strategic choices that impact plan
4. Gap Progress (from TYPE-003): Gaps closing faster/slower than expected
5. External Events: Timeline changes, new opportunities, policy changes

Adjustment Types:
- Minor: Timeline tweaks, milestone dates (1-2 week shifts)
- Moderate: Priority rebalancing, delegation changes (2-4 week shifts)
- Major: Strategy overhaul, complete re-planning (4+ week shifts)
- Emergency: Crisis response, immediate intervention

Adjustment Principles:
- Preserve Progress: Don't discard completed work or in-progress efforts
- Minimal Disruption: Make smallest effective change
- Evidence-Based: Adjustments backed by data, not emotion
- Forward-Looking: Focus on future, not dwelling on past
- Student-Centered: Consider student's capacity and wellbeing

Adjustment Scope:
- Timeline: Shift deadlines, extend/compress quarters
- Milestones: Add, remove, or modify milestone targets
- Priorities: Reorder P0/P1/P2 gaps based on new information
- Delegations: Change which agents handle which gaps
- Strategies: Switch orchestration strategies (sequential→parallel)
- Workload: Increase or decrease activity levels
"""

from typing import Dict, Any, List, Tuple
from backend.intelligence.types.base import BaseIntelligenceType
import time
from backend.utils.logger import intelligence_logger
from datetime import datetime, timedelta

class PlanAdjustmentEngine(BaseIntelligenceType):
    """TYPE-007: Plan Adjustment Engine"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-007",
            name="Plan Adjustment Engine",
            description="Dynamically adjusts GamePlan based on changes and deviations"
        )

        # Adjustment thresholds
        self.adjustment_thresholds = {
            "minor": {
                "timeline_shift": 2,      # ≤2 weeks shift
                "priority_changes": 1,    # 1 priority change
                "milestone_changes": 2    # ≤2 milestones affected
            },
            "moderate": {
                "timeline_shift": 4,      # 2-4 weeks shift
                "priority_changes": 3,    # 2-3 priority changes
                "milestone_changes": 5    # 3-5 milestones affected
            },
            "major": {
                "timeline_shift": 8,      # 4-8 weeks shift
                "priority_changes": 5,    # 4+ priority changes
                "milestone_changes": 10   # 6+ milestones affected
            }
        }

        # Adjustment triggers and their weights
        self.trigger_weights = {
            "critical_change": 1.0,       # Immediate action needed
            "high_urgency_change": 0.8,   # Address within week
            "multiple_setbacks": 0.9,     # Pattern of issues
            "major_achievement": 0.6,     # Leverage success
            "decision_impact": 0.7,       # Decision affects plan
            "gap_velocity_low": 0.8,      # Not closing gaps fast enough
            "workload_overload": 0.9      # Student overwhelmed
        }

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Adjust GamePlan based on triggers

        Input:
            - current_gameplan: Dict - Current GamePlan from TYPE-001
            - triggers: List[Dict] - Adjustment triggers
                [
                    {
                        source: str (TYPE-002, TYPE-006, TYPE-004),
                        trigger_type: str,
                        data: Dict,
                        urgency: str
                    }
                ]
            - changes: List[Dict] - Recent changes from TYPE-006
            - deviations: List[Dict] - Current deviations from TYPE-002
            - gap_progress: Dict - Gap closing progress from TYPE-003
            - student_id: str

        Output:
            - triggered: bool
            - data: {
                adjustment_needed: bool,
                adjustment_type: str (minor/moderate/major/emergency),
                adjustment_scope: Dict {
                    timeline: bool,
                    milestones: bool,
                    priorities: bool,
                    delegations: bool,
                    strategy: bool,
                    workload: bool
                },
                adjusted_gameplan: Dict - New GamePlan structure,
                adjustments_made: List[Dict] - Specific changes,
                rationale: str - Why adjustments made,
                preserved_elements: List[str] - What wasn't changed,
                implementation_steps: List[Dict] - How to implement,
                risk_assessment: Dict - Risks of adjustments,
                rollback_plan: Dict - How to undo if needed
            }
        """
        start_time = time.time()

        current_gameplan = input_data.get("current_gameplan", {})
        triggers = input_data.get("triggers", [])
        changes = input_data.get("changes", [])
        deviations = input_data.get("deviations", [])
        gap_progress = input_data.get("gap_progress", {})
        student_id = input_data.get("student_id", "unknown")

        # Analyze triggers to determine if adjustment needed
        adjustment_needed, adjustment_type = self._assess_adjustment_need(
            triggers,
            changes,
            deviations,
            gap_progress
        )

        if not adjustment_needed:
            return {
                "triggered": False,
                "data": {
                    "adjustment_needed": False,
                    "message": "Current GamePlan remains optimal"
                }
            }

        # Determine scope of adjustment
        adjustment_scope = self._determine_adjustment_scope(
            triggers,
            changes,
            deviations,
            adjustment_type
        )

        # Generate adjusted gameplan
        adjusted_gameplan = self._generate_adjusted_gameplan(
            current_gameplan,
            adjustment_scope,
            triggers,
            changes
        )

        # Document specific adjustments made
        adjustments_made = self._document_adjustments(
            current_gameplan,
            adjusted_gameplan,
            adjustment_scope
        )

        # Generate rationale
        rationale = self._generate_rationale(
            triggers,
            changes,
            deviations,
            adjustment_type
        )

        # Identify preserved elements
        preserved_elements = self._identify_preserved_elements(
            current_gameplan,
            adjusted_gameplan
        )

        # Create implementation steps
        implementation_steps = self._create_implementation_steps(
            adjustments_made,
            adjustment_type
        )

        # Assess risks
        risk_assessment = self._assess_adjustment_risks(
            adjustments_made,
            current_gameplan
        )

        # Create rollback plan
        rollback_plan = self._create_rollback_plan(
            current_gameplan,
            adjusted_gameplan
        )

        result = {
            "triggered": True,
            "data": {
                "adjustment_needed": True,
                "adjustment_type": adjustment_type,
                "adjustment_scope": adjustment_scope,
                "adjusted_gameplan": adjusted_gameplan,
                "adjustments_made": adjustments_made,
                "rationale": rationale,
                "preserved_elements": preserved_elements,
                "implementation_steps": implementation_steps,
                "risk_assessment": risk_assessment,
                "rollback_plan": rollback_plan,
                "execution_time": time.time() - start_time
            }
        }

        # Log adjustment
        intelligence_logger.log_intelligence_execution(
            type_code=self.type_code,
            input_data={
                "trigger_count": len(triggers),
                "adjustment_type": adjustment_type
            },
            output_data=result["data"],
            execution_time=time.time() - start_time,
            student_id=student_id
        )

        return result

    def _assess_adjustment_need(
        self,
        triggers: List[Dict],
        changes: List[Dict],
        deviations: List[Dict],
        gap_progress: Dict
    ) -> Tuple[bool, str]:
        """Determine if adjustment is needed and severity"""

        if not triggers and not changes and not deviations:
            return False, "none"

        # Calculate adjustment score
        score = 0.0

        # Score triggers
        for trigger in triggers:
            trigger_type = trigger.get("trigger_type", "")
            urgency = trigger.get("urgency", "low")

            weight = self.trigger_weights.get(trigger_type, 0.5)

            # Multiply by urgency factor
            if urgency == "critical":
                weight *= 1.5
            elif urgency == "high":
                weight *= 1.2

            score += weight

        # Score changes
        critical_changes = [c for c in changes if c.get("urgency") == "critical"]
        high_urgency_changes = [c for c in changes if c.get("urgency") == "high"]

        if critical_changes:
            score += len(critical_changes) * 1.0
        if high_urgency_changes:
            score += len(high_urgency_changes) * 0.6

        # Score deviations
        critical_deviations = [d for d in deviations if d.get("severity") == "critical"]
        high_deviations = [d for d in deviations if d.get("severity") == "high"]

        if critical_deviations:
            score += len(critical_deviations) * 0.9
        if high_deviations:
            score += len(high_deviations) * 0.5

        # Score gap progress
        stalled_gaps = gap_progress.get("stalled_gaps", [])
        if len(stalled_gaps) >= 2:
            score += 0.8

        # Determine adjustment type based on score
        if score >= 2.0:
            return True, "major"
        elif score >= 1.0:
            return True, "moderate"
        elif score >= 0.5:
            return True, "minor"
        else:
            return False, "none"

    def _determine_adjustment_scope(
        self,
        triggers: List[Dict],
        changes: List[Dict],
        deviations: List[Dict],
        adjustment_type: str
    ) -> Dict[str, bool]:
        """Determine which parts of plan need adjustment"""

        scope = {
            "timeline": False,
            "milestones": False,
            "priorities": False,
            "delegations": False,
            "strategy": False,
            "workload": False
        }

        # Analyze what's affected
        for trigger in triggers:
            trigger_type = trigger.get("trigger_type", "")

            if "timeline" in trigger_type or "deadline" in trigger_type:
                scope["timeline"] = True

            if "priority" in trigger_type or "gap" in trigger_type:
                scope["priorities"] = True

            if "workload" in trigger_type or "overload" in trigger_type:
                scope["workload"] = True

        for change in changes:
            dimension = change.get("dimension", "")
            change_type = change.get("type", "")

            # Academic changes might affect timeline
            if dimension == "academic" and change.get("category") == "setback":
                scope["timeline"] = True
                scope["priorities"] = True

            # Activity changes affect delegations
            if dimension == "extracurriculars":
                scope["delegations"] = True
                scope["milestones"] = True

        for deviation in deviations:
            if deviation.get("severity") in ["critical", "high"]:
                scope["priorities"] = True
                scope["milestones"] = True

        # For major adjustments, adjust strategy too
        if adjustment_type == "major":
            scope["strategy"] = True

        return scope

    def _generate_adjusted_gameplan(
        self,
        current_plan: Dict,
        scope: Dict,
        triggers: List[Dict],
        changes: List[Dict]
    ) -> Dict:
        """Generate new gameplan with adjustments"""

        adjusted = current_plan.copy()

        # Adjust timeline if needed
        if scope["timeline"]:
            adjusted["timeline"] = self._adjust_timeline(
                current_plan.get("timeline", {}),
                triggers,
                changes
            )

        # Adjust milestones if needed
        if scope["milestones"]:
            adjusted["milestones"] = self._adjust_milestones(
                current_plan.get("milestones", []),
                triggers,
                changes
            )

        # Adjust priorities if needed
        if scope["priorities"]:
            adjusted["priorities"] = self._adjust_priorities(
                current_plan.get("priorities", {}),
                triggers
            )

        # Adjust delegations if needed
        if scope["delegations"]:
            adjusted["delegations"] = self._adjust_delegations(
                current_plan.get("delegations", {}),
                changes
            )

        # Adjust strategy if needed
        if scope["strategy"]:
            adjusted["strategy"] = self._adjust_strategy(
                current_plan.get("strategy", "parallel"),
                triggers
            )

        # Adjust workload if needed
        if scope["workload"]:
            adjusted["workload"] = self._adjust_workload(
                current_plan.get("workload", {}),
                triggers
            )

        return adjusted

    def _adjust_timeline(
        self,
        current_timeline: Dict,
        triggers: List[Dict],
        changes: List[Dict]
    ) -> Dict:
        """Adjust timeline dates"""

        adjusted_timeline = current_timeline.copy()

        # Calculate shift needed
        shift_weeks = 0

        # Check for setbacks requiring more time
        for change in changes:
            if change.get("category") == "setback":
                severity = change.get("urgency", "low")
                if severity == "critical":
                    shift_weeks += 4
                elif severity == "high":
                    shift_weeks += 2

        # Check for achievements allowing compression
        for change in changes:
            if change.get("category") == "achievement":
                shift_weeks -= 1  # Can compress slightly

        # Limit shift
        shift_weeks = max(-4, min(shift_weeks, 8))  # Between -4 and +8 weeks

        if shift_weeks != 0:
            adjusted_timeline["shift_weeks"] = shift_weeks
            adjusted_timeline["reason"] = f"Timeline shifted by {shift_weeks} weeks due to recent changes"

        return adjusted_timeline

    def _adjust_milestones(
        self,
        current_milestones: List[Dict],
        triggers: List[Dict],
        changes: List[Dict]
    ) -> List[Dict]:
        """Adjust milestone targets and dates"""

        adjusted_milestones = current_milestones.copy()

        # Add new milestones for achievements
        for change in changes:
            if change.get("category") == "achievement":
                # Leverage this achievement
                adjusted_milestones.append({
                    "description": f"Build on {change.get('description')}",
                    "added_reason": "leverage_achievement",
                    "priority": "P1"
                })

        # Remove milestones that are no longer relevant
        for change in changes:
            if change.get("type") == "activity_dropped":
                # Remove related milestones
                adjusted_milestones = [
                    m for m in adjusted_milestones
                    if "activity" not in m.get("description", "").lower()
                ]

        return adjusted_milestones[:10]  # Keep reasonable number

    def _adjust_priorities(
        self,
        current_priorities: Dict,
        triggers: List[Dict]
    ) -> Dict:
        """Reorder priorities based on new information"""

        adjusted_priorities = current_priorities.copy()

        # Elevate priorities for critical triggers
        for trigger in triggers:
            if trigger.get("urgency") == "critical":
                trigger_type = trigger.get("trigger_type", "")

                if "academic" in trigger_type:
                    # Make academic P0
                    adjusted_priorities["P0"] = adjusted_priorities.get("P0", [])
                    adjusted_priorities["P0"].insert(0, "academic_recovery")

        return adjusted_priorities

    def _adjust_delegations(
        self,
        current_delegations: Dict,
        changes: List[Dict]
    ) -> Dict:
        """Adjust which agents handle which tasks"""

        adjusted_delegations = current_delegations.copy()

        # If activities changed, update EC agent delegation
        activity_changes = [c for c in changes if c.get("dimension") == "extracurriculars"]

        if activity_changes:
            adjusted_delegations["ecs_agent"] = {
                "task": "Address recent activity changes",
                "priority": "high"
            }

        return adjusted_delegations

    def _adjust_strategy(
        self,
        current_strategy: str,
        triggers: List[Dict]
    ) -> str:
        """Adjust orchestration strategy"""

        # Count critical triggers
        critical_count = len([t for t in triggers if t.get("urgency") == "critical"])

        if critical_count >= 2:
            return "sequential"  # Focus on one thing at a time
        elif current_strategy == "sequential" and critical_count == 0:
            return "parallel"  # Can handle multiple now

        return current_strategy  # Keep same

    def _adjust_workload(
        self,
        current_workload: Dict,
        triggers: List[Dict]
    ) -> Dict:
        """Adjust workload expectations"""

        adjusted_workload = current_workload.copy()

        # Check for overload triggers
        overload_triggers = [t for t in triggers if "overload" in t.get("trigger_type", "")]

        if overload_triggers:
            current_hours = adjusted_workload.get("target_hours_weekly", 20)
            adjusted_workload["target_hours_weekly"] = max(15, current_hours - 5)
            adjusted_workload["adjustment_reason"] = "Reduce workload due to overload"

        return adjusted_workload

    def _document_adjustments(
        self,
        current_plan: Dict,
        adjusted_plan: Dict,
        scope: Dict
    ) -> List[Dict]:
        """Document specific changes made"""

        adjustments = []

        if scope["timeline"]:
            shift = adjusted_plan.get("timeline", {}).get("shift_weeks", 0)
            if shift != 0:
                adjustments.append({
                    "type": "timeline",
                    "change": f"Timeline shifted by {shift} weeks",
                    "impact": "moderate" if abs(shift) > 2 else "minor"
                })

        if scope["milestones"]:
            current_count = len(current_plan.get("milestones", []))
            adjusted_count = len(adjusted_plan.get("milestones", []))
            if current_count != adjusted_count:
                adjustments.append({
                    "type": "milestones",
                    "change": f"Milestones changed from {current_count} to {adjusted_count}",
                    "impact": "moderate"
                })

        if scope["priorities"]:
            adjustments.append({
                "type": "priorities",
                "change": "Priority order adjusted",
                "impact": "high"
            })

        if scope["strategy"]:
            current_strat = current_plan.get("strategy", "")
            adjusted_strat = adjusted_plan.get("strategy", "")
            if current_strat != adjusted_strat:
                adjustments.append({
                    "type": "strategy",
                    "change": f"Strategy changed from {current_strat} to {adjusted_strat}",
                    "impact": "high"
                })

        if scope["workload"]:
            adjustments.append({
                "type": "workload",
                "change": "Workload expectations adjusted",
                "impact": "moderate"
            })

        return adjustments

    def _generate_rationale(
        self,
        triggers: List[Dict],
        changes: List[Dict],
        deviations: List[Dict],
        adjustment_type: str
    ) -> str:
        """Generate explanation for why adjustments made"""

        reasons = []

        # Summarize triggers
        if triggers:
            reasons.append(f"{len(triggers)} trigger(s) requiring plan update")

        # Summarize changes
        critical_changes = [c for c in changes if c.get("urgency") == "critical"]
        if critical_changes:
            reasons.append(f"{len(critical_changes)} critical change(s) detected")

        setbacks = [c for c in changes if c.get("category") == "setback"]
        if setbacks:
            reasons.append(f"{len(setbacks)} setback(s) requiring response")

        # Summarize deviations
        critical_devs = [d for d in deviations if d.get("severity") == "critical"]
        if critical_devs:
            reasons.append(f"{len(critical_devs)} critical deviation(s) from plan")

        rationale = f"{adjustment_type.title()} adjustment needed due to: " + ", ".join(reasons)

        return rationale

    def _identify_preserved_elements(
        self,
        current_plan: Dict,
        adjusted_plan: Dict
    ) -> List[str]:
        """Identify what wasn't changed (continuity)"""

        preserved = []

        # Check what stayed the same
        if current_plan.get("strategy") == adjusted_plan.get("strategy"):
            preserved.append("orchestration strategy")

        if current_plan.get("timeline", {}).get("ed_deadline") == adjusted_plan.get("timeline", {}).get("ed_deadline"):
            preserved.append("major deadlines")

        if len(current_plan.get("delegations", {})) == len(adjusted_plan.get("delegations", {})):
            preserved.append("agent delegations")

        return preserved

    def _create_implementation_steps(
        self,
        adjustments: List[Dict],
        adjustment_type: str
    ) -> List[Dict]:
        """Create steps to implement adjustments"""

        steps = []

        # Add standard first step
        steps.append({
            "step": 1,
            "action": "Communicate changes to student",
            "details": f"Explain {adjustment_type} adjustments and rationale",
            "timeline": "immediate"
        })

        # Add adjustment-specific steps
        for i, adjustment in enumerate(adjustments):
            steps.append({
                "step": i + 2,
                "action": f"Implement {adjustment['type']} changes",
                "details": adjustment["change"],
                "timeline": "within 1 week"
            })

        # Add monitoring step
        steps.append({
            "step": len(adjustments) + 2,
            "action": "Monitor impact of adjustments",
            "details": "Check-in after 2 weeks to assess effectiveness",
            "timeline": "2 weeks"
        })

        return steps

    def _assess_adjustment_risks(
        self,
        adjustments: List[Dict],
        current_plan: Dict
    ) -> Dict:
        """Assess risks of making adjustments"""

        risks = []

        # Timeline shifts risk missing deadlines
        timeline_adj = [a for a in adjustments if a["type"] == "timeline"]
        if timeline_adj:
            risks.append({
                "risk": "Timeline shift may compress final preparation time",
                "severity": "medium",
                "mitigation": "Monitor progress closely, have backup plan"
            })

        # Strategy changes risk disrupting momentum
        strategy_adj = [a for a in adjustments if a["type"] == "strategy"]
        if strategy_adj:
            risks.append({
                "risk": "Strategy change may disrupt established routines",
                "severity": "low",
                "mitigation": "Gradual transition over 2 weeks"
            })

        # Workload reduction might slow progress
        workload_adj = [a for a in adjustments if a["type"] == "workload"]
        if workload_adj:
            risks.append({
                "risk": "Reduced workload may slow gap closing",
                "severity": "low",
                "mitigation": "Focus on highest priority gaps only"
            })

        return {
            "total_risks": len(risks),
            "risks": risks,
            "overall_risk_level": "high" if len(risks) >= 3 else "medium" if len(risks) >= 2 else "low"
        }

    def _create_rollback_plan(
        self,
        current_plan: Dict,
        adjusted_plan: Dict
    ) -> Dict:
        """Create plan to rollback if adjustment fails"""

        return {
            "rollback_available": True,
            "original_plan_preserved": True,
            "rollback_trigger": "If student performance worsens or stress increases significantly",
            "rollback_steps": [
                "Revert to original timeline and milestones",
                "Restore original delegations and strategy",
                "Reassess situation with TYPE-002 and TYPE-006",
                "Consider alternative adjustment approach"
            ]
        }
