"""Tests for TYPE-013 EC Discovery"""

import pytest
from backend.intelligence.types.ec_discovery import ECDiscovery


@pytest.mark.asyncio
async def test_basic_ec_discovery():
    """Test basic EC discovery"""
    intel = ECDiscovery()

    result = await intel.execute({
        "student_profile": {
            "interests": ["biology", "research"],
            "academic_interests": ["science"]
        },
        "current_ecs": [],
        "gap_analysis": {},
        "time_available_hours": 10,
        "strategy": "all"
    })

    assert result["triggered"] == True
    assert "opportunities" in result["data"]
    assert "portfolio_analysis" in result["data"]
    assert "identified_gaps" in result["data"]


@pytest.mark.asyncio
async def test_portfolio_analysis():
    """Test current portfolio analysis"""
    intel = ECDiscovery()

    result = await intel.execute({
        "student_profile": {"interests": []},
        "current_ecs": [
            {
                "name": "Robotics Club",
                "category": "stem_competitions",
                "time_commitment_hours": 6,
                "leadership_role": True
            },
            {
                "name": "Math Club",
                "category": "academic_clubs",
                "time_commitment_hours": 4,
                "leadership_role": False
            }
        ],
        "gap_analysis": {},
        "time_available_hours": 10,
        "strategy": "all"
    })

    portfolio = result["data"]["portfolio_analysis"]
    assert portfolio["total_ecs"] == 2
    assert portfolio["has_leadership"] == True
    assert len(portfolio["categories_represented"]) == 2


@pytest.mark.asyncio
async def test_gap_identification():
    """Test gap identification"""
    intel = ECDiscovery()

    result = await intel.execute({
        "student_profile": {"interests": []},
        "current_ecs": [],
        "gap_analysis": {
            "leadership_deficit": {
                "severity": "high",
                "category": "leadership",
                "description": "No leadership experience"
            }
        },
        "time_available_hours": 10,
        "strategy": "all"
    })

    gaps = result["data"]["identified_gaps"]
    assert len(gaps) > 0
    assert any(gap["type"] == "leadership_gap" for gap in gaps)


@pytest.mark.asyncio
async def test_opportunity_scoring():
    """Test opportunity scoring"""
    intel = ECDiscovery()

    result = await intel.execute({
        "student_profile": {
            "interests": ["research", "science"],
            "academic_interests": ["biology"]
        },
        "current_ecs": [],
        "gap_analysis": {},
        "time_available_hours": 10,
        "strategy": "all"
    })

    opportunities = result["data"]["opportunities"]
    assert len(opportunities) > 0

    # Check that all opportunities have scores
    for opp in opportunities:
        assert "recommendation_score" in opp
        assert 0 <= opp["recommendation_score"] <= 1.0
        assert "score_breakdown" in opp


@pytest.mark.asyncio
async def test_gap_filling_strategy():
    """Test gap-filling strategy"""
    intel = ECDiscovery()

    result = await intel.execute({
        "student_profile": {"interests": []},
        "current_ecs": [],
        "gap_analysis": {},
        "time_available_hours": 10,
        "strategy": "gap_filling"
    })

    opportunities = result["data"]["opportunities"]
    # All opportunities should address gaps
    for opp in opportunities:
        assert len(opp.get("addresses_gaps", [])) > 0


@pytest.mark.asyncio
async def test_leadership_strategy():
    """Test leadership-focused strategy"""
    intel = ECDiscovery()

    result = await intel.execute({
        "student_profile": {"interests": []},
        "current_ecs": [],
        "gap_analysis": {},
        "time_available_hours": 10,
        "strategy": "leadership"
    })

    opportunities = result["data"]["opportunities"]
    # All opportunities should be leadership-related
    for opp in opportunities:
        assert opp["category"] == "leadership"


@pytest.mark.asyncio
async def test_quick_wins():
    """Test quick win identification"""
    intel = ECDiscovery()

    result = await intel.execute({
        "student_profile": {"interests": []},
        "current_ecs": [],
        "gap_analysis": {},
        "time_available_hours": 10,
        "strategy": "all"
    })

    quick_wins = result["data"]["quick_wins"]
    # Quick wins should have low difficulty and reasonable time
    for qw in quick_wins:
        assert qw.get("difficulty") == "low"
        assert qw.get("time_commitment_hours", 0) <= 10


@pytest.mark.asyncio
async def test_reach_opportunities():
    """Test reach opportunity identification"""
    intel = ECDiscovery()

    result = await intel.execute({
        "student_profile": {"interests": ["research"]},
        "current_ecs": [],
        "gap_analysis": {},
        "time_available_hours": 10,
        "strategy": "all"
    })

    reach = result["data"]["reach_opportunities"]
    # Reach opportunities should have high difficulty
    for r in reach:
        assert r.get("difficulty") == "high"
        assert r.get("recommendation_score", 0) >= 0.7
