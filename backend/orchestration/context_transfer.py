"""
Context Transfer

Transform and transfer context between agents to ensure compatibility.
Maps data structures from one agent format to another.
"""

from typing import Dict, Any, Optional, List
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ContextTransfer:
    """
    Transform context between agents.

    Each agent has its own expected context format. This class handles
    transforming data from one agent's output format to another agent's
    input format.
    """

    def __init__(self):
        """Initialize context transfer"""
        self.transfer_history: List[Dict[str, Any]] = []

    def transfer(
        self,
        source_agent: str,
        target_agent: str,
        source_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Transfer context from source agent to target agent

        Args:
            source_agent: Agent that generated the context
            target_agent: Agent that will receive the context
            source_context: Context data from source agent

        Returns:
            Transformed context for target agent
        """
        transfer_method = f"_transfer_{source_agent}_to_{target_agent}"

        # Check if specific transfer method exists
        if hasattr(self, transfer_method):
            method = getattr(self, transfer_method)
            transformed = method(source_context)
        else:
            # Use generic transfer
            transformed = self._generic_transfer(source_agent, target_agent, source_context)

        # Log transfer
        self._log_transfer(source_agent, target_agent, source_context, transformed)

        return transformed

    def _generic_transfer(
        self,
        source_agent: str,
        target_agent: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generic context transfer (pass-through with metadata)

        Args:
            source_agent: Source agent name
            target_agent: Target agent name
            context: Context to transfer

        Returns:
            Context with transfer metadata
        """
        return {
            **context,
            '_transfer_metadata': {
                'source_agent': source_agent,
                'target_agent': target_agent,
                'transferred_at': datetime.utcnow().isoformat()
            }
        }

    # Assessment → GamePlan
    def _transfer_assessment_to_gameplan(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transfer context from Assessment agent to GamePlan agent

        Assessment output includes:
        - Academic profile (GPA, test scores, courses)
        - Extracurricular activities
        - Target universities
        - Strengths and weaknesses

        GamePlan needs:
        - Goals (derived from assessment)
        - Current status (from assessment findings)
        - Timeline preferences
        """
        return {
            'goals': {
                'target_universities': context.get('target_universities', []),
                'target_gpa': context.get('target_gpa'),
                'target_test_scores': context.get('target_test_scores', {}),
                'extracurricular_goals': context.get('ec_recommendations', [])
            },
            'current_status': {
                'gpa': context.get('current_gpa'),
                'test_scores': context.get('test_scores', {}),
                'grade_level': context.get('grade_level'),
                'strengths': context.get('strengths', []),
                'areas_for_improvement': context.get('weaknesses', [])
            },
            'assessment_complete': True,
            'assessment_date': context.get('completed_at', datetime.utcnow().isoformat())
        }

    # Assessment → Execution
    def _transfer_assessment_to_execution(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transfer context from Assessment agent to Execution agent

        Execution needs:
        - Current academic standing
        - Prioritized action items from assessment
        - Schedule constraints
        """
        return {
            'academic_profile': {
                'gpa': context.get('current_gpa'),
                'grade_level': context.get('grade_level'),
                'test_scores': context.get('test_scores', {})
            },
            'priorities': context.get('recommended_priorities', []),
            'constraints': {
                'time_available': context.get('weekly_hours_available'),
                'commitments': context.get('current_commitments', [])
            }
        }

    # GamePlan → Execution
    def _transfer_gameplan_to_execution(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transfer context from GamePlan agent to Execution agent

        GamePlan output includes:
        - Strategic roadmap
        - Quarterly goals
        - Timeline with milestones

        Execution needs:
        - Actionable weekly tasks
        - Deadlines
        - Priorities
        """
        return {
            'roadmap': context.get('roadmap', {}),
            'current_quarter_goals': self._extract_current_quarter_goals(context),
            'upcoming_deadlines': self._extract_deadlines(context),
            'priorities': context.get('priorities', []),
            'gameplan_created_at': context.get('created_at', datetime.utcnow().isoformat())
        }

    # Execution → Awards
    def _transfer_execution_to_awards(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transfer context from Execution agent to Awards agent

        Execution provides:
        - Completed activities
        - Skills developed
        - Time availability

        Awards needs:
        - Accomplishments for matching
        - Available time for applications
        """
        return {
            'accomplishments': context.get('completed_actions', []),
            'skills': context.get('skills_developed', []),
            'availability': {
                'weekly_hours': context.get('available_hours'),
                'commitment_level': context.get('commitment_level', 'moderate')
            },
            'progress': {
                'weeks_completed': context.get('weeks_completed', 0),
                'actions_completed': context.get('actions_completed', 0)
            }
        }

    # Execution → Programs
    def _transfer_execution_to_programs(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transfer context from Execution agent to Programs agent

        Programs needs:
        - Academic achievements
        - Interests
        - Summer availability
        """
        return {
            'academic_achievements': context.get('academic_progress', {}),
            'interests': context.get('focus_areas', []),
            'availability': {
                'summer_available': context.get('summer_available', True),
                'commitment_level': context.get('commitment_level', 'moderate')
            }
        }

    # Execution → Scholarships
    def _transfer_execution_to_scholarships(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transfer context from Execution agent to Scholarships agent

        Scholarships needs:
        - Financial need info
        - Achievements
        - Demographics
        """
        return {
            'achievements': context.get('completed_actions', []),
            'financial_need': context.get('financial_info', {}),
            'demographics': context.get('student_demographics', {}),
            'academic_record': context.get('academic_progress', {})
        }

    # Awards → Execution
    def _transfer_awards_to_execution(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transfer context from Awards agent to Execution agent

        Awards provides:
        - Recommended awards
        - Application deadlines
        - Essay requirements

        Execution needs:
        - Tasks to schedule
        - Deadlines to track
        """
        return {
            'new_tasks': self._convert_awards_to_tasks(context),
            'deadlines': context.get('deadlines', []),
            'award_targets': context.get('recommended_awards', [])
        }

    # Programs → Execution
    def _transfer_programs_to_execution(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transfer context from Programs agent to Execution agent

        Programs provides:
        - Recommended programs
        - Application deadlines
        - Requirements

        Execution needs:
        - Tasks to schedule
        """
        return {
            'new_tasks': self._convert_programs_to_tasks(context),
            'deadlines': context.get('deadlines', []),
            'program_targets': context.get('recommended_programs', [])
        }

    # Scholarships → Execution
    def _transfer_scholarships_to_execution(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transfer context from Scholarships agent to Execution agent

        Scholarships provides:
        - Recommended scholarships
        - Deadlines
        - Requirements

        Execution needs:
        - Tasks to schedule
        """
        return {
            'new_tasks': self._convert_scholarships_to_tasks(context),
            'deadlines': context.get('deadlines', []),
            'scholarship_targets': context.get('recommended_scholarships', [])
        }

    # Extracurriculars → Execution
    def _transfer_extracurriculars_to_execution(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transfer context from Extracurriculars agent to Execution agent

        Extracurriculars provides:
        - EC recommendations
        - Time commitments
        - Impact assessment

        Execution needs:
        - Activities to schedule
        - Time allocations
        """
        return {
            'new_activities': context.get('recommended_ecs', []),
            'time_allocations': self._extract_time_commitments(context),
            'ec_goals': context.get('ec_goals', [])
        }

    # Helper methods
    def _extract_current_quarter_goals(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract current quarter goals from gameplan context"""
        timeline = context.get('timeline', {})
        current_date = datetime.utcnow()

        # Find current quarter
        for quarter, goals in timeline.items():
            quarter_start = datetime.fromisoformat(goals.get('start_date', ''))
            quarter_end = datetime.fromisoformat(goals.get('end_date', ''))

            if quarter_start <= current_date <= quarter_end:
                return goals.get('goals', [])

        # Return first quarter goals if no current quarter found
        if timeline:
            first_quarter = list(timeline.values())[0]
            return first_quarter.get('goals', [])

        return []

    def _extract_deadlines(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract upcoming deadlines from context"""
        deadlines = []
        timeline = context.get('timeline', {})

        for quarter, data in timeline.items():
            for milestone in data.get('milestones', []):
                if 'deadline' in milestone:
                    deadlines.append({
                        'name': milestone.get('name'),
                        'deadline': milestone.get('deadline'),
                        'priority': milestone.get('priority', 'medium')
                    })

        # Sort by deadline
        deadlines.sort(key=lambda x: x.get('deadline', ''))

        return deadlines

    def _convert_awards_to_tasks(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Convert award recommendations to executable tasks"""
        tasks = []
        awards = context.get('recommended_awards', [])

        for award in awards:
            # Create task for essay
            if award.get('essay_required'):
                tasks.append({
                    'type': 'essay',
                    'title': f"Write essay for {award.get('name')}",
                    'deadline': award.get('deadline'),
                    'priority': 'high',
                    'estimated_hours': 8,
                    'related_to': f"award:{award.get('id')}"
                })

            # Create task for application
            tasks.append({
                'type': 'application',
                'title': f"Complete {award.get('name')} application",
                'deadline': award.get('deadline'),
                'priority': award.get('priority', 'medium'),
                'estimated_hours': 4,
                'related_to': f"award:{award.get('id')}"
            })

        return tasks

    def _convert_programs_to_tasks(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Convert program recommendations to executable tasks"""
        tasks = []
        programs = context.get('recommended_programs', [])

        for program in programs:
            tasks.append({
                'type': 'application',
                'title': f"Apply to {program.get('name')}",
                'deadline': program.get('deadline'),
                'priority': program.get('priority', 'medium'),
                'estimated_hours': 6,
                'related_to': f"program:{program.get('id')}"
            })

        return tasks

    def _convert_scholarships_to_tasks(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Convert scholarship recommendations to executable tasks"""
        tasks = []
        scholarships = context.get('recommended_scholarships', [])

        for scholarship in scholarships:
            # Create task for essay if required
            if scholarship.get('essay_required'):
                tasks.append({
                    'type': 'essay',
                    'title': f"Write essay for {scholarship.get('name')}",
                    'deadline': scholarship.get('deadline'),
                    'priority': 'high',
                    'estimated_hours': 10,
                    'related_to': f"scholarship:{scholarship.get('id')}"
                })

            # Create task for application
            tasks.append({
                'type': 'application',
                'title': f"Complete {scholarship.get('name')} application",
                'deadline': scholarship.get('deadline'),
                'priority': scholarship.get('priority', 'high'),
                'estimated_hours': 5,
                'related_to': f"scholarship:{scholarship.get('id')}"
            })

        return tasks

    def _extract_time_commitments(self, context: Dict[str, Any]) -> Dict[str, int]:
        """Extract time commitments from extracurriculars context"""
        allocations = {}
        ecs = context.get('recommended_ecs', [])

        for ec in ecs:
            allocations[ec.get('name')] = ec.get('hours_per_week', 0)

        return allocations

    def _log_transfer(
        self,
        source_agent: str,
        target_agent: str,
        source_context: Dict[str, Any],
        transformed_context: Dict[str, Any]
    ) -> None:
        """Log context transfer for debugging"""
        transfer_log = {
            'timestamp': datetime.utcnow().isoformat(),
            'source_agent': source_agent,
            'target_agent': target_agent,
            'source_keys': list(source_context.keys()),
            'transformed_keys': list(transformed_context.keys()),
            'transfer_method': f"_transfer_{source_agent}_to_{target_agent}"
        }

        self.transfer_history.append(transfer_log)

        logger.info(
            f"Context transfer: {source_agent} → {target_agent} "
            f"({len(source_context)} keys → {len(transformed_context)} keys)"
        )

    def get_transfer_history(self) -> List[Dict[str, Any]]:
        """
        Get history of all context transfers

        Returns:
            List of transfer logs
        """
        return self.transfer_history

    def clear_history(self) -> None:
        """Clear transfer history"""
        self.transfer_history = []
        logger.info("Context transfer history cleared")
