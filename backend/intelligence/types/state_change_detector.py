"""TYPE-006: State Change Detector

Monitors student state and detects significant changes requiring attention.

Change Categories:
1. Achievements: Major wins, improvements, milestones reached
2. Setbacks: GPA drops, activity quits, rejections, missed deadlines
3. Opportunities: New programs announced, competitions opening, scholarships available
4. Priority Shifts: Student changes interests, discovers new passion
5. Timeline Changes: Graduation acceleration/delay, gap year decision
6. External Events: Family situation, school policy changes, college admission trends

Change Detection Methods:
- Direct Comparison: Compare current vs previous state
- Threshold Detection: Metric crosses critical threshold
- Pattern Recognition: Detect trends (improving, declining, stagnant)
- Velocity Tracking: Rate of change exceeds expectations
- Anomaly Detection: Unusual deviations from baseline

Response Triggers:
- Celebrate: Achievement worthy of recognition
- Intervene: Immediate action needed (setback/crisis)
- Adjust_Plan: GamePlan needs updating
- Monitor: Watch closely but no immediate action
- Notify: Inform student/counselor of change

Change Urgency Levels:
- Critical: Requires immediate attention (<24 hours)
- High: Address within week
- Medium: Address within month
- Low: Note for future reference
"""

from typing import Dict, Any, List, Tuple
from backend.intelligence.types.base import BaseIntelligenceType
import time
from backend.utils.logger import intelligence_logger
from datetime import datetime, timedelta

