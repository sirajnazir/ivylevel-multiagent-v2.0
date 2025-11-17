"""
FactStore - Single source of truth for all facts

This class provides the interface to load, store, and validate facts from the
existing v1.6 vital_facts table.

Key Features:
1. Queries EXISTING vital_facts table (doesn't create new table)
2. Works with existing 288 facts from v1.6
3. Validates against existing 104 fact_kinds
4. In-memory caching for performance
5. Handles both old schema (existing facts) and new schema (future facts)

Usage:
    fact_store = FactStore()
    facts = await fact_store.get_facts(
        student_id='student-123',
        categories=[FactCategory.STUDENT_PROFILE]
    )
"""

import logging
from typing import Dict, List, Optional, Set
from datetime import datetime
import json

from primitives.types import Fact, FactSet, FactCategory
from primitives.database import execute_query, execute_one, execute_update

logger = logging.getLogger(__name__)


class FactValidationError(Exception):
    """Raised when a fact fails validation"""
    pass


class FactStore:
    """
    Single source of truth for student facts

    This class provides a clean interface to the existing v1.6 vital_facts table,
    with caching and validation.
    """

    def __init__(self):
        """Initialize FactStore with empty cache"""
        self._cache: Dict[str, FactSet] = {}  # student_id -> FactSet
        self._fact_kinds_cache: Optional[Dict[str, Dict]] = None
        self.logger = logging.getLogger('ivylevel.fact_store')
        self.logger.info('[FACT_STORE] Initialized')

    # =========================================================================
    # PUBLIC API - Get Facts
    # =========================================================================

    async def get_facts(
        self,
        student_id: str,
        categories: Optional[List[FactCategory]] = None,
        use_cache: bool = True
    ) -> FactSet:
        """
        Get facts for a student, optionally filtered by categories

        Args:
            student_id: Student ID to load facts for
            categories: Optional list of FactCategory to filter by
            use_cache: Whether to use cached facts (default: True)

        Returns:
            FactSet containing the facts

        Example:
            facts = await fact_store.get_facts(
                student_id='student-123',
                categories=[FactCategory.STUDENT_PROFILE, FactCategory.ACADEMIC_DATA]
            )
        """
        # Check cache first
        if use_cache and student_id in self._cache:
            self.logger.debug(f'[CACHE HIT] student_id={student_id}')
            cached_facts = self._cache[student_id]

            # Filter by categories if specified
            if categories:
                filtered = self._filter_by_categories(cached_facts, categories)
                return filtered
            return cached_facts

        # Cache miss - load from database
        self.logger.debug(f'[CACHE MISS] Loading facts for student_id={student_id}')

        # Query existing vital_facts table
        # Note: is_current column may not exist in v1.6, so we handle both cases
        query = """
            SELECT
                fact_id,
                student_id,
                kind,
                value,
                confidence,
                extraction_method as extraction_source,
                modality as source_type,
                created_ts as created_at
            FROM vital_facts
            WHERE student_id = $1
            ORDER BY created_ts DESC
        """

        rows = await execute_query(query, student_id)

        # Convert rows to Fact objects
        facts = []
        for row in rows:
            fact = Fact(
                fact_id=str(row['fact_id']),
                student_id=row['student_id'],
                kind=row['kind'],
                value=row['value'],
                confidence=self._parse_confidence(row['confidence']),
                extraction_source=row['extraction_source'] or 'llm',
                source_type=row.get('source_type'),
                provenance=None,  # v1.6 doesn't have provenance column
                validation_status='validated',
                created_at=row['created_at']
            )
            facts.append(fact)

        fact_set = FactSet(facts=facts)

        # Cache for future requests
        self._cache[student_id] = fact_set

        self.logger.info(f'[LOADED] {len(facts)} facts for student_id={student_id}')

        # Filter by categories if specified
        if categories:
            filtered = self._filter_by_categories(fact_set, categories)
            return filtered

        return fact_set

    async def get_fact_by_id(self, fact_id: str) -> Optional[Fact]:
        """
        Get a specific fact by ID

        Args:
            fact_id: The fact ID

        Returns:
            Fact object or None if not found
        """
        query = """
            SELECT
                fact_id,
                student_id,
                kind,
                value,
                confidence,
                extraction_method as extraction_source,
                modality as source_type,
                created_ts as created_at
            FROM vital_facts
            WHERE fact_id = $1
        """

        row = await execute_one(query, fact_id)

        if not row:
            return None

        return Fact(
            fact_id=str(row['fact_id']),
            student_id=row['student_id'],
            kind=row['kind'],
            value=row['value'],
            confidence=self._parse_confidence(row['confidence']),
            extraction_source=row['extraction_source'] or 'llm',
            source_type=row.get('source_type'),
            provenance=None,
            validation_status='validated',
            created_at=row['created_at']
        )

    # =========================================================================
    # PUBLIC API - Store Facts
    # =========================================================================

    async def store_fact(
        self,
        student_id: str,
        kind: str,
        value: str,
        confidence: float,
        extraction_source: str,
        source_type: Optional[str] = None,
        provenance: Optional[Dict] = None
    ) -> Fact:
        """
        Store a new fact in the database

        Args:
            student_id: Student ID
            kind: Fact kind (must exist in fact_kinds table)
            value: Fact value
            confidence: Confidence score (0.0 to 1.0)
            extraction_source: 'regex', 'llm', or 'manual'
            source_type: Optional source type
            provenance: Optional provenance metadata

        Returns:
            Stored Fact object

        Raises:
            FactValidationError: If fact fails validation

        Example:
            fact = await fact_store.store_fact(
                student_id='student-123',
                kind='gpa_unweighted',
                value='3.8',
                confidence=0.95,
                extraction_source='llm'
            )
        """
        # ✅ v3.3.3 UNIVERSAL FIX: Graceful handling of invalid fact kinds
        try:
            await self._validate_fact(kind=kind, value=value)
        except FactValidationError as e:
            self.logger.warning(f'[INVALID_FACT_KIND] Skipping invalid fact: {str(e)}')
            # Return None instead of crashing - allows extraction to continue
            return None

        # Check for duplicate
        existing = await self._find_duplicate(student_id, kind, value)
        if existing:
            self.logger.debug(f'[DUPLICATE] Fact already exists: {existing.fact_id}')
            return existing

        # Insert into database (using v1.6 schema)
        query = """
            INSERT INTO vital_facts (
                student_id, kind, value, confidence, extraction_method,
                modality, fact_date, source_id, created_ts
            )
            VALUES ($1, $2, $3, $4, $5, $6, NOW(), $7, NOW())
            RETURNING fact_id
        """

        confidence_enum = self._confidence_to_enum(confidence)

        # ✅ FIX: Use dynamic source creation (ported from v1.6 working code)
        source_id = await self._get_or_create_assessment_source(student_id)

        result = await execute_one(
            query,
            student_id,
            kind,
            value,
            confidence_enum,
            extraction_source,
            source_type,
            source_id
        )

        fact_id = str(result['fact_id'])

        # Create Fact object
        fact = Fact(
            fact_id=fact_id,
            student_id=student_id,
            kind=kind,
            value=value,
            confidence=confidence,
            extraction_source=extraction_source,
            source_type=source_type,
            provenance=provenance,
            validation_status='validated',
            created_at=datetime.now()
        )

        # Invalidate cache
        if student_id in self._cache:
            del self._cache[student_id]

        self.logger.info(f'[STORED] New fact {fact_id} for student {student_id}: {kind}={value}')

        return fact

    # =========================================================================
    # PUBLIC API - Validation
    # =========================================================================

    async def validate_fact(self, kind: str, value: str) -> bool:
        """
        Validate a fact against fact_kinds table

        Args:
            kind: Fact kind
            value: Fact value

        Returns:
            True if valid, False otherwise
        """
        try:
            await self._validate_fact(kind, value)
            return True
        except FactValidationError:
            return False

    async def get_valid_fact_kinds(self) -> List[str]:
        """
        Get list of all valid fact kinds

        Returns:
            List of fact kind strings
        """
        fact_kinds = await self._get_fact_kinds()
        return list(fact_kinds.keys())

    # =========================================================================
    # PUBLIC API - Cache Management
    # =========================================================================

    def clear_cache(self, student_id: Optional[str] = None):
        """
        Clear cached facts

        Args:
            student_id: If specified, clear only this student's cache.
                       If None, clear entire cache.
        """
        if student_id:
            if student_id in self._cache:
                del self._cache[student_id]
                self.logger.debug(f'[CACHE] Cleared cache for student {student_id}')
        else:
            self._cache.clear()
            self.logger.debug('[CACHE] Cleared entire cache')

    def get_cache_stats(self) -> Dict[str, int]:
        """
        Get cache statistics

        Returns:
            Dictionary with cache stats
        """
        return {
            'cached_students': len(self._cache),
            'total_cached_facts': sum(len(fs.facts) for fs in self._cache.values())
        }

    # =========================================================================
    # INTERNAL METHODS
    # =========================================================================

    async def _validate_fact(self, kind: str, value: str):
        """
        Validate fact against fact_kinds table

        Raises:
            FactValidationError: If validation fails
        """
        fact_kinds = await self._get_fact_kinds()

        if kind not in fact_kinds:
            raise FactValidationError(
                f'Invalid fact kind: {kind}. Not found in fact_kinds table.'
            )

        # TODO: Add validation_rules checking from fact_kind_rules table
        # For now, just check kind exists

    async def _find_duplicate(
        self,
        student_id: str,
        kind: str,
        value: str
    ) -> Optional[Fact]:
        """Check if fact already exists"""
        query = """
            SELECT fact_id
            FROM vital_facts
            WHERE student_id = $1 AND kind = $2 AND value = $3
            LIMIT 1
        """

        row = await execute_one(query, student_id, kind, value)

        if row:
            return await self.get_fact_by_id(str(row['fact_id']))
        return None

    async def _get_fact_kinds(self) -> Dict[str, Dict]:
        """
        Get all fact kinds from database (with caching)

        Returns:
            Dictionary mapping kind -> fact_kind row
        """
        if self._fact_kinds_cache is not None:
            return self._fact_kinds_cache

        # v1.6 fact_kinds table has: kind, description
        query = """
            SELECT kind, description
            FROM fact_kinds
            ORDER BY kind
        """

        rows = await execute_query(query)

        self._fact_kinds_cache = {
            row['kind']: row for row in rows
        }

        self.logger.info(f'[FACT_KINDS] Loaded {len(self._fact_kinds_cache)} fact kinds')

        return self._fact_kinds_cache

    def _filter_by_categories(
        self,
        fact_set: FactSet,
        categories: List[FactCategory]
    ) -> FactSet:
        """Filter FactSet by categories"""
        filtered_facts = []
        for cat in categories:
            filtered_facts.extend(fact_set.get_facts_by_category(cat))
        return FactSet(facts=filtered_facts)

    @staticmethod
    def _parse_confidence(confidence_value) -> float:
        """
        Parse confidence from database (could be enum or float)

        Args:
            confidence_value: 'high', 'medium', 'low' OR float

        Returns:
            Float between 0.0 and 1.0
        """
        if isinstance(confidence_value, (int, float)):
            return float(confidence_value)

        # Handle enum values
        confidence_map = {
            'high': 0.9,
            'medium': 0.7,
            'low': 0.5
        }
        return confidence_map.get(str(confidence_value).lower(), 0.5)

    @staticmethod
    def _confidence_to_enum(confidence: float) -> str:
        """
        Convert confidence float to enum for database

        Args:
            confidence: Float between 0.0 and 1.0

        Returns:
            'high', 'medium', or 'low'
        """
        if confidence >= 0.8:
            return 'high'
        elif confidence >= 0.6:
            return 'medium'
        else:
            return 'low'

    async def _get_or_create_assessment_source(self, student_id: str) -> str:
        """
        Get or create assessment conversation source

        Ported from v1.6 working code to fix FK constraint violations.
        Creates dynamic per-student source IDs to prevent foreign key errors.

        Args:
            student_id: Student ID

        Returns:
            source_id that is guaranteed to exist in sources table
        """
        source_id = f"SRC-ASSESSMENT-{student_id}"

        # Check if source already exists
        query_check = "SELECT source_id FROM sources WHERE source_id = $1"
        existing = await execute_one(query_check, source_id)

        if existing:
            self.logger.debug(f'[SOURCE] Using existing source: {source_id}')
            return source_id

        # Create new source if it doesn't exist
        query_insert = """
            INSERT INTO sources (
                source_id, student_id, source_type, title, created_ts
            ) VALUES ($1, $2, 'other', 'Assessment Conversation', NOW())
        """

        await execute_update(query_insert, source_id, student_id)

        self.logger.info(f'[SOURCE] Created new source: {source_id}')

        return source_id
