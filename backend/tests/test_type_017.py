"""Tests for TYPE-017 Award Opportunity Detection"""

import pytest
from backend.intelligence.types.award_opportunity_detection import AwardOpportunityDetection

@pytest.mark.asyncio
async def test_basic_opportunity_detection():
    """Test basic award opportunity detection"""
    intel = AwardOpportunityDetection()

    result = await intel.execute({
        "student_profile": {
            "grade": 11,
            "gpa": 3.8,
            "interests": ["science", "research"],
            "achievements": ["original_research"],
            "demographics": [],
            "skills": []
        },
        "filters": {},
        "student_id": "test"
    })

    assert result["triggered"] == True
    assert result["data"]["total_opportunities"] > 0
    assert len(result["data"]["opportunities"]) > 0

@pytest.mark.asyncio
async def test_stem_student_matching():
    """Test STEM student gets STEM awards"""
    intel = AwardOpportunityDetection()

    result = await intel.execute({
        "student_profile": {
            "grade": 11,
            "gpa": 3.9,
            "interests": ["mathematics", "science", "research"],
            "achievements": ["amc_qualifier", "original_research"],
            "demographics": []
        },
        "filters": {},
        "student_id": "test"
    })

    opportunities = result["data"]["opportunities"]

    # Should match USAMO and science fairs
    award_names = [o["award"]["name"] for o in opportunities]
    assert any("Math" in name or "Science" in name for name in award_names)

@pytest.mark.asyncio
async def test_writing_student_matching():
    """Test writing student gets writing awards"""
    intel = AwardOpportunityDetection()

    result = await intel.execute({
        "student_profile": {
            "grade": 10,
            "gpa": 3.7,
            "interests": ["writing", "creative_writing", "journalism"],
            "achievements": [],
            "demographics": []
        },
        "filters": {},
        "student_id": "test"
    })

    opportunities = result["data"]["opportunities"]

    # Should match Scholastic Writing
    award_names = [o["award"]["name"] for o in opportunities]
    assert any("Writing" in name for name in award_names)

@pytest.mark.asyncio
async def test_grade_filtering():
    """Test that awards filter by grade"""
    intel = AwardOpportunityDetection()

    # Senior only awards
    result_senior = await intel.execute({
        "student_profile": {
            "grade": 12,
            "gpa": 3.8,
            "interests": ["science"],
            "achievements": ["original_research"]
        },
        "filters": {},
        "student_id": "test"
    })

    # Sophomore
    result_soph = await intel.execute({
        "student_profile": {
            "grade": 10,
            "gpa": 3.8,
            "interests": ["science"],
            "achievements": []
        },
        "filters": {},
        "student_id": "test"
    })

    # Senior should see Regeneron STS (grade 12 only)
    senior_names = [o["award"]["name"] for o in result_senior["data"]["opportunities"]]
    soph_names = [o["award"]["name"] for o in result_soph["data"]["opportunities"]]

    assert any("Regeneron" in name for name in senior_names)
    assert not any("Regeneron" in name for name in soph_names)

@pytest.mark.asyncio
async def test_reach_target_safety_categorization():
    """Test categorization into reach/target/safety"""
    intel = AwardOpportunityDetection()

    result = await intel.execute({
        "student_profile": {
            "grade": 11,
            "gpa": 3.8,
            "interests": ["science", "mathematics"],
            "achievements": ["original_research"]
        },
        "filters": {},
        "student_id": "test"
    })

    recommendations = result["data"]["recommendations"]

    # Should have all three categories
    assert "reach" in recommendations
    assert "target" in recommendations
    assert "safety" in recommendations

@pytest.mark.asyncio
async def test_prestige_filtering():
    """Test filtering by minimum prestige"""
    intel = AwardOpportunityDetection()

    result = await intel.execute({
        "student_profile": {
            "grade": 11,
            "gpa": 3.8,
            "interests": ["science"],
            "achievements": []
        },
        "filters": {
            "min_prestige": "national"  # Only national or transformative
        },
        "student_id": "test"
    })

    opportunities = result["data"]["opportunities"]

    # All should be national or transformative prestige
    for opp in opportunities:
        prestige = opp["award"]["prestige"]
        assert prestige in ["transformative", "national"]

@pytest.mark.asyncio
async def test_application_timeline():
    """Test application timeline generation"""
    intel = AwardOpportunityDetection()

    result = await intel.execute({
        "student_profile": {
            "grade": 11,
            "gpa": 3.8,
            "interests": ["science"],
            "achievements": []
        },
        "filters": {},
        "student_id": "test"
    })

    timeline = result["data"]["application_timeline"]

    # Should have timeline organized by month
    assert isinstance(timeline, dict)
    # Should have at least one month with deadlines
    assert len(timeline) > 0

@pytest.mark.asyncio
async def test_strategic_guidance():
    """Test strategic guidance generation"""
    intel = AwardOpportunityDetection()

    result = await intel.execute({
        "student_profile": {
            "grade": 11,
            "gpa": 3.8,
            "interests": ["science"],
            "achievements": []
        },
        "filters": {},
        "student_id": "test"
    })

    guidance = result["data"]["strategic_guidance"]

    # Should have guidance text
    assert isinstance(guidance, str)
    assert len(guidance) > 0
    assert "reach" in guidance.lower() or "target" in guidance.lower()
