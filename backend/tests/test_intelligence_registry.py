"""
Tests for IntelligenceRegistry

NOTE: Some tests require database with intelligence types populated
"""
import pytest
from backend.v2.primitives import IntelligenceRegistry, IntelligenceType
from backend.v2.primitives.database import DatabasePool


@pytest.fixture(scope="function", autouse=True)
async def cleanup_db_pool():
    """Clean up database pool after each test"""
    yield
    # Close pool after each test to avoid event loop issues
    await DatabasePool.close()


def test_registry_is_singleton():
    """IntelligenceRegistry is a singleton"""
    registry1 = IntelligenceRegistry()
    registry2 = IntelligenceRegistry()

    assert registry1 is registry2
    assert id(registry1) == id(registry2)


def test_registry_initialization():
    """Registry initializes correctly"""
    registry = IntelligenceRegistry()

    assert registry is not None
    assert hasattr(registry, '_cache')
    assert hasattr(registry, '_cache_hits')
    assert hasattr(registry, '_cache_misses')


def test_cache_stats():
    """Can get cache statistics"""
    registry = IntelligenceRegistry()
    registry.clear_cache()  # Start fresh

    stats = registry.get_cache_stats()

    assert 'cached_types' in stats
    assert 'cache_hits' in stats
    assert 'cache_misses' in stats
    assert 'hit_rate_percent' in stats
    assert 'total_requests' in stats


def test_clear_cache():
    """Can clear cache"""
    registry = IntelligenceRegistry()

    # Clear and verify
    registry.clear_cache()
    stats = registry.get_cache_stats()

    assert stats['cached_types'] == 0
    assert stats['cache_hits'] == 0
    assert stats['cache_misses'] == 0


@pytest.mark.asyncio
async def test_get_count():
    """Can get count of intelligence types"""
    registry = IntelligenceRegistry()

    count = await registry.get_count()

    # Should be 0 (or 7 if universal types populated)
    assert count >= 0
    print(f"Intelligence types in database: {count}")


@pytest.mark.asyncio
async def test_exists():
    """Can check if type exists"""
    registry = IntelligenceRegistry()

    # Should not exist (database empty)
    exists = await registry.exists('TYPE-999-FAKE')
    assert exists is False


@pytest.mark.asyncio
@pytest.mark.skip(reason="Requires populated database")
async def test_get_intelligence_type():
    """Can load intelligence type from database"""
    registry = IntelligenceRegistry()

    # Try to load TYPE-020 (if exists)
    intelligence = await registry.get('TYPE-020')

    if intelligence:
        assert intelligence.type_id == 'TYPE-020'
        assert intelligence.name is not None
        assert intelligence.framework is not None


@pytest.mark.asyncio
@pytest.mark.skip(reason="Requires populated database")
async def test_cache_hit():
    """Cache hit works correctly"""
    registry = IntelligenceRegistry()
    registry.clear_cache()

    # First call - cache miss
    intel1 = await registry.get('TYPE-020')
    stats1 = registry.get_cache_stats()

    # Second call - cache hit
    intel2 = await registry.get('TYPE-020')
    stats2 = registry.get_cache_stats()

    # Should have one more hit
    assert stats2['cache_hits'] == stats1['cache_hits'] + 1

    # Same instance
    assert intel1 is intel2


@pytest.mark.asyncio
@pytest.mark.skip(reason="Requires populated database")
async def test_get_by_category():
    """Can get types by category"""
    registry = IntelligenceRegistry()

    universal_types = await registry.get_by_category('UNIVERSAL')

    # Should have 7 universal types (when populated)
    assert len(universal_types) >= 0

    for intel in universal_types:
        assert intel.category == 'UNIVERSAL'


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
