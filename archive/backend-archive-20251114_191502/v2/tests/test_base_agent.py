"""
Tests for BaseAgent
"""
import pytest
from backend.v2.primitives import BaseAgent, AgentQuery, FactCategory, FactSet
from backend.v2.primitives.types import Fact


class TestAgentImplementation(BaseAgent):
    """Concrete implementation for testing"""

    def get_required_facts(self):
        return [FactCategory.STUDENT_PROFILE]

    def get_domain_intelligence_ids(self):
        return ['TYPE-080']

    async def generate_response(self, query, facts):
        return "Test response"


def test_base_agent_is_abstract():
    """BaseAgent cannot be instantiated directly"""
    with pytest.raises(TypeError):
        BaseAgent('test', 'Test')


def test_concrete_agent_can_be_instantiated():
    """Concrete implementation can be instantiated"""
    agent = TestAgentImplementation('test', 'TestAgent')
    assert agent.agent_id == 'test'
    assert agent.agent_name == 'TestAgent'


def test_universal_intelligence_ids():
    """All agents inherit 7 universal intelligence types"""
    assert len(BaseAgent.UNIVERSAL_INTELLIGENCE_IDS) == 7
    assert 'TYPE-005' in BaseAgent.UNIVERSAL_INTELLIGENCE_IDS
    assert 'TYPE-010' in BaseAgent.UNIVERSAL_INTELLIGENCE_IDS
    assert 'TYPE-011' in BaseAgent.UNIVERSAL_INTELLIGENCE_IDS
    assert 'TYPE-012' in BaseAgent.UNIVERSAL_INTELLIGENCE_IDS
    assert 'TYPE-018' in BaseAgent.UNIVERSAL_INTELLIGENCE_IDS
    assert 'TYPE-020' in BaseAgent.UNIVERSAL_INTELLIGENCE_IDS
    assert 'TYPE-021' in BaseAgent.UNIVERSAL_INTELLIGENCE_IDS


def test_agent_has_required_methods():
    """Concrete agent implements all required methods"""
    agent = TestAgentImplementation('test', 'TestAgent')

    # Check required methods exist
    assert hasattr(agent, 'get_required_facts')
    assert hasattr(agent, 'get_domain_intelligence_ids')
    assert hasattr(agent, 'generate_response')
    assert hasattr(agent, 'handle_query')


def test_agent_get_required_facts():
    """Concrete agent returns required fact categories"""
    agent = TestAgentImplementation('test', 'TestAgent')
    required_facts = agent.get_required_facts()

    assert isinstance(required_facts, list)
    assert len(required_facts) == 1
    assert FactCategory.STUDENT_PROFILE in required_facts


def test_agent_get_domain_intelligence_ids():
    """Concrete agent returns domain intelligence IDs"""
    agent = TestAgentImplementation('test', 'TestAgent')
    intelligence_ids = agent.get_domain_intelligence_ids()

    assert isinstance(intelligence_ids, list)
    assert len(intelligence_ids) == 1
    assert 'TYPE-080' in intelligence_ids


@pytest.mark.asyncio
async def test_handle_query_requires_dependencies():
    """handle_query fails if dependencies not injected"""
    agent = TestAgentImplementation('test', 'TestAgent')
    query = AgentQuery(
        query_id='test-123',
        student_id='student-1',
        message='Hello'
    )

    with pytest.raises(RuntimeError, match='FactStore not injected'):
        await agent.handle_query(query)


def test_agent_repr():
    """Agent has proper string representation"""
    agent = TestAgentImplementation('test', 'TestAgent')
    repr_str = repr(agent)

    assert 'TestAgent' in repr_str
    assert 'test' in repr_str


def test_fact_category_enum():
    """FactCategory enum has all required categories"""
    categories = [cat.value for cat in FactCategory]

    assert 'profile' in categories
    assert 'academic' in categories
    assert 'activities' in categories
    assert 'interests' in categories
    assert 'psychology' in categories
    assert 'context' in categories
    assert 'strategy' in categories
    assert 'awards' in categories
    assert 'programs' in categories
    assert 'scholarships' in categories


