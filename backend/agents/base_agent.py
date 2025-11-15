"""Base Agent - Foundation for all agents

Python translation of BaseAgentWithIntelligence from v36.2 TypeScript.
"""

from abc import ABC
from typing import Dict, List, Any, Optional
from memory.memory_system import MemorySystem
from intelligence.registry import intelligence_registry
from anthropic import Anthropic
from core.env_config import ANTHROPIC_API_KEY

class BaseAgent(ABC):
    """Base class for all agents

    Provides:
    - Memory system integration (3-tier)
    - Intelligence type loading
    - LLM calling
    - Context management
    """

    def __init__(self, student_id: str, agent_name: str, db_session=None):
        # Validate student_id
        if not student_id or not isinstance(student_id, str):
            raise ValueError(f"Invalid student_id: {student_id}. Must be a non-empty string.")

        if not student_id.strip():
            raise ValueError("student_id cannot be empty or whitespace-only.")

        self.student_id = student_id.strip()
        self.agent_name = agent_name

        # Initialize memory system
        self.memory = MemorySystem(student_id, db_session)

        # Initialize LLM client (API key from centralized config)
        self.anthropic = Anthropic(api_key=ANTHROPIC_API_KEY)

        # Load intelligence types for this agent
        self.intelligence_types = intelligence_registry.get_by_agent(agent_name)

        print(f"[{agent_name}] Initialized with {len(self.intelligence_types)} intelligence types for student '{self.student_id}'")

    async def run(self, user_message: str) -> Dict[str, Any]:
        """
        Run the agent - default implementation for v2.0 agents.

        V2 agents use chat() method instead. This provides backward
        compatibility and removes abstract requirement.

        Args:
            user_message: User's input message

        Returns:
            Agent response with metadata
        """
        # Default implementation: call chat() if it exists
        if hasattr(self, 'chat'):
            response = self.chat(user_message)
            return {
                "response": response,
                "agent_type": self.agent_name,
                "student_id": self.student_id
            }

        # Fallback for agents that don't implement chat()
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement either run() or chat() method"
        )

    async def get_context(self) -> Dict[str, Any]:
        """Get relevant context from memory"""
        return await self.memory.get_full_context()

    async def save_interaction(self, user_msg: str, agent_msg: str, metadata: Dict = None):
        """Save interaction to memory"""
        await self.memory.add_interaction(user_msg, agent_msg, metadata)

    async def call_llm(self, messages: List[Dict[str, str]], max_tokens: int = 1000) -> str:
        """Call Claude API

        Args:
            messages: List of {"role": "user/assistant", "content": "..."}
            max_tokens: Maximum response tokens

        Returns:
            LLM response text
        """
        response = self.anthropic.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=max_tokens,
            messages=messages
        )

        return response.content[0].text

    async def use_intelligence(self, type_code: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Use a specific intelligence type

        Args:
            type_code: Intelligence type code (e.g., "TYPE-082")
            input_data: Input for the intelligence type

        Returns:
            Intelligence type output
        """
        if type_code not in self.intelligence_types:
            raise ValueError(f"Intelligence type {type_code} not loaded for {self.agent_name}")

        intelligence = self.intelligence_types[type_code]
        return await intelligence.execute(input_data)

    async def cleanup(self):
        """Clean up resources"""
        await self.memory.cleanup()
