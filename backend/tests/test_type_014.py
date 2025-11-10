"""Tests for TYPE-014 EC Impact Assessment"""

import pytest
from backend.intelligence.types.ec_impact_assessment import ECImpactAssessment


@pytest.mark.asyncio
async def test_basic_impact_assessment():
    """Test basic impact assessment"""
    intel = ECImpactAssessment()

    result = await intel.execute({
        "ec_activity": {
            "name": "Robotics Club",
            "role": "President",
            "leadership_role": True,
            "time_commitment_hours": 10,
            "duration_years": 2
        },
        "student_context": {}
    })

    assert result["triggered"] == True
    assert "overall_impact_score" in result["data"]
    assert "impact_level" in result["data"]
    assert "dimension_scores" in result["data"]


@pytest.mark.asyncio
async def test_leadership_assessment():
    """Test leadership dimension"""
    intel = ECImpactAssessment()

    result = await intel.execute({
        "ec_activity": {
            "name": "Student Government",
            "role": "President",
            "leadership_role": True,
            "team_size_led": 25,
            "outcomes": ["Led team of 25 students", "Organized 5 major events"]
        },
        "student_context": {}
    })

    leadership_score = result["data"]["dimension_scores"]["leadership"]
    assert leadership_score >= 0.7


@pytest.mark.asyncio
async def test_community_impact_assessment():
    """Test community impact dimension"""
    intel = ECImpactAssessment()

    result = await intel.execute({
        "ec_activity": {
            "name": "Food Bank Volunteer",
            "people_impacted": 500,
            "service_hours": 150,
            "outcomes": ["Served 500 families", "Collected 1000 pounds of food"],
            "recognition": ["Community Service Award"]
        },
        "student_context": {}
    })

    community_score = result["data"]["dimension_scores"]["community_impact"]
    assert community_score >= 0.6


@pytest.mark.asyncio
async def test_personal_growth_assessment():
    """Test personal growth dimension"""
    intel = ECImpactAssessment()

    result = await intel.execute({
        "ec_activity": {
            "name": "Research Project",
            "skills_developed": ["data analysis", "lab techniques", "scientific writing"],
            "time_commitment_hours": 12,
            "duration_years": 3,
            "challenges_overcome": ["Experimental setbacks", "Time management"]
        },
        "student_context": {}
    })

    growth_score = result["data"]["dimension_scores"]["personal_growth"]
    assert growth_score >= 0.7


@pytest.mark.asyncio
async def test_scope_scale_assessment():
    """Test scope and scale dimension"""
    intel = ECImpactAssessment()

    result = await intel.execute({
        "ec_activity": {
            "name": "International Nonprofit",
            "geographic_reach": "international",
            "founded_organization": True,
            "budget_managed": 15000,
            "partnerships": ["Local NGO", "University", "Corporate Sponsor"]
        },
        "student_context": {}
    })

    scope_score = result["data"]["dimension_scores"]["scope_scale"]
    assert scope_score >= 0.8


@pytest.mark.asyncio
async def test_impact_level_determination():
    """Test impact level classification"""
    intel = ECImpactAssessment()

    # High impact activity
    result_high = await intel.execute({
        "ec_activity": {
            "name": "Award-Winning Initiative",
            "role": "Founder",
            "leadership_role": True,
            "team_size_led": 30,
            "people_impacted": 1000,
            "service_hours": 300,
            "time_commitment_hours": 15,
            "duration_years": 3,
            "geographic_reach": "national",
            "founded_organization": True,
            "ongoing_impact": True,
            "novel_approach": True
        },
        "student_context": {}
    })

    assert result_high["data"]["impact_level"] in ["exceptional", "strong", "moderate"]


@pytest.mark.asyncio
async def test_strengths_identification():
    """Test strength identification"""
    intel = ECImpactAssessment()

    result = await intel.execute({
        "ec_activity": {
            "name": "Community Service",
            "people_impacted": 500,
            "service_hours": 200
        },
        "student_context": {}
    })

    strengths = result["data"]["strengths"]
    assert isinstance(strengths, list)


@pytest.mark.asyncio
async def test_impact_narrative():
    """Test impact narrative generation"""
    intel = ECImpactAssessment()

    result = await intel.execute({
        "ec_activity": {
            "name": "Science Olympiad",
            "role": "Captain",
            "leadership_role": True,
            "time_commitment_hours": 8,
            "duration_years": 2
        },
        "student_context": {}
    })

    narrative = result["data"]["impact_narrative"]
    assert isinstance(narrative, str)
    assert len(narrative) > 0
    assert "Science Olympiad" in narrative
