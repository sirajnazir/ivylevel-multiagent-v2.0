"""
IntelligenceRegistry - Singleton registry for all intelligence types

This class loads intelligence types from the database and provides fast
cached access via a three-tier caching system:
1. In-memory cache (instant)
2. Redis cache (fast, 18-minute TTL) - optional for now
3. Database (authoritative source)

✅ v3.3.3 FIX: Now returns implementation class instances (with execute() method)
             instead of data models

Usage:
    # Get the singleton instance
    registry = IntelligenceRegistry()

    # Load an intelligence type implementation
    intelligence = await registry.get('TYPE-080')

    # Execute intelligence (v3.3.3: use execute(), not process())
    result = await intelligence.execute(input_data)
"""

import logging
from typing import Dict, List, Optional, Any
import threading

from primitives.intelligence_type import IntelligenceType
from primitives.database import execute_query, execute_one

logger = logging.getLogger(__name__)

# ============================================================================
# v3.3.3 UNIVERSAL FIX: Implementation Class Mapping
# ============================================================================
# Maps type_id to actual implementation class
# This allows registry to instantiate the correct class for each intelligence type
# ============================================================================

_IMPLEMENTATION_CLASSES = {
    # Assessment Intelligence Types (TYPE-080 through TYPE-085)
    'TYPE-080': 'intelligence.types.type_080_assessment_flow.TYPE080_FourPhaseAssessmentFlow',
    'TYPE-081': 'intelligence.types.type_081_ivyscore_calculation.TYPE081_IvyScoreCalculation',
    'TYPE-082': 'intelligence.types.type_082_gap_analysis_matrix.TYPE082_GapAnalysisMatrix',
    'TYPE-083': 'intelligence.types.type_083_potential_indicator_extraction.TYPE083_PotentialIndicatorExtraction',
    'TYPE-084': 'intelligence.types.type_084_mode_switching_engine.TYPE084_ModeSwitchingEngine',
    'TYPE-085': 'intelligence.types.type_085_rubric_scoring_engine.TYPE085_RubricScoringEngine',
}

def _import_class(class_path: str) -> Any:
    """
    Dynamically import a class from a module path

    Args:
        class_path: Full path like 'module.submodule.ClassName'

    Returns:
        The imported class

    Example:
        cls = _import_class('intelligence.types.type_080_assessment_flow.TYPE080_FourPhaseAssessmentFlow')
    """
    module_path, class_name = class_path.rsplit('.', 1)
    module = __import__(module_path, fromlist=[class_name])
    return getattr(module, class_name)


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

        # In-memory cache: type_id -> Implementation Instance (v3.3.3: changed from IntelligenceType)
        self._cache: Dict[str, Any] = {}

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
    ) -> Optional[Any]:
        """
        Get an intelligence type implementation by ID

        ✅ v3.3.3 FIX: Now returns implementation class instance (with execute() method)
                      instead of just the data model

        Args:
            type_id: Intelligence type ID (e.g., 'TYPE-080')
            use_cache: Whether to use cached version (default: True)

        Returns:
            Intelligence implementation instance or None if not found

        Example:
            intelligence = await registry.get('TYPE-080')
            if intelligence:
                result = await intelligence.execute(input_data)
        """
        # Check in-memory cache first (Tier 1)
        if use_cache and type_id in self._cache:
            self._cache_hits += 1
            self.logger.debug(f'[CACHE HIT] type_id={type_id}')
            return self._cache[type_id]

        # Cache miss - load from database and instantiate
        self._cache_misses += 1
        self.logger.debug(f'[CACHE MISS] Loading type_id={type_id}')

        # ✅ v3.3.3 UNIVERSAL FIX: Instantiate implementation class
        # Step 1: Check if we have an implementation class for this type
        if type_id not in _IMPLEMENTATION_CLASSES:
            self.logger.warning(f'[NOT IMPLEMENTED] No implementation class for {type_id}')
            return None

        # Step 2: Load metadata from database (for future use)
        query = """
            SELECT *
            FROM intelligence_type_registry
            WHERE type_id = $1
            AND active = true
        """
        row = await execute_one(query, type_id)

        if not row:
            self.logger.warning(f'[NOT FOUND] type_id={type_id} not in database')
            return None

        # Step 3: Import and instantiate the implementation class
        try:
            class_path = _IMPLEMENTATION_CLASSES[type_id]
            implementation_class = _import_class(class_path)

            # Instantiate the implementation
            intelligence_instance = implementation_class()

            # Cache the instance for future requests
            self._cache[type_id] = intelligence_instance

            self.logger.info(f'[LOADED] {type_id}: {implementation_class.__name__} instantiated')

            return intelligence_instance

        except Exception as e:
            self.logger.error(f'[ERROR] Failed to instantiate {type_id}: {str(e)}')
            return None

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
            AND active = true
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
            AND active = true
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
            WHERE active = true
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
            WHERE active = true
        """

        row = await execute_one(query)
        return row['count'] if row else 0

    # =========================================================================
    # INTERNAL METHODS
    # =========================================================================

    def __repr__(self) -> str:
        stats = self.get_cache_stats()
        return f'<IntelligenceRegistry cached={stats["cached_types"]} hit_rate={stats["hit_rate_percent"]}%>'