def test_agent_query_to_dict():
    """AgentQuery can be serialized to dict"""
    query = AgentQuery(
        query_id='test-123',
        student_id='student-1',
        message='Test message',
        context={'key': 'value'}
    )

    query_dict = query.to_dict()

    assert query_dict['query_id'] == 'test-123'
    assert query_dict['student_id'] == 'student-1'
    assert query_dict['message'] == 'Test message'
    assert query_dict['context'] == {'key': 'value'}
    assert 'timestamp' in query_dict


def test_fact_set_has_sufficient_data():
    """FactSet can check if it has sufficient data"""
    # Create facts for testing
    facts = [
        Fact(
            fact_id='fact-1',
            student_id='student-1',
            kind='profile_grade_level',
            value='11th grade',
            confidence=1.0,
            extraction_source='llm'
        ),
        Fact(
            fact_id='fact-2',
            student_id='student-1',
            kind='gpa_unweighted',
            value='3.8',
            confidence=1.0,
            extraction_source='llm'
        )
    ]

    fact_set = FactSet(facts=facts)

    # Should have profile data
    assert fact_set.has_sufficient_data([FactCategory.STUDENT_PROFILE])

    # Should have academic data
    assert fact_set.has_sufficient_data([FactCategory.ACADEMIC_DATA])

    # Should not have activity data
    assert not fact_set.has_sufficient_data([FactCategory.ACTIVITY_DATA])


def test_fact_set_get_fact_by_kind():
    """FactSet can retrieve specific fact by kind"""
    facts = [
        Fact(
            fact_id='fact-1',
            student_id='student-1',
            kind='profile_grade_level',
            value='11th grade',
            confidence=1.0,
            extraction_source='llm'
        ),
        Fact(
            fact_id='fact-2',
            student_id='student-1',
            kind='gpa_unweighted',
            value='3.8',
            confidence=1.0,
            extraction_source='llm'
        )
    ]

    fact_set = FactSet(facts=facts)

    # Should find GPA fact
    gpa_fact = fact_set.get_fact_by_kind('gpa_unweighted')
    assert gpa_fact is not None
    assert gpa_fact.value == '3.8'

    # Should not find non-existent fact
    missing_fact = fact_set.get_fact_by_kind('nonexistent_fact')
    assert missing_fact is None


def test_fact_set_get_all_fact_ids():
    """FactSet returns all fact IDs"""
    facts = [
        Fact(
            fact_id='fact-1',
            student_id='student-1',
            kind='profile_grade_level',
            value='11th grade',
            confidence=1.0,
            extraction_source='llm'
        ),
        Fact(
            fact_id='fact-2',
            student_id='student-1',
            kind='gpa_unweighted',
            value='3.8',
            confidence=1.0,
            extraction_source='llm'
        )
    ]

    fact_set = FactSet(facts=facts)
    fact_ids = fact_set.get_all_fact_ids()

    assert len(fact_ids) == 2
    assert 'fact-1' in fact_ids
    assert 'fact-2' in fact_ids


def test_fact_to_dict():
    """Fact can be serialized to dict"""
    fact = Fact(
        fact_id='fact-1',
        student_id='student-1',
        kind='gpa_unweighted',
        value='3.8',
        confidence=1.0,
        extraction_source='llm',
        source_type='assessment',
        provenance={'session_id': 'sess-123'}
    )

    fact_dict = fact.to_dict()

    assert fact_dict['fact_id'] == 'fact-1'
    assert fact_dict['student_id'] == 'student-1'
    assert fact_dict['kind'] == 'gpa_unweighted'
    assert fact_dict['value'] == '3.8'
    assert fact_dict['confidence'] == 1.0
    assert fact_dict['extraction_source'] == 'llm'
    assert fact_dict['source_type'] == 'assessment'
    assert fact_dict['provenance'] == {'session_id': 'sess-123'}


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
