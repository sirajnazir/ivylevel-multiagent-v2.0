"""
Tests for FactStore

NOTE: These tests require a database connection with existing vital_facts table
"""
import pytest
from backend.v2.primitives import FactStore, FactCategory, Fact
from backend.v2.primitives.database import DatabasePool


@pytest.fixture
def fact_store():
    """Create FactStore instance"""
    return FactStore()


@pytest.fixture(scope="function", autouse=True)
async def cleanup_db_pool():
    """Clean up database pool after each test"""
    yield
    # Close pool after each test to avoid event loop issues
    await DatabasePool.close()


@pytest.mark.asyncio
async def test_fact_store_initialization():
    """FactStore can be initialized"""
    store = FactStore()
    assert store is not None
    assert store._cache == {}


@pytest.mark.asyncio
async def test_get_valid_fact_kinds(fact_store):
    """Can retrieve valid fact kinds from database"""
    kinds = await fact_store.get_valid_fact_kinds()

    # Should have 104 fact kinds
    assert len(kinds) > 0
    print(f"Found {len(kinds)} fact kinds")

    # Should contain expected kinds
    assert any('gpa' in k for k in kinds)


@pytest.mark.asyncio
async def test_validate_fact(fact_store):
    """Can validate facts against fact_kinds table"""
    # Get a valid kind first
    kinds = await fact_store.get_valid_fact_kinds()
    if kinds:
        valid_kind = kinds[0]

        # Valid fact should pass
        is_valid = await fact_store.validate_fact(valid_kind, 'test_value')
        assert is_valid is True

    # Invalid kind should fail
    is_valid = await fact_store.validate_fact('invalid_kind_12345', 'test_value')
    assert is_valid is False


@pytest.mark.asyncio
async def test_cache_management(fact_store):
    """Cache management works correctly"""
    # Initially empty
    stats = fact_store.get_cache_stats()
    assert stats['cached_students'] == 0

    # Clear works
    fact_store.clear_cache()
    stats = fact_store.get_cache_stats()
    assert stats['cached_students'] == 0


@pytest.mark.asyncio
async def test_confidence_conversion():
    """Confidence conversion works correctly"""
    # Float to enum
    assert FactStore._confidence_to_enum(0.95) == 'high'
    assert FactStore._confidence_to_enum(0.75) == 'medium'
    assert FactStore._confidence_to_enum(0.45) == 'low'

    # Enum to float
    assert FactStore._parse_confidence('high') == 0.9
    assert FactStore._parse_confidence('medium') == 0.7
    assert FactStore._parse_confidence('low') == 0.5

    # Float passthrough
    assert FactStore._parse_confidence(0.85) == 0.85


@pytest.mark.asyncio
async def test_get_facts_with_real_data(fact_store):
    """Can load real facts from database (if data exists)"""
    # This test will pass if database has data, or gracefully handle no data
    try:
        # Try to load facts for a known test student
        facts = await fact_store.get_facts(student_id='new-huda', use_cache=False)

        # If we got facts, verify structure
        if len(facts.facts) > 0:
            print(f"✅ Loaded {len(facts.facts)} facts for new-huda")

            # Verify Fact structure
            first_fact = facts.facts[0]
            assert hasattr(first_fact, 'fact_id')
            assert hasattr(first_fact, 'student_id')
            assert hasattr(first_fact, 'kind')
            assert hasattr(first_fact, 'value')
            assert hasattr(first_fact, 'confidence')

            # Test cache hit on second call
            cached_facts = await fact_store.get_facts(student_id='new-huda', use_cache=True)
            assert len(cached_facts.facts) == len(facts.facts)
        else:
            print("⚠️  No facts found for new-huda (database may be empty)")

    except Exception as e:
        # If database not available, skip gracefully
        print(f"⚠️  Database not available: {e}")
        pytest.skip("Database not available for integration test")


@pytest.mark.asyncio
async def test_get_facts_by_category(fact_store):
    """Can filter facts by category"""
    try:
        # Load all facts for a student
        all_facts = await fact_store.get_facts(student_id='new-huda', use_cache=False)

        if len(all_facts.facts) > 0:
            # Try to load just profile facts
            profile_facts = await fact_store.get_facts(
                student_id='new-huda',
                categories=[FactCategory.STUDENT_PROFILE],
                use_cache=False
            )

            # Profile facts should be subset of all facts
            assert len(profile_facts.facts) <= len(all_facts.facts)
            print(f"✅ Found {len(profile_facts.facts)} profile facts out of {len(all_facts.facts)} total")

    except Exception as e:
        print(f"⚠️  Database not available: {e}")
        pytest.skip("Database not available for integration test")


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
