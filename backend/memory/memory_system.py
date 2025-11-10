"""Unified Memory System - 3-tier architecture"""

from typing import List, Dict, Any, Optional
from memory.hot_memory import HotMemory
from memory.warm_memory import WarmMemory
from sqlalchemy.ext.asyncio import AsyncSession

class MemorySystem:
    """Unified interface to 3-tier memory"""

    def __init__(self, student_id: str, db_session: AsyncSession = None):
        self.student_id = student_id

        # Initialize tiers
        self.hot = HotMemory(student_id)
        self.warm = WarmMemory(student_id)  # WarmMemory now manages its own connection
        self._cold = None  # Lazy load cold memory (Pinecone) only when needed

    async def add_interaction(self, user_msg: str, agent_msg: str, metadata: Dict = None):
        """Add interaction to hot memory"""
        await self.hot.add_message("user", user_msg, metadata)
        await self.hot.add_message("assistant", agent_msg, metadata)

    async def get_recent_context(self, count: int = 10) -> List[Dict[str, Any]]:
        """Get recent messages from hot memory"""
        return await self.hot.get_recent_messages(count)

    async def add_fact(self, tier: int, category: str, value: str, confidence: float):
        """Add fact to warm memory"""
        if self.warm:
            return await self.warm.add_fact(tier, category, value, confidence)

    async def get_facts(self, tier: int = None, category: str = None) -> List[Dict[str, Any]]:
        """Get facts from warm memory"""
        if self.warm:
            return await self.warm.get_facts(tier, category)
        return []

    async def search_history(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Search cold memory (lazy load Pinecone)"""
        if self._cold is None:
            try:
                from memory.cold_memory import ColdMemory
                self._cold = ColdMemory(self.student_id)
            except Exception as e:
                # Pinecone not available, return empty results
                print(f"Warning: Cold memory (Pinecone) not available: {e}")
                return []
        return await self._cold.search(query, top_k)

    async def get_full_context(self) -> Dict[str, Any]:
        """Get context from all memory tiers"""
        recent_messages = await self.get_recent_context()
        facts = await self.get_facts() if self.warm else []

        return {
            "recent_messages": recent_messages,
            "facts": facts,
            "fact_count": len(facts)
        }

    async def cleanup(self):
        """Close all connections"""
        await self.hot.disconnect()
        if self.warm:
            await self.warm.disconnect()
