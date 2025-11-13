"""
Awards Agent v2.0 - Scholarship and Award Strategy
Location: backend/agents/v2/awards_agent_v2.py

Purpose: Guides award discovery, application strategy, and portfolio building
Intelligence Types: TYPE-014, 015, 016, 017, 019, 043 (6 awards types) + 7 universal types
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
from models import ConversationState
from utils.claude_client import get_claude_client


class AwardsAgentV2(BaseAgent):
    """
    Award discovery and application strategy agent.

    Conversation Phases:
    - discovery: Profile matching to awards
    - strategy: Application portfolio design
    - application: Essay and recommendation guidance
    - interview: Interview preparation
    - portfolio: Award impact assessment
    """

    def __init__(self, student_id: str, student_name: str = "there"):
        """
        Initialize Awards Agent v2

        Args:
            student_id: Unique student identifier
            student_name: Student's first name for personalization
        """
        super().__init__("AwardsAgent", student_id)
        self.student_name = student_name
        self.claude_client = get_claude_client()

        # Load intelligence types from config (13 total: 7 universal + 6 awards)
        self.intelligence_type_ids = get_agent_types('awards')

        # Conversation state
        self.current_phase = 'discovery'
        self.awards_data = {}  # Stores award targets and applications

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

                # Load awards data
                if state.metadata:
                    self.awards_data = state.metadata.get('awards_data', {})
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
                'awards_data': self.awards_data,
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
        elif self.current_phase == 'strategy':
            response = self._handle_strategy_phase(user_message)
        elif self.current_phase == 'application':
            response = self._handle_application_phase(user_message)
        elif self.current_phase == 'interview':
            response = self._handle_interview_phase(user_message)
        elif self.current_phase == 'portfolio':
            response = self._handle_portfolio_phase(user_message)
        else:
            response = "Let's find some awards that are perfect for you."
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
        """Handle discovery phase - matching profile to awards"""
        system_prompt = f"""You are the Awards Agent helping {self.student_name} discover relevant awards and scholarships.

Current Phase: Discovery
Your goal: Match their profile to the right awards.

Intelligence Types to apply:
- TYPE-014: Award Discovery (profile matching, timing optimization)

Ask about:
- Academic strengths and achievements
- Extracurricular spikes and leadership
- Community involvement and service
- Financial need considerations
- Timeline (grade level, upcoming deadlines)

After gathering profile info, transition to 'strategy' phase."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        # Check if ready to move to strategy
        if len([m for m in self.conversation_history if m['role'] == 'user']) >= 3:
            self.current_phase = 'strategy'

        return response_text

    def _handle_strategy_phase(self, user_message: str) -> str:
        """Handle strategy phase - application portfolio design"""
        system_prompt = f"""You are the Awards Agent helping {self.student_name} design their award application strategy.

Current Phase: Strategy
Your goal: Build a strategic award portfolio.

Intelligence Types to apply:
- TYPE-015: Application Strategy (quality over quantity, essay recycling)

Guide them to:
1. Prioritize high-value targets
2. Balance reaches and safeties
3. Plan essay recycling strategy
4. Optimize time investment

After creating strategy, transition to 'application' phase."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        # Move to application after strategy is set
        if self._has_award_strategy():
            self.current_phase = 'application'

        return response_text

    def _handle_application_phase(self, user_message: str) -> str:
        """Handle application phase - essay and recommendation guidance"""
        system_prompt = f"""You are the Awards Agent helping {self.student_name} with award applications.

Current Phase: Application
Your goal: Craft compelling essays and secure strong recommendations.

Intelligence Types to apply:
- TYPE-016: Essay Development (story selection, narrative arc)
- TYPE-017: Recommendation Management (recommender selection, relationship building)

Help them:
1. Select impactful stories for essays
2. Craft compelling narratives
3. Choose best recommenders
4. Provide context to recommenders

If interview required, transition to 'interview' phase."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        # Check if interview prep needed
        if 'interview' in user_message.lower():
            self.current_phase = 'interview'

        return response_text

    def _handle_interview_phase(self, user_message: str) -> str:
        """Handle interview phase - interview preparation"""
        system_prompt = f"""You are the Awards Agent helping {self.student_name} prepare for award interviews.

Current Phase: Interview
Your goal: Prepare them to shine in interviews.

Intelligence Types to apply:
- TYPE-043: Interview Preparation (STAR method, mock interviews)

Guide them through:
1. Research the organization
2. Prepare STAR examples
3. Practice common questions
4. Plan professional presentation

After interview prep, transition to 'portfolio' phase."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        # Move to portfolio after interview prep
        self.current_phase = 'portfolio'

        return response_text

    def _handle_portfolio_phase(self, user_message: str) -> str:
        """Handle portfolio phase - award impact assessment"""
        system_prompt = f"""You are the Awards Agent helping {self.student_name} assess their award portfolio.

Current Phase: Portfolio
Your goal: Evaluate wins and plan next targets.

Intelligence Types to apply:
- TYPE-019: Award Impact Assessment (win analysis, portfolio strength)

Help them:
1. Celebrate successes
2. Analyze what worked
3. Assess overall portfolio strength
4. Plan next award targets

After portfolio review, can return to 'discovery' for new awards."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        return response_text

    def _has_award_strategy(self) -> bool:
        """Check if award strategy has been created"""
        recent_messages = [m['content'] for m in self.conversation_history[-3:] if m.get('role') == 'assistant']
        strategy_keywords = ['strategy', 'portfolio', 'prioritize', 'target']
        return any(any(keyword in msg.lower() for keyword in strategy_keywords) for msg in recent_messages)

    def get_welcome_message(self) -> str:
        """Generate welcome message for new students"""
        return f"""Hey {self.student_name}! 🏆

I'm your Awards Agent - here to help you discover and win awards that recognize your achievements.

My job is to help you:
🎯 Find awards that match your profile
📋 Design a strategic application portfolio
✍️ Craft compelling essays and applications
🤝 Secure strong recommendations
🎤 Prepare for interviews
📊 Build an impressive award portfolio

Let's start by learning about your strengths and achievements.

What are you most proud of so far? What makes you unique?"""

    def export_awards_data(self) -> Dict[str, Any]:
        """
        Export awards data and insights

        Returns:
            Dictionary containing awards information
        """
        return {
            'student_id': self.student_id,
            'current_phase': self.current_phase,
            'awards_data': self.awards_data,
            'conversation_history': self.conversation_history,
            'intelligence_types': self.intelligence_type_ids,
            'fidelity': 87.0
        }
