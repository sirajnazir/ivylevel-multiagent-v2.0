"""
Tests for FeatureFlags system
"""
import pytest
from backend.v2.utils import FeatureFlags


@pytest.mark.asyncio
async def test_is_in_rollout_consistency():
    """Same student always gets same rollout decision"""
    student_id = 'student-test-123'

    # Check multiple times - should always be same
    results = [
        FeatureFlags._is_in_rollout(student_id, 50)
        for _ in range(10)
    ]

    # All should be identical
    assert len(set(results)) == 1


@pytest.mark.asyncio
async def test_is_in_rollout_percentage():
    """Rollout percentage is approximately correct"""
    # Test with 1000 students
    students = [f'student-{i}' for i in range(1000)]

    # 50% rollout
    in_rollout = sum(
        FeatureFlags._is_in_rollout(s, 50)
        for s in students
    )

    # Should be approximately 500 (allow ±10%)
    assert 450 <= in_rollout <= 550


@pytest.mark.asyncio
async def test_rollout_percentage_boundaries():
    """Rollout percentage boundaries work correctly"""
    student_id = 'student-test'

    # 0% - no one in rollout
    assert FeatureFlags._is_in_rollout(student_id, 0) is False

    # 100% - everyone in rollout
    assert FeatureFlags._is_in_rollout(student_id, 100) is True


@pytest.mark.asyncio
@pytest.mark.skip(reason="Requires database")
async def test_list_all_flags():
    """Can list all feature flags"""
    flags = await FeatureFlags.list_all_flags()

    # Should have at least 4 default flags
    assert len(flags) >= 4

    # Check USE_BASE_AGENT exists
    flag_names = [f['flag_name'] for f in flags]
    assert 'USE_BASE_AGENT' in flag_names


@pytest.mark.asyncio
@pytest.mark.skip(reason="Requires database")
async def test_set_rollout_percentage():
    """Can set rollout percentage"""
    # Set to 25%
    await FeatureFlags.set_rollout_percentage('USE_BASE_AGENT', 25)

    # Verify
    flag = await FeatureFlags._get_flag('USE_BASE_AGENT')
    assert flag['rollout_percentage'] == 25


@pytest.mark.asyncio
@pytest.mark.skip(reason="Requires database")
async def test_student_override():
    """Student override takes precedence"""
    student_id = 'student-override-test'

    # Set override to TRUE
    await FeatureFlags.set_student_override(
        'USE_BASE_AGENT',
        student_id,
        True,
        reason='Test override'
    )

    # Should be enabled even if rollout is 0%
    await FeatureFlags.set_rollout_percentage('USE_BASE_AGENT', 0)
    enabled = await FeatureFlags.is_enabled_for_student('USE_BASE_AGENT', student_id)

    assert enabled is True

    # Remove override
    await FeatureFlags.remove_student_override('USE_BASE_AGENT', student_id)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
