"""Tests for TYPE-016 EC Portfolio Builder"""

import pytest
from backend.intelligence.types.ec_portfolio_builder import ECPortfolioBuilder


@pytest.mark.asyncio
async def test_basic_portfolio_building():
    """Test basic portfolio building"""
    intel = ECPortfolioBuilder()

    result = await intel.execute({
        "current_ecs": [
            {
                "name": "Robotics Club",
                "category": "stem_competitions",
                "time_commitment_hours": 8,
                "duration_months": 24,
                "leadership_role": True,
                "impact_score": 0.85
            },
            {
                "name": "Volunteer Work",
                "category": "community_service",
                "time_commitment_hours": 4,
                "duration_months": 18,
                "leadership_role": False,
                "impact_score": 0.7
            }
        ],
        "student_profile": {},
        "target_colleges": ["MIT", "Stanford"]
    })

    assert result["triggered"] == True
    assert "portfolio_quality_score" in result["data"]
    assert "portfolio_analysis" in result["data"]
    assert "spike_activities" in result["data"]


@pytest.mark.asyncio
async def test_portfolio_analysis():
    """Test portfolio analysis"""
    intel = ECPortfolioBuilder()

    result = await intel.execute({
        "current_ecs": [
            {
                "name": "Math Club",
                "category": "academic_clubs",
                "time_commitment_hours": 5,
                "duration_months": 12,
                "leadership_role": True
            },
            {
                "name": "Sports Team",
                "category": "athletics",
                "time_commitment_hours": 10,
                "duration_months": 24,
                "leadership_role": True
            },
            {
                "name": "Art Club",
                "category": "arts_performance",
                "time_commitment_hours": 3,
                "duration_months": 6,
                "leadership_role": False
            }
        ],
        "student_profile": {},
        "target_colleges": []
    })

    analysis = result["data"]["portfolio_analysis"]
    assert analysis["total_activities"] == 3
    assert analysis["leadership_count"] == 2
    assert analysis["category_count"] == 3


@pytest.mark.asyncio
async def test_quality_score_calculation():
    """Test quality score calculation"""
    intel = ECPortfolioBuilder()

    # High quality portfolio
    result_high = await intel.execute({
        "current_ecs": [
            {
                "name": "Activity 1",
                "category": "leadership",
                "time_commitment_hours": 10,
                "duration_months": 30,
                "leadership_role": True,
                "impact_score": 0.9
            },
            {
                "name": "Activity 2",
                "category": "research",
                "time_commitment_hours": 12,
                "duration_months": 24,
                "leadership_role": True,
                "impact_score": 0.85
            },
            {
                "name": "Activity 3",
                "category": "community_service",
                "time_commitment_hours": 6,
                "duration_months": 20,
                "leadership_role": False,
                "impact_score": 0.75
            }
        ],
        "student_profile": {},
        "target_colleges": []
    })

    assert result_high["data"]["portfolio_quality_score"] >= 0.70


@pytest.mark.asyncio
async def test_spike_identification():
    """Test spike activity identification"""
    intel = ECPortfolioBuilder()

    result = await intel.execute({
        "current_ecs": [
            {
                "name": "National Award Winner",
                "category": "stem_competitions",
                "time_commitment_hours": 10,
                "duration_months": 24,
                "leadership_role": True,
                "impact_score": 0.95,
                "national_recognition": True
            },
            {
                "name": "Regular Club",
                "category": "academic_clubs",
                "time_commitment_hours": 3,
                "duration_months": 6,
                "leadership_role": False,
                "impact_score": 0.5
            }
        ],
        "student_profile": {},
        "target_colleges": []
    })

    spikes = result["data"]["spike_activities"]
    assert len(spikes) >= 1
    assert any("National Award Winner" in spike["name"] for spike in spikes)


@pytest.mark.asyncio
async def test_balance_assessment():
    """Test portfolio balance assessment"""
    intel = ECPortfolioBuilder()

    result = await intel.execute({
        "current_ecs": [
            {
                "name": "Activity 1",
                "category": "stem_competitions",
                "time_commitment_hours": 10,
                "duration_months": 24,
                "impact_score": 0.9
            },
            {
                "name": "Activity 2",
                "category": "community_service",
                "time_commitment_hours": 5,
                "duration_months": 18,
                "impact_score": 0.7
            },
            {
                "name": "Activity 3",
                "category": "leadership",
                "time_commitment_hours": 3,
                "duration_months": 12,
                "impact_score": 0.6
            }
        ],
        "student_profile": {},
        "target_colleges": []
    })

    balance = result["data"]["balance_assessment"]
    assert "category_balance" in balance
    assert "time_commitment_balance" in balance
    assert "overall_balance" in balance


@pytest.mark.asyncio
async def test_gap_identification():
    """Test portfolio gap identification"""
    intel = ECPortfolioBuilder()

    # Portfolio with gaps
    result = await intel.execute({
        "current_ecs": [
            {
                "name": "Single Activity",
                "category": "academic_clubs",
                "time_commitment_hours": 3,
                "duration_months": 6,
                "leadership_role": False,
                "impact_score": 0.4
            }
        ],
        "student_profile": {},
        "target_colleges": []
    })

    gaps = result["data"]["portfolio_gaps"]
    assert len(gaps) > 0
    assert any(gap["type"] in ["leadership", "spike", "diversity"] for gap in gaps)


@pytest.mark.asyncio
async def test_optimization_recommendations():
    """Test optimization recommendations"""
    intel = ECPortfolioBuilder()

    result = await intel.execute({
        "current_ecs": [
            {
                "name": "Activity",
                "category": "academic_clubs",
                "time_commitment_hours": 3,
                "duration_months": 8,
                "leadership_role": False,
                "impact_score": 0.5
            }
        ],
        "student_profile": {},
        "target_colleges": []
    })

    recommendations = result["data"]["optimization_recommendations"]
    assert isinstance(recommendations, list)
    assert len(recommendations) > 0


@pytest.mark.asyncio
async def test_competitive_positioning():
    """Test competitive positioning assessment"""
    intel = ECPortfolioBuilder()

    # Strong portfolio
    result_strong = await intel.execute({
        "current_ecs": [
            {
                "name": "Spike Activity",
                "category": "research",
                "time_commitment_hours": 12,
                "duration_months": 30,
                "leadership_role": True,
                "impact_score": 0.95,
                "founded_organization": True
            },
            {
                "name": "Supporting 1",
                "category": "community_service",
                "time_commitment_hours": 6,
                "duration_months": 24,
                "leadership_role": True,
                "impact_score": 0.8
            },
            {
                "name": "Supporting 2",
                "category": "athletics",
                "time_commitment_hours": 8,
                "duration_months": 36,
                "leadership_role": False,
                "impact_score": 0.7
            }
        ],
        "student_profile": {},
        "target_colleges": ["Harvard", "MIT"]
    })

    positioning = result_strong["data"]["competitive_positioning"]
    assert positioning["competitiveness_tier"] in ["highly_competitive", "competitive"]
    assert positioning["application_readiness"] in ["ready", "mostly_ready"]
