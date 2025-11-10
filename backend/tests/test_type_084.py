"""Tests for TYPE-084 Question Flow Controller"""

import pytest
from backend.intelligence.types.question_flow_controller import QuestionFlowController


@pytest.mark.asyncio
async def test_basic_flow_control():
    """Test basic flow control"""
    intel = QuestionFlowController()

    result = await intel.execute({
        "conversation_history": [],
        "current_coverage": {},
        "time_elapsed": 0,
        "time_remaining": 60,
        "student_responsiveness": "medium",
        "detected_priorities": [],
        "student_id": "test"
    })

    assert result["triggered"] == True
    assert "next_question" in result["data"]
    assert "flow_state" in result["data"]
    assert result["data"]["flow_state"] == "opening"


@pytest.mark.asyncio
async def test_opening_state():
    """Test opening state"""
    intel = QuestionFlowController()

    result = await intel.execute({
        "conversation_history": [],
        "current_coverage": {},
        "time_elapsed": 0,
        "time_remaining": 60,
        "student_responsiveness": "medium",
        "detected_priorities": [],
        "student_id": "test"
    })

    assert result["data"]["flow_state"] == "opening"
    question = result["data"]["next_question"]
    assert question["type"] == "discovery"


@pytest.mark.asyncio
async def test_exploration_state():
    """Test exploration state"""
    intel = QuestionFlowController()

    result = await intel.execute({
        "conversation_history": [
            {"question": "Q1", "answer": "A1"},
            {"question": "Q2", "answer": "A2"},
            {"question": "Q3", "answer": "A3"}
        ],
        "current_coverage": {
            "academic_profile": {"coverage": 0.3, "questions_asked": 1}
        },
        "time_elapsed": 10,
        "time_remaining": 50,
        "student_responsiveness": "medium",
        "detected_priorities": [],
        "student_id": "test"
    })

    assert result["data"]["flow_state"] == "exploration"


@pytest.mark.asyncio
async def test_closing_state():
    """Test closing state"""
    intel = QuestionFlowController()

    result = await intel.execute({
        "conversation_history": [{"q": i, "a": i} for i in range(15)],
        "current_coverage": {
            area: {"coverage": 0.9, "questions_asked": 3}
            for area in ["academic_profile", "extracurriculars", "awards_honors"]
        },
        "time_elapsed": 55,
        "time_remaining": 5,
        "student_responsiveness": "medium",
        "detected_priorities": [],
        "student_id": "test"
    })

    assert result["data"]["flow_state"] == "closing"


@pytest.mark.asyncio
async def test_coverage_analysis():
    """Test coverage analysis"""
    intel = QuestionFlowController()

    result = await intel.execute({
        "conversation_history": [{"q": 1, "a": 1}],
        "current_coverage": {
            "academic_profile": {
                "coverage": 0.75,
                "questions_asked": 3,
                "topics_covered": ["gpa", "courses", "academic_interests"]
            },
            "extracurriculars": {
                "coverage": 0.25,
                "questions_asked": 1,
                "topics_covered": ["activities"]
            }
        },
        "time_elapsed": 15,
        "time_remaining": 45,
        "student_responsiveness": "medium",
        "detected_priorities": [],
        "student_id": "test"
    })

    coverage = result["data"]["coverage_status"]
    assert "academic_profile" in coverage
    assert "extracurriculars" in coverage
    assert coverage["academic_profile"]["coverage_percentage"] > 50


@pytest.mark.asyncio
async def test_priority_identification():
    """Test priority area identification"""
    intel = QuestionFlowController()

    result = await intel.execute({
        "conversation_history": [{"q": 1, "a": 1}],
        "current_coverage": {
            "academic_profile": {"coverage": 0.9, "questions_asked": 3},
            "extracurriculars": {"coverage": 0.2, "questions_asked": 1},
            "awards_honors": {"coverage": 0.0, "questions_asked": 0}
        },
        "time_elapsed": 10,
        "time_remaining": 50,
        "student_responsiveness": "medium",
        "detected_priorities": ["extracurriculars"],
        "student_id": "test"
    })

    priorities = result["data"]["priority_areas"]
    assert len(priorities) > 0
    # Detected priority should be boosted
    assert "extracurriculars" in priorities


@pytest.mark.asyncio
async def test_question_estimation():
    """Test remaining questions estimation"""
    intel = QuestionFlowController()

    result = await intel.execute({
        "conversation_history": [{"q": i, "a": i} for i in range(5)],
        "current_coverage": {
            "academic_profile": {"coverage": 0.5, "questions_asked": 2},
            "extracurriculars": {"coverage": 0.3, "questions_asked": 1},
            "awards_honors": {"coverage": 0.0, "questions_asked": 0}
        },
        "time_elapsed": 20,
        "time_remaining": 40,
        "student_responsiveness": "medium",
        "detected_priorities": [],
        "student_id": "test"
    })

    estimated = result["data"]["estimated_questions_remaining"]
    assert estimated > 0
    assert estimated <= 40 / 5  # Max questions given time


@pytest.mark.asyncio
async def test_time_allocation():
    """Test time allocation"""
    intel = QuestionFlowController()

    result = await intel.execute({
        "conversation_history": [{"q": 1, "a": 1}],
        "current_coverage": {
            "academic_profile": {"coverage": 0.3, "questions_asked": 1}
        },
        "time_elapsed": 10,
        "time_remaining": 50,
        "student_responsiveness": "medium",
        "detected_priorities": [],
        "student_id": "test"
    })

    allocation = result["data"]["time_allocation"]
    assert isinstance(allocation, dict)
