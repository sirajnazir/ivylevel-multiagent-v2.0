"""
Programs Agent v2.0 - Summer Programs and Enrichment Opportunities
Location: backend/agents/v2/programs_agent_v2.py

Purpose: Guides program discovery, application, maximization, and leverage
Intelligence Types: TYPE-027, 028, 029, 030, 031, 045 (6 program types) + 7 universal types
Average Fidelity: 87.5%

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


class ProgramsAgentV2(BaseAgent):
    """
    Summer programs and enrichment opportunity guidance agent.

    Conversation Phases:
    - discovery: Program matching to student profile
    - application: Application preparation and essays
    - maximization: Value extraction during program
    - leverage: Post-program recommendations and stories
    - portfolio: Multi-summer strategy
    """

    def __init__(self, student_id: str, student_name: str = "there"):
        """
        Initialize Programs Agent v2

        Args:
            student_id: Unique student identifier
            student_name: Student's first name for personalization
        """
        super().__init__("ProgramsAgent", student_id)
        self.student_name = student_name
        self.claude_client = get_claude_client()

        # Load intelligence types from config (13 total: 7 universal + 6 programs)
        self.intelligence_type_ids = get_agent_types('programs')

        # Conversation state
        self.current_phase = 'discovery'
        self.programs_data = {}  # Stores program portfolio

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

                # Load programs data
                if state.metadata:
                    self.programs_data = state.metadata.get('programs_data', {})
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
                'programs_data': self.programs_data,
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
        elif self.current_phase == 'application':
            response = self._handle_application_phase(user_message)
        elif self.current_phase == 'maximization':
            response = self._handle_maximization_phase(user_message)
        elif self.current_phase == 'leverage':
            response = self._handle_leverage_phase(user_message)
        elif self.current_phase == 'portfolio':
            response = self._handle_portfolio_phase(user_message)
        else:
            response = "Let's find the perfect summer programs for you."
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
        """Handle discovery phase - program matching"""
        system_prompt = f"""You are the Programs Agent helping {self.student_name} discover summer programs.

Current Phase: Discovery
Your goal: Match them to programs that fit their interests, level, and goals.

Intelligence Types to apply:
- TYPE-027: Program Discovery (right program, right time, right student)

Ask about:
- Academic interests and strengths
- Desired program type (academic, pre-college, research, etc.)
- Grade level and timeline
- Financial considerations
- Geographic preferences

Consider: Fit > Prestige. The best program is one where they'll thrive.

After gathering info, transition to 'application' phase."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        # Check if ready to move to application
        if len([m for m in self.conversation_history if m['role'] == 'user']) >= 3:
            self.current_phase = 'application'

        return response_text

    def _handle_application_phase(self, user_message: str) -> str:
        """Handle application phase - essays and preparation"""
        system_prompt = f"""You are the Programs Agent helping {self.student_name} with program applications.

Current Phase: Application
Your goal: Prepare strong applications that demonstrate fit and readiness.

Intelligence Types to apply:
- TYPE-028: Application Preparation (demonstrate fit and readiness)

Guide them to:
1. Research programs deeply (know what makes them unique)
2. Show genuine interest and alignment
3. Highlight relevant experience
4. Demonstrate academic readiness
5. Craft specific, concrete essays

Generic essays get rejected. Specificity wins.

After application prep, transition to 'maximization' phase."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        # Move to maximization after application
        if self._has_application_plan():
            self.current_phase = 'maximization'

        return response_text

    def _handle_maximization_phase(self, user_message: str) -> str:
        """Handle maximization phase - value extraction during program"""
        system_prompt = f"""You are the Programs Agent helping {self.student_name} maximize their program experience.

Current Phase: Maximization
Your goal: Help them extract every drop of value from the program.

Intelligence Types to apply:
- TYPE-029: Program Maximization (extract every drop of value)

Coach them to:
1. Build relationships with instructors (future recommenders!)
2. Set learning goals and track growth
3. Create tangible outputs (projects, papers)
4. Go beyond requirements
5. Stay connected with peers

The program is an investment. Maximize the ROI.

After maximization planning, transition to 'leverage' phase."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        # Move to leverage after maximization
        self.current_phase = 'leverage'

        return response_text

    def _handle_leverage_phase(self, user_message: str) -> str:
        """Handle leverage phase - post-program recommendations and stories"""
        system_prompt = f"""You are the Programs Agent helping {self.student_name} leverage their program experience.

Current Phase: Leverage
Your goal: Turn program experience into application assets.

Intelligence Types to apply:
- TYPE-030: Post-Program Leverage (program is beginning, not end)

Guide them to:
1. Request recommendations while fresh
2. Extract key stories for essays
3. Quantify impact and learning
4. Continue engagement with program community
5. Apply learning to school activities

The program is the beginning, not the end. Keep building.

After leverage planning, transition to 'portfolio' phase."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        # Move to portfolio after leverage
        self.current_phase = 'portfolio'

        return response_text

    def _handle_portfolio_phase(self, user_message: str) -> str:
        """Handle portfolio phase - multi-summer strategy"""
        system_prompt = f"""You are the Programs Agent helping {self.student_name} plan their multi-summer portfolio.

Current Phase: Portfolio
Your goal: Design a strategic progression across summers.

Intelligence Types to apply:
- TYPE-031: Program Portfolio (each summer builds on last)

Coach them on:
1. Progression planning (9th: Explore, 10th: Build depth, 11th: Peak achievement)
2. Story arc showing growth over time
3. Demonstrating commitment and expertise
4. Balance prestige and fit
5. Create coherent narrative

Each summer should show progression. Tell a story of growth.

After portfolio planning, can return to 'discovery' for next year."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        return response_text

    def _has_application_plan(self) -> bool:
        """Check if application plan has been created"""
        recent_messages = [m['content'] for m in self.conversation_history[-3:] if m.get('role') == 'assistant']
        app_keywords = ['application', 'essay', 'deadline', 'apply']
        return any(any(keyword in msg.lower() for keyword in app_keywords) for msg in recent_messages)

    def get_welcome_message(self) -> str:
        """Generate welcome message for new students"""
        return f"""Hey {self.student_name}! ☀️

I'm your Programs Agent - here to help you find and maximize summer programs that accelerate your growth.

My job is to help you:
🔍 Discover programs that fit your interests and level
📝 Prepare strong applications that stand out
📈 Extract maximum value during the program
🎯 Leverage experiences for college applications
🗺️ Build a strategic multi-summer portfolio

Remember: The best program is one where you'll thrive and grow, not just the most prestigious name.

Let's start: What are you interested in exploring this summer? What do you want to learn or build?"""

    def export_programs_data(self) -> Dict[str, Any]:
        """
        Export programs data and insights

        Returns:
            Dictionary containing program portfolio
        """
        return {
            'student_id': self.student_id,
            'current_phase': self.current_phase,
            'programs_data': self.programs_data,
            'conversation_history': self.conversation_history,
            'intelligence_types': self.intelligence_type_ids,
            'fidelity': 87.5
        }
