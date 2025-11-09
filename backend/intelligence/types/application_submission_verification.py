"""TYPE-044: Application Submission Verification

Verifies submission completeness and receipt confirmation.
"""

import logging
from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType
from datetime import datetime, timedelta

intelligence_logger = logging.getLogger('intelligence')


class ApplicationSubmissionVerification(BaseIntelligenceType):
    """Application Submission Verification Intelligence"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-044",
            name="Application Submission Verification",
            description="Verifies application submission completeness"
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute application submission verification

        Args:
            context: {
                "application": Dict,
                "current_date": str,
                "student_id": str
            }

        Returns:
            {
                "triggered": bool,
                "data": {
                    "verification_overview": Dict,
                    "verification_level": str,
                    "completeness_checklist": Dict,
                    "submission_confirmation": Dict,
                    "receipt_verification": Dict,
                    "identified_issues": List[Dict],
                    "follow_up_actions": List[Dict]
                }
            }
        """
        try:
            application = context.get("application", {})
            current_date_str = context.get("current_date", datetime.now().strftime("%Y-%m-%d"))

            try:
                current_date = datetime.strptime(current_date_str, "%Y-%m-%d")
            except:
                current_date = datetime.now()

            # Determine verification level (4-level system)
            verification_level = self._determine_verification_level(application)

            # Create verification overview
            verification_overview = self._create_verification_overview(application, verification_level)

            # Run completeness checklist
            completeness_checklist = self._run_completeness_checklist(application)

            # Verify submission confirmation
            submission_confirmation = self._verify_submission_confirmation(application, current_date)

            # Verify receipt
            receipt_verification = self._verify_receipt(application, current_date)

            # Identify issues
            identified_issues = self._identify_issues(application, completeness_checklist, receipt_verification)

            # Generate follow-up actions
            follow_up_actions = self._generate_follow_up_actions(identified_issues, application, current_date)

            result = {
                "triggered": True,
                "data": {
                    "verification_overview": verification_overview,
                    "verification_level": verification_level,
                    "completeness_checklist": completeness_checklist,
                    "submission_confirmation": submission_confirmation,
                    "receipt_verification": receipt_verification,
                    "identified_issues": identified_issues,
                    "follow_up_actions": follow_up_actions
                }
            }

            intelligence_logger.info(
                f"TYPE-044 Application Submission Verification completed: Level {verification_level}"
            )

            return result

        except Exception as e:
            intelligence_logger.error(f"TYPE-044 execution failed: {str(e)}")
            return {"triggered": False, "data": {}, "error": str(e)}

    def _determine_verification_level(self, application: Dict) -> str:
        """Determine verification level (4-level system)

        Level 1: Submitted - Application submitted but not confirmed received
        Level 2: Received - Receipt confirmed by school
        Level 3: Complete - All materials received and verified complete
        Level 4: Under Review - Application confirmed under admissions review
        """
        submission_status = application.get("submission_status", "not_started")

        if submission_status == "under_review":
            return "level_4_under_review"
        elif submission_status == "complete" or application.get("materials_verified_complete", False):
            return "level_3_complete"
        elif submission_status == "submitted" and application.get("receipt_confirmed", False):
            return "level_2_received"
        elif submission_status == "submitted":
            return "level_1_submitted"
        else:
            return "level_0_not_submitted"

    def _create_verification_overview(self, application: Dict, verification_level: str) -> Dict:
        """Create verification overview"""
        level_descriptions = {
            "level_0_not_submitted": "Application not yet submitted",
            "level_1_submitted": "Application submitted, awaiting receipt confirmation",
            "level_2_received": "Receipt confirmed by school",
            "level_3_complete": "All materials received and verified complete",
            "level_4_under_review": "Application confirmed under admissions review"
        }

        return {
            "school_name": application.get("school_name", ""),
            "application_type": application.get("application_type", ""),
            "verification_level": verification_level,
            "level_description": level_descriptions.get(verification_level, "Unknown"),
            "submission_date": application.get("submission_date", ""),
            "last_verified": application.get("last_verified_date", ""),
            "overall_status": self._calculate_overall_status(verification_level)
        }

    def _calculate_overall_status(self, verification_level: str) -> str:
        """Calculate overall status"""
        if verification_level == "level_4_under_review":
            return "excellent"
        elif verification_level == "level_3_complete":
            return "good"
        elif verification_level == "level_2_received":
            return "fair"
        elif verification_level == "level_1_submitted":
            return "needs_attention"
        else:
            return "incomplete"

    def _run_completeness_checklist(self, application: Dict) -> Dict:
        """Run comprehensive completeness checklist"""
        checklist = {}

        # Application form
        checklist["application_form"] = self._check_component(
            application.get("application_form_status"),
            application.get("application_form_submitted_date")
        )

        # Essays
        checklist["essays"] = self._check_component(
            application.get("essays_status"),
            application.get("essays_submitted_date"),
            required_count=application.get("essays_required", 0)
        )

        # Test scores
        checklist["test_scores"] = self._check_component(
            application.get("test_scores_status"),
            application.get("test_scores_sent_date")
        )

        # Recommendations
        checklist["recommendations"] = self._check_component(
            application.get("recommendations_status"),
            application.get("recommendations_submitted_date"),
            required_count=application.get("recommendations_required", 2)
        )

        # Transcripts
        checklist["transcripts"] = self._check_component(
            application.get("transcripts_status"),
            application.get("transcripts_sent_date")
        )

        # Financial aid (if applicable)
        if application.get("requires_financial_aid", False):
            checklist["financial_aid"] = self._check_component(
                application.get("financial_aid_status"),
                application.get("financial_aid_submitted_date")
            )

        # Application fee
        checklist["application_fee"] = self._check_component(
            application.get("fee_status"),
            application.get("fee_paid_date")
        )

        # Calculate completion percentage
        total_items = len(checklist)
        complete_items = sum(1 for item in checklist.values() if item.get("status") == "complete")

        checklist["_summary"] = {
            "total_components": total_items,
            "complete_components": complete_items,
            "completion_percentage": (complete_items / total_items * 100) if total_items > 0 else 0,
            "all_components_complete": complete_items == total_items
        }

        return checklist

    def _check_component(self, status: str = None, submitted_date: str = None, required_count: int = None) -> Dict:
        """Check individual component status"""
        component_status = status or "pending"

        result = {
            "status": component_status,
            "submitted": component_status in ["complete", "submitted"],
            "submitted_date": submitted_date or "",
            "verified": component_status == "complete"
        }

        if required_count is not None:
            result["required_count"] = required_count

        return result

    def _verify_submission_confirmation(self, application: Dict, current_date: datetime) -> Dict:
        """Verify submission confirmation"""
        submission_date_str = application.get("submission_date", "")
        confirmation_received = application.get("submission_confirmation_received", False)
        confirmation_number = application.get("confirmation_number", "")

        if not submission_date_str:
            return {
                "confirmed": False,
                "status": "not_submitted",
                "message": "Application not yet submitted"
            }

        try:
            submission_date = datetime.strptime(submission_date_str, "%Y-%m-%d")
            days_since_submission = (current_date - submission_date).days
        except:
            days_since_submission = 0

        if confirmation_received and confirmation_number:
            return {
                "confirmed": True,
                "status": "confirmed",
                "confirmation_number": confirmation_number,
                "submission_date": submission_date_str,
                "days_since_submission": days_since_submission,
                "message": "Submission confirmed"
            }
        elif days_since_submission > 3:
            return {
                "confirmed": False,
                "status": "needs_attention",
                "submission_date": submission_date_str,
                "days_since_submission": days_since_submission,
                "message": f"No confirmation received after {days_since_submission} days"
            }
        else:
            return {
                "confirmed": False,
                "status": "pending",
                "submission_date": submission_date_str,
                "days_since_submission": days_since_submission,
                "message": "Awaiting confirmation (normal processing time)"
            }

    def _verify_receipt(self, application: Dict, current_date: datetime) -> Dict:
        """Verify receipt of all materials"""
        receipt_confirmations = {
            "application_form": application.get("application_form_received", False),
            "essays": application.get("essays_received", False),
            "test_scores": application.get("test_scores_received", False),
            "recommendations": application.get("recommendations_received", False),
            "transcripts": application.get("transcripts_received", False)
        }

        if application.get("requires_financial_aid", False):
            receipt_confirmations["financial_aid"] = application.get("financial_aid_received", False)

        total_components = len(receipt_confirmations)
        received_components = sum(1 for received in receipt_confirmations.values() if received)

        all_received = received_components == total_components

        return {
            "all_materials_received": all_received,
            "received_components": received_components,
            "total_components": total_components,
            "receipt_percentage": (received_components / total_components * 100) if total_components > 0 else 0,
            "component_status": receipt_confirmations,
            "last_portal_check": application.get("portal_last_checked", ""),
            "portal_check_needed": self._check_portal_check_needed(application, current_date)
        }

    def _check_portal_check_needed(self, application: Dict, current_date: datetime) -> bool:
        """Check if portal needs to be checked"""
        last_check_str = application.get("portal_last_checked", "")

        if not last_check_str:
            return True

        try:
            last_check = datetime.strptime(last_check_str, "%Y-%m-%d")
            days_since_check = (current_date - last_check).days
            return days_since_check >= 7
        except:
            return True

    def _identify_issues(self, application: Dict, completeness: Dict, receipt: Dict) -> List[Dict]:
        """Identify issues with submission"""
        issues = []

        # Check for incomplete components
        for component, details in completeness.items():
            if component == "_summary":
                continue

            if not details.get("submitted", False):
                issues.append({
                    "issue_type": "incomplete_component",
                    "severity": "high",
                    "component": component,
                    "description": f"{component.replace('_', ' ').title()} not submitted",
                    "action_required": f"Submit {component.replace('_', ' ')}"
                })

        # Check for unreceived materials
        if not receipt.get("all_materials_received", False):
            unreceived = [
                comp for comp, received in receipt.get("component_status", {}).items()
                if not received
            ]

            if unreceived:
                issues.append({
                    "issue_type": "materials_not_received",
                    "severity": "medium",
                    "components": unreceived,
                    "description": f"{len(unreceived)} materials not confirmed received",
                    "action_required": "Check application portal for missing materials"
                })

        # Check portal check needed
        if receipt.get("portal_check_needed", False):
            issues.append({
                "issue_type": "portal_check_overdue",
                "severity": "low",
                "description": "Application portal has not been checked recently",
                "action_required": "Check application portal for updates"
            })

        # Check for deadline concerns
        deadline_str = application.get("deadline", "")
        submission_status = application.get("submission_status", "not_started")

        if deadline_str and submission_status != "submitted":
            try:
                deadline = datetime.strptime(deadline_str, "%Y-%m-%d")
                current_date = datetime.now()
                days_until = (deadline - current_date).days

                if days_until < 0:
                    issues.append({
                        "issue_type": "deadline_passed",
                        "severity": "critical",
                        "description": f"Deadline passed {abs(days_until)} days ago",
                        "action_required": "Contact admissions office immediately"
                    })
                elif days_until <= 3:
                    issues.append({
                        "issue_type": "deadline_imminent",
                        "severity": "critical",
                        "description": f"Deadline in {days_until} days",
                        "action_required": "Submit application immediately"
                    })
            except:
                pass

        return issues

    def _generate_follow_up_actions(self, issues: List[Dict], application: Dict, current_date: datetime) -> List[Dict]:
        """Generate follow-up actions based on issues"""
        actions = []

        # Convert issues to actions
        for issue in issues:
            actions.append({
                "action": issue.get("action_required", ""),
                "priority": self._convert_severity_to_priority(issue.get("severity", "low")),
                "category": issue.get("issue_type", ""),
                "deadline": self._calculate_action_deadline(issue, current_date),
                "details": issue.get("description", "")
            })

        # Add standard follow-up actions
        submission_status = application.get("submission_status", "not_started")

        if submission_status == "submitted":
            actions.append({
                "action": "Monitor application portal weekly",
                "priority": "medium",
                "category": "monitoring",
                "deadline": (current_date + timedelta(days=7)).strftime("%Y-%m-%d"),
                "details": "Regular portal checks until all materials confirmed"
            })

        if not application.get("thank_you_note_sent", False):
            actions.append({
                "action": "Send thank you notes to recommenders",
                "priority": "low",
                "category": "courtesy",
                "deadline": (current_date + timedelta(days=14)).strftime("%Y-%m-%d"),
                "details": "Thank recommenders for their support"
            })

        # Sort by priority
        priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        actions.sort(key=lambda x: priority_order.get(x.get("priority", "low"), 3))

        return actions

    def _convert_severity_to_priority(self, severity: str) -> str:
        """Convert issue severity to action priority"""
        severity_map = {
            "critical": "critical",
            "high": "high",
            "medium": "medium",
            "low": "low"
        }
        return severity_map.get(severity, "medium")

    def _calculate_action_deadline(self, issue: Dict, current_date: datetime) -> str:
        """Calculate deadline for action based on severity"""
        severity = issue.get("severity", "low")

        deadline_days = {
            "critical": 1,
            "high": 3,
            "medium": 7,
            "low": 14
        }

        days = deadline_days.get(severity, 7)
        deadline = current_date + timedelta(days=days)

        return deadline.strftime("%Y-%m-%d")
