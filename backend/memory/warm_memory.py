"""Warm Memory - PostgreSQL (Facts and Goals)"""

from typing import List, Dict, Any
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

class WarmMemory:
    """PostgreSQL-based fact and goal storage"""

    def __init__(self, student_id: str, db_session: AsyncSession):
        self.student_id = student_id
        self.db = db_session

    async def add_fact(
        self,
        tier: int,
        category: str,
        value: str,
        confidence: float,
        subcategory: str = None,
        source_type: str = None
    ):
        """Add fact to warm memory"""
        query = """
        INSERT INTO facts (student_id, tier, category, subcategory, value, confidence, source_type)
        VALUES ($1, $2, $3, $4, $5, $6, $7)
        RETURNING id
        """
        result = await self.db.execute(
            query,
            self.student_id,
            tier,
            category,
            subcategory,
            value,
            confidence,
            source_type
        )
        return result.fetchone()[0]

    async def get_facts(
        self,
        tier: int = None,
        category: str = None,
        min_confidence: float = 0.0
    ) -> List[Dict[str, Any]]:
        """Get facts from warm memory"""
        conditions = ["student_id = $1", "confidence >= $2"]
        params = [self.student_id, min_confidence]
        param_count = 2

        if tier is not None:
            param_count += 1
            conditions.append(f"tier = ${param_count}")
            params.append(tier)

        if category:
            param_count += 1
            conditions.append(f"category = ${param_count}")
            params.append(category)

        query = f"""
        SELECT id, tier, category, subcategory, value, confidence, created_at
        FROM facts
        WHERE {' AND '.join(conditions)}
        ORDER BY tier ASC, created_at DESC
        """

        results = await self.db.fetch(query, *params)
        return [dict(row) for row in results]

    async def add_goal(
        self,
        goal_type: str,
        description: str,
        target_date: str = None
    ):
        """Add goal to warm memory"""
        query = """
        INSERT INTO goals (student_id, type, description, target_date)
        VALUES ($1, $2, $3, $4)
        RETURNING id
        """
        result = await self.db.execute(
            query,
            self.student_id,
            goal_type,
            description,
            target_date
        )
        return result.fetchone()[0]

    async def get_goals(self, status: str = None) -> List[Dict[str, Any]]:
        """Get goals from warm memory"""
        if status:
            query = """
            SELECT id, type, description, status, progress, target_date, created_at
            FROM goals
            WHERE student_id = $1 AND status = $2
            ORDER BY created_at DESC
            """
            results = await self.db.fetch(query, self.student_id, status)
        else:
            query = """
            SELECT id, type, description, status, progress, target_date, created_at
            FROM goals
            WHERE student_id = $1
            ORDER BY created_at DESC
            """
            results = await self.db.fetch(query, self.student_id)

        return [dict(row) for row in results]
