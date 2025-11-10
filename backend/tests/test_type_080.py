"""Tests for TYPE-080 Four-Phase Assessment Flow"""

import pytest
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.intelligence.types.four_phase_flow import FourPhaseFlow

@pytest.mark.asyncio
async def test_phase_1_discovery():
    """Test Discovery phase (0-25 facts)"""
    intel = FourPhaseFlow()

    result = await intel.execute({
        "facts_collected": 10,
        "target_facts": 105,
        "conversation_turns": 5,
        "student_id": "test-123"
    })

    assert result["triggered"] == True
    assert result["data"]["current_phase"] == 1
    assert result["data"]["phase_name"] == "Discovery"
    assert result["data"]["completion_percentage"] == pytest.approx(9.52, rel=0.1)
    assert result["data"]["should_transition"] == False

@pytest.mark.asyncio
async def test_phase_2_deep_dive():
    """Test Deep Dive phase (26-60 facts)"""
    intel = FourPhaseFlow()

    result = await intel.execute({
        "facts_collected": 40,
        "target_facts": 105,
        "conversation_turns": 20,
        "student_id": "test-456"
    })

    assert result["data"]["current_phase"] == 2
    assert result["data"]["phase_name"] == "Deep Dive"
    assert "specific_targeted" in result["data"]["recommended_question_style"]

@pytest.mark.asyncio
async def test_phase_3_validation():
    """Test Validation phase (61-90 facts)"""
    intel = FourPhaseFlow()

    result = await intel.execute({
        "facts_collected": 75,
        "target_facts": 105,
        "conversation_turns": 35,
        "student_id": "test-789"
    })

    assert result["data"]["current_phase"] == 3
    assert result["data"]["phase_name"] == "Validation"

@pytest.mark.asyncio
async def test_phase_4_synthesis():
    """Test Synthesis phase (91-105 facts)"""
    intel = FourPhaseFlow()

    result = await intel.execute({
        "facts_collected": 95,
        "target_facts": 105,
        "conversation_turns": 45,
        "student_id": "test-xyz"
    })

    assert result["data"]["current_phase"] == 4
    assert result["data"]["phase_name"] == "Synthesis"
    assert result["data"]["completion_percentage"] > 90

@pytest.mark.asyncio
async def test_phase_transition_detection():
    """Test phase transition detection"""
    intel = FourPhaseFlow()

    # At edge of Phase 1
    result = await intel.execute({
        "facts_collected": 25,
        "target_facts": 105,
        "conversation_turns": 12,
        "student_id": "test-edge"
    })

    assert result["data"]["current_phase"] == 1
    assert result["data"]["should_transition"] == True  # Ready to move to Phase 2

    # In Phase 2
    result = await intel.execute({
        "facts_collected": 26,
        "target_facts": 105,
        "conversation_turns": 13,
        "student_id": "test-edge"
    })

    assert result["data"]["current_phase"] == 2
    assert result["data"]["should_transition"] == False
