"""
Extracurriculars Agent v2.0 - Activity Development and Leadership
Location: backend/agents/v2/extracurriculars_agent_v2.py

Purpose: Guides activity selection, leadership development, and impact amplification
Intelligence Types: TYPE-022, 023, 024, 025, 026, 044 (6 EC types) + 7 universal types
Average Fidelity: 87.2%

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
from models import ConversationState
from utils.claude_client import get_claude_client


class ExtracurricularsAgentV2(BaseAgent):
    """
    Activity development and leadership guidance agent.

    Conversation Phases:
    - selection: Activity selection and spike development
    - leadership: Path to leadership roles
    - impact: Maximizing measurable impact
    - optimization: Time and energy optimization
    - narrative: Crafting activity descriptions
    """

    def __init__(self, student_id: str, student_name: str = "there"):
        """
        Initialize Extracurriculars Agent v2

        Args:
            student_id: Unique student identifier
            student_name: Student's first name for personalization
        """
        super().__init__("ExtracurricularsAgent", student_id)
        self.student_name = student_name
        self.claude_client = get_claude_client()

        # Load intelligence types from config (13 total: 7 universal + 6 EC)
        self.intelligence_type_ids = get_agent_types('extracurriculars')

        # Conversation state
        self.current_phase = 'selection'
        self.ec_data = {}  # Stores activity portfolio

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
                self.current_phase = state.current_phase or 'selection'

                # Load EC data
                if state.metadata:
                    self.ec_data = state.metadata.get('ec_data', {})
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
                'ec_data': self.ec_data,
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
        if self.current_phase == 'selection':
            response = self._handle_selection_phase(user_message)
        elif self.current_phase == 'leadership':
            response = self._handle_leadership_phase(user_message)
        elif self.current_phase == 'impact':
            response = self._handle_impact_phase(user_message)
        elif self.current_phase == 'optimization':
            response = self._handle_optimization_phase(user_message)
        elif self.current_phase == 'narrative':
            response = self._handle_narrative_phase(user_message)
        else:
            response = "Let's build an activity portfolio that showcases your unique strengths."
            self.current_phase = 'selection'

        # Add response to history
        self.conversation_history.append({
            "role": "assistant",
            "content": response
        })

        # Save state
        self._save_state()

        return response

    def _handle_selection_phase(self, user_message: str) -> str:
        """Handle selection phase - strategic activity selection"""
        system_prompt = f"""You are the Extracurriculars Agent helping {self.student_name} select strategic activities.

Current Phase: Selection
Your goal: Guide them to choose activities that build a compelling spike.

Intelligence Types to apply:
- TYPE-022: Activity Selection (depth over breadth, spike development)

Ask about:
- Genuine interests and passions
- Current activities and time commitment
- Potential for leadership and impact
- Portfolio balance (academic vs. non-academic, individual vs. team)

Focus on: 1-2 core activities for deep commitment, not 10+ surface-level activities.

After activity selection, transition to 'leadership' phase."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        # Check if ready to move to leadership
        if len([m for m in self.conversation_history if m['role'] == 'user']) >= 3:
            self.current_phase = 'leadership'

        return response_text

    def _handle_leadership_phase(self, user_message: str) -> str:
        """Handle leadership phase - building path to leadership"""
        system_prompt = f"""You are the Extracurriculars Agent helping {self.student_name} develop leadership.

Current Phase: Leadership
Your goal: Build a path to leadership roles in their chosen activities.

Intelligence Types to apply:
- TYPE-023: Leadership Development (leadership earned, not given)

Guide them through:
1. Role progression (member → contributor → leader)
2. Value creation (solve real problems)
3. Building relationships with advisors
4. Strategic positioning for elections/appointments

Leadership is earned through contribution, not just titles.

After leadership planning, transition to 'impact' phase."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        # Move to impact after leadership planning
        if self._has_leadership_plan():
            self.current_phase = 'impact'

        return response_text

    def _handle_impact_phase(self, user_message: str) -> str:
        """Handle impact phase - maximizing measurable impact"""
        system_prompt = f"""You are the Extracurriculars Agent helping {self.student_name} amplify their impact.

Current Phase: Impact
Your goal: Maximize measurable, documentable impact.

Intelligence Types to apply:
- TYPE-024: Impact Amplification (document and amplify)

Help them:
1. Define success metrics for activities
2. Track quantifiable results
3. Scale impact systematically
4. Frame impact narratively (before/after)

Impact = What changed because you were there?

After impact planning, transition to 'optimization' phase."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        # Move to optimization after impact planning
        self.current_phase = 'optimization'

        return response_text

    def _handle_optimization_phase(self, user_message: str) -> str:
        """Handle optimization phase - time and energy management"""
        system_prompt = f"""You are the Extracurriculars Agent helping {self.student_name} optimize their time investment.

Current Phase: Optimization
Your goal: Get ROI on every hour invested in activities.

Intelligence Types to apply:
- TYPE-025: Time Optimization (ROI on every hour)

Guide them to:
1. Audit time actually spent
2. Compare to value created
3. Cut low-value activities ruthlessly
4. Batch tasks and streamline processes

Quality > Quantity. Depth > Breadth.

After optimization, transition to 'narrative' phase."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        # Move to narrative after optimization
        self.current_phase = 'narrative'

        return response_text

    def _handle_narrative_phase(self, user_message: str) -> str:
        """Handle narrative phase - crafting activity descriptions"""
        system_prompt = f"""You are the Extracurriculars Agent helping {self.student_name} craft compelling activity descriptions.

Current Phase: Narrative
Your goal: Create descriptions that show impact, not just list activities.

Intelligence Types to apply:
- TYPE-026: Activity Narrative (show, don't just tell)

Guide them to:
1. Start with action verbs
2. Quantify impact (numbers, results)
3. Show leadership and initiative
4. Use STAR structure (Situation, Task, Action, Result)

Example: "Founded coding club (10 members)" → "Founded coding club, trained 10 members, built 3 apps deployed to 200+ users"

After narrative, can return to any phase based on needs."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        return response_text

    def _has_leadership_plan(self) -> bool:
        """Check if leadership plan has been created"""
        recent_messages = [m['content'] for m in self.conversation_history[-3:] if m.get('role') == 'assistant']
        leadership_keywords = ['leadership', 'role', 'progression', 'captain', 'president']
        return any(any(keyword in msg.lower() for keyword in leadership_keywords) for msg in recent_messages)

    def get_welcome_message(self) -> str:
        """Generate welcome message for new students"""
        return f"""Hey {self.student_name}! 🌟

I'm your Extracurriculars Agent - here to help you build activities that showcase your unique strengths and passions.

My job is to help you:
🎯 Choose activities strategically (depth over breadth)
👑 Develop leadership through contribution
📈 Amplify measurable impact
⚡ Optimize time investment (ROI on every hour)
✍️ Craft compelling activity descriptions

Remember: Colleges want to see depth, not a laundry list. Better to be exceptional at 2-3 things than mediocre at 10.

Let's start: What are you genuinely passionate about? What activities light you up?"""

    def export_ec_data(self) -> Dict[str, Any]:
        """
        Export EC data and insights

        Returns:
            Dictionary containing activity portfolio
        """
        return {
            'student_id': self.student_id,
            'current_phase': self.current_phase,
            'ec_data': self.ec_data,
            'conversation_history': self.conversation_history,
            'intelligence_types': self.intelligence_type_ids,
            'fidelity': 87.2
        }
