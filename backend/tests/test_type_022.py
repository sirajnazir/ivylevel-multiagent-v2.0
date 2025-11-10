"""Tests for TYPE-022 Award Application Strategy"""

import pytest
from backend.intelligence.types.award_application_strategy import AwardApplicationStrategy

@pytest.mark.asyncio
async def test_basic_strategy_generation():
    """Test basic strategy generation"""
    intel = AwardApplicationStrategy()

    result = await intel.execute({
        "award": {
            "name": "Science Fair",
            "category": "science_research",
            "application_requirements": {
                "research_paper": True,
                "presentation": True,
                "hours_required": 80
            },
            "interests": ["science", "research"]
        },
        "student_profile": {
            "grade": 11,
            "gpa": 3.8,
            "interests": ["biology", "research"],
            "achievements": ["original_research"]
        },
        "weeks_until_deadline": 12,
        "existing_materials": {},
        "student_id": "test"
    })

    assert result["triggered"] == True
    assert "strategy_overview" in result["data"]
    assert "application_timeline" in result["data"]

@pytest.mark.asyncio
async def test_gap_analysis():
    """Test gap detection"""
    intel = AwardApplicationStrategy()

    result = await intel.execute({
        "award": {
            "name": "Writing Contest",
            "category": "writing",
            "application_requirements": {
                "essay": True,
                "portfolio": True,
                "hours_required": 40
            },
            "interests": ["writing"]
        },
        "student_profile": {
            "grade": 10,
            "gpa": 3.7,
            "interests": ["writing"],
            "achievements": []
        },
        "weeks_until_deadline": 8,
        "existing_materials": {
            "essay": True  # Has essay but not portfolio
        },
        "student_id": "test"
    })

    gaps = result["data"]["gap_analysis"]
    assert len(gaps) > 0
    assert any("portfolio" in g["gap"].lower() for g in gaps)

@pytest.mark.asyncio
async def test_positioning_strategy():
    """Test positioning strategy development"""
    intel = AwardApplicationStrategy()

    result = await intel.execute({
        "award": {
            "name": "Math Competition",
            "category": "mathematics",
            "application_requirements": {"hours_required": 200},
            "interests": ["mathematics"]
        },
        "student_profile": {
            "grade": 11,
            "gpa": 4.0,
            "interests": ["mathematics", "problem_solving"],
            "achievements": ["amc_qualifier"] * 5  # Multiple achievements
        },
        "weeks_until_deadline": 10,
        "existing_materials": {},
        "student_id": "test"
    })

    positioning = result["data"]["positioning_strategy"]
    assert "positioning_type" in positioning
    assert positioning["positioning_type"] in [
        "spike_emphasis", "well_rounded", "growth_trajectory", "underdog"
    ]

@pytest.mark.asyncio
async def test_timeline_generation():
    """Test application timeline creation"""
    intel = AwardApplicationStrategy()

    result = await intel.execute({
        "award": {
            "name": "Research Competition",
            "category": "science_research",
            "application_requirements": {
                "research_paper": True,
                "hours_required": 100
            },
            "interests": ["science"]
        },
        "student_profile": {
            "grade": 11,
            "gpa": 3.8,
            "interests": ["science"],
            "achievements": []
        },
        "weeks_until_deadline": 13,
        "existing_materials": {},
        "student_id": "test"
    })

    timeline = result["data"]["application_timeline"]
    assert len(timeline) >= 3  # At least 3 phases
    assert any("Research" in phase["phase"] for phase in timeline)
    assert any("Drafting" in phase["phase"] for phase in timeline)

@pytest.mark.asyncio
async def test_submission_readiness():
    """Test readiness assessment"""
    intel = AwardApplicationStrategy()

    # Test with complete materials (ready)
    result_ready = await intel.execute({
        "award": {
            "name": "Essay Contest",
            "category": "writing",
            "application_requirements": {
                "essay": True,
                "hours_required": 30
            },
            "interests": ["writing"]
        },
        "student_profile": {
            "grade": 11,
            "gpa": 3.8,
            "interests": ["writing"],
            "achievements": []
        },
        "weeks_until_deadline": 8,
        "existing_materials": {
            "essay": True  # Already have essay
        },
        "student_id": "test"
    })

    readiness = result_ready["data"]["submission_readiness"]
    assert "readiness_score" in readiness
    assert readiness["readiness_level"] in ["ready", "nearly_ready", "needs_work", "not_ready"]

@pytest.mark.asyncio
async def test_success_probability():
    """Test success probability calculation"""
    intel = AwardApplicationStrategy()

    result = await intel.execute({
        "award": {
            "name": "Science Award",
            "category": "science_research",
            "application_requirements": {"hours_required": 80},
            "interests": ["science"]
        },
        "student_profile": {
            "grade": 11,
            "gpa": 4.0,
            "interests": ["science", "research"],
            "achievements": ["original_research"] * 5
        },
        "weeks_until_deadline": 12,
        "existing_materials": {},
        "student_id": "test"
    })

    probability = result["data"]["success_probability"]
    assert 0.0 <= probability <= 1.0

@pytest.mark.asyncio
async def test_content_strategy():
    """Test content strategy generation"""
    intel = AwardApplicationStrategy()

    result = await intel.execute({
        "award": {
            "name": "Writing Competition",
            "category": "writing",
            "application_requirements": {
                "essay": True,
                "portfolio": True,
                "hours_required": 40
            },
            "interests": ["writing"]
        },
        "student_profile": {
            "grade": 10,
            "gpa": 3.7,
            "interests": ["creative_writing"],
            "achievements": []
        },
        "weeks_until_deadline": 10,
        "existing_materials": {},
        "student_id": "test"
    })

    content_strategy = result["data"]["content_strategy"]
    assert len(content_strategy) > 0
    # Should have essay or portfolio strategy
    assert "essay_strategy" in content_strategy or "portfolio_strategy" in content_strategy

@pytest.mark.asyncio
async def test_risk_assessment():
    """Test risk assessment"""
    intel = AwardApplicationStrategy()

    # Test with short timeline (risky)
    result = await intel.execute({
        "award": {
            "name": "Research Competition",
            "category": "science_research",
            "application_requirements": {
                "research_paper": True,
                "presentation": True,
                "hours_required": 100
            },
            "interests": ["science"]
        },
        "student_profile": {
            "grade": 11,
            "gpa": 3.5,
            "interests": ["science"],
            "achievements": []
        },
        "weeks_until_deadline": 4,  # Very short time
        "existing_materials": {},  # Nothing ready
        "student_id": "test"
    })

    risk_assessment = result["data"]["risk_assessment"]
    assert "total_risks" in risk_assessment
    assert risk_assessment["total_risks"] > 0  # Should identify time risk
