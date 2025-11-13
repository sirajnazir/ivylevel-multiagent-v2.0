"""Test intelligence configuration"""

import pytest
from backend.config.intelligence_config import (
    get_agent_types,
    get_universal_types,
    get_domain_types,
    validate_type_id,
    get_all_types,
    UNIVERSAL_INTELLIGENCE_TYPES,
    ASSESSMENT_TYPES,
    GAMEPLAN_TYPES,
)


def test_universal_types_count():
    """Test universal types count is 7"""
    assert len(UNIVERSAL_INTELLIGENCE_TYPES) == 7


def test_assessment_types_count():
    """Test assessment types count is 6"""
    assert len(ASSESSMENT_TYPES) == 6


def test_gameplan_types_count():
    """Test gameplan types count is 6"""
    assert len(GAMEPLAN_TYPES) == 6


def test_get_agent_types_assessment():
    """Test get_agent_types for assessment"""
    types = get_agent_types('assessment')

    # Should have 7 universal + 6 assessment = 13 total
    assert len(types) == 13

    # First 7 should be universal
    assert types[:7] == UNIVERSAL_INTELLIGENCE_TYPES

    # Last 6 should be assessment
    assert types[7:] == ASSESSMENT_TYPES


def test_get_agent_types_gameplan():
    """Test get_agent_types for gameplan"""
    types = get_agent_types('gameplan')

    # Should have 7 universal + 6 gameplan = 13 total
    assert len(types) == 13

    # First 7 should be universal
    assert types[:7] == UNIVERSAL_INTELLIGENCE_TYPES

    # Last 6 should be gameplan
    assert types[7:] == GAMEPLAN_TYPES


def test_get_agent_types_invalid():
    """Test get_agent_types with invalid agent"""
    with pytest.raises(ValueError, match="Unknown agent"):
        get_agent_types('invalid_agent')


def test_get_universal_types():
    """Test get_universal_types"""
    types = get_universal_types()
    assert types == UNIVERSAL_INTELLIGENCE_TYPES


def test_get_domain_types():
    """Test get_domain_types"""
    assessment_types = get_domain_types('assessment')
    assert assessment_types == ASSESSMENT_TYPES

    gameplan_types = get_domain_types('gameplan')
    assert gameplan_types == GAMEPLAN_TYPES


def test_validate_type_id():
    """Test TYPE-ID validation"""
    # Valid
    assert validate_type_id('TYPE-001')
    assert validate_type_id('TYPE-080')
    assert validate_type_id('TYPE-999')

    # Invalid
    assert not validate_type_id('TYPE-1')     # Too short
    assert not validate_type_id('TYPE-0001')  # Too long
    assert not validate_type_id('TYPEABC')    # No hyphen
    assert not validate_type_id('TYPE-ABC')   # Not digits


def test_get_all_types():
    """Test get_all_types returns all unique types"""
    all_types = get_all_types()

    # Should include universal + assessment + gameplan (so far)
    # 7 + 6 + 6 = 19 types
    assert len(all_types) >= 19

    # Should be sorted
    assert all_types == sorted(all_types)

    # Should have no duplicates
    assert len(all_types) == len(set(all_types))
