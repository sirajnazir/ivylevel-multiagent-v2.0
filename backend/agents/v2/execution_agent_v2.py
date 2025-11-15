"""
Execution Agent v2.0 - Week-by-Week Implementation Tracking
Location: backend/agents/v2/execution_agent_v2.py

Purpose: Tracks weekly execution, progress monitoring, and accountability check-ins
Intelligence Types: TYPE-037 through TYPE-042 (6 execution types) + 7 universal types
Average Fidelity: 87.0%

CRITICAL DEPENDENCIES:
- backend/config/intelligence_config.py (SOURCE OF TRUTH for TYPE-IDs)
- backend/database/session.py (database connection)
- backend/models.py (ConversationState model)
- backend/agents/base_agent.py (BaseAgent class)
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import json

from agents.base_agent import BaseAgent
from config.intelligence_config import get_agent_types
from database.session import get_db
from utils.claude_client import get_claude_client
from models import ConversationState


class ExecutionAgentV2(BaseAgent):
    """
    Week-by-week execution tracking and accountability agent.

    Conversation Phases:
    - discovery: Understanding current execution state
    - planning: Weekly sprint planning
    - tracking: Progress monitoring and blocker detection
    - accountability: Review and course correction
    - optimizing: Habit formation and energy management
    """

    def __init__(self, student_id: str, student_name: str = "there"):
        """
        Initialize Execution Agent v2

        Args:
            student_id: Unique student identifier
            student_name: Student's first name for personalization
        """
        super().__init__("ExecutionAgent", student_id)
        self.student_name = student_name
        self.claude_client = get_claude_client()

        # Load intelligence types from config (13 total: 7 universal + 6 execution)
        self.intelligence_type_ids = get_agent_types('execution')

        # Conversation state
        self.current_phase = 'discovery'  # discovery → planning → tracking → accountability → optimizing
        self.execution_data = {}  # Stores execution metrics

        self._load_state()

    def _load_state(self):
        """Load conversation state from database"""
        db = next(get_db())
        try:
            state = db.query(ConversationState).filter(
                ConversationState.student_id == self.student_id,
                ConversationState.agent_name == self.agent_name
            ).first()

            if state:
                self.conversation_history = state.conversation_history or []
                self.current_phase = state.current_phase or 'discovery'

                # Load execution metrics
                if state.metadata:
                    self.execution_data = state.metadata.get('execution_data', {})
        finally:
            db.close()

    def _save_state(self):
        """Save conversation state to database"""
        db = next(get_db())
        try:
            state = db.query(ConversationState).filter(
                ConversationState.student_id == self.student_id,
                ConversationState.agent_name == self.agent_name
            ).first()

            if not state:
                state = ConversationState(
                    student_id=self.student_id,
                    agent_name=self.agent_name
                )
                db.add(state)

            state.conversation_history = self.conversation_history
            state.current_phase = self.current_phase
            state.metadata = {
                'execution_data': self.execution_data,
                'last_updated': datetime.utcnow().isoformat()
            }
            state.updated_at = datetime.utcnow()

            db.commit()
        finally:
            db.close()

    def chat(self, user_message: str) -> str:
        """
        Process user message and return response

        Args:
            user_message: User's input message

        Returns:
            Agent's response
        """
        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })

        # Generate response based on current phase
        if self.current_phase == 'discovery':
            response = self._handle_discovery_phase(user_message)
        elif self.current_phase == 'planning':
            response = self._handle_planning_phase(user_message)
        elif self.current_phase == 'tracking':
            response = self._handle_tracking_phase(user_message)
        elif self.current_phase == 'accountability':
            response = self._handle_accountability_phase(user_message)
        elif self.current_phase == 'optimizing':
            response = self._handle_optimizing_phase(user_message)
        else:
            response = "I'm not sure what to do next. Let's start fresh."
            self.current_phase = 'discovery'

        # Add response to history
        self.conversation_history.append({
            "role": "assistant",
            "content": response
        })

        # Save state
        self._save_state()

        return response

    def _handle_discovery_phase(self, user_message: str) -> str:
        """Handle discovery phase - understanding current execution state"""
        system_prompt = f"""You are the Execution Agent helping {self.student_name} with week-by-week implementation tracking.

Current Phase: Discovery
Your goal: Understand their current execution state, weekly capacity, and existing commitments.

Ask about:
- Current weekly schedule and time commitments
- Existing habits and routines
- Biggest execution challenges
- What's working vs. what's not

After gathering this information, transition to 'planning' phase."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        # Check if ready to move to planning
        if self._should_transition_to_planning():
            self.current_phase = 'planning'

        return response_text

    def _handle_planning_phase(self, user_message: str) -> str:
        """Handle planning phase - weekly sprint planning"""
        system_prompt = f"""You are the Execution Agent helping {self.student_name} with weekly sprint planning.

Current Phase: Planning
Your goal: Create a concrete weekly execution plan.

Intelligence Types to apply:
- TYPE-037: Weekly Sprint Planning (break down goals into weekly sprints)
- TYPE-040: Deadline Management (track deadlines, build buffer time)

Guide them to:
1. Define weekly goals and priorities
2. Break down into daily tasks
3. Allocate time blocks
4. Build in buffer time

After creating a plan, transition to 'tracking' phase."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        # Check if plan is complete
        if self._has_weekly_plan():
            self.current_phase = 'tracking'

        return response_text

    def _handle_tracking_phase(self, user_message: str) -> str:
        """Handle tracking phase - progress monitoring"""
        system_prompt = f"""You are the Execution Agent helping {self.student_name} track weekly progress.

