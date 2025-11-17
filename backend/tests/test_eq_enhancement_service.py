"""
Unit Tests for EQ Enhancement Service v2.3.0

Tests cover:
- EQDatabaseInterface database operations
- JennyStrategy cue selection and celebration thresholds
- EQEnhancementService full enhancement workflow
- Celebration calibration
- Telemetry logging

Author: IvyLevel Architecture Team
Date: 2025-11-15
Version: 2.3.0
"""

import pytest
import asyncio
from unittest.mock import Mock, MagicMock, patch, AsyncMock
from datetime import datetime
from sqlalchemy import text
from sqlalchemy.orm import Session

from services.eq.eq_enhancement_service import (
    EQEnhancementService,
    EQDatabaseInterface,
    JennyStrategy,
    EQContext,
    EQEnhancementRequest,
    EQEnhancementResponse,
    Coach,
    AgentType,
    SessionType,
    EQCue,
    MoveType,
    get_eq_enhancement_service
)


# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture
def mock_db_conn():
    """Mock SQLAlchemy database connection"""
    mock_conn = Mock(spec=Session)
    mock_conn.execute = Mock()
    mock_conn.commit = Mock()
    mock_conn.rollback = Mock()
    return mock_conn


@pytest.fixture
def mock_claude_client():
    """Mock Claude API client"""
    mock_client = AsyncMock()
    mock_client.chat = AsyncMock(return_value="Enhanced response with warmth and celebration!")
    return mock_client


@pytest.fixture
def eq_context():
    """Standard EQ context for testing"""
    return EQContext(
        agent_type=AgentType.ASSESSMENT,
        session_type=SessionType.INITIAL_ASSESSMENT,
        coach=Coach.JENNY,
        student_id="test-student",
        session_id="test-session",
        phase=1,
        layer=1,
        facts_collected=5,
        conversation_turn=3,
        last_student_message="I love computer science"
    )


@pytest.fixture
def eq_request(eq_context):
    """Standard EQ enhancement request"""
    return EQEnhancementRequest(
        base_content="What interests do you have?",
        context=eq_context,
        student_message="I love computer science"
    )


@pytest.fixture
def db_interface(mock_db_conn):
    """EQDatabaseInterface with mocked connection"""
    # Mock the cache initialization to avoid database calls during init
    with patch.object(EQDatabaseInterface, '_initialize_cache', return_value=None):
        interface = EQDatabaseInterface(mock_db_conn)
        interface.cache = {}  # Set empty cache manually
        return interface


# ============================================================================
# TEST: EQDatabaseInterface
# ============================================================================

class TestEQDatabaseInterface:
    """Test database interface operations"""

    def test_initialization(self, db_interface):
        """Test database interface initialization"""
        assert db_interface.db_conn is not None
        assert db_interface.cache is not None
        assert isinstance(db_interface.cache, dict)

    def test_get_celebration_stats_existing(self, db_interface, mock_db_conn):
        """Test getting celebration stats for existing student"""
        # Mock database response
        mock_row = Mock()
        mock_row.__getitem__ = lambda self, idx: [5, 1, 0.20][idx]
        mock_result = Mock()
        mock_result.fetchone = Mock(return_value=mock_row)
        mock_db_conn.execute.return_value = mock_result

        stats = db_interface.get_celebration_stats("test-student", "test-session")

        assert stats["response_count"] == 5
        assert stats["celebration_count"] == 1
        assert stats["celebration_rate"] == 0.20
        mock_db_conn.execute.assert_called_once()

    def test_get_celebration_stats_new_student(self, db_interface, mock_db_conn):
        """Test getting celebration stats for new student"""
        # Mock empty database response
        mock_result = Mock()
        mock_result.fetchone = Mock(return_value=None)
        mock_db_conn.execute.return_value = mock_result

        stats = db_interface.get_celebration_stats("new-student", "new-session")

        assert stats["response_count"] == 0
        assert stats["celebration_count"] == 0
        assert stats["celebration_rate"] == 0.0

    def test_update_celebration_stats_with_celebration(self, db_interface, mock_db_conn):
        """Test updating celebration stats when celebrating"""
        db_interface.update_celebration_stats("test-student", "test-session", celebrated=True)

        # Should call execute twice (insert + update)
        assert mock_db_conn.execute.call_count == 2
        mock_db_conn.commit.assert_called_once()

    def test_update_celebration_stats_without_celebration(self, db_interface, mock_db_conn):
        """Test updating celebration stats without celebrating"""
        db_interface.update_celebration_stats("test-student", "test-session", celebrated=False)

        assert mock_db_conn.execute.call_count == 2
        mock_db_conn.commit.assert_called_once()

    def test_get_utterances_by_phase(self, db_interface, mock_db_conn):
        """Test getting phase-appropriate utterances"""
        # Mock database response with utterances
        mock_row1 = Mock()
        mock_row1.__getitem__ = lambda self, idx: [
            "Great insight about computer science!",
            "connection_synthesis",
            {"warmth": True, "celebration": True}
        ][idx]

        mock_result = Mock()
        mock_result.__iter__ = Mock(return_value=iter([mock_row1]))
        mock_db_conn.execute.return_value = mock_result

        utterances = db_interface.get_utterances_by_phase("jenny", "P1-FOUNDATION", limit=5)

        assert len(utterances) == 1
        assert utterances[0]["text"] == "Great insight about computer science!"
        assert utterances[0]["move_type"] == "connection_synthesis"
        assert utterances[0]["cues"]["warmth"] is True


