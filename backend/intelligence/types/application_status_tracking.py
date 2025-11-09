"""TYPE-042: Application Status Tracking

Tracks submission status and material receipt across schools.
"""

import logging
from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType
from datetime import datetime, timedelta

intelligence_logger = logging.getLogger('intelligence')


class ApplicationStatusTracking(BaseIntelligenceType):
    """Application Status Tracking Intelligence"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-042",
            name="Application Status Tracking",
            description="Tracks application submission status and materials"
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute application status tracking

        Args:
            context: {
                "applications": List[Dict],
                "current_date": str,
                "student_id": str
            }

        Returns:
            {
                "triggered": bool,
                "data": {
                    "status_overview": Dict,
                    "application_statuses": List[Dict],
                    "materials_tracking": Dict,
                    "missing_items": List[Dict],
                    "next_actions": List[Dict],
                    "decisions_summary": Dict
                }
            }
        """
        try:
            applications = context.get("applications", [])
            current_date_str = context.get("current_date", datetime.now().strftime("%Y-%m-%d"))

            try:
                current_date = datetime.strptime(current_date_str, "%Y-%m-%d")
            except:
                current_date = datetime.now()

            # Create status overview
            status_overview = self._create_status_overview(applications, current_date)

            # Track individual application statuses
            application_statuses = self._track_application_statuses(applications, current_date)

            # Track materials
            materials_tracking = self._track_materials(applications)

            # Identify missing items
            missing_items = self._identify_missing_items(applications)

            # Generate next actions
            next_actions = self._generate_next_actions(applications, current_date)

            # Summarize decisions
            decisions_summary = self._summarize_decisions(applications, current_date)

            result = {
                "triggered": True,
                "data": {
                    "status_overview": status_overview,
                    "application_statuses": application_statuses,
                    "materials_tracking": materials_tracking,
                    "missing_items": missing_items,
                    "next_actions": next_actions,
                    "decisions_summary": decisions_summary
                }
            }

            intelligence_logger.info(
                f"TYPE-042 Application Status Tracking completed: {len(applications)} applications"
            )

            return result

        except Exception as e:
            intelligence_logger.error(f"TYPE-042 execution failed: {str(e)}")
            return {"triggered": False, "data": {}, "error": str(e)}

    def _create_status_overview(self, applications: List[Dict], current_date: datetime) -> Dict:
        """Create status overview"""
        total = len(applications)

        status_counts = {
            "not_started": 0,
            "in_progress": 0,
            "submitted": 0,
            "complete": 0,
            "under_review": 0,
            "decision_received": 0
        }

        for app in applications:
            status = app.get("submission_status", "not_started")
            status_counts[status] = status_counts.get(status, 0) + 1

        completion_rate = (status_counts.get("submitted", 0) +
                          status_counts.get("complete", 0) +
                          status_counts.get("under_review", 0) +
                          status_counts.get("decision_received", 0)) / total * 100 if total > 0 else 0

        return {
            "total_applications": total,
            "status_breakdown": status_counts,
            "completion_rate": completion_rate,
            "applications_submitted": status_counts.get("submitted", 0) +
                                     status_counts.get("complete", 0) +
                                     status_counts.get("under_review", 0) +
                                     status_counts.get("decision_received", 0),
            "applications_pending": status_counts.get("not_started", 0) +
                                   status_counts.get("in_progress", 0)
        }

    def _track_application_statuses(self, applications: List[Dict], current_date: datetime) -> List[Dict]:
        """Track individual application statuses"""
        statuses = []

        for app in applications:
            deadline_str = app.get("deadline", "")
            days_until_deadline = None

            if deadline_str:
                try:
                    deadline = datetime.strptime(deadline_str, "%Y-%m-%d")
                    days_until_deadline = (deadline - current_date).days
                except:
                    pass

            submission_date = app.get("submission_date", "")
            verification_level = self._calculate_verification_level(app)

            statuses.append({
                "school_name": app.get("school_name", ""),
                "application_type": app.get("application_type", ""),
                "submission_status": app.get("submission_status", "not_started"),
                "verification_level": verification_level,
                "deadline": deadline_str,
                "days_until_deadline": days_until_deadline,
                "submission_date": submission_date,
                "materials_complete": self._check_materials_complete(app),
                "portal_checked": app.get("portal_last_checked", ""),
                "notes": app.get("status_notes", "")
            })

        return statuses

    def _calculate_verification_level(self, application: Dict) -> str:
        """Calculate verification level (4-level system)"""
        submission_status = application.get("submission_status", "not_started")

        if submission_status == "decision_received":
            return "level_4_complete"
        elif submission_status == "under_review":
            return "level_3_verified"
        elif submission_status == "complete":
            return "level_2_received"
        elif submission_status == "submitted":
            return "level_1_submitted"
        else:
            return "level_0_not_submitted"

    def _check_materials_complete(self, application: Dict) -> bool:
        """Check if all materials are complete"""
        required_materials = {
            "application_form": application.get("application_form_status") == "complete",
            "essays": application.get("essays_status") == "complete",
            "test_scores": application.get("test_scores_status") == "complete",
            "recommendations": application.get("recommendations_status") == "complete",
            "transcripts": application.get("transcripts_status") == "complete"
        }

        if application.get("requires_financial_aid", False):
            required_materials["financial_aid"] = application.get("financial_aid_status") == "complete"

        return all(required_materials.values())

    def _track_materials(self, applications: List[Dict]) -> Dict:
        """Track materials across all applications"""
        materials = {
            "application_forms": {"complete": 0, "pending": 0},
            "essays": {"complete": 0, "pending": 0},
            "test_scores": {"complete": 0, "pending": 0},
            "recommendations": {"complete": 0, "pending": 0},
            "transcripts": {"complete": 0, "pending": 0},
            "financial_aid": {"complete": 0, "pending": 0}
        }

        for app in applications:
            for material_type in ["application_form", "essays", "test_scores", "recommendations", "transcripts"]:
                # Build status key name
                if material_type == "application_form":
                    status_key = "application_form_status"
                elif material_type == "essays":
                    status_key = "essays_status"
                else:
                    status_key = f"{material_type}_status"

                status = app.get(status_key, "pending")

                # Build material key name (handle plurals correctly)
                if material_type == "application_form":
                    material_key = "application_forms"
                elif material_type == "essays":
                    material_key = "essays"
                elif material_type == "test_scores":
                    material_key = "test_scores"
                elif material_type == "recommendations":
                    material_key = "recommendations"
                elif material_type == "transcripts":
                    material_key = "transcripts"
                else:
                    material_key = f"{material_type}s"

                if status == "complete":
                    materials[material_key]["complete"] += 1
                else:
                    materials[material_key]["pending"] += 1

            if app.get("requires_financial_aid", False):
                fin_status = app.get("financial_aid_status", "pending")
                if fin_status == "complete":
                    materials["financial_aid"]["complete"] += 1
                else:
                    materials["financial_aid"]["pending"] += 1

        return materials

    def _identify_missing_items(self, applications: List[Dict]) -> List[Dict]:
        """Identify missing items across applications"""
        missing = []

        for app in applications:
            school_name = app.get("school_name", "")

            material_types = {
                "application_form_status": "Application Form",
                "essays_status": "Essays",
                "test_scores_status": "Test Scores",
                "recommendations_status": "Recommendations",
                "transcripts_status": "Transcripts"
            }

            if app.get("requires_financial_aid", False):
                material_types["financial_aid_status"] = "Financial Aid"

            for status_key, material_name in material_types.items():
                if app.get(status_key, "pending") != "complete":
                    missing.append({
                        "school_name": school_name,
                        "material_type": material_name,
                        "status": app.get(status_key, "pending"),
                        "priority": self._calculate_missing_item_priority(app, status_key)
                    })

        missing.sort(key=lambda x: (0 if x["priority"] == "critical" else 1 if x["priority"] == "high" else 2))
        return missing

    def _calculate_missing_item_priority(self, application: Dict, material_key: str) -> str:
        """Calculate priority for missing item"""
        submission_status = application.get("submission_status", "not_started")

        if submission_status in ["submitted", "complete", "under_review"]:
            return "critical"
        elif submission_status == "in_progress":
            return "high"
        else:
            return "medium"

    def _generate_next_actions(self, applications: List[Dict], current_date: datetime) -> List[Dict]:
        """Generate next actions needed"""
        actions = []

        for app in applications:
            school_name = app.get("school_name", "")
            submission_status = app.get("submission_status", "not_started")

            if submission_status == "not_started":
                actions.append({
                    "school_name": school_name,
                    "action": "Begin application",
                    "priority": "high",
                    "category": "start"
                })
            elif submission_status == "in_progress":
                missing = self._get_missing_materials(app)
                if missing:
                    actions.append({
                        "school_name": school_name,
                        "action": f"Complete {missing[0]}",
                        "priority": "high",
                        "category": "materials"
                    })
            elif submission_status == "submitted":
                portal_checked = app.get("portal_last_checked", "")
                if not portal_checked or self._needs_portal_check(portal_checked, current_date):
                    actions.append({
                        "school_name": school_name,
                        "action": "Check application portal",
                        "priority": "medium",
                        "category": "verification"
                    })

        actions.sort(key=lambda x: (0 if x["priority"] == "critical" else 1 if x["priority"] == "high" else 2))
        return actions[:10]  # Return top 10 actions

    def _get_missing_materials(self, application: Dict) -> List[str]:
        """Get list of missing materials for an application"""
        missing = []

        material_types = {
            "application_form_status": "application form",
            "essays_status": "essays",
            "test_scores_status": "test scores",
            "recommendations_status": "recommendations",
            "transcripts_status": "transcripts"
        }

        for status_key, material_name in material_types.items():
            if application.get(status_key, "pending") != "complete":
                missing.append(material_name)

        return missing

    def _needs_portal_check(self, last_checked: str, current_date: datetime) -> bool:
        """Check if portal needs to be checked"""
        if not last_checked:
            return True

        try:
            last_check = datetime.strptime(last_checked, "%Y-%m-%d")
            days_since = (current_date - last_check).days
            return days_since >= 7
        except:
            return True

    def _summarize_decisions(self, applications: List[Dict], current_date: datetime) -> Dict:
        """Summarize decision status"""
        decisions = {
            "received": 0,
            "pending": 0,
            "accepted": 0,
            "waitlisted": 0,
            "deferred": 0,
            "denied": 0
        }

        decision_list = []

        for app in applications:
            decision = app.get("decision", "")

            if decision:
                decisions["received"] += 1
                decisions[decision] = decisions.get(decision, 0) + 1

                decision_list.append({
                    "school_name": app.get("school_name", ""),
                    "decision": decision,
                    "decision_date": app.get("decision_date", ""),
                    "notification_method": app.get("notification_method", "")
                })
            else:
                submission_status = app.get("submission_status", "not_started")
                if submission_status in ["submitted", "complete", "under_review"]:
                    decisions["pending"] += 1

        return {
            "decisions_summary": decisions,
            "decisions_list": decision_list,
            "acceptance_rate": (decisions["accepted"] / decisions["received"] * 100)
                              if decisions["received"] > 0 else 0
        }