Current Phase: Tracking
Your goal: Monitor completion, identify blockers, maintain momentum.

Intelligence Types to apply:
- TYPE-038: Progress Tracking (track completion rates, identify patterns)
- TYPE-042: Energy Management (optimize energy levels, prevent burnout)

Help them:
1. Review what's been completed
2. Identify blockers early
3. Celebrate small wins
4. Adjust plan if needed

After tracking progress, transition to 'accountability' phase for weekly review."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        # Check if ready for accountability check-in
        if self._should_do_accountability_checkin():
            self.current_phase = 'accountability'

        return response_text

    def _handle_accountability_phase(self, user_message: str) -> str:
        """Handle accountability phase - weekly review and course correction"""
        system_prompt = f"""You are the Execution Agent conducting a weekly accountability check-in with {self.student_name}.

Current Phase: Accountability
Your goal: Honest assessment, course correction, motivation boost.

Intelligence Types to apply:
- TYPE-039: Accountability Check-ins (non-judgmental feedback, growth mindset)

Guide them through:
1. Commitments vs. actuals review
2. Honest effort assessment
3. Learning opportunities identification
4. Next week adjustments

After accountability, transition to 'optimizing' phase."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        # Move to optimizing after accountability
        self.current_phase = 'optimizing'

        return response_text

    def _handle_optimizing_phase(self, user_message: str) -> str:
        """Handle optimizing phase - habit formation and system improvement"""
        system_prompt = f"""You are the Execution Agent helping {self.student_name} optimize their execution systems.

Current Phase: Optimizing
Your goal: Build sustainable habits, improve systems, compound results.

Intelligence Types to apply:
- TYPE-041: Habit Formation (habit stacking, consistency tracking)
- TYPE-042: Energy Management (optimize scheduling, prevent burnout)

Help them:
1. Identify keystone habits
2. Design for consistency
3. Optimize energy allocation
4. Build long-term systems

After optimizing, return to 'planning' for next week's sprint."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        # Cycle back to planning for next week
        if self._ready_for_next_week():
            self.current_phase = 'planning'

        return response_text

    # Helper methods for phase transitions

    def _should_transition_to_planning(self) -> bool:
        """Check if enough discovery information has been gathered"""
        # Simple heuristic: at least 3 exchanges in discovery
        discovery_messages = [m for m in self.conversation_history if m.get('role') == 'user']
        return len(discovery_messages) >= 3

    def _has_weekly_plan(self) -> bool:
        """Check if a weekly plan has been created"""
        # Look for planning confirmation in recent messages
        recent_assistant_messages = [
            m['content'] for m in self.conversation_history[-3:]
            if m.get('role') == 'assistant'
        ]
        plan_keywords = ['plan', 'schedule', 'time block', 'weekly goal']
        return any(
            any(keyword in msg.lower() for keyword in plan_keywords)
            for msg in recent_assistant_messages
        )

    def _should_do_accountability_checkin(self) -> bool:
        """Check if it's time for an accountability check-in"""
        # Transition after tracking for at least 2 exchanges
        tracking_messages = [
            m for m in self.conversation_history
            if m.get('role') == 'user' and self.current_phase == 'tracking'
        ]
        return len(tracking_messages) >= 2

    def _ready_for_next_week(self) -> bool:
        """Check if ready to plan next week"""
        # After at least 1 exchange in optimizing
        optimizing_messages = [
            m for m in self.conversation_history
            if m.get('role') == 'user' and self.current_phase == 'optimizing'
        ]
        return len(optimizing_messages) >= 1

    def get_welcome_message(self) -> str:
        """Generate welcome message for new students"""
        return f"""Hey {self.student_name}! 👋

I'm your Execution Agent - here to help you turn plans into reality through week-by-week implementation.

My job is to help you:
📅 Plan weekly sprints that actually get done
📊 Track progress and spot blockers early
✅ Stay accountable with honest check-ins
⚡ Build habits that compound over time
🎯 Manage energy, not just time

Let's start by understanding where you are right now.

What's your biggest execution challenge? What's working, and what's not?"""

    def export_execution_metrics(self) -> Dict[str, Any]:
        """
        Export execution metrics and insights

        Returns:
            Dictionary containing execution data
        """
        return {
            'student_id': self.student_id,
            'current_phase': self.current_phase,
            'execution_data': self.execution_data,
            'conversation_history': self.conversation_history,
            'intelligence_types': self.intelligence_type_ids,
            'fidelity': 87.0
        }
