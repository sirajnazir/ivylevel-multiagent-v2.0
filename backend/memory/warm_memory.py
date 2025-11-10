"""Warm Memory - PostgreSQL fact storage using vital_facts table"""

from typing import List, Dict, Any
import asyncpg
import os

try:
    from backend.utils.logger import intelligence_logger
except ImportError:
    from utils.logger import intelligence_logger

try:
    from backend.memory.warm_memory_vital_facts_adapter import WarmMemoryVitalFactsAdapter
except ImportError:
    from memory.warm_memory_vital_facts_adapter import WarmMemoryVitalFactsAdapter

class WarmMemory:
    """PostgreSQL-based fact storage using vital_facts table via adapter"""

    def __init__(self, student_id: str):
        self.student_id = student_id
        self.pool = None
        self.adapter = WarmMemoryVitalFactsAdapter()

    async def connect(self):
        """Connect to PostgreSQL"""
        if not self.pool:
            self.pool = await asyncpg.create_pool(
                os.getenv("DATABASE_URL"),
                min_size=1,
                max_size=10
            )
            # Share pool with adapter
            self.adapter.pool = self.pool

    async def disconnect(self):
        """Close connection"""
        if self.pool:
            await self.pool.close()

    async def store_fact(
        self,
        tier: int,
        category: str,
        fact_type: str,
        value: str,
        confidence: float,
        evidence: str = None,
        source_message: str = None
    ) -> str:
        """Store fact in vital_facts table via adapter

        Returns: fact_id (UUID)
        """
        await self.connect()

        try:
            fact_id = await self.adapter.store_fact(
                student_id=self.student_id,
                tier=tier,
                category=category,
                subcategory=fact_type,
                value=value,
                confidence=confidence,
                source_type="conversation",
                extracted_from=source_message
            )

            # Log successful write
            intelligence_logger.log_database_write(
                table="vital_facts",
                operation="INSERT",
                data={
                    "id": str(fact_id),
                    "tier": tier,
                    "category": category,
                    "subcategory": fact_type,
                    "value": value
                },
                success=True
            )

            return str(fact_id)

        except Exception as e:
            intelligence_logger.log_database_write(
                table="vital_facts",
                operation="INSERT",
                data={"error": str(e)},
                success=False
            )
            raise

    async def get_facts(self, tier: int = None, category: str = None) -> List[Dict[str, Any]]:
        """
        Get facts with optional filtering from vital_facts table via adapter.

        Args:
            tier: Optional tier filter (1, 2, or 3)
            category: Optional category filter

        Returns:
            List of facts matching the filters
        """
        await self.connect()

        try:
            facts = await self.adapter.get_facts(
                student_id=self.student_id,
                tier=tier,
                category=category
            )

            # Convert to format expected by callers
            return [
                {
                    "id": f["id"],
                    "tier": f["tier"],
                    "category": f["category"],
                    "fact_type": f.get("subcategory"),
                    "value": f["value"],
                    "confidence": f["confidence"]
                }
                for f in facts
            ]
        except Exception as e:
            intelligence_logger.log_database_write(
                table="vital_facts",
                operation="SELECT",
                data={"error": str(e)},
                success=False
            )
            return []

    async def get_all_facts(self) -> List[Dict[str, Any]]:
        """Get all facts via adapter"""
        return await self.get_facts()

    async def get_fact_count(self) -> int:
        """Get total fact count via adapter"""
        await self.connect()
        return await self.adapter.count_facts(self.student_id)

    async def get_facts_by_tier(self, tier: int) -> List[Dict[str, Any]]:
        """Get facts by tier via adapter"""
        return await self.get_facts(tier=tier)

    async def get_facts_by_category(self, category: str) -> List[Dict[str, Any]]:
        """Get facts by category via adapter"""
        return await self.get_facts(category=category)
