"""TYPE-041: Application Checklist Generation

Generates comprehensive checklists for each application with all requirements.
"""

import logging
from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType
from datetime import datetime, timedelta

intelligence_logger = logging.getLogger('intelligence')


class ApplicationChecklistGeneration(BaseIntelligenceType):
    """Application Checklist Generation Intelligence"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-041",
            name="Application Checklist Generation",
            description="Generates comprehensive checklists for applications"
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute application checklist generation

        Args:
            context: {
                "application": Dict,
                "student_profile": Dict,
                "current_date": str,
                "student_id": str
            }

        Returns:
            {
                "triggered": bool,
                "data": {
                    "checklist_overview": Dict,
                    "task_categories": Dict,
                    "all_tasks": List[Dict],
                    "critical_items": List[Dict],
                    "upcoming_tasks": List[Dict],
                    "completion_progress": Dict,
                    "task_dependencies": List[Dict]
                }
            }
        """
        try:
            application = context.get("application", {})
            student_profile = context.get("student_profile", {})
            current_date_str = context.get("current_date", datetime.now().strftime("%Y-%m-%d"))

            try:
                current_date = datetime.strptime(current_date_str, "%Y-%m-%d")
            except:
                current_date = datetime.now()

            # Generate all tasks
            all_tasks = self._generate_all_tasks(application, student_profile, current_date)

            # Organize by category
            task_categories = self._organize_by_category(all_tasks)

            # Create checklist overview
            checklist_overview = self._create_checklist_overview(all_tasks, application)

            # Identify critical items
            critical_items = self._identify_critical_items(all_tasks, current_date)

            # Identify upcoming tasks
            upcoming_tasks = self._identify_upcoming_tasks(all_tasks, current_date)

            # Calculate completion progress
            completion_progress = self._calculate_completion_progress(all_tasks)

            # Map task dependencies
            task_dependencies = self._map_task_dependencies(all_tasks)

            result = {
                "triggered": True,
                "data": {
                    "checklist_overview": checklist_overview,
                    "task_categories": task_categories,
                    "all_tasks": all_tasks,
                    "critical_items": critical_items,
                    "upcoming_tasks": upcoming_tasks,
                    "completion_progress": completion_progress,
                    "task_dependencies": task_dependencies
                }
            }

            intelligence_logger.info(
                f"TYPE-041 Application Checklist Generation completed: {len(all_tasks)} tasks"
            )

            return result

        except Exception as e:
            intelligence_logger.error(f"TYPE-041 execution failed: {str(e)}")
            return {"triggered": False, "data": {}, "error": str(e)}

    def _generate_all_tasks(self, application: Dict, student_profile: Dict, current_date: datetime) -> List[Dict]:
        """Generate all tasks for the application"""
        tasks = []

        # Pre-application research tasks
        tasks.extend(self._generate_research_tasks(application, current_date))

        # Essay tasks
        tasks.extend(self._generate_essay_tasks(application, current_date))

        # Test score tasks
        tasks.extend(self._generate_test_score_tasks(application, student_profile, current_date))

        # Recommendation tasks
        tasks.extend(self._generate_recommendation_tasks(application, current_date))

        # Transcript tasks
        tasks.extend(self._generate_transcript_tasks(application, current_date))

        # Financial aid tasks
        tasks.extend(self._generate_financial_aid_tasks(application, current_date))

        # Application form tasks
        tasks.extend(self._generate_application_form_tasks(application, current_date))

        # Review and submission tasks
        tasks.extend(self._generate_submission_tasks(application, current_date))

        # Post-submission tasks
        tasks.extend(self._generate_post_submission_tasks(application, current_date))

        return tasks

    def _generate_research_tasks(self, application: Dict, current_date: datetime) -> List[Dict]:
        """Generate pre-application research tasks"""
        school_name = application.get("school_name", "")

        return [
            {
                "task_id": "research_001",
                "category": "pre_application",
                "title": f"Research {school_name} requirements",
                "description": "Review all application requirements and deadlines",
                "priority": "high",
                "estimated_hours": 1,
                "status": "pending",
                "due_date": (current_date + timedelta(days=3)).strftime("%Y-%m-%d"),
                "dependencies": []
            },
            {
                "task_id": "research_002",
                "category": "pre_application",
                "title": f"Review {school_name} essays prompts",
                "description": "Read and understand all essay prompts",
                "priority": "high",
                "estimated_hours": 1,
                "status": "pending",
                "due_date": (current_date + timedelta(days=3)).strftime("%Y-%m-%d"),
                "dependencies": ["research_001"]
            }
        ]

    def _generate_essay_tasks(self, application: Dict, current_date: datetime) -> List[Dict]:
        """Generate essay-related tasks"""
        essays_required = application.get("essays_required", 0)
        tasks = []

        for i in range(essays_required):
            tasks.append({
                "task_id": f"essay_{i+1:03d}",
                "category": "essays",
                "title": f"Complete essay {i+1}",
                "description": f"Write and finalize essay {i+1}",
                "priority": "critical",
                "estimated_hours": 8,
                "status": "pending",
                "due_date": (current_date + timedelta(days=14)).strftime("%Y-%m-%d"),
                "dependencies": ["research_002"]
            })

        return tasks

    def _generate_test_score_tasks(self, application: Dict, student_profile: Dict, current_date: datetime) -> List[Dict]:
        """Generate test score submission tasks"""
        return [
            {
                "task_id": "test_001",
                "category": "test_scores",
                "title": "Send official SAT/ACT scores",
                "description": "Request official test score reports",
                "priority": "high",
                "estimated_hours": 1,
                "status": "pending",
                "due_date": (current_date + timedelta(days=21)).strftime("%Y-%m-%d"),
                "dependencies": ["research_001"]
            }
        ]

    def _generate_recommendation_tasks(self, application: Dict, current_date: datetime) -> List[Dict]:
        """Generate recommendation-related tasks"""
        recommendations_required = application.get("recommendations_required", 2)
        tasks = []

        for i in range(recommendations_required):
            tasks.append({
                "task_id": f"rec_{i+1:03d}",
                "category": "recommendations",
                "title": f"Request recommendation {i+1}",
                "description": f"Request and follow up on recommendation letter {i+1}",
                "priority": "high",
                "estimated_hours": 2,
                "status": "pending",
                "due_date": (current_date + timedelta(days=10)).strftime("%Y-%m-%d"),
                "dependencies": ["research_001"]
            })

        return tasks

    def _generate_transcript_tasks(self, application: Dict, current_date: datetime) -> List[Dict]:
        """Generate transcript-related tasks"""
        return [
            {
                "task_id": "transcript_001",
                "category": "transcripts",
                "title": "Request official transcript",
                "description": "Request official high school transcript",
                "priority": "high",
                "estimated_hours": 1,
                "status": "pending",
                "due_date": (current_date + timedelta(days=14)).strftime("%Y-%m-%d"),
                "dependencies": ["research_001"]
            }
        ]

    def _generate_financial_aid_tasks(self, application: Dict, current_date: datetime) -> List[Dict]:
        """Generate financial aid tasks"""
        if not application.get("requires_financial_aid", False):
            return []

        return [
            {
                "task_id": "finaid_001",
                "category": "financial_aid",
                "title": "Complete FAFSA",
                "description": "Submit Free Application for Federal Student Aid",
                "priority": "high",
                "estimated_hours": 3,
                "status": "pending",
                "due_date": (current_date + timedelta(days=14)).strftime("%Y-%m-%d"),
                "dependencies": ["research_001"]
            },
            {
                "task_id": "finaid_002",
                "category": "financial_aid",
                "title": "Complete CSS Profile",
                "description": "Submit CSS Profile for institutional aid",
                "priority": "high",
                "estimated_hours": 2,
                "status": "pending",
                "due_date": (current_date + timedelta(days=14)).strftime("%Y-%m-%d"),
                "dependencies": ["research_001"]
            }
        ]

    def _generate_application_form_tasks(self, application: Dict, current_date: datetime) -> List[Dict]:
        """Generate application form tasks"""
        return [
            {
                "task_id": "form_001",
                "category": "application_form",
                "title": "Complete application form",
                "description": "Fill out all sections of the application",
                "priority": "critical",
                "estimated_hours": 4,
                "status": "pending",
                "due_date": (current_date + timedelta(days=21)).strftime("%Y-%m-%d"),
                "dependencies": ["research_001"]
            },
            {
                "task_id": "form_002",
                "category": "application_form",
                "title": "Upload activities list",
                "description": "Complete and upload extracurricular activities",
                "priority": "high",
                "estimated_hours": 2,
                "status": "pending",
                "due_date": (current_date + timedelta(days=21)).strftime("%Y-%m-%d"),
                "dependencies": ["form_001"]
            }
        ]

    def _generate_submission_tasks(self, application: Dict, current_date: datetime) -> List[Dict]:
        """Generate review and submission tasks"""
        deadline_str = application.get("deadline", "")

        try:
            deadline = datetime.strptime(deadline_str, "%Y-%m-%d")
            review_due = (deadline - timedelta(days=3)).strftime("%Y-%m-%d")
            submit_due = (deadline - timedelta(days=1)).strftime("%Y-%m-%d")
        except:
            review_due = (current_date + timedelta(days=25)).strftime("%Y-%m-%d")
            submit_due = (current_date + timedelta(days=27)).strftime("%Y-%m-%d")

        return [
            {
                "task_id": "review_001",
                "category": "review",
                "title": "Review entire application",
                "description": "Complete final review of all materials",
                "priority": "critical",
                "estimated_hours": 2,
                "status": "pending",
                "due_date": review_due,
                "dependencies": ["form_002"]
            },
            {
                "task_id": "submit_001",
                "category": "submission",
                "title": "Submit application",
                "description": "Submit completed application before deadline",
                "priority": "critical",
                "estimated_hours": 1,
                "status": "pending",
                "due_date": submit_due,
                "dependencies": ["review_001"]
            }
        ]

    def _generate_post_submission_tasks(self, application: Dict, current_date: datetime) -> List[Dict]:
        """Generate post-submission tasks"""
        return [
            {
                "task_id": "post_001",
                "category": "post_submission",
                "title": "Verify application receipt",
                "description": "Confirm application was received",
                "priority": "high",
                "estimated_hours": 0.5,
                "status": "pending",
                "due_date": (current_date + timedelta(days=31)).strftime("%Y-%m-%d"),
                "dependencies": ["submit_001"]
            },
            {
                "task_id": "post_002",
                "category": "post_submission",
                "title": "Monitor application portal",
                "description": "Check portal for missing materials",
                "priority": "medium",
                "estimated_hours": 0.5,
                "status": "pending",
                "due_date": (current_date + timedelta(days=35)).strftime("%Y-%m-%d"),
                "dependencies": ["post_001"]
            }
        ]

    def _organize_by_category(self, tasks: List[Dict]) -> Dict:
        """Organize tasks by category"""
        categories = {}

        for task in tasks:
            category = task.get("category", "other")
            if category not in categories:
                categories[category] = []
            categories[category].append(task)

        return categories

    def _create_checklist_overview(self, tasks: List[Dict], application: Dict) -> Dict:
        """Create checklist overview"""
        total_tasks = len(tasks)
        completed = sum(1 for t in tasks if t.get("status") == "completed")
        pending = sum(1 for t in tasks if t.get("status") == "pending")
        in_progress = sum(1 for t in tasks if t.get("status") == "in_progress")

        total_hours = sum(t.get("estimated_hours", 0) for t in tasks)

        return {
            "school_name": application.get("school_name", ""),
            "application_type": application.get("application_type", ""),
            "deadline": application.get("deadline", ""),
            "total_tasks": total_tasks,
            "tasks_completed": completed,
            "tasks_pending": pending,
            "tasks_in_progress": in_progress,
            "completion_percentage": (completed / total_tasks * 100) if total_tasks > 0 else 0,
            "total_estimated_hours": total_hours
        }

    def _identify_critical_items(self, tasks: List[Dict], current_date: datetime) -> List[Dict]:
        """Identify critical items that need immediate attention"""
        critical = []

        for task in tasks:
            if task.get("priority") == "critical" and task.get("status") == "pending":
                due_date_str = task.get("due_date", "")
                if due_date_str:
                    try:
                        due_date = datetime.strptime(due_date_str, "%Y-%m-%d")
                        days_until = (due_date - current_date).days

                        if days_until <= 7:
                            critical.append({
                                **task,
                                "days_until_due": days_until,
                                "urgency": "critical" if days_until <= 3 else "high"
                            })
                    except:
                        pass

        critical.sort(key=lambda x: x.get("days_until_due", 999))
        return critical

    def _identify_upcoming_tasks(self, tasks: List[Dict], current_date: datetime) -> List[Dict]:
        """Identify upcoming tasks ready to start"""
        upcoming = []

        for task in tasks:
            if task.get("status") == "pending":
                # Check if dependencies are met
                dependencies = task.get("dependencies", [])
                dependencies_met = all(
                    any(t.get("task_id") == dep and t.get("status") == "completed" for t in tasks)
                    for dep in dependencies
                ) if dependencies else True

                if dependencies_met or not dependencies:
                    upcoming.append(task)

        return upcoming[:5]  # Return top 5 upcoming tasks

    def _calculate_completion_progress(self, tasks: List[Dict]) -> Dict:
        """Calculate completion progress"""
        if not tasks:
            return {"overall_progress": 0, "category_progress": {}}

        total_tasks = len(tasks)
        completed = sum(1 for t in tasks if t.get("status") == "completed")

        category_progress = {}
        categories = set(t.get("category") for t in tasks)

        for category in categories:
            category_tasks = [t for t in tasks if t.get("category") == category]
            category_completed = sum(1 for t in category_tasks if t.get("status") == "completed")
            category_progress[category] = {
                "total": len(category_tasks),
                "completed": category_completed,
                "percentage": (category_completed / len(category_tasks) * 100) if category_tasks else 0
            }

        return {
            "overall_progress": (completed / total_tasks * 100) if total_tasks > 0 else 0,
            "category_progress": category_progress
        }

    def _map_task_dependencies(self, tasks: List[Dict]) -> List[Dict]:
        """Map task dependencies"""
        dependencies = []

        for task in tasks:
            task_dependencies = task.get("dependencies", [])
            if task_dependencies:
                for dep_id in task_dependencies:
                    dependencies.append({
                        "task_id": task.get("task_id"),
                        "depends_on": dep_id,
                        "task_title": task.get("title"),
                        "dependency_met": any(
                            t.get("task_id") == dep_id and t.get("status") == "completed"
                            for t in tasks
                        )
                    })

        return dependencies
