"""
FeatureFlags - Database-backed feature flag system

Enables gradual rollout from v1.6 to v2.0 with percentage-based
rollout and student-level overrides.

Key Features:
1. Database-backed (persists across restarts)
2. Percentage rollout (1% → 5% → 10% → 25% → 50% → 100%)
3. Student-level overrides (force on/off for specific students)
4. Consistent hashing (same student always gets same version)
5. Instant rollback (set percentage to 0%)
6. Usage statistics (track adoption)

Usage:
    # Check if flag is enabled for a student
    if await FeatureFlags.is_enabled_for_student('USE_BASE_AGENT', student_id):
        agent = AssessmentAgentV2()  # Use v2.0
    else:
        agent = AssessmentAgent()    # Use v1.6

    # Admin: Set rollout percentage
    await FeatureFlags.set_rollout_percentage('USE_BASE_AGENT', 10)  # 10% of students

    # Admin: Override for specific student
    await FeatureFlags.set_student_override('USE_BASE_AGENT', 'student-123', True)
"""

import logging
import hashlib
from typing import Dict, Optional, List
from datetime import datetime, date

from ..primitives.database import execute_query, execute_one, execute_update

logger = logging.getLogger(__name__)


class FeatureFlags:
    """
    Database-backed feature flag system

    This class provides a clean interface to feature flags stored in
    the database, with percentage-based rollout and student overrides.
    """

    # In-memory cache (refreshed every 60 seconds)
    _cache: Dict[str, Dict] = {}
    _cache_timestamp: Optional[datetime] = None
    _cache_ttl_seconds = 60

    # =========================================================================
    # PUBLIC API - Check Flags
    # =========================================================================

    @classmethod
    async def is_enabled(cls, flag_name: str) -> bool:
        """
        Check if a flag is globally enabled

        Args:
            flag_name: Name of the flag (e.g., 'USE_BASE_AGENT')

        Returns:
            True if enabled globally, False otherwise
        """
        flag = await cls._get_flag(flag_name)
        if not flag:
            return False

        return flag['enabled']

    @classmethod
    async def is_enabled_for_student(
        cls,
        flag_name: str,
        student_id: str
    ) -> bool:
        """
        Check if a flag is enabled for a specific student

        This is the main method to use. It checks:
        1. Student-specific override (highest priority)
        2. Percentage rollout (hash-based, consistent)
        3. Global enabled flag (fallback)

        Args:
            flag_name: Name of the flag
            student_id: Student ID

        Returns:
            True if enabled for this student, False otherwise

        Example:
            if await FeatureFlags.is_enabled_for_student('USE_BASE_AGENT', 'student-123'):
                # Use v2.0
            else:
                # Use v1.6
        """
        # Check student-specific override first (highest priority)
        override = await cls._get_student_override(flag_name, student_id)
        if override is not None:
            logger.debug(
                f'[FLAG] {flag_name} for {student_id}: '
                f'override={override}'
            )
            return override

        # Get flag configuration
        flag = await cls._get_flag(flag_name)
        if not flag:
            return False

        # If flag is disabled globally, return False
        if not flag['enabled']:
            return False

        # Check percentage rollout using consistent hash
        rollout_percentage = flag['rollout_percentage']

        if rollout_percentage == 0:
            return False
        elif rollout_percentage >= 100:
            return True
        else:
            # Use consistent hashing to determine if this student is in rollout
            in_rollout = cls._is_in_rollout(student_id, rollout_percentage)

            logger.debug(
                f'[FLAG] {flag_name} for {student_id}: '
                f'rollout={rollout_percentage}%, in_rollout={in_rollout}'
            )

            return in_rollout

    # =========================================================================
    # PUBLIC API - Manage Flags (Admin)
    # =========================================================================

    @classmethod
    async def set_rollout_percentage(
        cls,
        flag_name: str,
        percentage: int,
        updated_by: str = 'admin'
    ):
        """
        Set rollout percentage for a flag

        Args:
            flag_name: Name of the flag
            percentage: Percentage to enable (0-100)
            updated_by: Who made this change

        Example:
            # Roll out to 10% of students
            await FeatureFlags.set_rollout_percentage('USE_BASE_AGENT', 10)

            # Roll back (set to 0%)
            await FeatureFlags.set_rollout_percentage('USE_BASE_AGENT', 0)
        """
        if not 0 <= percentage <= 100:
            raise ValueError('Percentage must be between 0 and 100')

        query = """
            UPDATE feature_flags
            SET
                rollout_percentage = $2,
                updated_at = NOW(),
                updated_by = $3
            WHERE flag_name = $1
        """

        await execute_update(query, flag_name, percentage, updated_by)

        # Clear cache
        cls._clear_cache()

        logger.info(
            f'[FLAG] Set {flag_name} rollout to {percentage}% '
            f'(by {updated_by})'
        )

    @classmethod
    async def enable_flag(
        cls,
        flag_name: str,
        updated_by: str = 'admin'
    ):
        """
        Enable a flag globally (still respects rollout percentage)

        Args:
            flag_name: Name of the flag
            updated_by: Who made this change
        """
        query = """
            UPDATE feature_flags
            SET
                enabled = TRUE,
                updated_at = NOW(),
                updated_by = $2
            WHERE flag_name = $1
        """

        await execute_update(query, flag_name, updated_by)

        cls._clear_cache()

        logger.info(f'[FLAG] Enabled {flag_name} (by {updated_by})')

    @classmethod
    async def disable_flag(
        cls,
        flag_name: str,
        updated_by: str = 'admin'
    ):
        """
        Disable a flag globally (instant rollback)

        Args:
            flag_name: Name of the flag
            updated_by: Who made this change
        """
        query = """
            UPDATE feature_flags
            SET
                enabled = FALSE,
                updated_at = NOW(),
                updated_by = $2
            WHERE flag_name = $1
        """

        await execute_update(query, flag_name, updated_by)

        cls._clear_cache()

        logger.warning(f'[FLAG] Disabled {flag_name} (by {updated_by})')

    @classmethod
    async def set_student_override(
        cls,
        flag_name: str,
        student_id: str,
        enabled: bool,
        reason: str = '',
        created_by: str = 'admin'
    ):
        """
        Override flag for a specific student

        Args:
            flag_name: Name of the flag
            student_id: Student ID
            enabled: Whether to enable or disable
            reason: Why this override exists
            created_by: Who made this override

        Example:
            # Force student to v2.0 for testing
            await FeatureFlags.set_student_override(
                'USE_BASE_AGENT',
                'student-123',
                True,
                reason='Beta tester'
            )
        """
        query = """
            INSERT INTO feature_flag_overrides (
                flag_name, student_id, enabled, reason, created_by
            )
            VALUES ($1, $2, $3, $4, $5)
            ON CONFLICT (flag_name, student_id)
            DO UPDATE SET
                enabled = EXCLUDED.enabled,
                reason = EXCLUDED.reason,
                created_at = NOW(),
                created_by = EXCLUDED.created_by
        """

        await execute_update(
            query,
            flag_name,
            student_id,
            enabled,
            reason,
            created_by
        )

        logger.info(
            f'[FLAG] Override {flag_name} for {student_id}: {enabled} '
            f'(reason: {reason})'
        )

    @classmethod
    async def remove_student_override(
        cls,
        flag_name: str,
        student_id: str
    ):
        """
        Remove student-specific override

        Args:
            flag_name: Name of the flag
            student_id: Student ID
        """
        query = """
            DELETE FROM feature_flag_overrides
            WHERE flag_name = $1 AND student_id = $2
        """

        await execute_update(query, flag_name, student_id)

        logger.info(f'[FLAG] Removed override for {student_id} on {flag_name}')

    # =========================================================================
    # PUBLIC API - Statistics
    # =========================================================================

    @classmethod
    async def get_stats(cls, flag_name: str) -> Dict:
        """
        Get usage statistics for a flag

        Args:
            flag_name: Name of the flag

        Returns:
            Dictionary with stats (enabled_count, disabled_count, etc.)
        """
        # Get flag config
        flag = await cls._get_flag(flag_name)

        # Get override count
        query_overrides = """
            SELECT
                COUNT(*) FILTER (WHERE enabled = TRUE) as overrides_enabled,
                COUNT(*) FILTER (WHERE enabled = FALSE) as overrides_disabled
            FROM feature_flag_overrides
            WHERE flag_name = $1
        """

        overrides = await execute_one(query_overrides, flag_name)

        # Get today's usage stats
        query_usage = """
            SELECT
                total_checks,
                enabled_count,
                disabled_count,
                unique_students_enabled,
                unique_students_disabled
            FROM feature_flag_usage_stats
            WHERE flag_name = $1 AND date = $2
        """

        usage = await execute_one(query_usage, flag_name, date.today())

        return {
            'flag_name': flag_name,
            'enabled': flag['enabled'] if flag else False,
            'rollout_percentage': flag['rollout_percentage'] if flag else 0,
            'overrides_enabled': overrides['overrides_enabled'] if overrides else 0,
            'overrides_disabled': overrides['overrides_disabled'] if overrides else 0,
            'today_checks': usage['total_checks'] if usage else 0,
            'today_enabled': usage['enabled_count'] if usage else 0,
            'today_disabled': usage['disabled_count'] if usage else 0,
            'unique_students_enabled': usage['unique_students_enabled'] if usage else 0,
        }

    @classmethod
    async def list_all_flags(cls) -> List[Dict]:
        """
        List all feature flags

        Returns:
            List of flag dictionaries
        """
        query = """
            SELECT
                flag_name,
                enabled,
                rollout_percentage,
                description,
                updated_at,
                updated_by
            FROM feature_flags
            ORDER BY flag_name
        """

        flags = await execute_query(query)
        return flags

    # =========================================================================
    # INTERNAL METHODS
    # =========================================================================

    @classmethod
    async def _get_flag(cls, flag_name: str) -> Optional[Dict]:
        """Get flag configuration from database (with caching)"""
        # Check cache
        if cls._is_cache_valid() and flag_name in cls._cache:
            return cls._cache[flag_name]

        # Query database
        query = """
            SELECT
                flag_name,
                enabled,
                rollout_percentage,
                description
            FROM feature_flags
            WHERE flag_name = $1
        """

        flag = await execute_one(query, flag_name)

        # Update cache
        if flag:
            cls._cache[flag_name] = flag
            cls._cache_timestamp = datetime.now()

        return flag

    @classmethod
    async def _get_student_override(
        cls,
        flag_name: str,
        student_id: str
    ) -> Optional[bool]:
        """Check if student has an override"""
        query = """
            SELECT enabled
            FROM feature_flag_overrides
            WHERE flag_name = $1 AND student_id = $2
        """

        row = await execute_one(query, flag_name, student_id)

        return row['enabled'] if row else None

    @classmethod
    def _is_in_rollout(cls, student_id: str, percentage: int) -> bool:
        """
        Determine if student is in rollout using consistent hashing

        Uses SHA256 hash of student_id to deterministically assign
        students to rollout groups. Same student always gets same result.

        Args:
            student_id: Student ID
            percentage: Rollout percentage (0-100)

        Returns:
            True if student is in the rollout percentage
        """
        # Hash student ID to get consistent value
        hash_value = hashlib.sha256(student_id.encode()).hexdigest()

        # Convert first 8 hex chars to integer (0 to 4,294,967,295)
        hash_int = int(hash_value[:8], 16)

        # Map to percentage (0-100)
        student_percentage = (hash_int % 100) + 1

        # Student is in rollout if their percentage <= rollout percentage
        return student_percentage <= percentage

    @classmethod
    def _is_cache_valid(cls) -> bool:
        """Check if cache is still valid"""
        if cls._cache_timestamp is None:
            return False

        age = (datetime.now() - cls._cache_timestamp).total_seconds()
        return age < cls._cache_ttl_seconds

    @classmethod
    def _clear_cache(cls):
        """Clear the cache"""
        cls._cache.clear()
        cls._cache_timestamp = None
