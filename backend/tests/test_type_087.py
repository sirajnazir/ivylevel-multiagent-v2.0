"""Tests for TYPE-087 Response Analyzer"""

import pytest
from backend.intelligence.types.response_analyzer import ResponseAnalyzer


@pytest.mark.asyncio
async def test_basic_response_analysis():
    """Test basic response analysis"""
    intel = ResponseAnalyzer()

    result = await intel.execute({
        "question": "What are your favorite subjects?",
        "response": "I really love biology and chemistry because I'm fascinated by how living things work at the molecular level.",
        "context": {},
        "student_id": "test"
    })

    assert result["triggered"] == True
    assert "quality_assessment" in result["data"]
    assert "response_type" in result["data"]
    assert "insights_extracted" in result["data"]


@pytest.mark.asyncio
async def test_quality_assessment():
    """Test quality assessment"""
    intel = ResponseAnalyzer()

    # Detailed response
    result_detailed = await intel.execute({
        "question": "Tell me about your activities",
        "response": "I'm the president of the robotics club where I lead a team of 15 students. We meet 10 hours per week and compete in regional competitions. Last year we won first place at the state championship.",
        "context": {},
        "student_id": "test"
    })

    quality = result_detailed["data"]["quality_assessment"]
    assert quality["overall_quality"] >= 0.60
    assert quality["specificity"] >= 0.60

    # Vague response
    result_vague = await intel.execute({
        "question": "What do you do?",
        "response": "I do some stuff.",
        "context": {},
        "student_id": "test"
    })

    quality_vague = result_vague["data"]["quality_assessment"]
    assert quality_vague["overall_quality"] < 0.50


@pytest.mark.asyncio
async def test_response_type_classification():
    """Test response type classification"""
    intel = ResponseAnalyzer()

    result = await intel.execute({
        "question": "What are your goals?",
        "response": "I want to become a doctor and help underserved communities. I've been volunteering at a free clinic for 2 years and it's shown me the impact healthcare can have.",
        "context": {},
        "student_id": "test"
    })

    response_type = result["data"]["response_type"]
    assert response_type in ["detailed", "adequate", "vague", "minimal", "unclear"]


@pytest.mark.asyncio
async def test_insight_extraction():
    """Test insight extraction"""
    intel = ResponseAnalyzer()

    result = await intel.execute({
        "question": "Tell me about yourself",
        "response": "I'm taking AP Biology and have a 3.9 GPA. I'm passionate about environmental science and volunteer with the local conservation club every weekend.",
        "context": {},
        "student_id": "test"
    })

    insights = result["data"]["insights_extracted"]
    assert len(insights) > 0
    assert any(i["category"] == "academic" for i in insights)


@pytest.mark.asyncio
async def test_red_flag_detection():
    """Test red flag detection"""
    intel = ResponseAnalyzer()

    result = await intel.execute({
        "question": "How are your grades?",
        "response": "I'm really stressed and overwhelmed. My grades have been dropping because I can't handle all the pressure.",
        "context": {},
        "student_id": "test"
    })

    red_flags = result["data"]["red_flags"]
    assert len(red_flags) > 0
    assert any("burnout" in flag["type"] or "academic_struggle" in flag["type"] for flag in red_flags)


@pytest.mark.asyncio
async def test_authenticity_assessment():
    """Test authenticity assessment"""
    intel = ResponseAnalyzer()

    result = await intel.execute({
        "question": "Why do you like science?",
        "response": "I personally find it fascinating how the natural world works. I really enjoy conducting experiments and discovering new things.",
        "context": {},
        "student_id": "test"
    })

    authenticity = result["data"]["authenticity_score"]
    assert 0.0 <= authenticity <= 1.0


@pytest.mark.asyncio
async def test_emotional_tone_detection():
    """Test emotional tone detection"""
    intel = ResponseAnalyzer()

    result_enthusiastic = await intel.execute({
        "question": "What do you love?",
        "response": "I absolutely love music! I'm so excited about my band and passionate about performing.",
        "context": {},
        "student_id": "test"
    })

    tone = result_enthusiastic["data"]["emotional_tone"]
    assert tone == "enthusiastic"


@pytest.mark.asyncio
async def test_follow_up_recommendation():
    """Test follow-up recommendation"""
    intel = ResponseAnalyzer()

    # Low quality response should trigger follow-up
    result = await intel.execute({
        "question": "Tell me about your activities",
        "response": "I do some stuff.",
        "context": {},
        "student_id": "test"
    })

    assert result["data"]["follow_up_recommended"] == True
    assert len(result["data"]["follow_up_questions"]) > 0
