"""
Goal Tracker

Cross-agent goal tracking system for student progress monitoring.
Tracks milestones, progress metrics, and coaching phases.
"""

from enum import Enum
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import logging

# Handle both relative and absolute imports
try:
    from memory.memory_system import MemorySystem
except ImportError:
    from backend.memory.memory_system import MemorySystem


logger = logging.getLogger(__name__)


class CoachingPhase(str, Enum):
    """Student coaching phases"""
    INITIAL = "initial"
    ASSESSMENT = "assessment"
    GAMEPLAN = "gameplan"
    EXECUTION = "execution"
    MAINTENANCE = "maintenance"


class GoalTracker:
    """
    Track student goals and progress across all agent interactions.

    Stores goals in WarmMemory (vital_facts table) with category='goals'.
    Provides cross-agent visibility into student progress and milestones.
    """

    def __init__(self, memory_system: MemorySystem):
        """
        Initialize goal tracker

        Args:
            memory_system: MemorySystem instance for goal storage
        """
        self.memory = memory_system
        self.student_id: Optional[str] = None
        self.goals: Dict[str, Any] = {}
        self.milestones: Dict[str, bool] = {}
        self.progress: Dict[str, int] = {}
        self.current_phase: CoachingPhase = CoachingPhase.INITIAL

    async def initialize(self, student_id: str) -> None:
        """
        Initialize goal tracker for a student

        Loads existing goals from WarmMemory or creates initial structure.

        Args:
            student_id: Student ID to track goals for
        """
        self.student_id = student_id

        # Load existing goals from memory
        try:
            goal_data = await self.memory.warm.get(
                student_id=student_id,
                category='goals'
            )

            if goal_data:
                self.goals = goal_data.get('goals', {})
                self.milestones = goal_data.get('milestones', {})
                self.progress = goal_data.get('progress', {})
                self.current_phase = CoachingPhase(goal_data.get('phase', 'initial'))
                logger.info(f"Loaded existing goals for student {student_id}")
            else:
                # Initialize new goal structure
                await self._initialize_new_goals()
                logger.info(f"Initialized new goals for student {student_id}")

        except Exception as e:
            logger.error(f"Error loading goals for student {student_id}: {e}")
            await self._initialize_new_goals()

    async def _initialize_new_goals(self) -> None:
        """Initialize new goal structure for a student"""
        self.goals = {
            'target_universities': [],
            'target_gpa': None,
            'target_test_scores': {},
            'extracurricular_goals': [],
            'awards_goals': [],
            'scholarship_goals': [],
            'timeline_goals': {}
        }

        self.milestones = {
            'assessment_complete': False,
            'gameplan_created': False,
            'execution_started': False,
            'first_quarter_complete': False,
            'first_year_complete': False
        }

        self.progress = {
            'weeks_completed': 0,
            'actions_completed': 0,
            'awards_applied': 0,
            'programs_applied': 0,
            'scholarships_applied': 0,
            'essays_written': 0
        }

        self.current_phase = CoachingPhase.INITIAL

        # Save initial structure
        await self._save_goals()

    async def _save_goals(self) -> None:
        """Save current goals to WarmMemory"""
        if not self.student_id:
            logger.warning("Cannot save goals: no student_id set")
            return

        goal_data = {
            'goals': self.goals,
            'milestones': self.milestones,
            'progress': self.progress,
            'phase': self.current_phase.value,
            'last_updated': datetime.utcnow().isoformat()
        }

        try:
            await self.memory.warm.save(
                student_id=self.student_id,
                category='goals',
                subcategory='tracking',
                fact_type='goal_status',
                fact_value=goal_data,
                confidence=1.0,
                source='goal_tracker',
                tier=4  # Long-term goals
            )
            logger.info(f"Saved goals for student {self.student_id}")
        except Exception as e:
            logger.error(f"Error saving goals: {e}")

    async def get_status(self) -> Dict[str, Any]:
        """
        Get current goal status

        Returns:
            Dict with current phase, milestones, progress, and goals
        """
        return {
            'student_id': self.student_id,
            'current_phase': self.current_phase.value,
            'milestones': self.milestones,
            'progress': self.progress,
            'goals': self.goals,
            'completion_percentage': self._calculate_completion()
        }

    def _calculate_completion(self) -> float:
        """Calculate overall completion percentage"""
        milestone_count = len(self.milestones)
        completed_milestones = sum(1 for m in self.milestones.values() if m)

        if milestone_count == 0:
            return 0.0

        return (completed_milestones / milestone_count) * 100

    async def update_from_interaction(
        self,
        agent_type: str,
        interaction_data: Dict[str, Any]
    ) -> None:
        """
        Update goals based on agent interaction

        Args:
            agent_type: Type of agent that generated the interaction
            interaction_data: Interaction data with potential goal updates
        """
        updated = False

        # Assessment agent updates
        if agent_type == 'assessment':
            if self._update_assessment_goals(interaction_data):
                self.milestones['assessment_complete'] = True
                self.current_phase = CoachingPhase.ASSESSMENT
                updated = True

        # GamePlan agent updates
        elif agent_type == 'gameplan':
            if self._update_gameplan_goals(interaction_data):
                self.milestones['gameplan_created'] = True
                self.current_phase = CoachingPhase.GAMEPLAN
                updated = True

        # Execution agent updates
        elif agent_type == 'execution':
            if self._update_execution_goals(interaction_data):
                if not self.milestones['execution_started']:
                    self.milestones['execution_started'] = True
                    self.current_phase = CoachingPhase.EXECUTION
                updated = True

        # Awards agent updates
        elif agent_type == 'awards':
            if self._update_awards_goals(interaction_data):
                updated = True

        # Programs agent updates
        elif agent_type == 'programs':
            if self._update_programs_goals(interaction_data):
                updated = True

        # Scholarships agent updates
        elif agent_type == 'scholarships':
            if self._update_scholarships_goals(interaction_data):
                updated = True

        # Extracurriculars agent updates
        elif agent_type == 'extracurriculars':
            if self._update_ecs_goals(interaction_data):
                updated = True

        # Save if any updates occurred
        if updated:
            await self._save_goals()

    def _update_assessment_goals(self, data: Dict[str, Any]) -> bool:
        """Update goals from assessment agent interaction"""
        updated = False

        # Extract target universities
        if 'target_universities' in data:
            self.goals['target_universities'] = data['target_universities']
            updated = True

        # Extract GPA goals
        if 'target_gpa' in data:
            self.goals['target_gpa'] = data['target_gpa']
            updated = True

        # Extract test score goals
        if 'target_test_scores' in data:
            self.goals['target_test_scores'] = data['target_test_scores']
            updated = True

        # Extract extracurricular goals
        if 'extracurricular_goals' in data:
            self.goals['extracurricular_goals'] = data['extracurricular_goals']
            updated = True

        return updated

    def _update_gameplan_goals(self, data: Dict[str, Any]) -> bool:
        """Update goals from gameplan agent interaction"""
        updated = False

        # Extract timeline goals
        if 'timeline' in data:
            self.goals['timeline_goals'] = data['timeline']
            updated = True

        # Extract quarterly goals
        if 'quarterly_goals' in data:
            if 'timeline_goals' not in self.goals:
                self.goals['timeline_goals'] = {}
            self.goals['timeline_goals']['quarterly'] = data['quarterly_goals']
            updated = True

        return updated

    def _update_execution_goals(self, data: Dict[str, Any]) -> bool:
        """Update goals from execution agent interaction"""
        updated = False

        # Increment weeks completed
        if data.get('week_completed'):
            self.progress['weeks_completed'] += 1
            updated = True

        # Increment actions completed
        if 'actions_completed' in data:
            self.progress['actions_completed'] += data['actions_completed']
            updated = True

        # Check quarterly completion
        if self.progress['weeks_completed'] >= 12:
            self.milestones['first_quarter_complete'] = True
            updated = True

        # Check yearly completion
        if self.progress['weeks_completed'] >= 52:
            self.milestones['first_year_complete'] = True
            self.current_phase = CoachingPhase.MAINTENANCE
            updated = True

        return updated

    def _update_awards_goals(self, data: Dict[str, Any]) -> bool:
        """Update goals from awards agent interaction"""
        updated = False

        # Track awards applied
        if data.get('award_applied'):
            self.progress['awards_applied'] += 1
            updated = True

        # Update award goals
        if 'award_targets' in data:
            self.goals['awards_goals'] = data['award_targets']
            updated = True

        # Track essays written
        if data.get('essay_completed'):
            self.progress['essays_written'] += 1
            updated = True

        return updated

    def _update_programs_goals(self, data: Dict[str, Any]) -> bool:
        """Update goals from programs agent interaction"""
        updated = False

        # Track programs applied
        if data.get('program_applied'):
            self.progress['programs_applied'] += 1
            updated = True

        return updated

    def _update_scholarships_goals(self, data: Dict[str, Any]) -> bool:
        """Update goals from scholarships agent interaction"""
        updated = False

        # Track scholarships applied
        if data.get('scholarship_applied'):
            self.progress['scholarships_applied'] += 1
            updated = True

        # Update scholarship goals
        if 'scholarship_targets' in data:
            self.goals['scholarship_goals'] = data['scholarship_targets']
            updated = True

        return updated

    def _update_ecs_goals(self, data: Dict[str, Any]) -> bool:
        """Update goals from extracurriculars agent interaction"""
        updated = False

        # Update extracurricular goals
        if 'ec_recommendations' in data:
            self.goals['extracurricular_goals'] = data['ec_recommendations']
            updated = True

        return updated

    async def set_goal(
        self,
        goal_category: str,
        goal_value: Any
    ) -> None:
        """
        Manually set a goal

        Args:
            goal_category: Category of goal (e.g., 'target_universities')
            goal_value: Value to set
        """
        self.goals[goal_category] = goal_value
        await self._save_goals()

    async def increment_goal(
        self,
        progress_metric: str,
        amount: int = 1
    ) -> None:
        """
        Increment a progress metric

        Args:
            progress_metric: Metric to increment (e.g., 'weeks_completed')
            amount: Amount to increment by
        """
        if progress_metric in self.progress:
            self.progress[progress_metric] += amount
        else:
            self.progress[progress_metric] = amount

        await self._save_goals()

    def get_milestone_timeline(self) -> List[Dict[str, Any]]:
        """
        Get milestone timeline with completion status

        Returns:
            List of milestones with completion status and dates
        """
        timeline = []

        for milestone_name, completed in self.milestones.items():
            timeline.append({
                'milestone': milestone_name,
                'completed': completed,
                'phase': self._get_milestone_phase(milestone_name)
            })

        return timeline

    def _get_milestone_phase(self, milestone: str) -> str:
        """Get the phase associated with a milestone"""
        phase_map = {
            'assessment_complete': 'assessment',
            'gameplan_created': 'gameplan',
            'execution_started': 'execution',
            'first_quarter_complete': 'execution',
            'first_year_complete': 'maintenance'
        }
        return phase_map.get(milestone, 'initial')

    def get_progress_summary(self) -> Dict[str, Any]:
        """
        Get progress summary across all metrics

        Returns:
            Dict with progress metrics and completion rates
        """
        return {
            'total_weeks': self.progress.get('weeks_completed', 0),
            'total_actions': self.progress.get('actions_completed', 0),
            'awards_applied': self.progress.get('awards_applied', 0),
            'programs_applied': self.progress.get('programs_applied', 0),
            'scholarships_applied': self.progress.get('scholarships_applied', 0),
            'essays_written': self.progress.get('essays_written', 0),
            'completion_percentage': self._calculate_completion(),
            'current_phase': self.current_phase.value
        }

    def should_transition_phase(self) -> Optional[CoachingPhase]:
        """
        Check if student should transition to next phase

        Returns:
            Next phase if transition is recommended, None otherwise
        """
        # Assessment → GamePlan
        if (self.current_phase == CoachingPhase.ASSESSMENT and
            self.milestones.get('assessment_complete')):
            return CoachingPhase.GAMEPLAN

        # GamePlan → Execution
        if (self.current_phase == CoachingPhase.GAMEPLAN and
            self.milestones.get('gameplan_created')):
            return CoachingPhase.EXECUTION

        # Execution → Maintenance
        if (self.current_phase == CoachingPhase.EXECUTION and
            self.milestones.get('first_year_complete')):
            return CoachingPhase.MAINTENANCE

        return None

    async def cleanup(self) -> None:
        """Cleanup resources"""
        # Final save before cleanup
        if self.student_id:
            await self._save_goals()

        logger.info("GoalTracker cleanup complete")
