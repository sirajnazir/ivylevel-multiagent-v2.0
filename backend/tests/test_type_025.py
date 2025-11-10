"""Tests for TYPE-025 Award Impact Assessment"""

import pytest
from backend.intelligence.types.award_impact_assessment import AwardImpactAssessment


@pytest.mark.asyncio
async def test_basic_impact_assessment():
    """Test basic impact assessment"""
    intel = AwardImpactAssessment()

    result = await intel.execute({
        "award": {
            "name": "State Science Fair Winner",
            "category": "science_research",
            "recognition_level": "state",
            "placement": "winner",
            "hours_invested": 100
        },
        "student_profile": {
            "current_awards": [],
            "gaps": [{"dimension": "awards", "priority": "P1"}],
            "target_schools": ["MIT", "Stanford"],
            "interests": ["biology", "research"],
            "gpa": 3.9,
            "test_scores": {"sat": 1520}
        },
        "context": {},
        "student_id": "test"
    })

    assert result["triggered"] == True
    assert "overall_impact_rating" in result["data"]
    assert "impact_score" in result["data"]
    assert "admissions_boost" in result["data"]
    assert "prestige_analysis" in result["data"]


@pytest.mark.asyncio
async def test_tier_1_transformative_award():
    """Test Tier 1 transformative award assessment"""
    intel = AwardImpactAssessment()

    result = await intel.execute({
        "award": {
            "name": "Intel ISEF Grand Award",
            "category": "science_research",
            "recognition_level": "international",
            "placement": "winner",
            "hours_invested": 300
        },
        "student_profile": {
            "current_awards": [],
            "gaps": [],
            "target_schools": ["MIT"],
            "interests": ["science"],
            "gpa": 4.0,
            "test_scores": {"sat": 1580}
        },
        "context": {"target_school_tier": "most_selective"},
        "student_id": "test"
    })

    assert result["data"]["overall_impact_rating"] == "transformative"
    prestige = result["data"]["prestige_analysis"]
    assert prestige["prestige_score"] >= 0.95

    boost = result["data"]["admissions_boost"]
    assert boost["percentage_boost"] >= 40


@pytest.mark.asyncio
async def test_tier_5_participation_award():
    """Test Tier 5 participation award assessment"""
    intel = AwardImpactAssessment()

    result = await intel.execute({
        "award": {
            "name": "Participation Certificate",
            "category": "competition",
            "recognition_level": "local",
            "placement": "participant",
            "hours_invested": 10
        },
        "student_profile": {
            "current_awards": [],
            "gaps": [],
            "target_schools": ["State University"],
            "interests": ["math"],
            "gpa": 3.5,
            "test_scores": {"sat": 1200}
        },
        "context": {},
        "student_id": "test"
    })

    assert result["data"]["overall_impact_rating"] in ["minimal", "notable"]
    prestige = result["data"]["prestige_analysis"]
    assert prestige["prestige_score"] <= 0.30


@pytest.mark.asyncio
async def test_gap_closing_analysis():
    """Test gap closing effectiveness"""
    intel = AwardImpactAssessment()

    result = await intel.execute({
        "award": {
            "name": "National Writing Award",
            "category": "writing",
            "recognition_level": "national",
            "placement": "winner",
            "hours_invested": 80
        },
        "student_profile": {
            "current_awards": [],
            "gaps": [
                {"dimension": "academic", "priority": "P0"},
                {"dimension": "extracurriculars", "priority": "P2"}
            ],
            "target_schools": ["Yale"],
            "interests": ["writing"],
            "gpa": 3.8,
            "test_scores": {}
        },
        "context": {},
        "student_id": "test"
    })

    gap_analysis = result["data"]["gap_closing_analysis"]
    assert gap_analysis["gap_closing_score"] >= 0.7
    assert gap_analysis["highest_priority_addressed"] == "P0"


@pytest.mark.asyncio
async def test_narrative_value_uniqueness():
    """Test narrative value with unique award"""
    intel = AwardImpactAssessment()

    result = await intel.execute({
        "award": {
            "name": "Debate National Champion",
            "category": "debate",
            "recognition_level": "national",
            "placement": "winner",
            "hours_invested": 150
        },
        "student_profile": {
            "current_awards": [
                {"category": "math"},
                {"category": "science"}
            ],
            "gaps": [],
            "target_schools": ["Harvard"],
            "interests": ["debate", "public_speaking"],
            "gpa": 3.9,
            "test_scores": {}
        },
        "context": {},
        "student_id": "test"
    })

    narrative = result["data"]["narrative_value_analysis"]
    assert narrative["uniqueness_score"] >= 0.9
    assert "distinctive" in narrative["uniqueness_level"].lower()


@pytest.mark.asyncio
async def test_portfolio_positioning_depth():
    """Test portfolio depth building"""
    intel = AwardImpactAssessment()

    result = await intel.execute({
        "award": {
            "name": "Regional Math Competition",
            "category": "math",
            "recognition_level": "regional",
            "placement": "winner",
            "hours_invested": 50
        },
        "student_profile": {
            "current_awards": [
                {"category": "math"}
            ],
            "gaps": [],
            "target_schools": ["Caltech"],
            "interests": ["mathematics"],
            "gpa": 4.0,
            "test_scores": {}
        },
        "context": {},
        "student_id": "test"
    })

    portfolio = result["data"]["portfolio_positioning"]
    assert portfolio["portfolio_contribution"] == "depth"
    assert "spike" in portfolio["interpretation"].lower()


@pytest.mark.asyncio
async def test_roi_calculation():
    """Test ROI calculation"""
    intel = AwardImpactAssessment()

    result = await intel.execute({
        "award": {
            "name": "Quick Win National Award",
            "category": "writing",
            "recognition_level": "national",
            "placement": "winner",
            "hours_invested": 30
        },
        "student_profile": {
            "current_awards": [],
            "gaps": [],
            "target_schools": ["Columbia"],
            "interests": ["writing"],
            "gpa": 3.9,
            "test_scores": {}
        },
        "context": {},
        "student_id": "test"
    })

    roi = result["data"]["roi_analysis"]
    assert roi["roi_score"] >= 0.6
    assert roi["roi_rating"] in ["Excellent", "Good"]


@pytest.mark.asyncio
async def test_peer_comparison():
    """Test peer comparison analysis"""
    intel = AwardImpactAssessment()

    result = await intel.execute({
        "award": {
            "name": "National Science Award",
            "category": "science",
            "recognition_level": "national",
            "placement": "finalist",
            "hours_invested": 100
        },
        "student_profile": {
            "current_awards": [],
            "gaps": [],
            "target_schools": ["Princeton"],
            "interests": ["science"],
            "gpa": 3.9,
            "test_scores": {}
        },
        "context": {
            "peer_awards": [
                {"name": "Local Award", "recognition_level": "local"},
                {"name": "Regional Award", "recognition_level": "regional"}
            ]
        },
        "student_id": "test"
    })

    peer_comp = result["data"]["peer_comparison"]
    assert "advantage" in peer_comp["competitive_advantage"].lower()
    assert peer_comp["prestige_percentile"] >= 80
