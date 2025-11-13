"""
Tests for Hybrid Intelligence System
=====================================

Tests the integration of:
- Base intelligence framework (FactStore, BaseIntelligenceType, BaseAgent)
- TYPE-080 Assessment Flow
- Assessment Agent v2

Author: IvyLevel Platform Team
Date: 2025-11-12
"""

import pytest
from backend.intelligence.base.base_intelligence import (
    Fact,
    FactStore,
    AgentQuery,
    IntelligenceResult
)
from backend.intelligence.types.type_080_assessment_flow import TYPE_080_FourPhaseAssessmentFlow
from backend.agents.v2.assessment_agent_v2 import AssessmentAgentV2


class TestFactStore:
    """Test FactStore functionality."""

    def test_fact_creation(self):
        """Test creating a fact."""
        fact = Fact(
            category='profile',
            key='grade_level',
            value='11th',
            confidence=1.0,
            source='test'
        )

        assert fact.category == 'profile'
        assert fact.key == 'grade_level'
        assert fact.value == '11th'
        assert fact.confidence == 1.0

    def test_fact_store_add_and_get(self):
        """Test adding and retrieving facts."""
        store = FactStore()

        fact1 = Fact(category='profile', key='grade_level', value='11th')
        fact2 = Fact(category='academics', key='gpa', value='3.8')

        store.add_fact(fact1)
        store.add_fact(fact2)

        assert store.get_fact_count() == 2
        assert store.get_fact('profile', 'grade_level') == fact1
        assert store.get_fact('academics', 'gpa') == fact2

    def test_fact_store_has_fact(self):
        """Test checking if fact exists."""
        store = FactStore()

        fact = Fact(category='profile', key='name', value='Alex')
        store.add_fact(fact)

        assert store.has_fact('profile', 'name')
        assert not store.has_fact('profile', 'age')

    def test_fact_store_get_category_facts(self):
        """Test getting all facts in a category."""
        store = FactStore()

        store.add_fact(Fact(category='academics', key='gpa', value='3.8'))
        store.add_fact(Fact(category='academics', key='sat', value='1450'))
        store.add_fact(Fact(category='profile', key='name', value='Alex'))

        academic_facts = store.get_category_facts('academics')
        assert len(academic_facts) == 2

    def test_fact_store_to_dict(self):
        """Test serializing fact store to dictionary."""
        store = FactStore()

        store.add_fact(Fact(category='profile', key='name', value='Alex'))

        result = store.to_dict()

        assert 'facts' in result
        assert 'fact_count' in result
        assert result['fact_count'] == 1


class TestTYPE080AssessmentFlow:
    """Test TYPE-080 Assessment Flow."""

    def test_initialization(self):
        """Test initializing TYPE-080 without database intelligence."""
        assessment = TYPE_080_FourPhaseAssessmentFlow()

        assert assessment.type_id == 'TYPE-080'
        assert assessment.name == 'Four Phase Assessment Flow'
        assert len(assessment.phases) == 4
        assert assessment.total_questions == 48

    def test_questions_built(self):
        """Test that 48 questions are built."""
        assessment = TYPE_080_FourPhaseAssessmentFlow()

        total_questions = sum(len(questions) for questions in assessment.questions.values())
        assert total_questions == 48

    def test_phase_structure(self):
        """Test that all phases have 12 questions."""
        assessment = TYPE_080_FourPhaseAssessmentFlow()

        for phase in assessment.phases:
            assert len(assessment.questions[phase]) == 12

    def test_process_first_question(self):
        """Test processing first interaction."""
        assessment = TYPE_080_FourPhaseAssessmentFlow()
        store = FactStore()

        query = AgentQuery(
            message="I'm in 11th grade",
            student_id="test_123",
            fact_store=store,
            context={}
        )

        result = assessment.process(query)

        assert isinstance(result, IntelligenceResult)
        assert result.response  # Should have a response
        assert result.metadata['phase'] == 'foundation'

    def test_determine_phase(self):
        """Test phase determination based on facts."""
        assessment = TYPE_080_FourPhaseAssessmentFlow()
        store = FactStore()

        # Add foundation facts
        for i in range(5):
            store.add_fact(Fact(category='foundation', key=f'fact_{i}', value='test'))

        phase = assessment._determine_phase(store)
        assert phase == 'foundation'

        # Add more facts to trigger academics phase
        for i in range(10):
            store.add_fact(Fact(category='foundation', key=f'fact2_{i}', value='test'))

        phase = assessment._determine_phase(store)
        assert phase == 'academics'

    def test_assessment_completion(self):
        """Test assessment completion detection."""
        assessment = TYPE_080_FourPhaseAssessmentFlow()
        store = FactStore()

        # Add enough facts to complete assessment
        for i in range(45):
            store.add_fact(Fact(category='strategic', key=f'fact_{i}', value='test'))

        assert assessment._is_assessment_complete(store)

    def test_calculate_progress(self):
        """Test progress calculation."""
        assessment = TYPE_080_FourPhaseAssessmentFlow()
        store = FactStore()

        # Empty store = 0% progress
        assert assessment._calculate_progress(store) == 0.0

        # Add 20 facts = 50% progress
        for i in range(20):
            store.add_fact(Fact(category='test', key=f'fact_{i}', value='test'))

        progress = assessment._calculate_progress(store)
        assert 0.4 <= progress <= 0.6  # Approximately 50%

        # Add 20 more facts = 100% progress
        for i in range(20):
            store.add_fact(Fact(category='test', key=f'fact2_{i}', value='test'))

        assert assessment._calculate_progress(store) == 1.0


