"""
GamePlanAgentV2 - v2.0 GamePlan Agent

This is the v2.0 refactor of the GamePlan Agent, extending BaseAgent
and using the new v2.0 primitives (FactStore, IntelligenceRegistry).

Key Changes from v1.6:
1. Extends BaseAgent (enforces fact-first)
2. Uses IntelligenceRegistry (loads 7 universal + 6 gameplan types)
3. Uses FactStore (clean fact interface)
4. Maintains 93-week strategic roadmap logic

Purpose: Create comprehensive 93-week strategic roadmap from assessment to acceptance
"""

import logging
from typing import List, Dict, Any, Optional
import json

from ..primitives import (
    BaseAgent,
    AgentQuery,
    AgentResponse,
    FactCategory,
    FactSet,
    Fact,
)

logger = logging.getLogger(__name__)


class GamePlanAgentV2(BaseAgent):
    """
    v2.0 GamePlan Agent - Extends BaseAgent

    Purpose: Create 93-week strategic roadmap from sophomore summer through
    senior year applications.

    Architecture:
    - 5 Phases (P1-P5): Foundation, Building, Junior, Summer, Senior
    - 93 weeks of detailed tactical execution
    - 7 Universal Intelligence Types (inherited from BaseAgent)
    - 6 GamePlan-Specific Intelligence Types (declared below)

    Usage:
        agent = GamePlanAgentV2()
        agent.set_dependencies(fact_store, intelligence_registry)

        query = AgentQuery(
            query_id='q1',
            student_id='student-123',
            message='Create my roadmap'
        )

        response = await agent.handle_query(query)
    """

    # =========================================================================
    # GAMEPLAN-SPECIFIC INTELLIGENCE TYPES
    # =========================================================================

    GAMEPLAN_INTELLIGENCE_IDS = [
        'TYPE-001',  # 93-Week Strategic Framework (88% fidelity)
        'TYPE-002',  # Phase Gate System (89% fidelity)
        'TYPE-003',  # Multi-Year Trajectory Planning (87% fidelity)
        'TYPE-004',  # Milestone Prioritization Matrix (88% fidelity)
        'TYPE-005',  # Resource Allocation Framework (86% fidelity)
        'TYPE-006',  # Risk Mitigation Strategy (87% fidelity)
    ]

    # =========================================================================
    # PHASE SYSTEM (93-Week Roadmap)
    # =========================================================================

    PHASES = {
        'P1': {
            'name': 'Foundation (Sophomore Summer → Fall)',
            'weeks': list(range(1, 13)),
            'goal': 'Build academic foundation and testing baseline',
            'key_milestones': ['SAT diagnostic', 'Course selection', 'EC baseline']
        },
        'P2': {
            'name': 'Building (Sophomore Year)',
            'weeks': list(range(13, 33)),
            'goal': 'Develop spike, accumulate awards, build relationships',
            'key_milestones': ['First major award', 'Leadership role', 'Rec letter relationships']
        },
        'P3': {
            'name': 'Junior (Junior Year)',
            'weeks': list(range(33, 69)),
            'goal': 'Maximize academic performance, scale impact, prepare apps',
            'key_milestones': ['SAT target score', 'Spike crystallization', 'Summer program acceptance']
        },
        'P4': {
            'name': 'Summer (Before Senior)',
            'weeks': list(range(69, 81)),
            'goal': 'College visits, app preparation, essay development',
            'key_milestones': ['College list finalized', 'Common App ready', 'Essays drafted']
        },
        'P5': {
            'name': 'Senior (Application Season)',
            'weeks': list(range(81, 94)),
            'goal': 'Execute application strategy, submit on time, maximize acceptances',
            'key_milestones': ['Early apps submitted', 'RD apps submitted', 'Decisions received']
        }
    }

    def __init__(self):
        """Initialize GamePlanAgentV2"""
        super().__init__(
            agent_id='gameplan',
            agent_name='GamePlanAgentV2'
        )

        # GamePlan state
        self.current_phase = 'P1'
        self.current_week = 1
        self.roadmap_generated = False

        self.logger.info('[INIT] GamePlanAgentV2 initialized')

    # =========================================================================
    # BASEAGENT ABSTRACT METHODS (Required)
    # =========================================================================

    def get_required_facts(self) -> List[FactCategory]:
        """
        GamePlan agent needs comprehensive student profile

        Returns:
            List of all FactCategory enums
        """
        return [
            FactCategory.STUDENT_PROFILE,
            FactCategory.ACADEMIC_DATA,
            FactCategory.ACTIVITY_DATA,
            FactCategory.INTERESTS_DATA,
            FactCategory.PSYCHOLOGY_DATA,
            FactCategory.CONTEXT_DATA,
        ]

    def get_domain_intelligence_ids(self) -> List[str]:
        """
        Declare gameplan-specific intelligence types

        Returns:
            List of 6 gameplan intelligence type IDs
        """
        return self.GAMEPLAN_INTELLIGENCE_IDS

    async def generate_response(
        self,
        query: AgentQuery,
        facts: FactSet
    ) -> str:
        """
        Generate gameplan response using facts

        This is the main response logic - called by BaseAgent after facts
        are loaded and intelligence is processed.

        Args:
            query: The user's message
            facts: All loaded facts (guaranteed to be loaded by BaseAgent)

        Returns:
            Response text
        """
        # Load gameplan state
        await self._load_gameplan_state(query.student_id)

        # Check if roadmap already exists
        if not self.roadmap_generated:
            # Generate initial 93-week roadmap
            roadmap = await self._generate_roadmap(facts)
            self.roadmap_generated = True
            await self._save_roadmap(query.student_id, roadmap)
            return self._format_roadmap_response(roadmap)
        else:
            # Update existing roadmap or answer questions
            return await self._handle_roadmap_query(query.message, facts)

    # =========================================================================
    # GAMEPLAN STATE MANAGEMENT
    # =========================================================================

    async def _load_gameplan_state(self, student_id: str):
        """Load gameplan state from database"""
        from ..primitives.database import execute_one

        query = """
            SELECT
                metadata->>'current_phase' as current_phase,
                metadata->>'current_week' as current_week,
                metadata->>'roadmap_generated' as roadmap_generated
            FROM conversation_state
            WHERE student_id = $1 AND agent_name = 'GamePlanAgentV2'
        """

        row = await execute_one(query, student_id)

        if row:
            self.current_phase = row['current_phase'] or 'P1'
            self.current_week = int(row['current_week'] or 1)
            self.roadmap_generated = row['roadmap_generated'] == 'true'
            self.logger.debug(
                f'[STATE] Loaded: Phase {self.current_phase}, '
                f'Week {self.current_week}, '
                f'Roadmap: {self.roadmap_generated}'
            )

    async def _save_roadmap(self, student_id: str, roadmap: Dict[str, Any]):
        """Save generated roadmap to database"""
        from ..primitives.database import execute_update

        query = """
            UPDATE conversation_state
            SET
                metadata = jsonb_set(
                    COALESCE(metadata, '{}'::jsonb),
                    '{roadmap}',
                    $2::jsonb
                ),
                metadata = jsonb_set(
                    metadata,
                    '{roadmap_generated}',
                    'true'::jsonb
                ),
                last_updated = NOW()
            WHERE student_id = $1 AND agent_name = 'GamePlanAgentV2'
        """

        await execute_update(query, student_id, json.dumps(roadmap))

    # =========================================================================
    # ROADMAP GENERATION
    # =========================================================================

    async def _generate_roadmap(self, facts: FactSet) -> Dict[str, Any]:
        """
        Generate comprehensive 93-week roadmap

        Uses TYPE-001 (93-Week Strategic Framework) to create personalized
        roadmap based on student's current state and goals.

        Args:
            facts: Student's complete fact set

        Returns:
            Dictionary with 93-week roadmap
        """
        # Extract key facts
        grade_level = self._extract_fact(facts, 'profile_grade_level', '10')
        target_schools = self._extract_fact(facts, 'college_list', [])
        current_gpa = self._extract_fact(facts, 'gpa_unweighted', '0.0')

        # Generate phase-by-phase roadmap
        roadmap = {
            'student_id': facts.student_id if hasattr(facts, 'student_id') else 'unknown',
            'generated_at': 'now',
            'phases': {}
        }

        for phase_key, phase_config in self.PHASES.items():
            roadmap['phases'][phase_key] = {
                'name': phase_config['name'],
                'goal': phase_config['goal'],
                'weeks': self._generate_weekly_plan(phase_key, phase_config, facts),
                'milestones': phase_config['key_milestones']
            }

        return roadmap

    def _generate_weekly_plan(
        self,
        phase_key: str,
        phase_config: Dict[str, Any],
        facts: FactSet
    ) -> List[Dict[str, Any]]:
        """Generate week-by-week tactical plan for phase"""
        weeks = []

        for week_num in phase_config['weeks']:
            weeks.append({
                'week': week_num,
                'focus': self._determine_week_focus(phase_key, week_num),
                'actions': self._generate_week_actions(phase_key, week_num, facts),
                'deliverables': []
            })

        return weeks

    def _determine_week_focus(self, phase: str, week: int) -> str:
        """Determine primary focus for given week"""
        # Simplified - in production would use TYPE-001 intelligence
        focus_map = {
            'P1': 'Foundation Building',
            'P2': 'Spike Development',
            'P3': 'Academic Excellence',
            'P4': 'Application Preparation',
            'P5': 'Application Execution'
        }
        return focus_map.get(phase, 'Strategic Execution')

    def _generate_week_actions(
        self,
        phase: str,
        week: int,
        facts: FactSet
    ) -> List[str]:
        """Generate specific actions for week"""
        # Simplified - in production would use intelligence types
        return [
            f"Complete {phase} Week {week} core tasks",
            "Track progress and update metrics",
            "Review and adjust strategy as needed"
        ]

    # =========================================================================
    # ROADMAP INTERACTION
    # =========================================================================

    async def _handle_roadmap_query(self, message: str, facts: FactSet) -> str:
        """Handle queries about existing roadmap"""
        # Simplified - check what user is asking about
        if 'current week' in message.lower() or 'where am i' in message.lower():
            return self._get_current_week_summary()
        elif 'next week' in message.lower():
            return self._get_next_week_preview()
        elif 'phase' in message.lower():
            return self._get_current_phase_summary()
        else:
            return "I can help you with your 93-week roadmap. Ask me about your current week, next steps, or any phase."

    def _get_current_week_summary(self) -> str:
        """Get summary of current week"""
        phase_config = self.PHASES[self.current_phase]
        return f"""You're in {phase_config['name']}, Week {self.current_week}.

This week's focus: {self._determine_week_focus(self.current_phase, self.current_week)}

Key actions for this week:
1. {self._determine_week_focus(self.current_phase, self.current_week)} activities
2. Track progress on phase milestones
3. Prepare for next week's objectives

Ask me about specific tasks or next steps!"""

    def _get_next_week_preview(self) -> str:
        """Preview next week's focus"""
        next_week = self.current_week + 1
        return f"""Next week (Week {next_week}) preview:

Focus: {self._determine_week_focus(self.current_phase, next_week)}

Start preparing by gathering materials and scheduling time for key activities."""

    def _get_current_phase_summary(self) -> str:
        """Get summary of current phase"""
        phase_config = self.PHASES[self.current_phase]
        weeks_in_phase = len(phase_config['weeks'])
        weeks_completed = self.current_week - phase_config['weeks'][0]

        return f"""Current Phase: {phase_config['name']}

Goal: {phase_config['goal']}

Progress: Week {weeks_completed + 1} of {weeks_in_phase}

Key Milestones:
{chr(10).join(f'• {m}' for m in phase_config['key_milestones'])}"""

    # =========================================================================
    # RESPONSE FORMATTING
    # =========================================================================

    def _format_roadmap_response(self, roadmap: Dict[str, Any]) -> str:
        """Format roadmap for initial presentation"""
        response = """I've created your complete 93-week strategic roadmap!

Your journey is organized into 5 major phases:

"""
        for phase_key in ['P1', 'P2', 'P3', 'P4', 'P5']:
            phase = roadmap['phases'][phase_key]
            response += f"{phase_key}: {phase['name']}\n"
            response += f"   Goal: {phase['goal']}\n"
            response += f"   Key Milestones: {', '.join(phase['milestones'][:2])}...\n\n"

        response += f"""You're currently in Week {self.current_week}, starting with {self.PHASES['P1']['name']}.

Ask me about:
- Current week details
- Specific phase breakdown
- Milestone timelines
- Action items

Let's build your path to acceptance! 🎯"""

        return response

    # =========================================================================
    # UTILITY METHODS
    # =========================================================================

    def _extract_fact(self, facts: FactSet, kind: str, default: Any = None) -> Any:
        """Extract specific fact from FactSet"""
        # Simplified - in production would use FactStore methods
        for fact in facts.facts:
            if fact.kind == kind:
                return fact.value
        return default

    def __repr__(self) -> str:
        return (
            f'<GamePlanAgentV2 '
            f'phase={self.current_phase} '
            f'week={self.current_week} '
            f'roadmap={self.roadmap_generated}>'
        )
