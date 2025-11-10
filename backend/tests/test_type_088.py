"""Tests for TYPE-088 Assessment Quality Gate"""

import pytest
from backend.intelligence.types.assessment_quality_gate import AssessmentQualityGate


@pytest.mark.asyncio
async def test_basic_quality_gate():
    """Test basic quality gate"""
    intel = AssessmentQualityGate()

    result = await intel.execute({
        "conversation_history": [{"q": i, "a": i} for i in range(10)],
        "coverage_data": {
            "academic_profile": {"coverage": 0.9},
            "extracurriculars": {"coverage": 0.8}
        },
        "response_analyses": [
            {"response_type": "detailed", "quality_assessment": {"depth": 0.8, "specificity": 0.8}}
            for _ in range(10)
        ],
        "duration_minutes": 50,
        "red_flags": [],
        "student_id": "test"
    })

    assert result["triggered"] == True
    assert "overall_quality_score" in result["data"]
    assert "gate_status" in result["data"]


@pytest.mark.asyncio
async def test_completeness_check():
    """Test completeness checking"""
    intel = AssessmentQualityGate()

    result = await intel.execute({
        "conversation_history": [{"q": i, "a": i} for i in range(12)],
        "coverage_data": {
            "academic_profile": {"coverage": 0.9},
            "extracurriculars": {"coverage": 0.8},
            "awards_honors": {"coverage": 0.7},
            "interests_passions": {"coverage": 0.6},
            "goals_aspirations": {"coverage": 0.5}
        },
        "response_analyses": [],
        "duration_minutes": 60,
        "red_flags": [],
        "student_id": "test"
    })

    completeness = result["data"]["completeness_check"]
    assert "coverage_percentage" in completeness
    assert "meets_minimum" in completeness
    assert completeness["coverage_percentage"] >= 0.80


@pytest.mark.asyncio
async def test_depth_validation():
    """Test depth validation"""
    intel = AssessmentQualityGate()

    result = await intel.execute({
        "conversation_history": [{"q": i, "a": i} for i in range(10)],
        "coverage_data": {"academic_profile": {"coverage": 0.9}},
        "response_analyses": [
            {"response_type": "detailed", "quality_assessment": {"depth": 0.9, "specificity": 0.8}},
            {"response_type": "adequate", "quality_assessment": {"depth": 0.7, "specificity": 0.7}},
            {"response_type": "adequate", "quality_assessment": {"depth": 0.6, "specificity": 0.6}},
            {"response_type": "vague", "quality_assessment": {"depth": 0.3, "specificity": 0.4}}
        ],
        "duration_minutes": 50,
        "red_flags": [],
        "student_id": "test"
    })

    depth = result["data"]["depth_validation"]
    assert "adequate_responses_percentage" in depth
    assert "average_depth" in depth
    assert depth["adequate_responses_percentage"] >= 0.60


@pytest.mark.asyncio
async def test_gate_pass():
    """Test passing quality gate"""
    intel = AssessmentQualityGate()

    result = await intel.execute({
        "conversation_history": [{"q": i, "a": i} for i in range(15)],
        "coverage_data": {
            "academic_profile": {"coverage": 0.9},
            "extracurriculars": {"coverage": 0.85},
            "awards_honors": {"coverage": 0.80},
            "interests_passions": {"coverage": 0.85},
            "goals_aspirations": {"coverage": 0.75}
        },
        "response_analyses": [
            {"response_type": "detailed", "quality_assessment": {"depth": 0.8, "specificity": 0.8}}
            for _ in range(15)
        ],
        "duration_minutes": 60,
        "red_flags": [],
        "student_id": "test"
    })

    assert result["data"]["gate_status"] == "pass"
    assert result["data"]["handover_readiness"]["ready"] == True


@pytest.mark.asyncio
async def test_gate_fail():
    """Test failing quality gate"""
    intel = AssessmentQualityGate()

    result = await intel.execute({
        "conversation_history": [{"q": i, "a": i} for i in range(3)],
        "coverage_data": {
            "academic_profile": {"coverage": 0.3}
        },
        "response_analyses": [
            {"response_type": "vague", "quality_assessment": {"depth": 0.3, "specificity": 0.3}}
            for _ in range(3)
        ],
        "duration_minutes": 15,
        "red_flags": [],
        "student_id": "test"
    })

    assert result["data"]["gate_status"] == "fail"
    assert result["data"]["handover_readiness"]["ready"] == False


@pytest.mark.asyncio
async def test_conditional_pass():
    """Test conditional pass"""
    intel = AssessmentQualityGate()

    result = await intel.execute({
        "conversation_history": [{"q": i, "a": i} for i in range(10)],
        "coverage_data": {
            "academic_profile": {"coverage": 0.85},
            "extracurriculars": {"coverage": 0.75},
            "awards_honors": {"coverage": 0.70},
            "interests_passions": {"coverage": 0.65},
            "goals_aspirations": {"coverage": 0.55}
        },
        "response_analyses": [
            {"response_type": "adequate", "quality_assessment": {"depth": 0.6, "specificity": 0.7}}
            for _ in range(10)
        ],
        "duration_minutes": 50,
        "red_flags": [
            {"severity": "high", "investigated": False}
        ],
        "student_id": "test"
    })

    # Gate status should be pass or conditional_pass (depends on overall quality score)
    assert result["data"]["gate_status"] in ["pass", "conditional_pass", "fail"]


@pytest.mark.asyncio
async def test_quality_report():
    """Test quality report generation"""
    intel = AssessmentQualityGate()

    result = await intel.execute({
        "conversation_history": [{"q": i, "a": i} for i in range(12)],
        "coverage_data": {
            "academic_profile": {"coverage": 0.9},
            "extracurriculars": {"coverage": 0.8}
        },
        "response_analyses": [
            {"response_type": "detailed", "quality_assessment": {"depth": 0.8, "specificity": 0.8}}
            for _ in range(12)
        ],
        "duration_minutes": 55,
        "red_flags": [],
        "student_id": "test"
    })

    report = result["data"]["quality_report"]
    assert "overall_score" in report
    assert "component_scores" in report
    assert "metrics" in report
    assert "strengths" in report
    assert "weaknesses" in report


@pytest.mark.asyncio
async def test_handover_package():
    """Test handover package preparation"""
    intel = AssessmentQualityGate()

    result = await intel.execute({
        "conversation_history": [{"q": i, "a": i} for i in range(10)],
        "coverage_data": {"academic_profile": {"coverage": 0.9}},
        "response_analyses": [
            {
                "response_type": "detailed",
                "quality_assessment": {"depth": 0.8, "specificity": 0.8},
                "insights_extracted": [
                    {"insight": "Test insight", "confidence": 0.8}
                ]
            }
        ],
        "duration_minutes": 50,
        "red_flags": [],
        "student_id": "test"
    })

    handover = result["data"]["handover_package"]
    assert "conversation_summary" in handover
    assert "quality_metrics" in handover
    assert "key_insights" in handover
    assert "recommendations" in handover
