"""
Test Suite for All v2 Agents
Location: backend/tests/v2/test_all_agents_v2.py

Tests all 5 remaining agents:
- ExecutionAgentV2
- AwardsAgentV2
- ExtracurricularsAgentV2
- ProgramsAgentV2
- ScholarshipsAgentV2
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from agents.v2.execution_agent_v2 import ExecutionAgentV2
from agents.v2.awards_agent_v2 import AwardsAgentV2
from agents.v2.extracurriculars_agent_v2 import ExtracurricularsAgentV2
from agents.v2.programs_agent_v2 import ProgramsAgentV2
from agents.v2.scholarships_agent_v2 import ScholarshipsAgentV2


# Test fixtures
@pytest.fixture
def mock_db():
    """Mock database session"""
    with patch('agents.base_agent.get_db') as mock:
        db = MagicMock()
        db.query.return_value.filter.return_value.first.return_value = None
        mock.return_value.__next__.return_value = db
        yield mock


@pytest.fixture
def mock_claude_client():
    """Mock Claude client"""
    with patch('agents.v2.execution_agent_v2.get_claude_client') as mock_exec, \
         patch('agents.v2.awards_agent_v2.get_claude_client') as mock_awards, \
         patch('agents.v2.extracurriculars_agent_v2.get_claude_client') as mock_ec, \
         patch('agents.v2.programs_agent_v2.get_claude_client') as mock_prog, \
         patch('agents.v2.scholarships_agent_v2.get_claude_client') as mock_schol:

        client = MagicMock()
        client.chat.return_value = "Mock response from Claude"

        mock_exec.return_value = client
        mock_awards.return_value = client
        mock_ec.return_value = client
        mock_prog.return_value = client
        mock_schol.return_value = client

        yield client


# ============================================================================
# EXECUTION AGENT TESTS
# ============================================================================

def test_execution_agent_initialization(mock_db, mock_claude_client):
    """Test ExecutionAgentV2 initialization"""
    agent = ExecutionAgentV2(student_id="test-123", student_name="Test Student")

    assert agent.student_id == "test-123"
    assert agent.student_name == "Test Student"
    assert agent.agent_name == "ExecutionAgent"
    assert agent.current_phase == "discovery"
    assert len(agent.intelligence_type_ids) == 13  # 7 universal + 6 execution


def test_execution_agent_welcome_message(mock_db, mock_claude_client):
    """Test ExecutionAgentV2 welcome message"""
    agent = ExecutionAgentV2(student_id="test-123", student_name="Alex")
    welcome = agent.get_welcome_message()

    assert "Alex" in welcome
    assert "Execution Agent" in welcome
    assert "weekly sprints" in welcome.lower() or "execution" in welcome.lower()


def test_execution_agent_chat_discovery(mock_db, mock_claude_client):
    """Test ExecutionAgentV2 chat in discovery phase"""
    agent = ExecutionAgentV2(student_id="test-123", student_name="Alex")

    response = agent.chat("I have trouble staying on track with my goals")

    assert isinstance(response, str)
    assert len(response) > 0
    assert agent.current_phase in ['discovery', 'planning']  # May transition


def test_execution_agent_export_metrics(mock_db, mock_claude_client):
    """Test ExecutionAgentV2 export functionality"""
    agent = ExecutionAgentV2(student_id="test-123")
    metrics = agent.export_execution_metrics()

    assert metrics['student_id'] == "test-123"
    assert 'current_phase' in metrics
    assert 'intelligence_types' in metrics
    assert metrics['fidelity'] == 87.0


# ============================================================================
# AWARDS AGENT TESTS
# ============================================================================

def test_awards_agent_initialization(mock_db, mock_claude_client):
    """Test AwardsAgentV2 initialization"""
    agent = AwardsAgentV2(student_id="test-456", student_name="Jordan")

    assert agent.student_id == "test-456"
    assert agent.student_name == "Jordan"
    assert agent.agent_name == "AwardsAgent"
    assert agent.current_phase == "discovery"
    assert len(agent.intelligence_type_ids) == 13  # 7 universal + 6 awards


def test_awards_agent_welcome_message(mock_db, mock_claude_client):
    """Test AwardsAgentV2 welcome message"""
    agent = AwardsAgentV2(student_id="test-456", student_name="Jordan")
    welcome = agent.get_welcome_message()

    assert "Jordan" in welcome
    assert "Awards Agent" in welcome
    assert "awards" in welcome.lower() or "scholarships" in welcome.lower()


def test_awards_agent_chat_discovery(mock_db, mock_claude_client):
    """Test AwardsAgentV2 chat in discovery phase"""
    agent = AwardsAgentV2(student_id="test-456", student_name="Jordan")

    response = agent.chat("I'm interested in STEM awards")

    assert isinstance(response, str)
    assert len(response) > 0


def test_awards_agent_export_data(mock_db, mock_claude_client):
    """Test AwardsAgentV2 export functionality"""
    agent = AwardsAgentV2(student_id="test-456")
    data = agent.export_awards_data()

    assert data['student_id'] == "test-456"
    assert 'current_phase' in data
    assert 'intelligence_types' in data
    assert data['fidelity'] == 87.0


# ============================================================================
# EXTRACURRICULARS AGENT TESTS
# ============================================================================

def test_ec_agent_initialization(mock_db, mock_claude_client):
    """Test ExtracurricularsAgentV2 initialization"""
    agent = ExtracurricularsAgentV2(student_id="test-789", student_name="Sam")

    assert agent.student_id == "test-789"
    assert agent.student_name == "Sam"
    assert agent.agent_name == "ExtracurricularsAgent"
    assert agent.current_phase == "selection"
    assert len(agent.intelligence_type_ids) == 13  # 7 universal + 6 EC


def test_ec_agent_welcome_message(mock_db, mock_claude_client):
    """Test ExtracurricularsAgentV2 welcome message"""
    agent = ExtracurricularsAgentV2(student_id="test-789", student_name="Sam")
    welcome = agent.get_welcome_message()

    assert "Sam" in welcome
    assert "Extracurriculars" in welcome or "activities" in welcome.lower()
    assert "depth" in welcome.lower() or "leadership" in welcome.lower()


def test_ec_agent_chat_selection(mock_db, mock_claude_client):
    """Test ExtracurricularsAgentV2 chat in selection phase"""
    agent = ExtracurricularsAgentV2(student_id="test-789", student_name="Sam")

    response = agent.chat("I'm passionate about robotics and computer science")

    assert isinstance(response, str)
    assert len(response) > 0


def test_ec_agent_export_data(mock_db, mock_claude_client):
    """Test ExtracurricularsAgentV2 export functionality"""
    agent = ExtracurricularsAgentV2(student_id="test-789")
    data = agent.export_ec_data()

    assert data['student_id'] == "test-789"
    assert 'current_phase' in data
    assert 'intelligence_types' in data
    assert data['fidelity'] == 87.2


# ============================================================================
# PROGRAMS AGENT TESTS
# ============================================================================

def test_programs_agent_initialization(mock_db, mock_claude_client):
    """Test ProgramsAgentV2 initialization"""
    agent = ProgramsAgentV2(student_id="test-101", student_name="Casey")

    assert agent.student_id == "test-101"
    assert agent.student_name == "Casey"
    assert agent.agent_name == "ProgramsAgent"
    assert agent.current_phase == "discovery"
    assert len(agent.intelligence_type_ids) == 13  # 7 universal + 6 programs


def test_programs_agent_welcome_message(mock_db, mock_claude_client):
    """Test ProgramsAgentV2 welcome message"""
    agent = ProgramsAgentV2(student_id="test-101", student_name="Casey")
    welcome = agent.get_welcome_message()

    assert "Casey" in welcome
    assert "Programs Agent" in welcome
    assert "summer" in welcome.lower() or "programs" in welcome.lower()


def test_programs_agent_chat_discovery(mock_db, mock_claude_client):
    """Test ProgramsAgentV2 chat in discovery phase"""
    agent = ProgramsAgentV2(student_id="test-101", student_name="Casey")

    response = agent.chat("I want to do a summer program in AI")

    assert isinstance(response, str)
    assert len(response) > 0


def test_programs_agent_export_data(mock_db, mock_claude_client):
    """Test ProgramsAgentV2 export functionality"""
    agent = ProgramsAgentV2(student_id="test-101")
    data = agent.export_programs_data()

    assert data['student_id'] == "test-101"
    assert 'current_phase' in data
    assert 'intelligence_types' in data
    assert data['fidelity'] == 87.5


# ============================================================================
# SCHOLARSHIPS AGENT TESTS
# ============================================================================

def test_scholarships_agent_initialization(mock_db, mock_claude_client):
    """Test ScholarshipsAgentV2 initialization"""
    agent = ScholarshipsAgentV2(student_id="test-202", student_name="Taylor")

    assert agent.student_id == "test-202"
    assert agent.student_name == "Taylor"
    assert agent.agent_name == "ScholarshipsAgent"
    assert agent.current_phase == "discovery"
    assert len(agent.intelligence_type_ids) == 13  # 7 universal + 6 scholarships


def test_scholarships_agent_welcome_message(mock_db, mock_claude_client):
    """Test ScholarshipsAgentV2 welcome message"""
    agent = ScholarshipsAgentV2(student_id="test-202", student_name="Taylor")
    welcome = agent.get_welcome_message()

    assert "Taylor" in welcome
    assert "Scholarships Agent" in welcome
    assert "scholarship" in welcome.lower() or "financial" in welcome.lower()


def test_scholarships_agent_chat_discovery(mock_db, mock_claude_client):
    """Test ScholarshipsAgentV2 chat in discovery phase"""
    agent = ScholarshipsAgentV2(student_id="test-202", student_name="Taylor")

    response = agent.chat("I need help finding scholarships")

    assert isinstance(response, str)
    assert len(response) > 0


def test_scholarships_agent_export_data(mock_db, mock_claude_client):
    """Test ScholarshipsAgentV2 export functionality"""
    agent = ScholarshipsAgentV2(student_id="test-202")
    data = agent.export_scholarships_data()

    assert data['student_id'] == "test-202"
    assert 'current_phase' in data
    assert 'intelligence_types' in data
    assert data['fidelity'] == 87.8


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

def test_all_agents_have_intelligence_types(mock_db, mock_claude_client):
    """Test that all agents have correct number of intelligence types"""
    agents = [
        ExecutionAgentV2("test-1"),
        AwardsAgentV2("test-2"),
        ExtracurricularsAgentV2("test-3"),
        ProgramsAgentV2("test-4"),
        ScholarshipsAgentV2("test-5"),
    ]

    for agent in agents:
        assert len(agent.intelligence_type_ids) == 13, f"{agent.agent_name} should have 13 types"


def test_all_agents_can_export_data(mock_db, mock_claude_client):
    """Test that all agents can export their data"""
    test_cases = [
        (ExecutionAgentV2("test-1"), 'export_execution_metrics', 87.0),
        (AwardsAgentV2("test-2"), 'export_awards_data', 87.0),
        (ExtracurricularsAgentV2("test-3"), 'export_ec_data', 87.2),
        (ProgramsAgentV2("test-4"), 'export_programs_data', 87.5),
        (ScholarshipsAgentV2("test-5"), 'export_scholarships_data', 87.8),
    ]

    for agent, export_method, expected_fidelity in test_cases:
        data = getattr(agent, export_method)()
        assert 'student_id' in data
        assert 'current_phase' in data
        assert 'intelligence_types' in data
        assert data['fidelity'] == expected_fidelity


def test_all_agents_have_unique_names(mock_db, mock_claude_client):
    """Test that all agents have unique names"""
    agents = [
        ExecutionAgentV2("test-1"),
        AwardsAgentV2("test-2"),
        ExtracurricularsAgentV2("test-3"),
        ProgramsAgentV2("test-4"),
        ScholarshipsAgentV2("test-5"),
    ]

    agent_names = [agent.agent_name for agent in agents]
    assert len(agent_names) == len(set(agent_names)), "Agent names must be unique"


def test_all_agents_inherit_base_agent(mock_db, mock_claude_client):
    """Test that all agents inherit from BaseAgent"""
    from agents.base_agent import BaseAgent

    agents = [
        ExecutionAgentV2("test-1"),
        AwardsAgentV2("test-2"),
        ExtracurricularsAgentV2("test-3"),
        ProgramsAgentV2("test-4"),
        ScholarshipsAgentV2("test-5"),
    ]

    for agent in agents:
        assert isinstance(agent, BaseAgent), f"{agent.agent_name} should inherit from BaseAgent"
