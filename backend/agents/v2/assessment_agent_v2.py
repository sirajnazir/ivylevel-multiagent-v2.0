"""
Assessment Agent v2 - Hybrid Edition
=====================================

Complete assessment agent using TYPE-080 Four Phase Assessment Flow.
This agent orchestrates the 48-question assessment conversation, extracting
facts and building a comprehensive student profile.

Hybrid Pattern:
1. Load TYPE-080 intelligence from database
2. Instantiate TYPE_080_FourPhaseAssessmentFlow with database intelligence
3. Execute assessment through natural conversation
4. Extract facts and store in FactStore
5. Use Claude LLM for natural language generation

Features:
- 4-phase progressive assessment (Foundation → Academics → ECs → Strategic)
- Smart fact extraction from natural language
- Phase transition detection
- Progress tracking
- Natural conversation flow with LLM augmentation

Author: IvyLevel Platform Team
Date: 2025-11-12
"""

from typing import Dict, List, Optional, Any
from backend.intelligence.base.base_intelligence import (
    BaseAgent,
    AgentQuery,
    Fact,
    FactStore
)
from backend.intelligence.types.type_080_assessment_flow import TYPE_080_FourPhaseAssessmentFlow
from backend.v2.primitives.intelligence_registry import IntelligenceRegistry
from backend.utils.claude_client import get_claude_client


