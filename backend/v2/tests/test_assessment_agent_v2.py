"""
Tests for AssessmentAgentV2
"""
import pytest
from backend.v2.agents import AssessmentAgentV2
from backend.v2.primitives import (
    AgentQuery,
    FactCategory,
    FactStore,
    IntelligenceRegistry
)


def test_assessment_agent_initialization():
    """AssessmentAgentV2 can be initialized"""
    agent = AssessmentAgentV2()

    assert agent.agent_id == 'assessment'
    assert agent.agent_name == 'AssessmentAgentV2'
    assert agent.current_phase == 1
    assert agent.current_layer == 1


def test_assessment_agent_extends_base_agent():
    """AssessmentAgentV2 extends BaseAgent"""
    from backend.v2.primitives import BaseAgent

    agent = AssessmentAgentV2()
    assert isinstance(agent, BaseAgent)


def test_required_facts():
    """AssessmentAgentV2 declares required fact categories"""
    agent = AssessmentAgentV2()

    required = agent.get_required_facts()

    assert len(required) == 6
    assert FactCategory.STUDENT_PROFILE in required
    assert FactCategory.ACADEMIC_DATA in required
    assert FactCategory.ACTIVITY_DATA in required


def test_domain_intelligence_ids():
    """AssessmentAgentV2 declares 6 assessment intelligence types"""
    agent = AssessmentAgentV2()

    domain_types = agent.get_domain_intelligence_ids()

    assert len(domain_types) == 6
    assert 'TYPE-080' in domain_types  # Diagnostic Profile
    assert 'TYPE-081' in domain_types  # Identity Fusion
    assert 'TYPE-082' in domain_types  # Gap Analysis


def test_inherits_universal_intelligence():
    """AssessmentAgentV2 inherits 7 universal intelligence types"""
    agent = AssessmentAgentV2()

    assert len(agent.UNIVERSAL_INTELLIGENCE_IDS) == 7
    assert 'TYPE-005' in agent.UNIVERSAL_INTELLIGENCE_IDS
    assert 'TYPE-020' in agent.UNIVERSAL_INTELLIGENCE_IDS


def test_regex_extraction_gpa():
    """Regex extraction works for GPA patterns"""
    agent = AssessmentAgentV2()

    # GPA extraction
    facts = agent._regex_extract('student-123', "My GPA is 3.85")
    assert len(facts) > 0
    assert facts[0]['kind'] == 'gpa_unweighted'
    assert facts[0]['value'] == '3.85'
    assert facts[0]['student_id'] == 'student-123'


def test_regex_extraction_sat():
    """Regex extraction works for SAT patterns"""
    agent = AssessmentAgentV2()

    # SAT extraction
    facts = agent._regex_extract('student-123', "I got a 1450 on the SAT")
    assert len(facts) > 0
    assert any(f['kind'] == 'sat_total' for f in facts)
    assert any(f['value'] == '1450' for f in facts)


def test_regex_extraction_grade():
    """Regex extraction works for grade level patterns"""
    agent = AssessmentAgentV2()

    # Grade level extraction
    facts = agent._regex_extract('student-123', "I'm a junior in high school")
    assert len(facts) > 0
    assert any(f['kind'] == 'profile_grade_level' for f in facts)
    assert any(f['value'] == '11' for f in facts)


def test_phase_system():
    """Phase system configuration is correct"""
    agent = AssessmentAgentV2()

    assert len(agent.PHASES) == 4
    assert agent.PHASES[1]['name'] == 'Introduction'
    assert agent.PHASES[2]['name'] == 'Core Assessment'
    assert agent.PHASES[3]['name'] == 'Deep Dive'
    assert agent.PHASES[4]['name'] == 'Synthesis'


def test_phase_min_facts():
    """Each phase has correct minimum fact requirements"""
    agent = AssessmentAgentV2()

    assert agent.PHASES[1]['min_facts'] == 10
    assert agent.PHASES[2]['min_facts'] == 40
    assert agent.PHASES[3]['min_facts'] == 65
    assert agent.PHASES[4]['min_facts'] == 75


def test_assessment_progress():
    """Can get assessment progress metrics"""
    agent = AssessmentAgentV2()
    agent.current_phase = 2
    agent.facts_collected = 25

    progress = agent.get_assessment_progress()

    assert progress['current_phase'] == 2
    assert progress['phase_name'] == 'Core Assessment'
    assert progress['facts_collected'] == 25
    assert 0 <= progress['phase_progress'] <= 1.0


def test_total_intelligence_types():
    """Total intelligence types = 7 universal + 6 domain"""
    agent = AssessmentAgentV2()

    universal_count = len(agent.UNIVERSAL_INTELLIGENCE_IDS)
    domain_count = len(agent.get_domain_intelligence_ids())

    assert universal_count == 7
    assert domain_count == 6
    assert universal_count + domain_count == 13


def test_repr():
    """String representation is correct"""
    agent = AssessmentAgentV2()
    agent.current_phase = 2
    agent.current_layer = 5
    agent.facts_collected = 25

    repr_str = repr(agent)
    assert 'AssessmentAgentV2' in repr_str
    assert 'phase=2' in repr_str
    assert 'layer=5' in repr_str
    assert 'facts=25' in repr_str


@pytest.mark.asyncio
@pytest.mark.skip(reason="Requires database and dependencies")
async def test_handle_query_with_dependencies():
    """AssessmentAgentV2 can handle query with dependencies injected"""
    agent = AssessmentAgentV2()

    # Inject dependencies
    fact_store = FactStore()
    intelligence_registry = IntelligenceRegistry()
    agent.set_dependencies(fact_store, intelligence_registry)

    # Create query
    query = AgentQuery(
        query_id='test-1',
        student_id='student-test',
        message='Hi, I am a junior in high school'
    )

    # Handle query
    response = await agent.handle_query(query)

    assert response is not None
    assert response.response_text is not None
    assert len(response.response_text) > 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