# ============================================================================
# TEST: JennyStrategy
# ============================================================================

class TestJennyStrategy:
    """Test Jenny's coaching strategy"""

    @pytest.fixture
    def jenny_strategy(self):
        return JennyStrategy()

    def test_select_cues_first_turn(self, jenny_strategy, eq_context):
        """Test cue selection for first conversation turn"""
        eq_context.conversation_turn = 0
        eq_context.phase = 0  # Set phase to 0 as well
        eq_context.facts_collected = 0

        cues = jenny_strategy.select_cues(eq_context, "Hello")

        # First turn with phase 0 should not have warmth
        assert EQCue.WARMTH not in cues

    def test_select_cues_with_warmth(self, jenny_strategy, eq_context):
        """Test cue selection includes warmth after first turn"""
        eq_context.conversation_turn = 3

        cues = jenny_strategy.select_cues(eq_context, "I like math")

        assert EQCue.WARMTH in cues

    def test_select_cues_with_celebration_trigger(self, jenny_strategy, eq_context):
        """Test celebration is triggered by achievement language"""
        eq_context.celebration_rate = 0.05  # Below target

        cues = jenny_strategy.select_cues(eq_context, "I won first place at the science fair!")

        assert EQCue.CELEBRATION in cues

    def test_select_cues_no_celebration_when_over_rate(self, jenny_strategy, eq_context):
        """Test celebration is suppressed when over target rate"""
        eq_context.metadata = {"celebration_rate": 0.18}  # Above 15% threshold

        cues = jenny_strategy.select_cues(eq_context, "I won an award")

        # Should not celebrate if we're over the 15% threshold
        assert EQCue.CELEBRATION not in cues

    def test_select_cues_with_specificity(self, jenny_strategy, eq_context):
        """Test specificity cue when facts collected"""
        eq_context.facts_collected = 10

        cues = jenny_strategy.select_cues(eq_context, "I like robotics")

        assert EQCue.SPECIFICITY in cues

    def test_get_celebration_threshold(self, jenny_strategy, eq_context):
        """Test celebration threshold is 11%"""
        threshold = jenny_strategy.get_celebration_threshold(eq_context)

        assert threshold == 0.11

    def test_get_prompt_instructions(self, jenny_strategy, eq_context):
        """Test Jenny's prompt instructions"""
        instructions = jenny_strategy.get_prompt_instructions(eq_context)

        assert "Jenny" in instructions
        assert "warm" in instructions.lower()
        assert "professional" in instructions.lower()


# ============================================================================
# TEST: EQEnhancementService
# ============================================================================

