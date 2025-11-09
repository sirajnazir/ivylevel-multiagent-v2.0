"""TYPE-040: Application Timeline Management

Manages application timelines across all schools with deadline coordination.
"""

import logging
from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType
from datetime import datetime, timedelta

intelligence_logger = logging.getLogger('intelligence')


class ApplicationTimelineManagement(BaseIntelligenceType):
    """Application Timeline Management Intelligence"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-040",
            name="Application Timeline Management",
            description="Manages application timelines and deadlines"
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute application timeline management

        Args:
            context: {
                "applications": List[Dict],
                "current_date": str,
                "student_capacity": Dict,
                "student_id": str
            }

        Returns:
            {
                "triggered": bool,
                "data": {
                    "timeline_overview": Dict,
                    "prioritized_schedule": List[Dict],
                    "milestone_plan": Dict,
                    "risk_assessment": Dict,
                    "time_allocation": Dict,
                    "weekly_plan": List[Dict],
                    "deadline_alerts": List[Dict]
                }
            }
        """
        try:
            applications = context.get("applications", [])
            current_date_str = context.get("current_date", datetime.now().strftime("%Y-%m-%d"))
            student_capacity = context.get("student_capacity", {})

            try:
                current_date = datetime.strptime(current_date_str, "%Y-%m-%d")
            except:
                current_date = datetime.now()

            # Create timeline overview
            timeline_overview = self._create_timeline_overview(applications, current_date)

            # Generate prioritized schedule
            prioritized_schedule = self._generate_prioritized_schedule(applications, current_date)

            # Create milestone plan
            milestone_plan = self._create_milestone_plan(applications, current_date)

            # Assess risks
            risk_assessment = self._assess_timeline_risks(applications, current_date)

            # Allocate time
            time_allocation = self._allocate_time(applications, student_capacity, current_date)

            # Generate weekly plan
            weekly_plan = self._generate_weekly_plan(prioritized_schedule, current_date)

            # Generate deadline alerts
            deadline_alerts = self._generate_deadline_alerts(applications, current_date)

            result = {
                "triggered": True,
                "data": {
                    "timeline_overview": timeline_overview,
                    "prioritized_schedule": prioritized_schedule,
                    "milestone_plan": milestone_plan,
                    "risk_assessment": risk_assessment,
                    "time_allocation": time_allocation,
                    "weekly_plan": weekly_plan,
                    "deadline_alerts": deadline_alerts
                }
            }

            intelligence_logger.info(
                f"TYPE-040 Application Timeline Management completed: {len(applications)} applications"
            )

            return result

        except Exception as e:
            intelligence_logger.error(f"TYPE-040 execution failed: {str(e)}")
            return {"triggered": False, "data": {}, "error": str(e)}

    def _create_timeline_overview(self, applications: List[Dict], current_date: datetime) -> Dict:
        """Create timeline overview"""
        total_apps = len(applications)

        by_type = {}
        by_status = {}
        for app in applications:
            app_type = app.get("application_type", "RD")
            by_type[app_type] = by_type.get(app_type, 0) + 1

            status = app.get("current_status", "not_started")
            by_status[status] = by_status.get(status, 0) + 1

        earliest_deadline = None
        for app in applications:
            deadline_str = app.get("deadline", "")
            if deadline_str:
                try:
                    deadline = datetime.strptime(deadline_str, "%Y-%m-%d")
                    if earliest_deadline is None or deadline < earliest_deadline:
                        earliest_deadline = deadline
                except:
                    pass

        days_to_first = (earliest_deadline - current_date).days if earliest_deadline else 0

        return {
            "total_applications": total_apps,
            "by_application_type": by_type,
            "by_status": by_status,
            "earliest_deadline": earliest_deadline.strftime("%Y-%m-%d") if earliest_deadline else None,
            "days_to_first_deadline": days_to_first,
            "timeline_health": self._assess_timeline_health(days_to_first)
        }

    def _assess_timeline_health(self, days_to_first: int) -> str:
        """Assess timeline health"""
        if days_to_first < 0:
            return "critical_overdue"
        elif days_to_first < 14:
            return "urgent"
        elif days_to_first < 30:
            return "tight"
        elif days_to_first < 60:
            return "manageable"
        else:
            return "comfortable"

    def _generate_prioritized_schedule(self, applications: List[Dict], current_date: datetime) -> List[Dict]:
        """Generate prioritized schedule"""
        schedule = []

        for app in applications:
            deadline_str = app.get("deadline", "")
            if not deadline_str:
                continue

            try:
                deadline = datetime.strptime(deadline_str, "%Y-%m-%d")
            except:
                continue

            days_until = (deadline - current_date).days
            urgency = self._calculate_urgency(days_until, app.get("current_status", "not_started"))

            schedule.append({
                "school_name": app.get("school_name", ""),
                "application_type": app.get("application_type", ""),
                "deadline": deadline_str,
                "days_until_deadline": days_until,
                "current_status": app.get("current_status", ""),
                "urgency_score": urgency,
                "priority_level": self._determine_priority_level(urgency),
                "estimated_hours_needed": app.get("essays_required", 0) * 4 + 5
            })

        schedule.sort(key=lambda x: x["urgency_score"], reverse=True)
        return schedule

    def _calculate_urgency(self, days_until: int, status: str) -> float:
        """Calculate urgency score"""
        urgency = 0.5

        if days_until < 0:
            urgency = 1.0
        elif days_until < 7:
            urgency += 0.40
        elif days_until < 14:
            urgency += 0.30
        elif days_until < 30:
            urgency += 0.20

        if status == "not_started":
            urgency += 0.20

        return min(1.0, urgency)

    def _determine_priority_level(self, urgency: float) -> str:
        """Determine priority level"""
        if urgency >= 0.80:
            return "critical"
        elif urgency >= 0.65:
            return "high"
        elif urgency >= 0.50:
            return "medium"
        else:
            return "low"

    def _create_milestone_plan(self, applications: List[Dict], current_date: datetime) -> Dict:
        """Create milestone plan"""
        milestones = {}

        for app in applications:
            deadline_str = app.get("deadline", "")
            if not deadline_str:
                continue

            try:
                deadline = datetime.strptime(deadline_str, "%Y-%m-%d")
                month_key = deadline.strftime("%B %Y")

                if month_key not in milestones:
                    milestones[month_key] = {
                        "applications_due": [],
                        "key_milestones": []
                    }

                milestones[month_key]["applications_due"].append(app.get("school_name", ""))
            except:
                pass

        return milestones

    def _assess_timeline_risks(self, applications: List[Dict], current_date: datetime) -> Dict:
        """Assess timeline risks"""
        risks = []

        deadline_dates = {}
        for app in applications:
            deadline_str = app.get("deadline", "")
            if deadline_str:
                deadline_dates[deadline_str] = deadline_dates.get(deadline_str, 0) + 1

        for date, count in deadline_dates.items():
            if count >= 3:
                risks.append({
                    "risk_type": "deadline_cluster",
                    "severity": "high",
                    "description": f"{count} applications due on {date}"
                })

        return {
            "risk_count": len(risks),
            "risks": risks,
            "overall_risk_level": "high" if any(r["severity"] == "high" for r in risks) else "low"
        }

    def _allocate_time(self, applications: List[Dict], student_capacity: Dict, current_date: datetime) -> Dict:
        """Allocate time across applications"""
        weekly_hours = student_capacity.get("weekly_hours", 10)
        total_hours_needed = sum(app.get("essays_required", 0) * 4 + 5 for app in applications)

        return {
            "weekly_hours_available": weekly_hours,
            "total_hours_needed": total_hours_needed,
            "feasibility": "feasible" if weekly_hours * 10 >= total_hours_needed else "tight"
        }

    def _generate_weekly_plan(self, prioritized_schedule: List[Dict], current_date: datetime) -> List[Dict]:
        """Generate weekly plan"""
        weekly_plan = []

        for week_num in range(4):
            week_start = current_date + timedelta(weeks=week_num)
            week_end = week_start + timedelta(days=6)

            weekly_plan.append({
                "week": f"Week {week_num + 1}",
                "dates": f"{week_start.strftime('%m/%d')} - {week_end.strftime('%m/%d')}",
                "focus_applications": [app["school_name"] for app in prioritized_schedule[:2]],
                "estimated_hours": 10
            })

        return weekly_plan

    def _generate_deadline_alerts(self, applications: List[Dict], current_date: datetime) -> List[Dict]:
        """Generate deadline alerts"""
        alerts = []

        for app in applications:
            deadline_str = app.get("deadline", "")
            if not deadline_str:
                continue

            try:
                deadline = datetime.strptime(deadline_str, "%Y-%m-%d")
                days_until = (deadline - current_date).days

                if days_until <= 7:
                    alerts.append({
                        "school_name": app.get("school_name", ""),
                        "alert_type": "urgent",
                        "severity": "high",
                        "message": f"Due in {days_until} days"
                    })
            except:
                pass

        return alerts
