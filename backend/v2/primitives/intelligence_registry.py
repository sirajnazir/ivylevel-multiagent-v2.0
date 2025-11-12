"""
IntelligenceRegistry - Singleton registry for all intelligence types

This class loads intelligence types from the database and provides fast
cached access via a three-tier caching system:
1. In-memory cache (instant)
2. Redis cache (fast, 18-minute TTL) - optional for now
3. Database (authoritative source)

Usage:
    # Get the singleton instance
    registry = IntelligenceRegistry()

    # Load an intelligence type
    intelligence = await registry.get('TYPE-020')

    # Process query
    result = await intelligence.process(query, facts)
"""

import logging
from typing import Dict, List, Optional
import threading

from .intelligence_type import IntelligenceType
from .database import execute_query, execute_one

logger = logging.getLogger(__name__)


class IntelligenceRegistry:
    """
    Singleton registry for all intelligence types

    Provides three-tier caching:
    - Tier 1: In-memory cache (instant)
    - Tier 2: Redis cache (optional, 18-minute TTL)
    - Tier 3: Database (authoritative)

    Thread-safe via lock mechanism.
    """

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        """Singleton pattern - only one instance exists"""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        """Initialize registry (only runs once due to singleton)"""
        if self._initialized:
            return

        # In-memory cache: type_id -> IntelligenceType
        self._cache: Dict[str, IntelligenceType] = {}

        # Cache statistics
        self._cache_hits = 0
        self._cache_misses = 0

        # Redis cache (future enhancement)
        self._redis = None

        self.logger = logging.getLogger('ivylevel.intelligence_registry')
        self.logger.info('[REGISTRY] IntelligenceRegistry initialized')

        self._initialized = True

    # =========================================================================
    # PUBLIC API - Get Intelligence Types
    # =========================================================================

    async def get(
        self,
        type_id: str,
        use_cache: bool = True
    ) -> Optional[IntelligenceType]:
        """
        Get an intelligence type by ID

        Args:
            type_id: Intelligence type ID (e.g., 'TYPE-020')
            use_cache: Whether to use cached version (default: True)

        Returns:
            IntelligenceType instance or None if not found

        Example:
            intelligence = await registry.get('TYPE-020')
            if intelligence:
                result = await intelligence.process(query, facts)
        """
        # Check in-memory cache first (Tier 1)
        if use_cache and type_id in self._cache:
            self._cache_hits += 1
            self.logger.debug(f'[CACHE HIT] type_id={type_id}')
            return self._cache[type_id]

        # Cache miss - load from database
        self._cache_misses += 1
        self.logger.debug(f'[CACHE MISS] Loading type_id={type_id}')

        # Query database (Tier 3)
        query = """
            SELECT *
            FROM intelligence_type_registry
            WHERE type_id = $1
            AND status = 'active'
        """

        row = await execute_one(query, type_id)

        if not row:
            self.logger.warning(f'[NOT FOUND] type_id={type_id}')
            return None

        # Create IntelligenceType from row
        intelligence_type = IntelligenceType.from_db_row(row)

        # Cache for future requests
        self._cache[type_id] = intelligence_type

        self.logger.info(f'[LOADED] {type_id}: {intelligence_type.name}')

        return intelligence_type

    async def get_by_category(
        self,
        category: str,  # 'UNIVERSAL' or 'DOMAIN_SPECIFIC'
        use_cache: bool = True
    ) -> List[IntelligenceType]:
        """
        Get all intelligence types for a category

        Args:
            category: 'UNIVERSAL' or 'DOMAIN_SPECIFIC'
            use_cache: Whether to use cached versions

        Returns:
            List of IntelligenceType instances

        Example:
            universal_types = await registry.get_by_category('UNIVERSAL')
        """
        query = """
            SELECT type_id
            FROM intelligence_type_registry
            WHERE category = $1
            AND status = 'active'
            ORDER BY type_id
        """

        rows = await execute_query(query, category)

        # Load each type (will use cache if available)
        types = []
        for row in rows:
            intelligence_type = await self.get(row['type_id'], use_cache=use_cache)
            if intelligence_type:
                types.append(intelligence_type)

        self.logger.info(f'[CATEGORY] {category}: {len(types)} types')

        return types

    async def get_by_domain(
        self,
        domain: str,  # 'assessment', 'gameplan', etc.
        use_cache: bool = True
    ) -> List[IntelligenceType]:
        """
        Get all intelligence types for a domain

        Args:
            domain: Domain name ('assessment', 'gameplan', etc.)
            use_cache: Whether to use cached versions

        Returns:
            List of IntelligenceType instances

        Example:
            assessment_types = await registry.get_by_domain('assessment')
        """
        query = """
            SELECT type_id
            FROM intelligence_type_registry
            WHERE domain = $1
            AND status = 'active'
            ORDER BY type_id
        """

        rows = await execute_query(query, domain)

        # Load each type
        types = []
        for row in rows:
            intelligence_type = await self.get(row['type_id'], use_cache=use_cache)
            if intelligence_type:
                types.append(intelligence_type)

        self.logger.info(f'[DOMAIN] {domain}: {len(types)} types')

        return types

    async def get_all(
        self,
        use_cache: bool = True
    ) -> List[IntelligenceType]:
        """
        Get all active intelligence types

        Args:
            use_cache: Whether to use cached versions

        Returns:
            List of all IntelligenceType instances
        """
        query = """
            SELECT type_id
            FROM intelligence_type_registry
            WHERE status = 'active'
            ORDER BY category, domain, type_id
        """

        rows = await execute_query(query)

        # Load each type
        types = []
        for row in rows:
            intelligence_type = await self.get(row['type_id'], use_cache=use_cache)
            if intelligence_type:
                types.append(intelligence_type)

        self.logger.info(f'[ALL] Loaded {len(types)} intelligence types')

        return types

    # =========================================================================
    # PUBLIC API - Cache Management
    # =========================================================================

    async def refresh(self, type_id: str) -> Optional[IntelligenceType]:
        """
        Refresh a specific intelligence type from database

        Invalidates cache and reloads from database.

        Args:
            type_id: Intelligence type ID to refresh

        Returns:
            Refreshed IntelligenceType or None if not found
        """
        # Remove from cache
        if type_id in self._cache:
            del self._cache[type_id]
            self.logger.debug(f'[REFRESH] Invalidated cache for {type_id}')

        # Reload from database
        return await self.get(type_id, use_cache=False)

    def clear_cache(self):
        """Clear entire in-memory cache"""
        self._cache.clear()
        self._cache_hits = 0
        self._cache_misses = 0
        self.logger.info('[CACHE] Cleared all cached intelligence types')

    def get_cache_stats(self) -> Dict[str, any]:
        """
        Get cache statistics

        Returns:
            Dictionary with cache metrics
        """
        total_requests = self._cache_hits + self._cache_misses
        hit_rate = (self._cache_hits / total_requests * 100) if total_requests > 0 else 0

        return {
            'cached_types': len(self._cache),
            'cache_hits': self._cache_hits,
            'cache_misses': self._cache_misses,
            'hit_rate_percent': round(hit_rate, 2),
            'total_requests': total_requests
        }

    # =========================================================================
    # PUBLIC API - Preloading
    # =========================================================================

    async def preload_all(self):
        """
        Preload all intelligence types into cache

        Useful for startup to ensure fast first requests.
        """
        self.logger.info('[PRELOAD] Loading all intelligence types...')

        types = await self.get_all(use_cache=False)

        self.logger.info(f'[PRELOAD] Loaded {len(types)} intelligence types into cache')

    async def preload_universal(self):
        """Preload only universal intelligence types"""
        self.logger.info('[PRELOAD] Loading universal types...')

        types = await self.get_by_category('UNIVERSAL', use_cache=False)

        self.logger.info(f'[PRELOAD] Loaded {len(types)} universal types')

    # =========================================================================
    # PUBLIC API - Validation
    # =========================================================================

    async def exists(self, type_id: str) -> bool:
        """
        Check if an intelligence type exists

        Args:
            type_id: Intelligence type ID

        Returns:
            True if exists, False otherwise
        """
        intelligence_type = await self.get(type_id)
        return intelligence_type is not None

    async def get_count(self) -> int:
        """
        Get total count of active intelligence types

        Returns:
            Number of active intelligence types in database
        """
        query = """
            SELECT COUNT(*) as count
            FROM intelligence_type_registry
            WHERE status = 'active'
        """

        row = await execute_one(query)
        return row['count'] if row else 0

    # =========================================================================
    # INTERNAL METHODS
    # =========================================================================

    def __repr__(self) -> str:
        stats = self.get_cache_stats()
        return f'<IntelligenceRegistry cached={stats["cached_types"]} hit_rate={stats["hit_rate_percent"]}%>'