class StateChangeDetector(BaseIntelligenceType):
    """TYPE-006: State Change Detector"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-006",
            name="State Change Detector",
            description="Monitors state and detects significant changes"
        )

        # Change detection thresholds by dimension
        self.thresholds = {
            "academic": {
                "gpa_change": 0.2,           # GPA change of ±0.2 is significant
                "test_score_change": 100,    # SAT change of ±100 points
                "course_rigor_change": 2     # ±2 AP courses
            },
            "extracurriculars": {
                "hours_change": 5,           # ±5 hours per week
                "activity_count_change": 1,  # ±1 activity
                "leadership_change": 1       # ±1 leadership role
            },
            "awards": {
                "new_awards": 1,             # Any new award is significant
                "competition_entries": 2     # ±2 competition entries
            },
            "applications": {
                "apps_submitted": 1,         # Any submission is notable
                "essays_completed": 2,       # ±2 essays
                "missed_deadlines": 1        # Any missed deadline is critical
            }
        }

        # Response type priorities
        self.response_priorities = {
            "intervene": 1,      # Highest priority
            "adjust_plan": 2,
            "celebrate": 3,
            "notify": 4,
            "monitor": 5         # Lowest priority
        }

        # Urgency thresholds (days)
        self.urgency_windows = {
            "critical": 1,       # <24 hours
            "high": 7,           # <1 week
            "medium": 30,        # <1 month
            "low": float('inf')  # No time pressure
        }

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Detect state changes and recommend responses

        Input:
            - current_state: Dict - Student's current state
                {
                    timestamp: datetime,
                    academic: {...},
                    extracurriculars: {...},
                    awards: {...},
                    applications: {...},
                    programs: {...},
                    scholarships: {...}
                }
            - previous_state: Dict - Previous state snapshot
            - baseline_state: Dict - Initial baseline for comparison
            - timeline: Dict - Timeline context
            - student_id: str

        Output:
            - triggered: bool
            - data: {
                changes_detected: List[Dict] - All significant changes,
                achievements: List[Dict] - Positive changes,
                setbacks: List[Dict] - Negative changes,
                opportunities: List[Dict] - New opportunities,
                priority_shifts: List[Dict] - Changed priorities,
                response_recommendations: List[Dict] - What to do,
                change_velocity: Dict - Rate of change analysis,
                patterns: List[Dict] - Detected patterns,
                predictions: List[Dict] - Predicted future changes,
                urgency_summary: Dict - Changes by urgency level
            }
        """
        start_time = time.time()

        current_state = input_data.get("current_state", {})
        previous_state = input_data.get("previous_state", {})
        baseline_state = input_data.get("baseline_state", {})
        timeline = input_data.get("timeline", {})
        student_id = input_data.get("student_id", "unknown")

        # Detect changes across all dimensions
        all_changes = []

        # Academic changes
        academic_changes = self._detect_academic_changes(
            current_state.get("academic", {}),
            previous_state.get("academic", {}),
            baseline_state.get("academic", {})
        )
        all_changes.extend(academic_changes)

        # Extracurricular changes
        ec_changes = self._detect_ec_changes(
            current_state.get("extracurriculars", {}),
            previous_state.get("extracurriculars", {}),
            baseline_state.get("extracurriculars", {})
        )
        all_changes.extend(ec_changes)

        # Award changes
        award_changes = self._detect_award_changes(
            current_state.get("awards", {}),
            previous_state.get("awards", {})
        )
        all_changes.extend(award_changes)

        # Application changes
        app_changes = self._detect_application_changes(
            current_state.get("applications", {}),
            previous_state.get("applications", {})
        )
        all_changes.extend(app_changes)

        # Program changes
        program_changes = self._detect_program_changes(
            current_state.get("programs", {}),
            previous_state.get("programs", {})
        )
        all_changes.extend(program_changes)

        # Categorize changes
        achievements = [c for c in all_changes if c.get("category") == "achievement"]
        setbacks = [c for c in all_changes if c.get("category") == "setback"]
        opportunities = [c for c in all_changes if c.get("category") == "opportunity"]
        priority_shifts = [c for c in all_changes if c.get("category") == "priority_shift"]

        # Generate response recommendations
        response_recommendations = self._generate_response_recommendations(
            all_changes,
            timeline
        )

        # Calculate change velocity
        change_velocity = self._calculate_change_velocity(
            current_state,
            previous_state,
            baseline_state
        )

        # Detect patterns
        patterns = self._detect_patterns(all_changes, change_velocity)

        # Predict future changes
        predictions = self._predict_future_changes(
            patterns,
            change_velocity,
            timeline
        )

        # Summarize by urgency
        urgency_summary = self._summarize_by_urgency(all_changes)

        result = {
            "triggered": len(all_changes) > 0,
            "data": {
                "changes_detected": all_changes,
                "achievements": achievements,
                "setbacks": setbacks,
                "opportunities": opportunities,
                "priority_shifts": priority_shifts,
                "response_recommendations": response_recommendations,
                "change_velocity": change_velocity,
                "patterns": patterns,
                "predictions": predictions,
                "urgency_summary": urgency_summary,
                "total_changes": len(all_changes),
                "execution_time": time.time() - start_time
            }
        }

        # Log detection
        intelligence_logger.log_intelligence_execution(
            type_code=self.type_code,
            input_data={
                "total_changes": len(all_changes),
                "achievements": len(achievements),
                "setbacks": len(setbacks)
            },
            output_data=result["data"],
            execution_time=time.time() - start_time,
            student_id=student_id
        )

        return result

    def _detect_academic_changes(
        self,
        current: Dict,
        previous: Dict,
        baseline: Dict
    ) -> List[Dict]:
        """Detect changes in academic performance"""

        changes = []

        # GPA changes
        current_gpa = current.get("gpa", 0.0)
        previous_gpa = previous.get("gpa", 0.0)
        baseline_gpa = baseline.get("gpa", 0.0)

        gpa_change = current_gpa - previous_gpa

        if abs(gpa_change) >= self.thresholds["academic"]["gpa_change"]:
            if gpa_change > 0:
                changes.append({
                    "dimension": "academic",
                    "type": "gpa_improvement",
                    "category": "achievement",
                    "description": f"GPA improved by {gpa_change:.2f} points",
                    "magnitude": abs(gpa_change),
                    "from_value": previous_gpa,
                    "to_value": current_gpa,
                    "urgency": "low",  # Positive change, no urgency
                    "response_type": "celebrate"
                })
            else:
                changes.append({
                    "dimension": "academic",
                    "type": "gpa_drop",
                    "category": "setback",
                    "description": f"GPA dropped by {abs(gpa_change):.2f} points",
                    "magnitude": abs(gpa_change),
                    "from_value": previous_gpa,
                    "to_value": current_gpa,
                    "urgency": "high" if abs(gpa_change) >= 0.3 else "medium",
                    "response_type": "intervene"
                })

        # Test score changes
        current_sat = current.get("test_score_sat", 0)
        previous_sat = previous.get("test_score_sat", 0)

        if current_sat > 0 and previous_sat > 0:
            sat_change = current_sat - previous_sat

            if abs(sat_change) >= self.thresholds["academic"]["test_score_change"]:
                if sat_change > 0:
                    changes.append({
                        "dimension": "academic",
                        "type": "test_score_improvement",
                        "category": "achievement",
                        "description": f"SAT score improved by {sat_change} points",
                        "magnitude": abs(sat_change),
                        "from_value": previous_sat,
                        "to_value": current_sat,
                        "urgency": "low",
                        "response_type": "celebrate"
                    })
                else:
                    changes.append({
                        "dimension": "academic",
                        "type": "test_score_decline",
                        "category": "setback",
                        "description": f"SAT score declined by {abs(sat_change)} points",
                        "magnitude": abs(sat_change),
                        "from_value": previous_sat,
                        "to_value": current_sat,
                        "urgency": "medium",
                        "response_type": "adjust_plan"
                    })

        # New test score (first time taking)
        elif current_sat > 0 and previous_sat == 0:
            changes.append({
                "dimension": "academic",
                "type": "first_test_score",
                "category": "achievement",
                "description": f"First SAT score: {current_sat}",
                "magnitude": current_sat / 1600,  # Normalize to 0-1
                "to_value": current_sat,
                "urgency": "low",
                "response_type": "notify"
            })

        # Course rigor changes
        current_aps = current.get("ap_courses", 0)
        previous_aps = previous.get("ap_courses", 0)

        ap_change = current_aps - previous_aps

        if abs(ap_change) >= self.thresholds["academic"]["course_rigor_change"]:
            if ap_change > 0:
                changes.append({
                    "dimension": "academic",
                    "type": "rigor_increase",
                    "category": "achievement",
                    "description": f"Increased AP course load by {ap_change} courses",
                    "magnitude": abs(ap_change),
                    "from_value": previous_aps,
                    "to_value": current_aps,
                    "urgency": "low",
                    "response_type": "monitor"  # Watch for workload issues
                })

        return changes

    def _detect_ec_changes(
        self,
        current: Dict,
        previous: Dict,
        baseline: Dict
    ) -> List[Dict]:
        """Detect changes in extracurricular engagement"""

        changes = []

        # Activity count changes
        current_count = current.get("activities_count", 0)
        previous_count = previous.get("activities_count", 0)

        count_change = current_count - previous_count

        if abs(count_change) >= self.thresholds["extracurriculars"]["activity_count_change"]:
            if count_change > 0:
                changes.append({
                    "dimension": "extracurriculars",
                    "type": "new_activity",
                    "category": "achievement",
                    "description": f"Started {count_change} new activity(ies)",
                    "magnitude": abs(count_change),
                    "from_value": previous_count,
                    "to_value": current_count,
                    "urgency": "low",
                    "response_type": "adjust_plan"
                })
            else:
                changes.append({
                    "dimension": "extracurriculars",
                    "type": "activity_dropped",
                    "category": "setback",
                    "description": f"Dropped {abs(count_change)} activity(ies)",
                    "magnitude": abs(count_change),
                    "from_value": previous_count,
                    "to_value": current_count,
                    "urgency": "high",  # Understand why they quit
                    "response_type": "intervene"
                })

        # Hours commitment changes
        current_hours = current.get("hours_weekly", 0)
        previous_hours = previous.get("hours_weekly", 0)

        hours_change = current_hours - previous_hours

        if abs(hours_change) >= self.thresholds["extracurriculars"]["hours_change"]:
            if hours_change > 0:
                changes.append({
                    "dimension": "extracurriculars",
                    "type": "increased_commitment",
                    "category": "achievement",
                    "description": f"Increased EC hours by {hours_change}/week",
                    "magnitude": abs(hours_change),
                    "from_value": previous_hours,
                    "to_value": current_hours,
                    "urgency": "low",
                    "response_type": "monitor"  # Watch for burnout
                })
            else:
                changes.append({
                    "dimension": "extracurriculars",
                    "type": "decreased_commitment",
                    "category": "setback",
                    "description": f"Decreased EC hours by {abs(hours_change)}/week",
                    "magnitude": abs(hours_change),
                    "from_value": previous_hours,
                    "to_value": current_hours,
                    "urgency": "medium",
                    "response_type": "intervene"
                })

        # Leadership role changes
        current_leadership = current.get("leadership_roles", 0)
        previous_leadership = previous.get("leadership_roles", 0)

        leadership_change = current_leadership - previous_leadership

        if leadership_change >= self.thresholds["extracurriculars"]["leadership_change"]:
            changes.append({
                "dimension": "extracurriculars",
                "type": "new_leadership",
                "category": "achievement",
                "description": f"Earned {leadership_change} new leadership role(s)",
                "magnitude": leadership_change,
                "from_value": previous_leadership,
                "to_value": current_leadership,
                "urgency": "low",
                "response_type": "celebrate"
            })

        return changes

    def _detect_award_changes(
        self,
        current: Dict,
        previous: Dict
    ) -> List[Dict]:
        """Detect new awards and competition results"""

        changes = []

        # New awards
        current_wins = current.get("wins", 0)
        previous_wins = previous.get("wins", 0)

        new_wins = current_wins - previous_wins

        if new_wins >= self.thresholds["awards"]["new_awards"]:
            changes.append({
                "dimension": "awards",
                "type": "award_won",
                "category": "achievement",
                "description": f"Won {new_wins} new award(s)",
                "magnitude": new_wins,
                "from_value": previous_wins,
                "to_value": current_wins,
                "urgency": "low",
                "response_type": "celebrate"
            })

        # Competition participation
        current_apps = current.get("applications_submitted", 0)
        previous_apps = previous.get("applications_submitted", 0)

        new_apps = current_apps - previous_apps

        if new_apps >= self.thresholds["awards"]["competition_entries"]:
            changes.append({
                "dimension": "awards",
                "type": "competition_applications",
                "category": "achievement",
                "description": f"Submitted {new_apps} new competition application(s)",
                "magnitude": new_apps,
                "from_value": previous_apps,
                "to_value": current_apps,
                "urgency": "low",
                "response_type": "monitor"
            })

        return changes

    def _detect_application_changes(
        self,
        current: Dict,
        previous: Dict
    ) -> List[Dict]:
        """Detect college application progress changes"""

        changes = []

        # Applications submitted
        current_apps = current.get("apps_submitted", 0)
        previous_apps = previous.get("apps_submitted", 0)

        new_apps = current_apps - previous_apps

        if new_apps >= self.thresholds["applications"]["apps_submitted"]:
            changes.append({
                "dimension": "applications",
                "type": "app_submitted",
                "category": "achievement",
                "description": f"Submitted {new_apps} college application(s)",
                "magnitude": new_apps,
                "from_value": previous_apps,
                "to_value": current_apps,
                "urgency": "low",
                "response_type": "celebrate"
            })

        # Essays completed
        current_essays = current.get("essays_completed", 0)
        previous_essays = previous.get("essays_completed", 0)

        new_essays = current_essays - previous_essays

        if new_essays >= self.thresholds["applications"]["essays_completed"]:
            changes.append({
                "dimension": "applications",
                "type": "essays_completed",
                "category": "achievement",
                "description": f"Completed {new_essays} essay(s)",
                "magnitude": new_essays,
                "from_value": previous_essays,
                "to_value": current_essays,
                "urgency": "low",
                "response_type": "notify"
            })

        # Missed deadlines
        current_missed = current.get("deadlines_missed", 0)
        previous_missed = previous.get("deadlines_missed", 0)

        new_missed = current_missed - previous_missed

        if new_missed >= self.thresholds["applications"]["missed_deadlines"]:
            changes.append({
                "dimension": "applications",
                "type": "deadline_missed",
                "category": "setback",
                "description": f"Missed {new_missed} application deadline(s)",
                "magnitude": new_missed,
                "from_value": previous_missed,
                "to_value": current_missed,
                "urgency": "critical",  # Very serious
                "response_type": "intervene"
            })

        return changes

    def _detect_program_changes(
        self,
        current: Dict,
        previous: Dict
    ) -> List[Dict]:
        """Detect summer program changes"""

        changes = []

        # Program acceptances
        current_accepted = current.get("acceptances", 0)
        previous_accepted = previous.get("acceptances", 0)

        new_acceptances = current_accepted - previous_accepted

        if new_acceptances > 0:
            changes.append({
                "dimension": "programs",
                "type": "program_acceptance",
                "category": "achievement",
                "description": f"Accepted to {new_acceptances} summer program(s)",
                "magnitude": new_acceptances,
                "from_value": previous_accepted,
                "to_value": current_accepted,
                "urgency": "medium",  # Need to decide soon
                "response_type": "notify"
            })

        # Program attendance
        current_attending = current.get("attending", False)
        previous_attending = previous.get("attending", False)

        if current_attending and not previous_attending:
            changes.append({
                "dimension": "programs",
                "type": "program_enrolled",
                "category": "achievement",
                "description": "Enrolled in summer program",
                "magnitude": 1.0,
                "urgency": "low",
                "response_type": "adjust_plan"
            })

        return changes

    def _generate_response_recommendations(
        self,
        changes: List[Dict],
        timeline: Dict
    ) -> List[Dict]:
        """Generate recommended responses for each change"""

        recommendations = []

        # Group by response type
        by_response_type = {}
        for change in changes:
            response_type = change.get("response_type", "monitor")
            if response_type not in by_response_type:
                by_response_type[response_type] = []
            by_response_type[response_type].append(change)

        # Generate recommendations for each type
        for response_type, response_changes in by_response_type.items():
            if response_type == "celebrate":
                recommendations.append({
                    "response_type": "celebrate",
                    "priority": self.response_priorities.get(response_type, 5),
                    "action": "Acknowledge achievement",
                    "details": f"Celebrate {len(response_changes)} achievement(s)",
                    "changes": [c["description"] for c in response_changes]
                })

            elif response_type == "intervene":
                recommendations.append({
                    "response_type": "intervene",
                    "priority": self.response_priorities.get(response_type, 1),
                    "action": "Immediate intervention required",
                    "details": f"Address {len(response_changes)} setback(s) urgently",
                    "changes": [c["description"] for c in response_changes],
                    "suggested_actions": [
                        "Schedule urgent check-in call",
                        "Identify root cause of setback",
                        "Create recovery plan",
                        "Monitor closely for 2 weeks"
                    ]
                })

            elif response_type == "adjust_plan":
                recommendations.append({
                    "response_type": "adjust_plan",
                    "priority": self.response_priorities.get(response_type, 2),
                    "action": "Update GamePlan",
                    "details": f"Adjust plan based on {len(response_changes)} change(s)",
                    "changes": [c["description"] for c in response_changes],
                    "suggested_actions": [
                        "Run TYPE-007 Plan Adjustment Engine",
                        "Update timeline and milestones",
                        "Rebalance workload"
                    ]
                })

            elif response_type == "notify":
                recommendations.append({
                    "response_type": "notify",
                    "priority": self.response_priorities.get(response_type, 4),
                    "action": "Notify student/counselor",
                    "details": f"Share {len(response_changes)} update(s)",
                    "changes": [c["description"] for c in response_changes]
                })

            elif response_type == "monitor":
                recommendations.append({
                    "response_type": "monitor",
                    "priority": self.response_priorities.get(response_type, 5),
                    "action": "Monitor situation",
                    "details": f"Watch {len(response_changes)} change(s) closely",
                    "changes": [c["description"] for c in response_changes],
                    "suggested_actions": [
                        "Check-in weekly",
                        "Watch for further changes",
                        "Be prepared to intervene if needed"
                    ]
                })

        # Sort by priority
        recommendations.sort(key=lambda r: r["priority"])

        return recommendations

    def _calculate_change_velocity(
        self,
        current: Dict,
        previous: Dict,
        baseline: Dict
    ) -> Dict[str, Any]:
        """Calculate rate of change (velocity) across dimensions"""

        # Assume states are 4 weeks apart for velocity calculation
        weeks_elapsed = 4

        velocity = {}

        # Academic velocity
        current_gpa = current.get("academic", {}).get("gpa", 0.0)
        previous_gpa = previous.get("academic", {}).get("gpa", 0.0)
        baseline_gpa = baseline.get("academic", {}).get("gpa", 0.0)

        gpa_velocity = (current_gpa - previous_gpa) / weeks_elapsed if weeks_elapsed > 0 else 0

        velocity["academic"] = {
            "gpa_velocity": round(gpa_velocity, 3),
            "trend": "improving" if gpa_velocity > 0.01 else "declining" if gpa_velocity < -0.01 else "stable"
        }

        # EC velocity
        current_hours = current.get("extracurriculars", {}).get("hours_weekly", 0)
        previous_hours = previous.get("extracurriculars", {}).get("hours_weekly", 0)

        hours_velocity = (current_hours - previous_hours) / weeks_elapsed if weeks_elapsed > 0 else 0

        velocity["extracurriculars"] = {
            "hours_velocity": round(hours_velocity, 2),
            "trend": "increasing" if hours_velocity > 0.5 else "decreasing" if hours_velocity < -0.5 else "stable"
        }

        # Awards velocity
        current_wins = current.get("awards", {}).get("wins", 0)
        previous_wins = previous.get("awards", {}).get("wins", 0)

        awards_velocity = (current_wins - previous_wins) / weeks_elapsed if weeks_elapsed > 0 else 0

        velocity["awards"] = {
            "wins_velocity": round(awards_velocity, 2),
            "trend": "increasing" if awards_velocity > 0.1 else "stable"
        }

        return velocity

    def _detect_patterns(
        self,
        changes: List[Dict],
        velocity: Dict
    ) -> List[Dict]:
        """Detect patterns in changes"""

        patterns = []

        # Consistent improvement pattern
        achievements = [c for c in changes if c.get("category") == "achievement"]
        setbacks = [c for c in changes if c.get("category") == "setback"]

        if len(achievements) >= 3 and len(setbacks) == 0:
            patterns.append({
                "pattern": "consistent_improvement",
                "description": "Student showing consistent positive progress across multiple areas",
                "confidence": "high"
            })

        # Struggling pattern
        if len(setbacks) >= 2 and len(achievements) == 0:
            patterns.append({
                "pattern": "struggling",
                "description": "Multiple setbacks detected, student may need additional support",
                "confidence": "high"
            })

        # Velocity patterns
        academic_trend = velocity.get("academic", {}).get("trend", "stable")
        ec_trend = velocity.get("extracurriculars", {}).get("trend", "stable")

        if academic_trend == "improving" and ec_trend == "increasing":
            patterns.append({
                "pattern": "balanced_growth",
                "description": "Both academics and extracurriculars trending positive",
                "confidence": "medium"
            })

        if academic_trend == "declining":
            patterns.append({
                "pattern": "academic_decline",
                "description": "GPA trending downward, needs attention",
                "confidence": "high"
            })

        return patterns

    def _predict_future_changes(
        self,
        patterns: List[Dict],
        velocity: Dict,
        timeline: Dict
    ) -> List[Dict]:
        """Predict likely future changes based on patterns"""

        predictions = []

        # Predict based on velocity
        gpa_velocity = velocity.get("academic", {}).get("gpa_velocity", 0.0)

        if abs(gpa_velocity) > 0.02:  # Significant velocity
            future_gpa_change = gpa_velocity * 12  # Project 12 weeks ahead

            predictions.append({
                "prediction": "gpa_trajectory",
                "description": f"At current rate, GPA will change by {future_gpa_change:+.2f} in 12 weeks",
                "confidence": "medium",
                "timeframe": "12 weeks"
            })

        # Predict based on patterns
        for pattern in patterns:
            if pattern["pattern"] == "struggling":
                predictions.append({
                    "prediction": "continued_struggle",
                    "description": "Without intervention, challenges likely to persist or worsen",
                    "confidence": "medium",
                    "timeframe": "4-8 weeks"
                })

            elif pattern["pattern"] == "consistent_improvement":
                predictions.append({
                    "prediction": "continued_growth",
                    "description": "Positive momentum likely to continue with current support",
                    "confidence": "medium",
                    "timeframe": "ongoing"
                })

        return predictions

    def _summarize_by_urgency(
        self,
        changes: List[Dict]
    ) -> Dict[str, Any]:
        """Summarize changes by urgency level"""

        by_urgency = {
            "critical": [],
            "high": [],
            "medium": [],
            "low": []
        }

        for change in changes:
            urgency = change.get("urgency", "low")
            by_urgency[urgency].append(change["description"])

        return {
            "critical": {
                "count": len(by_urgency["critical"]),
                "changes": by_urgency["critical"]
            },
            "high": {
                "count": len(by_urgency["high"]),
                "changes": by_urgency["high"]
            },
            "medium": {
                "count": len(by_urgency["medium"]),
                "changes": by_urgency["medium"]
            },
            "low": {
                "count": len(by_urgency["low"]),
                "changes": by_urgency["low"]
            }
        }
