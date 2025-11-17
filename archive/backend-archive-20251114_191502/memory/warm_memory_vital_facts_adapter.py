"""
WarmMemory Adapter for vital_facts Table

Adapts WarmMemory interface to use the production vital_facts table,
providing access to 258+ existing production facts while enabling
new fact storage from v1.0 Python agents.

Design:
- Maps WarmMemory tier system to vital_facts modality field
- Maps category/subcategory to vital_facts kind field
- Preserves all existing vital_facts data
- Compatible with fact_kinds validation rules
"""

from typing import Any, Dict, List, Optional
from datetime import datetime
import asyncpg
import os


class WarmMemoryVitalFactsAdapter:
    """
    Production-ready adapter for WarmMemory to use vital_facts table.

    Maps WarmMemory's tier-based fact system to vital_facts schema:
    - tier (1/2/3) → modality field (tier_1/tier_2/tier_3)
    - category_subcategory → kind field
    - confidence (0.0-1.0) → confidence enum (high/medium/low)
    """

    def __init__(self):
        """Initialize adapter (pool will be set by WarmMemory)"""
        self.pool: Optional[asyncpg.Pool] = None
        self.source_ref = 'python_warmmemory_v1'  # Identifier for v1.0 facts

    async def _ensure_source_exists(self, source_id: str, student_id: str) -> None:
        """
        Ensure a source exists in sources table.
        Creates it if it doesn't exist.

        Args:
            source_id: The source ID to ensure exists
            student_id: Student ID for the source
        """
        try:
            await self.pool.execute("""
                INSERT INTO sources (source_id, student_id, source_type, title)
                VALUES ($1, $2, 'other', 'Python WarmMemory v1.0 Agent')
                ON CONFLICT (source_id) DO NOTHING
            """, source_id, student_id)
        except asyncpg.PostgresError:
            # Ignore if sources table has different schema or constraint fails
            pass

    async def _ensure_fact_kind_exists(self, kind: str) -> None:
        """
        Ensure a fact kind exists in fact_kinds table.
        Creates it if it doesn't exist (with ON CONFLICT DO NOTHING).

        Args:
            kind: The fact kind to ensure exists
        """
        try:
            await self.pool.execute("""
                INSERT INTO fact_kinds (kind, fact_type, category, priority)
                VALUES ($1, 'extracted', 'dynamic', 'medium')
                ON CONFLICT (kind) DO NOTHING
            """, kind)
        except asyncpg.PostgresError:
            # If fact_kinds doesn't have these columns, try minimal insert
            try:
                await self.pool.execute("""
                    INSERT INTO fact_kinds (kind)
                    VALUES ($1)
                    ON CONFLICT (kind) DO NOTHING
                """, kind)
            except asyncpg.PostgresError:
                # Ignore if we can't insert - let the vital_facts insert fail with clear error
                pass

    async def store_fact(
        self,
        student_id: str,
        tier: int,
        category: str,
        subcategory: str,
        value: Any,
        confidence: float,
        source_type: str = None,
        extracted_from: str = None
    ) -> str:
        """
        Store a fact in vital_facts table.

        Args:
            student_id: Student identifier (TEXT)
            tier: Fact importance (1=critical, 2=important, 3=nice-to-have)
            category: Fact category (e.g., 'academic', 'extracurricular')
            subcategory: Fact subcategory (e.g., 'gpa', 'test_score')
            value: Fact value (will be converted to TEXT)
            confidence: Confidence score (0.0 to 1.0)
            source_type: Optional source type (defaults to source_ref)
            extracted_from: Optional extraction context

        Returns:
            fact_id (UUID as string)

        Raises:
            ValueError: If tier or confidence out of range
            asyncpg.PostgresError: If database operation fails
        """

        # Validate and normalize inputs
        if not isinstance(tier, int) or tier < 1:
            raise ValueError(f"Invalid tier: {tier}. Must be a positive integer")

        # Map tier to valid range (1-3) - tiers 4-5 map to tier 3
        if tier > 3:
            tier = 3

        if not 0.0 <= confidence <= 1.0:
            raise ValueError(f"Invalid confidence: {confidence}. Must be between 0.0 and 1.0")

        # Build kind field: category_subcategory or just category
        kind = f"{category}_{subcategory}" if subcategory else category

        # Use source_type or default to source_ref
        source_id = source_type or self.source_ref

        # Ensure fact kind and source exist in respective tables
        await self._ensure_fact_kind_exists(kind)
        await self._ensure_source_exists(source_id, student_id)

        # Map confidence float to enum
        if confidence >= 0.8:
            confidence_enum = 'high'
        elif confidence >= 0.5:
            confidence_enum = 'medium'
        else:
            confidence_enum = 'low'

        # Map tier to modality
        modality = f"tier_{tier}"

        # Try to extract numeric value if value is numeric
        numeric_value = None
        try:
            numeric_value = int(value) if isinstance(value, (int, float)) or str(value).isdigit() else None
        except (ValueError, TypeError):
            pass

        # Insert into vital_facts
        query = """
        INSERT INTO vital_facts (
            fact_id, student_id, kind, value,
            fact_date, source_id, confidence, modality, numeric_value, created_ts
        )
        VALUES (uuid_generate_v4(), $1, $2, $3, $4, $5, $6::fact_confidence, $7, $8, NOW())
        RETURNING fact_id
        """

        try:
            fact_id = await self.pool.fetchval(
                query,
                student_id,
                kind,
                str(value),
                datetime.now(),  # fact_date (when fact applies)
                source_id,
                confidence_enum,
                modality,
                numeric_value
            )

            return str(fact_id)

        except asyncpg.PostgresError as e:
            raise Exception(f"Failed to store fact in vital_facts: {e}") from e

    async def get_facts(
        self,
        student_id: str,
        tier: Optional[int] = None,
        category: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve facts from vital_facts table.

        Args:
            student_id: Student identifier
            tier: Optional tier filter (1, 2, or 3)
            category: Optional category filter (matches kind prefix)

        Returns:
            List of facts in WarmMemory format:
            [
                {
                    'id': 'uuid',
                    'student_id': 'student-id',
                    'category': 'category',
                    'subcategory': 'subcategory' or None,
                    'value': 'value',
                    'tier': 1,
                    'confidence': 0.9,
                    'source_type': 'source_id',
                    'extracted_from': 'source_id',
                    'created_at': datetime,
                    'fact_date': datetime
                }
            ]
        """

        # Build query conditions
        conditions = ["student_id = $1"]
        params = [student_id]

        # Add tier filter
        if tier is not None:
            conditions.append(f"modality = ${len(params) + 1}")
            params.append(f"tier_{tier}")

        # Add category filter (matches kind prefix)
        if category:
            conditions.append(f"kind LIKE ${len(params) + 1} || '%'")
            params.append(category)

        # Build and execute query
        query = f"""
        SELECT fact_id, kind, value, confidence, source_id,
               fact_date, modality, numeric_value, created_ts
        FROM vital_facts
        WHERE {' AND '.join(conditions)}
        ORDER BY fact_date DESC, created_ts DESC
        """

        try:
            rows = await self.pool.fetch(query, *params)
        except asyncpg.PostgresError as e:
            raise Exception(f"Failed to retrieve facts from vital_facts: {e}") from e

        # Convert to WarmMemory format
        facts = []

        for row in rows:
            # Parse kind into category and subcategory
            kind_parts = row['kind'].split('_', 1)
            category_val = kind_parts[0]
            subcategory_val = kind_parts[1] if len(kind_parts) > 1 else None

            # Parse tier from modality
            tier_val = 2  # Default tier
            if row['modality'] and row['modality'].startswith('tier_'):
                try:
                    tier_val = int(row['modality'].replace('tier_', ''))
                except (ValueError, TypeError):
                    pass

            # Map confidence enum to float
            confidence_map = {
                'high': 0.9,
                'medium': 0.7,
                'low': 0.5
            }
            confidence_val = confidence_map.get(str(row['confidence']), 0.7)

            fact = {
                'id': str(row['fact_id']),
                'student_id': student_id,
                'category': category_val,
                'subcategory': subcategory_val,
                'value': row['value'],
                'tier': tier_val,
                'confidence': confidence_val,
                'source_type': row['source_id'],
                'extracted_from': row['source_id'],
                'created_at': row['created_ts'],
                'fact_date': row['fact_date']
            }

            # Add numeric_value if available
            if row['numeric_value'] is not None:
                fact['numeric_value'] = row['numeric_value']

            facts.append(fact)

        return facts

    async def get_facts_by_category(
        self,
        student_id: str,
        categories: List[str]
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get facts grouped by category.

        Args:
            student_id: Student identifier
            categories: List of categories to retrieve

        Returns:
            Dictionary mapping category to list of facts
        """
        result = {}

        for category in categories:
            facts = await self.get_facts(student_id, category=category)
            result[category] = facts

        return result

    async def count_facts(
        self,
        student_id: str,
        category: Optional[str] = None,
        tier: Optional[int] = None
    ) -> int:
        """
        Count facts for a student.

        Args:
            student_id: Student identifier
            category: Optional category filter
            tier: Optional tier filter

        Returns:
            Number of facts matching criteria
        """

        conditions = ["student_id = $1"]
        params = [student_id]

        if tier is not None:
            conditions.append(f"modality = ${len(params) + 1}")
            params.append(f"tier_{tier}")

        if category:
            conditions.append(f"kind LIKE ${len(params) + 1} || '%'")
            params.append(category)

        query = f"""
        SELECT COUNT(*)
        FROM vital_facts
        WHERE {' AND '.join(conditions)}
        """

        count = await self.pool.fetchval(query, *params)
        return count or 0

    async def get_fact_kinds(self, student_id: str) -> List[str]:
        """
        Get all unique fact kinds for a student.

        Args:
            student_id: Student identifier

        Returns:
            List of unique kind values
        """

        query = """
        SELECT DISTINCT kind
        FROM vital_facts
        WHERE student_id = $1
        ORDER BY kind
        """

        rows = await self.pool.fetch(query, student_id)
        return [row['kind'] for row in rows]

    async def update_fact(
        self,
        fact_id: str,
        value: Optional[str] = None,
        confidence: Optional[float] = None
    ) -> bool:
        """
        Update an existing fact.

        Args:
            fact_id: UUID of fact to update
            value: New value (optional)
            confidence: New confidence (optional)

        Returns:
            True if update successful, False otherwise
        """

        updates = []
        params = []
        param_num = 1

        if value is not None:
            updates.append(f"value = ${param_num}")
            params.append(str(value))
            param_num += 1

            # Try to update numeric_value too
            try:
                numeric_val = int(value) if str(value).isdigit() else None
                if numeric_val is not None:
                    updates.append(f"numeric_value = ${param_num}")
                    params.append(numeric_val)
                    param_num += 1
            except (ValueError, TypeError):
                pass

        if confidence is not None:
            if not 0.0 <= confidence <= 1.0:
                raise ValueError(f"Invalid confidence: {confidence}")

            confidence_enum = 'high' if confidence >= 0.8 else 'medium' if confidence >= 0.5 else 'low'
            updates.append(f"confidence = ${param_num}::fact_confidence")
            params.append(confidence_enum)
            param_num += 1

        if not updates:
            return False

        # Add fact_id to params
        params.append(fact_id)

        query = f"""
        UPDATE vital_facts
        SET {', '.join(updates)}
        WHERE fact_id = ${param_num}
        """

        try:
            result = await self.pool.execute(query, *params)
            return result == 'UPDATE 1'
        except asyncpg.PostgresError:
            return False


# Example usage:
"""
# Initialize adapter with database pool
import asyncpg

pool = await asyncpg.create_pool(os.getenv("DATABASE_URL"))
adapter = WarmMemoryVitalFactsAdapter()
adapter.pool = pool

# Store a new fact
fact_id = await adapter.store_fact(
    student_id='huda-2025',
    tier=2,
    category='academic',
    subcategory='gpa',
    value='3.8',
    confidence=0.95,
    source_type='python_agent',
    extracted_from='assessment_conversation'
)

# Retrieve all facts for student
all_facts = await adapter.get_facts('huda-2025')
print(f"Found {len(all_facts)} facts")

# Retrieve facts by category
academic_facts = await adapter.get_facts('huda-2025', category='academic')

# Retrieve facts by tier
tier1_facts = await adapter.get_facts('huda-2025', tier=1)

# Get fact counts
total_count = await adapter.count_facts('huda-2025')
academic_count = await adapter.count_facts('huda-2025', category='academic')

# Get all fact kinds
kinds = await adapter.get_fact_kinds('huda-2025')
print(f"Fact kinds: {kinds}")

# Update a fact
success = await adapter.update_fact(fact_id, value='3.9', confidence=0.98)
"""