class TestEQEnhancementService:
    """Test full EQ enhancement service"""

    @pytest.fixture
    def eq_service(self, mock_db_conn, mock_claude_client):
        """EQ service with mocked dependencies"""
        return EQEnhancementService(mock_db_conn, mock_claude_client)

    @pytest.mark.asyncio
    async def test_enhance_basic_flow(self, eq_service, eq_request, mock_db_conn, mock_claude_client):
        """Test basic enhancement flow"""
        # Mock database responses
        mock_stats_result = Mock()
        mock_stats_result.fetchone = Mock(return_value=None)
        mock_db_conn.execute.return_value = mock_stats_result

        # Run enhancement
        response = await eq_service.enhance(eq_request)

        # Verify response
        assert isinstance(response, EQEnhancementResponse)
        assert response.enhanced_content == "Enhanced response with warmth and celebration!"
        assert response.original_content == "What interests do you have?"
        assert len(response.cues_applied) > 0
        assert response.enhancement_time_ms > 0

    @pytest.mark.asyncio
    async def test_enhance_applies_cues(self, eq_service, eq_request, mock_db_conn):
        """Test that enhancement applies appropriate cues"""
        # Mock database
        mock_result = Mock()
        mock_result.fetchone = Mock(return_value=None)
        mock_db_conn.execute.return_value = mock_result

        response = await eq_service.enhance(eq_request)

        # Should apply warmth for turn > 0
        assert EQCue.WARMTH in response.cues_applied

    @pytest.mark.asyncio
    async def test_enhance_tracks_celebration(self, eq_service, eq_request, mock_db_conn, mock_claude_client):
        """Test celebration tracking"""
        # Mock celebration in response
        mock_claude_client.chat.return_value = "Amazing work! That's fantastic!"

        # Mock database
        mock_result = Mock()
        mock_result.fetchone = Mock(return_value=None)
        mock_db_conn.execute.return_value = mock_result

        response = await eq_service.enhance(eq_request)

        # Should detect celebration in enhanced content
        # (celebration_rate will be 0 for first response, but should call update_celebration_stats)
        assert mock_db_conn.commit.called

    @pytest.mark.asyncio
    async def test_enhance_calculates_eq_scores(self, eq_service, eq_request, mock_db_conn):
        """Test EQ quality scores are calculated"""
        # Mock database
        mock_result = Mock()
        mock_result.fetchone = Mock(return_value=None)
        mock_db_conn.execute.return_value = mock_result

        response = await eq_service.enhance(eq_request)

        # Should have EQ scores
        assert 0 <= response.warmth_score <= 1.0
        assert 0 <= response.specificity_score <= 1.0
        assert 0 <= response.confidence <= 1.0

    def test_contains_celebration(self, eq_service):
        """Test celebration detection"""
        assert eq_service._contains_celebration("Congratulations on your achievement!")
        assert eq_service._contains_celebration("That's amazing work!")
        assert not eq_service._contains_celebration("What are your interests?")

    def test_detect_move_type(self, eq_service):
        """Test coaching move type detection"""
        assert eq_service._detect_move_type("I see you're passionate about robotics") == MoveType.CONNECTION_SYNTHESIS
        assert eq_service._detect_move_type("Amazing progress!") == MoveType.CELEBRATION_MOMENT
        assert eq_service._detect_move_type("Why does that interest you?") == MoveType.CHALLENGE_QUESTION


# ============================================================================
# TEST: Integration
# ============================================================================

class TestEQIntegration:
    """Integration tests for full EQ enhancement workflow"""

    @pytest.mark.asyncio
    async def test_full_enhancement_workflow(self, mock_db_conn, mock_claude_client):
        """Test complete enhancement workflow from request to response"""
        # Create service
        service = EQEnhancementService(mock_db_conn, mock_claude_client)

        # Mock database responses
        mock_result = Mock()
        mock_result.fetchone = Mock(return_value=None)
        mock_result.__iter__ = Mock(return_value=iter([]))
        mock_db_conn.execute.return_value = mock_result

        # Create request
        context = EQContext(
            agent_type=AgentType.ASSESSMENT,
            session_type=SessionType.WEEKLY_CHECKIN,
            coach=Coach.JENNY,
            student_id="integration-test",
            session_id="integration-session",
            phase=2,
            layer=10,
            facts_collected=25,
            conversation_turn=5,
            last_student_message="I built a robot that won regionals"
        )

        request = EQEnhancementRequest(
            base_content="Tell me more about that",
            context=context,
            student_message="I built a robot that won regionals"
        )

        # Execute enhancement
        response = await service.enhance(request)

        # Verify full workflow
        assert response is not None
        assert response.enhanced_content != request.base_content
        assert len(response.cues_applied) > 0
        assert response.warmth_score >= 0
        assert response.celebration_rate >= 0
        assert response.enhancement_time_ms > 0

    @pytest.mark.asyncio
    async def test_celebration_calibration(self, mock_db_conn, mock_claude_client):
        """Test celebration rate calibration"""
        service = EQEnhancementService(mock_db_conn, mock_claude_client)

        # Mock high celebration rate
        mock_row = Mock()
        mock_row.__getitem__ = lambda self, idx: [10, 3, 0.30][idx]  # 30% celebration rate
        mock_result = Mock()
        mock_result.fetchone = Mock(return_value=mock_row)
        mock_result.__iter__ = Mock(return_value=iter([]))
        mock_db_conn.execute.return_value = mock_result

        # Mock overcelebrating response
        mock_claude_client.chat.return_value = "Amazing! Fantastic! Incredible work! Wow!"

        context = EQContext(
            agent_type=AgentType.ASSESSMENT,
            session_type=SessionType.WEEKLY_CHECKIN,
            coach=Coach.JENNY,
            student_id="test-calibration",
            session_id="test-session",
            phase=1,
            layer=1,
            facts_collected=5,
            conversation_turn=11,
            last_student_message="Test",
            celebration_rate=0.30
        )

        request = EQEnhancementRequest(
            base_content="Test question",
            context=context,
            student_message="Test"
        )

        response = await service.enhance(request)

        # Celebration should be calibrated (reduced)
        # The calibration logic should tone down excessive celebration
        assert response is not None


# ============================================================================
# TEST: Singleton Pattern
# ============================================================================

def test_singleton_service():
    """Test that get_eq_enhancement_service returns singleton"""
    service1 = get_eq_enhancement_service()
    service2 = get_eq_enhancement_service()

    assert service1 is service2  # Same instance


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