class AssessmentAgentV2(BaseAgent):
    """
    Assessment Agent v2 with hybrid intelligence.

    This agent uses TYPE-080 (Four Phase Assessment Flow) to conduct
    comprehensive student assessments through natural conversation.

    Usage:
        # Create agent
        agent = AssessmentAgentV2(student_id="student_123", student_name="Alex")

        # Initialize with database intelligence
        await agent.initialize()

        # Chat
        response = agent.chat("Hi! I'm a junior in high school.")

        # Get progress
        progress = agent.get_assessment_progress()
    """

    def __init__(self, student_id: str, student_name: str = "there"):
        """
        Initialize Assessment Agent v2.

        Args:
            student_id: Student identifier
            student_name: Student's first name (for personalization)
        """
        super().__init__(
            agent_name="Assessment Agent v2",
            student_id=student_id
        )

        self.student_name = student_name
        self.assessment_flow: Optional[TYPE_080_FourPhaseAssessmentFlow] = None
        self.claude_client = get_claude_client()
        self.registry = IntelligenceRegistry()

        # Initialize assessment state
        self.current_phase = 'foundation'
        self.questions_asked = 0
        self.is_initialized = False

    async def initialize(self):
        """
        Initialize agent with database intelligence.

        This loads TYPE-080 from the database and instantiates the
        assessment flow with rich coaching data.
        """
        # Load TYPE-080 intelligence from database
        intelligence_data = await self.registry.get_type('TYPE-080')

        # Instantiate assessment flow with database intelligence
        self.assessment_flow = TYPE_080_FourPhaseAssessmentFlow(intelligence_data)

        self.is_initialized = True

    def chat(self, message: str) -> str:
        """
        Handle a chat message from the student.

        This is the main entry point for assessment conversations.
        It processes the user's message through TYPE-080, extracts facts,
        and generates a natural language response.

        Args:
            message: User's message

        Returns:
            Agent's response (next question or acknowledgment)
        """
        # Check if initialized
        if not self.is_initialized:
            return "Agent not initialized. Please call initialize() first."

        # Add user message to history
        self.add_to_history("user", message)

        # Handle first message (welcome)
        if len(self.conversation_history) == 1:
            response = self._generate_welcome_message()
            self.add_to_history("assistant", response)
            return response

        # Create query
        query = AgentQuery(
            message=message,
            student_id=self.student_id,
            fact_store=self.fact_store,
            context={
                'conversation_history': self.conversation_history,
                'phase': self.current_phase
            }
        )

        # Process through TYPE-080
        result = self.assessment_flow.process(query)

        # Update phase if changed
        new_phase = result.metadata.get('phase', self.current_phase)
        if new_phase != self.current_phase:
            self.current_phase = new_phase

        # Update questions count
        self.questions_asked = result.metadata.get('question_number', self.questions_asked)

        # Generate natural language response with LLM
        natural_response = self._generate_natural_response(
            structured_response=result.response,
            extracted_facts=result.facts,
            user_message=message
        )

        # Add to history
        self.add_to_history("assistant", natural_response)

        return natural_response

    def _generate_welcome_message(self) -> str:
        """Generate welcome message for assessment."""
        return f"""Hi {self.student_name}! I'm so excited to work with you.

I'm going to ask you a series of questions to understand your background, academics, activities, and goals. This usually takes about 20-30 minutes, but we can take breaks anytime.

There are no wrong answers - I just want to get to know the real you. Ready to start?

Let's begin with the basics - what grade are you currently in?"""

    def _generate_natural_response(
        self,
        structured_response: str,
        extracted_facts: List[Fact],
        user_message: str
    ) -> str:
        """
        Generate natural language response using Claude LLM.

        This takes the structured response from TYPE-080 and makes it
        more conversational and personalized.

        Args:
            structured_response: Response from TYPE-080
            extracted_facts: Facts extracted from user message
            user_message: User's original message

        Returns:
            Natural, conversational response
        """
        # If assessment is complete, return structured response as-is
        if 'comprehensive understanding' in structured_response:
            return structured_response

        # Build system prompt
        system_prompt = f"""You are Jenny, an expert college admissions coach conducting a student assessment.

Your role:
- Ask questions naturally and conversationally
- Acknowledge and validate student responses
- Show genuine interest in their answers
- Keep the conversation flowing smoothly
- Use the student's name ({self.student_name}) occasionally

Current context:
- Phase: {self.current_phase}
- Questions asked: {self.questions_asked}/48
- Facts collected: {self.fact_store.get_fact_count()}

The assessment flow has provided this next question: {structured_response}

Make it natural and conversational. Acknowledge what the student just said, then ask the next question."""

        # Build messages
        messages = [
            {
                "role": "user",
                "content": f"""Student just said: "{user_message}"

Generate a natural, conversational response that:
1. Briefly acknowledges their answer (1 sentence)
2. Asks the next question naturally

Next question to ask: {structured_response}"""
            }
        ]

        # Call Claude API
        try:
            response = self.claude_client.chat(
                system=system_prompt,
                messages=messages
            )

            return response.content[0].text

        except Exception as e:
            # Fallback to structured response if LLM fails
            return f"Thanks for sharing! {structured_response}"

    def get_assessment_progress(self) -> Dict[str, Any]:
        """
        Get current assessment progress.

        Returns:
            Dictionary with progress metrics
        """
        if not self.assessment_flow:
            return {'error': 'Agent not initialized'}

        return self.assessment_flow.get_assessment_summary(self.fact_store)

    def get_assessment_summary(self) -> Dict[str, Any]:
        """
        Get comprehensive assessment summary.

        Returns:
            Dictionary with all collected facts organized by category
        """
        progress = self.get_assessment_progress()

        return {
            'student_id': self.student_id,
            'student_name': self.student_name,
            'progress': progress,
            'facts_by_category': {
                'foundation': [
                    fact.to_dict() for fact in
                    self.fact_store.get_category_facts('foundation')
                ],
                'academics': [
                    fact.to_dict() for fact in
                    self.fact_store.get_category_facts('academics')
                ],
                'extracurriculars': [
                    fact.to_dict() for fact in
                    self.fact_store.get_category_facts('extracurriculars')
                ],
                'strategic': [
                    fact.to_dict() for fact in
                    self.fact_store.get_category_facts('strategic')
                ]
            },
            'conversation_length': len(self.conversation_history),
            'is_complete': progress.get('is_complete', False)
        }

    def export_facts(self) -> Dict[str, Any]:
        """
        Export all collected facts for storage.

        Returns:
            Dictionary suitable for JSON serialization
        """
        return {
            'student_id': self.student_id,
            'student_name': self.student_name,
            'timestamp': self.fact_store.get_all_facts()[-1].timestamp.isoformat() if self.fact_store.get_all_facts() else None,
            'facts': [fact.to_dict() for fact in self.fact_store.get_all_facts()],
            'total_facts': self.fact_store.get_fact_count(),
            'conversation_history': self.conversation_history
        }

    def __repr__(self) -> str:
        return f"<AssessmentAgentV2 student={self.student_id} phase={self.current_phase} facts={self.fact_store.get_fact_count()}>"
