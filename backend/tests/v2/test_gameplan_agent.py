"""Test GamePlan Agent v2.0"""

import pytest
from backend.agents.v2.gameplan_agent_v2 import GamePlanAgentV2
from backend.intelligence.base.base_intelligence import Fact


def test_gameplan_agent_initialization():
    """Test GamePlan agent initializes correctly"""
    agent = GamePlanAgentV2(student_id="TEST-001", student_name="Alice")

    # Should have 13 intelligence type IDs (7 universal + 6 gameplan)
    assert len(agent.intelligence_type_ids) == 13
    assert agent.student_name == "Alice"
    assert agent.current_phase == "planning"


def test_gameplan_agent_welcome_no_assessment():
    """Test GamePlan agent welcome when assessment incomplete"""
    agent = GamePlanAgentV2(student_id="TEST-001", student_name="Bob")

    response = agent.chat("")

    assert "Hi Bob" in response
    assert "GamePlan Agent" in response
    assert "assessment" in response.lower()


def test_gameplan_agent_welcome_with_assessment():
    """Test GamePlan agent welcome when assessment complete"""
    agent = GamePlanAgentV2(student_id="TEST-001", student_name="Charlie")

    # Add some assessment facts
    for i in range(15):
        agent.fact_store.add_fact(Fact(
            category='assessment',
            key=f'fact_{i}',
            value=f'value_{i}'
        ))

    response = agent.chat("")

    assert "Hi Charlie" in response
    assert "ready to create" in response.lower()
    assert "93-week roadmap" in response


def test_gameplan_agent_roadmap_generation():
    """Test GamePlan agent generates roadmap"""
    agent = GamePlanAgentV2(student_id="TEST-001", student_name="Diana")

    # Add assessment facts
    for i in range(15):
        agent.fact_store.add_fact(Fact(
            category='assessment',
            key=f'fact_{i}',
            value=f'value_{i}'
        ))

    # Start conversation
    agent.chat("")  # Welcome

    # Agree to generate
    response = agent.chat("yes")

    assert "roadmap is ready" in response.lower()
    assert agent.roadmap is not None
    assert agent.current_phase == "review"


def test_gameplan_agent_roadmap_summary():
    """Test GamePlan agent roadmap summary"""
    agent = GamePlanAgentV2(student_id="TEST-001", student_name="Eve")

    # Before generation
    summary = agent.get_roadmap_summary()
    assert summary['status'] == 'not_generated'

    # Add facts and generate
    for i in range(15):
        agent.fact_store.add_fact(Fact(
            category='assessment',
            key=f'fact_{i}',
            value=f'value_{i}'
        ))

    agent.chat("")
    agent.chat("yes")

    # After generation
    summary = agent.get_roadmap_summary()
    assert summary['status'] == 'generated'
    assert summary['total_facts_used'] == 15
    assert len(summary['priority_gaps']) > 0


def test_gameplan_types_in_config():
    """Test all 6 GamePlan types are defined in config"""
    from backend.config.intelligence_config import GAMEPLAN_TYPES

    expected_types = ['TYPE-001', 'TYPE-002', 'TYPE-003', 'TYPE-004', 'TYPE-006', 'TYPE-007']

    assert len(GAMEPLAN_TYPES) == 6
    for type_id in expected_types:
        assert type_id in GAMEPLAN_TYPES


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
