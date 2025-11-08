"""Assessment Agent - Initial student evaluation

Simplified first version. Will enhance with full intelligence types later.
"""

from typing import Dict, Any
from backend.agents.base_agent import BaseAgent

class AssessmentAgent(BaseAgent):
    """Assessment Agent - Evaluates student profile"""

    def __init__(self, student_id: str, db_session=None):
        super().__init__(student_id, "assessment", db_session)
        self.facts_collected = []

    async def run(self, user_message: str) -> Dict[str, Any]:
        """Run assessment conversation

        Simple version:
        1. Get context
        2. Call LLM with coaching style
        3. Save interaction
        4. Return response
        """
        # Get context
        context = await self.get_context()

        # Build prompt
        system_prompt = self._build_system_prompt(context)

        # Call LLM
        messages = [
            {"role": "user", "content": system_prompt + "\n\nStudent: " + user_message}
        ]

        response = await self.call_llm(messages, max_tokens=1000)

        # Save interaction
        await self.save_interaction(user_message, response)

        # TODO: Extract facts (will add later)

        return {
            "response": response,
            "agent": self.agent_name,
            "facts_collected": len(self.facts_collected)
        }

    def _build_system_prompt(self, context: Dict[str, Any]) -> str:
        """Build system prompt with context"""
        prompt = """You are Jenny, an experienced college admissions coach.

Your goal: Understand the student deeply through natural conversation.

Ask ONE question at a time. Be warm, encouraging, and specific.

Context:
"""

        # Add recent messages
        if context.get("recent_messages"):
            prompt += "\nRecent conversation:\n"
            for msg in context["recent_messages"][-5:]:
                prompt += f"{msg['role']}: {msg['content']}\n"

        # Add known facts
        if context.get("facts"):
            prompt += f"\nKnown facts: {len(context['facts'])} facts collected\n"

        return prompt
