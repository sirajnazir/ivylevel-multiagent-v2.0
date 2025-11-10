"""TYPE-024: Award Timeline Management

Manages award application deadlines, milestones, and progress tracking.
"""

from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType
from datetime import datetime, timedelta


class AwardTimelineManagement(BaseIntelligenceType):
    """TYPE-024: Award Timeline Management

    Manages award application deadlines and ensures students stay on track.
    """

    def __init__(self):
        super().__init__(
            type_code="TYPE-024",
            name="Award Timeline Management",
            description="Manages award application deadlines and progress"
        )

        # Timeline status thresholds
        self.status_thresholds = {
            "on_track": 0.85,      # ≥85% on schedule
            "at_risk": 0.65,       # 65-85% on schedule
            "critical": 0.40,      # 40-65% on schedule
            "overdue": 0.0         # <40% on schedule
        }

        # Alert timing (days before deadline)
        self.alert_windows = {
            "urgent": 7,           # 1 week warning
            "important": 14,       # 2 weeks warning
            "reminder": 30         # 1 month reminder
        }

        # Milestone templates
        self.milestone_templates = {
            "research": {"duration_weeks": 2, "effort_hours": 8},
            "planning": {"duration_weeks": 2, "effort_hours": 12},
            "drafting": {"duration_weeks": 4, "effort_hours": 30},
            "review": {"duration_weeks": 3, "effort_hours": 15},
            "polish": {"duration_weeks": 1, "effort_hours": 8},
            "submit": {"duration_weeks": 1, "effort_hours": 3}
        }

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Manage award application timelines

        Args:
            context: {
                "applications": List[Dict] - Active award applications,
                "current_date": datetime,
                "student_workload": Dict - Current time commitments,
                "student_id": str
            }

        Returns:
            {
                "triggered": bool,
                "data": {
                    "timeline_overview": Dict,
                    "applications_status": List[Dict],
                    "upcoming_deadlines": List[Dict],
                    "milestones_this_week": List[Dict],
                    "alerts": List[Dict],
                    "schedule_conflicts": List[Dict],
                    "priority_ranking": List[Dict],
                    "time_pressure_analysis": Dict,
                    "recommendations": List[Dict],
                    "drop_suggestions": List[Dict]
                }
            }
        """

        applications = context.get("applications", [])
        current_date = context.get("current_date", datetime.now())
        student_workload = context.get("student_workload", {})

        if not applications:
            return {
                "triggered": False,
                "data": {"message": "No active applications to manage"}
            }

        # Analyze each application's status
        applications_status = self._analyze_applications_status(
            applications,
            current_date
        )

        # Identify upcoming deadlines
        upcoming_deadlines = self._identify_upcoming_deadlines(
            applications,
            current_date,
            window_days=30
        )

        # Get this week's milestones
        milestones_this_week = self._get_weekly_milestones(
            applications_status,
            current_date
        )

        # Generate alerts
        alerts = self._generate_alerts(
            applications_status,
            current_date
        )

        # Detect schedule conflicts
        schedule_conflicts = self._detect_schedule_conflicts(
            applications_status,
            student_workload
        )

        # Rank priorities
        priority_ranking = self._rank_priorities(
            applications_status,
            current_date
        )

        # Analyze time pressure
        time_pressure_analysis = self._analyze_time_pressure(
            applications_status,
            student_workload,
            current_date
        )

        # Generate recommendations
        recommendations = self._generate_recommendations(
            applications_status,
            time_pressure_analysis,
            alerts
        )

        # Suggest drops if overwhelmed
        drop_suggestions = self._suggest_drops(
            applications_status,
            time_pressure_analysis
        )

        # Create overview
        timeline_overview = self._create_timeline_overview(
            applications_status,
            upcoming_deadlines,
            time_pressure_analysis
        )

        return {
            "triggered": True,
            "data": {
                "timeline_overview": timeline_overview,
                "applications_status": applications_status,
                "upcoming_deadlines": upcoming_deadlines,
                "milestones_this_week": milestones_this_week,
                "alerts": alerts,
                "schedule_conflicts": schedule_conflicts,
                "priority_ranking": priority_ranking,
                "time_pressure_analysis": time_pressure_analysis,
                "recommendations": recommendations,
                "drop_suggestions": drop_suggestions
            }
        }

    def _analyze_applications_status(
        self,
        applications: List[Dict],
        current_date: datetime
    ) -> List[Dict]:
        """Analyze status of each application"""

        status_list = []

        for app in applications:
            deadline = app.get("deadline")
            if isinstance(deadline, str):
                deadline = datetime.fromisoformat(deadline)

            days_remaining = (deadline - current_date).days

            # Calculate progress
            milestones = app.get("milestones", [])
            if milestones:
                completed = sum(1 for m in milestones if m.get("completed", False))
                total = len(milestones)
                progress_percentage = (completed / total) * 100
            else:
                progress_percentage = 0

            # Calculate expected progress based on time elapsed
            time_estimate_weeks = app.get("time_estimate_hours", 60) / 10  # ~10 hrs/week
            total_days = time_estimate_weeks * 7
            days_elapsed = total_days - days_remaining
            expected_progress = (days_elapsed / total_days) * 100 if days_elapsed > 0 else 0

            # Determine status
            if expected_progress > 0:
                progress_ratio = progress_percentage / max(expected_progress, 1)
            else:
                progress_ratio = 1.0  # Not started yet

            if progress_ratio >= self.status_thresholds["on_track"]:
                status = "on_track"
            elif progress_ratio >= self.status_thresholds["at_risk"]:
                status = "at_risk"
            elif progress_ratio >= self.status_thresholds["critical"]:
                status = "critical"
            else:
                status = "overdue"

            status_list.append({
                "award_name": app.get("award_name", ""),
                "deadline": deadline.isoformat(),
                "days_remaining": days_remaining,
                "progress_percentage": round(progress_percentage, 1),
                "expected_progress": round(expected_progress, 1),
                "status": status,
                "milestones": milestones,
                "prestige_score": app.get("prestige_score", 0.5),
                "time_estimate_hours": app.get("time_estimate_hours", 60)
            })

        return status_list

    def _identify_upcoming_deadlines(
        self,
        applications: List[Dict],
        current_date: datetime,
        window_days: int
    ) -> List[Dict]:
        """Identify deadlines in next N days"""

        upcoming = []

        for app in applications:
            deadline = app.get("deadline")
            if isinstance(deadline, str):
                deadline = datetime.fromisoformat(deadline)

            days_until = (deadline - current_date).days

            if 0 <= days_until <= window_days:
                upcoming.append({
                    "award_name": app.get("award_name", ""),
                    "deadline": deadline.isoformat(),
                    "days_until": days_until,
                    "urgency": self._calculate_urgency(days_until)
                })

        # Sort by deadline
        upcoming.sort(key=lambda x: x["days_until"])

        return upcoming

    def _calculate_urgency(self, days_until: int) -> str:
        """Calculate urgency level"""

        if days_until <= self.alert_windows["urgent"]:
            return "urgent"
        elif days_until <= self.alert_windows["important"]:
            return "important"
        elif days_until <= self.alert_windows["reminder"]:
            return "reminder"
        else:
            return "low"

    def _get_weekly_milestones(
        self,
        applications_status: List[Dict],
        current_date: datetime
    ) -> List[Dict]:
        """Get milestones due this week"""

        weekly_milestones = []
        week_end = current_date + timedelta(days=7)

        for app_status in applications_status:
            milestones = app_status.get("milestones", [])

            for milestone in milestones:
                if milestone.get("completed", False):
                    continue

                due_date = milestone.get("due_date")
                if due_date:
                    if isinstance(due_date, str):
                        due_date = datetime.fromisoformat(due_date)

                    if current_date <= due_date <= week_end:
                        weekly_milestones.append({
                            "award_name": app_status["award_name"],
                            "milestone_name": milestone.get("name", ""),
                            "due_date": due_date.isoformat(),
                            "estimated_hours": milestone.get("estimated_hours", 5)
                        })

        return weekly_milestones

    def _generate_alerts(
        self,
        applications_status: List[Dict],
        current_date: datetime
    ) -> List[Dict]:
        """Generate alerts for urgent items"""

        alerts = []

        for app_status in applications_status:
            days_remaining = app_status["days_remaining"]
            status = app_status["status"]

            # Deadline alerts
            if days_remaining <= self.alert_windows["urgent"]:
                alerts.append({
                    "type": "deadline_urgent",
                    "severity": "high",
                    "award_name": app_status["award_name"],
                    "message": f"Deadline in {days_remaining} days!",
                    "action": "Prioritize this application immediately"
                })

            # Status alerts
            if status == "critical":
                alerts.append({
                    "type": "progress_critical",
                    "severity": "high",
                    "award_name": app_status["award_name"],
                    "message": "Application critically behind schedule",
                    "action": "Consider dropping or dramatically increase effort"
                })
            elif status == "at_risk":
                alerts.append({
                    "type": "progress_at_risk",
                    "severity": "medium",
                    "award_name": app_status["award_name"],
                    "message": "Application falling behind schedule",
                    "action": "Allocate more time this week"
                })

        return alerts

    def _detect_schedule_conflicts(
        self,
        applications_status: List[Dict],
        student_workload: Dict
    ) -> List[Dict]:
        """Detect scheduling conflicts"""

        conflicts = []

        # Calculate total hours needed this week
        total_hours_needed = sum(
            app["time_estimate_hours"] / 10  # ~10 hrs/week assumption
            for app in applications_status
            if app["status"] != "complete"
        )

        available_hours = student_workload.get("available_hours_weekly", 20)

        if total_hours_needed > available_hours * 1.2:  # >120% of capacity
            conflicts.append({
                "type": "overcommitment",
                "severity": "high",
                "message": f"Need {total_hours_needed:.0f} hours but only {available_hours} available",
                "resolution": "Consider dropping lower-priority applications"
            })

        # Check for overlapping deadlines
        deadlines = sorted(
            [(app["award_name"], app["deadline"]) for app in applications_status],
            key=lambda x: x[1]
        )

        for i in range(len(deadlines) - 1):
            name1, date1 = deadlines[i]
            name2, date2 = deadlines[i + 1]

            date1_dt = datetime.fromisoformat(date1) if isinstance(date1, str) else date1
            date2_dt = datetime.fromisoformat(date2) if isinstance(date2, str) else date2

            days_apart = (date2_dt - date1_dt).days

            if days_apart <= 7:  # Within 1 week
                conflicts.append({
                    "type": "overlapping_deadlines",
                    "severity": "medium",
                    "message": f"{name1} and {name2} due within {days_apart} days",
                    "resolution": "Start earlier on one or both applications"
                })

        return conflicts

    def _rank_priorities(
        self,
        applications_status: List[Dict],
        current_date: datetime
    ) -> List[Dict]:
        """Rank applications by priority"""

        priorities = []

        for app_status in applications_status:
            if app_status["status"] == "complete":
                continue

            # Calculate priority score
            urgency_score = 1.0 - (app_status["days_remaining"] / 365)  # Closer = higher
            importance_score = app_status.get("prestige_score", 0.5)
            progress_score = app_status["progress_percentage"] / 100  # Momentum

            priority_score = (
                urgency_score * 0.40 +
                importance_score * 0.35 +
                progress_score * 0.25
            )

            priorities.append({
                "award_name": app_status["award_name"],
                "priority_score": round(priority_score, 2),
                "urgency_score": round(urgency_score, 2),
                "importance_score": round(importance_score, 2),
                "rank": 0  # Will set after sorting
            })

        # Sort by priority score
        priorities.sort(key=lambda x: x["priority_score"], reverse=True)

        # Assign ranks
        for i, priority in enumerate(priorities):
            priority["rank"] = i + 1

        return priorities

    def _analyze_time_pressure(
        self,
        applications_status: List[Dict],
        student_workload: Dict,
        current_date: datetime
    ) -> Dict:
        """Analyze overall time pressure"""

        active_apps = [a for a in applications_status if a["status"] != "complete"]

        # Calculate total time needed
        total_hours_needed = sum(
            app["time_estimate_hours"] * (1 - app["progress_percentage"]/100)
            for app in active_apps
        )

        # Calculate available time until earliest deadline
        if active_apps:
            earliest_deadline = min(
                datetime.fromisoformat(app["deadline"]) if isinstance(app["deadline"], str) else app["deadline"]
                for app in active_apps
            )
            weeks_available = (earliest_deadline - current_date).days / 7
        else:
            weeks_available = 0

        available_hours = student_workload.get("available_hours_weekly", 20) * weeks_available

        # Calculate pressure metrics
        if available_hours > 0:
            utilization = total_hours_needed / available_hours
        else:
            utilization = 999  # Infinite pressure

        if utilization <= 0.70:
            pressure_level = "manageable"
        elif utilization <= 0.90:
            pressure_level = "moderate"
        elif utilization <= 1.20:
            pressure_level = "high"
        else:
            pressure_level = "overwhelming"

        return {
            "active_applications": len(active_apps),
            "total_hours_needed": round(total_hours_needed, 1),
            "available_hours": round(available_hours, 1),
            "utilization": round(utilization, 2),
            "pressure_level": pressure_level,
            "at_risk_count": sum(1 for a in active_apps if a["status"] in ["at_risk", "critical"])
        }

    def _generate_recommendations(
        self,
        applications_status: List[Dict],
        time_pressure_analysis: Dict,
        alerts: List[Dict]
    ) -> List[Dict]:
        """Generate actionable recommendations"""

        recommendations = []

        # High-priority alerts
        urgent_alerts = [a for a in alerts if a.get("severity") == "high"]
        if urgent_alerts:
            recommendations.append({
                "priority": "high",
                "recommendation": f"Address {len(urgent_alerts)} urgent alert(s) immediately",
                "actions": [alert["action"] for alert in urgent_alerts]
            })

        # Time pressure
        pressure_level = time_pressure_analysis["pressure_level"]
        if pressure_level == "overwhelming":
            recommendations.append({
                "priority": "high",
                "recommendation": "Workload is overwhelming - drop applications",
                "actions": ["Review drop suggestions and cut lowest-priority applications"]
            })
        elif pressure_level == "high":
            recommendations.append({
                "priority": "medium",
                "recommendation": "High time pressure - increase focus",
                "actions": ["Reduce other commitments", "Work ahead on nearest deadlines"]
            })

        # Behind schedule apps
        at_risk_apps = [a for a in applications_status if a["status"] == "at_risk"]
        if at_risk_apps:
            recommendations.append({
                "priority": "medium",
                "recommendation": f"{len(at_risk_apps)} application(s) behind schedule",
                "actions": [f"Allocate 5+ extra hours to {a['award_name']}" for a in at_risk_apps]
            })

        return recommendations

    def _suggest_drops(
        self,
        applications_status: List[Dict],
        time_pressure_analysis: Dict
    ) -> List[Dict]:
        """Suggest applications to drop if overwhelmed"""

        suggestions = []

        # Only suggest drops if pressure is high or overwhelming
        if time_pressure_analysis["pressure_level"] not in ["high", "overwhelming"]:
            return suggestions

        # Identify drop candidates (low prestige + behind schedule)
        for app_status in applications_status:
            if app_status["status"] in ["critical", "at_risk"]:
                if app_status.get("prestige_score", 0.5) < 0.70:  # Lower prestige
                    suggestions.append({
                        "award_name": app_status["award_name"],
                        "reason": f"Low prestige ({app_status['prestige_score']:.2f}) and {app_status['status']} status",
                        "recommendation": "Consider dropping to focus on higher-priority applications",
                        "hours_saved": app_status["time_estimate_hours"] * (1 - app_status["progress_percentage"]/100)
                    })

        return suggestions

    def _create_timeline_overview(
        self,
        applications_status: List[Dict],
        upcoming_deadlines: List[Dict],
        time_pressure_analysis: Dict
    ) -> Dict:
        """Create high-level timeline overview"""

        return {
            "total_applications": len(applications_status),
            "on_track": sum(1 for a in applications_status if a["status"] == "on_track"),
            "at_risk": sum(1 for a in applications_status if a["status"] == "at_risk"),
            "critical": sum(1 for a in applications_status if a["status"] == "critical"),
            "upcoming_deadlines_30days": len(upcoming_deadlines),
            "pressure_level": time_pressure_analysis["pressure_level"],
            "utilization": time_pressure_analysis["utilization"],
            "summary": self._generate_summary(applications_status, time_pressure_analysis)
        }

    def _generate_summary(
        self,
        applications_status: List[Dict],
        time_pressure_analysis: Dict
    ) -> str:
        """Generate summary text"""

        total = len(applications_status)
        on_track = sum(1 for a in applications_status if a["status"] == "on_track")
        pressure = time_pressure_analysis["pressure_level"]

        if pressure == "manageable":
            return f"Managing {total} applications smoothly - {on_track} on track"
        elif pressure == "moderate":
            return f"{total} applications with moderate time pressure"
        elif pressure == "high":
            return f"High time pressure with {total} applications - stay focused"
        else:
            return f"Overwhelming workload - consider dropping applications"
