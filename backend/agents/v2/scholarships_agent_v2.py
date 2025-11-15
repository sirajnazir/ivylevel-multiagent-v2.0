"""
Scholarships Agent v2.0 - Financial Aid and Scholarship Strategy
Location: backend/agents/v2/scholarships_agent_v2.py

Purpose: Guides scholarship discovery, financial aid strategy, and application efficiency
Intelligence Types: TYPE-032, 033, 034, 035, 036, 046 (6 scholarship types) + 7 universal types
Average Fidelity: 87.8%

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


class ScholarshipsAgentV2(BaseAgent):
    """
    Financial aid and scholarship strategy agent.

    Conversation Phases:
    - discovery: Scholarship matching and discovery
    - strategy: Financial aid optimization
    - application: Essay strategy and efficiency
    - tracking: Portfolio tracking and ROI
    - local: Local scholarship mining
    """

    def __init__(self, student_id: str, student_name: str = "there"):
        """
        Initialize Scholarships Agent v2

        Args:
            student_id: Unique student identifier
            student_name: Student's first name for personalization
        """
        super().__init__("ScholarshipsAgent", student_id)
        self.student_name = student_name
        self.claude_client = get_claude_client()

        # Load intelligence types from config (13 total: 7 universal + 6 scholarships)
        self.intelligence_type_ids = get_agent_types('scholarships')

        # Conversation state
        self.current_phase = 'discovery'
        self.scholarships_data = {}  # Stores scholarship portfolio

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

                # Load scholarships data
                if state.metadata:
                    self.scholarships_data = state.metadata.get('scholarships_data', {})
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
                'scholarships_data': self.scholarships_data,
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
        elif self.current_phase == 'tracking':
            response = self._handle_tracking_phase(user_message)
        elif self.current_phase == 'local':
            response = self._handle_local_phase(user_message)
        else:
            response = "Let's find scholarships to help fund your education."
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
        """Handle discovery phase - scholarship matching"""
        system_prompt = f"""You are the Scholarships Agent helping {self.student_name} discover scholarship opportunities.

Current Phase: Discovery
Your goal: Match them to relevant scholarships based on profile and need.

Intelligence Types to apply:
- TYPE-032: Scholarship Discovery (every dollar counts)

Ask about:
- Financial need and EFC
- Academic profile (GPA, test scores)
- Special characteristics (heritage, interests, location)
- Parent employment and affiliations
- Timeline and deadlines

Remember: Local scholarships = less competition = higher win rate.

After gathering profile, transition to 'strategy' phase."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        # Check if ready to move to strategy
        if len([m for m in self.conversation_history if m['role'] == 'user']) >= 3:
            self.current_phase = 'strategy'

        return response_text

    def _handle_strategy_phase(self, user_message: str) -> str:
        """Handle strategy phase - financial aid optimization"""
        system_prompt = f"""You are the Scholarships Agent helping {self.student_name} optimize their financial aid strategy.

Current Phase: Strategy
Your goal: Maximize aid through FAFSA, CSS Profile, and merit scholarships.

Intelligence Types to apply:
- TYPE-033: Financial Aid Strategy (need-based + merit-based = full package)

Guide them on:
1. FAFSA completion (early and accurate)
2. CSS Profile strategy (special circumstances documentation)
3. Merit aid pursuit (target schools with merit, exceed thresholds)
4. Appeal process if needed

Aid maximization = Need-based + Merit-based + Negotiation.

After strategy, transition to 'application' phase."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        # Move to application after strategy
        if self._has_aid_strategy():
            self.current_phase = 'application'

        return response_text

    def _handle_application_phase(self, user_message: str) -> str:
        """Handle application phase - essay strategy and efficiency"""
        system_prompt = f"""You are the Scholarships Agent helping {self.student_name} apply efficiently to scholarships.

Current Phase: Application
Your goal: Maximize applications with minimal time through smart recycling.

Intelligence Types to apply:
- TYPE-034: Essay Strategy (why you, why this scholarship)
- TYPE-035: Application Efficiency (work smart, not just hard)

Coach them on:
1. Creating reusable essay templates
2. Adapting essays for each scholarship
3. Batch processing similar applications
4. Maintaining quality while scaling

Work smart: 20 quality apps > 50 rushed apps.

After application strategy, transition to 'tracking' phase."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        # Move to tracking after application
        self.current_phase = 'tracking'

        return response_text

    def _handle_tracking_phase(self, user_message: str) -> str:
        """Handle tracking phase - portfolio tracking and ROI"""
        system_prompt = f"""You are the Scholarships Agent helping {self.student_name} track their scholarship portfolio.

Current Phase: Tracking
Your goal: Track applications, celebrate wins, optimize ROI.

Intelligence Types to apply:
- TYPE-036: Award Tracking (track everything, celebrate wins)

Help them:
1. Log all applications and deadlines
2. Track submission status
3. Record wins and renewal requirements
4. Calculate ROI (hours invested vs. dollars won)

Every win is a victory. Celebrate progress!

After tracking setup, transition to 'local' phase."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        # Move to local after tracking
        self.current_phase = 'local'

        return response_text

    def _handle_local_phase(self, user_message: str) -> str:
        """Handle local phase - local scholarship mining"""
        system_prompt = f"""You are the Scholarships Agent helping {self.student_name} find local scholarships.

Current Phase: Local
Your goal: Uncover hidden local scholarship gems with less competition.

Intelligence Types to apply:
- TYPE-046: Local Scholarship Mining (local = less competition)

Guide them to:
1. Contact guidance counselor for local lists
2. Check parent employers for programs
3. Survey community organizations
4. Target heritage and hobby groups
5. Look for niche characteristics

Local scholarships have highest ROI. Less competition = higher win rate.

After local mining, can return to 'discovery' for more opportunities."""

        response_text = self.claude_client.chat(
            system=system_prompt,
            messages=self.conversation_history
        )

        return response_text

    def _has_aid_strategy(self) -> bool:
        """Check if financial aid strategy has been created"""
        recent_messages = [m['content'] for m in self.conversation_history[-3:] if m.get('role') == 'assistant']
        strategy_keywords = ['fafsa', 'css', 'merit', 'strategy']
        return any(any(keyword in msg.lower() for keyword in strategy_keywords) for msg in recent_messages)

    def get_welcome_message(self) -> str:
        """Generate welcome message for new students"""
        return f"""Hey {self.student_name}! 💰

I'm your Scholarships Agent - here to help you find and win scholarships to fund your education.

My job is to help you:
🔍 Discover relevant scholarships (national + local)
📊 Optimize financial aid (FAFSA, CSS, merit)
✍️ Apply efficiently through smart essay recycling
📈 Track applications and celebrate wins
💎 Mine local scholarship gems (less competition!)

Remember: Every dollar you win is a dollar less in loans. Local scholarships = highest ROI.

Let's start: What's your financial situation? Do you need aid, or are you hunting merit scholarships?"""

    def export_scholarships_data(self) -> Dict[str, Any]:
        """
        Export scholarships data and insights

        Returns:
            Dictionary containing scholarship portfolio
        """
        return {
            'student_id': self.student_id,
            'current_phase': self.current_phase,
            'scholarships_data': self.scholarships_data,
            'conversation_history': self.conversation_history,
            'intelligence_types': self.intelligence_type_ids,
            'fidelity': 87.8
        }