class TestAssessmentAgentV2:
    """Test Assessment Agent v2."""

    def test_initialization(self):
        """Test creating assessment agent."""
        agent = AssessmentAgentV2(
            student_id="test_123",
            student_name="Alex"
        )

        assert agent.student_id == "test_123"
        assert agent.student_name == "Alex"
        assert agent.agent_name == "Assessment Agent v2"
        assert not agent.is_initialized

    def test_fact_store_created(self):
        """Test that agent creates fact store."""
        agent = AssessmentAgentV2(
            student_id="test_123",
            student_name="Alex"
        )

        assert isinstance(agent.fact_store, FactStore)
        assert agent.fact_store.get_fact_count() == 0

    def test_welcome_message(self):
        """Test welcome message generation."""
        agent = AssessmentAgentV2(
            student_id="test_123",
            student_name="Alex"
        )

        welcome = agent._generate_welcome_message()

        assert "Alex" in welcome
        assert "questions" in welcome.lower()
        assert "grade" in welcome.lower()

    def test_get_assessment_progress_uninitialized(self):
        """Test getting progress when not initialized."""
        agent = AssessmentAgentV2(
            student_id="test_123",
            student_name="Alex"
        )

        progress = agent.get_assessment_progress()
        assert 'error' in progress

    def test_export_facts(self):
        """Test exporting collected facts."""
        agent = AssessmentAgentV2(
            student_id="test_123",
            student_name="Alex"
        )

        # Add some facts
        agent.fact_store.add_fact(Fact(
            category='profile',
            key='name',
            value='Alex'
        ))

        export = agent.export_facts()

        assert export['student_id'] == "test_123"
        assert export['student_name'] == "Alex"
        assert export['total_facts'] == 1
        assert len(export['facts']) == 1


class TestHybridIntegration:
    """Test hybrid intelligence integration."""

    def test_agent_uses_assessment_flow(self):
        """Test that agent properly uses assessment flow."""
        agent = AssessmentAgentV2(
            student_id="test_123",
            student_name="Alex"
        )

        # Assessment flow should be None until initialized
        assert agent.assessment_flow is None

    def test_fact_extraction_flow(self):
        """Test complete fact extraction flow."""
        # Create assessment flow
        assessment = TYPE_080_FourPhaseAssessmentFlow()
        store = FactStore()

        # Simulate conversation
        messages = [
            "I'm in 11th grade",
            "My GPA is 3.8",
            "I play soccer and I'm team captain"
        ]

        for message in messages:
            query = AgentQuery(
                message=message,
                student_id="test_123",
                fact_store=store,
                context={}
            )

            result = assessment.process(query)

            # Facts should be extracted
            assert len(result.facts) > 0

            # Progress should increase
            assert result.metadata['progress'] > 0

    def test_end_to_end_without_llm(self):
        """Test end-to-end flow without LLM calls."""
        # Create agent
        agent = AssessmentAgentV2(
            student_id="test_123",
            student_name="Alex"
        )

        # Manually initialize assessment flow (without database)
        agent.assessment_flow = TYPE_080_FourPhaseAssessmentFlow()
        agent.is_initialized = True

        # Add facts directly
        agent.fact_store.add_fact(Fact(
            category='profile',
            key='grade_level',
            value='11th'
        ))

        agent.fact_store.add_fact(Fact(
            category='academics',
            key='gpa',
            value='3.8'
        ))

        # Get progress
        progress = agent.get_assessment_progress()

        assert progress['total_facts'] == 2
        assert progress['current_phase'] == 'foundation'
        assert not progress['is_complete']


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
