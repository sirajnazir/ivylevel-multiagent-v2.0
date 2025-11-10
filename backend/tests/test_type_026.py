"""Tests for TYPE-026 Award Portfolio Builder"""

import pytest
from backend.intelligence.types.award_portfolio_builder import AwardPortfolioBuilder


@pytest.mark.asyncio
async def test_basic_portfolio_building():
    """Test basic portfolio building"""
    intel = AwardPortfolioBuilder()

    result = await intel.execute({
        "available_awards": [
            {"name": "Award1", "prestige_score": 0.85, "hours_required": 80, "category": "science"},
            {"name": "Award2", "prestige_score": 0.65, "hours_required": 60, "category": "math"},
            {"name": "Award3", "prestige_score": 0.45, "hours_required": 40, "category": "writing"}
        ],
        "student_profile": {
            "current_awards": [],
            "gaps": [],
            "interests": ["science", "math"],
            "available_hours_weekly": 20,
            "target_schools": ["MIT"],
            "gpa": 3.9,
            "grade": 11
        },
        "optimization_strategy": "balanced",
        "target_portfolio_type": "competitive",
        "constraints": {},
        "student_id": "test"
    })

    assert result["triggered"] == True
    assert "recommended_portfolio" in result["data"]
    assert "portfolio_metrics" in result["data"]
    assert len(result["data"]["recommended_portfolio"]) > 0


@pytest.mark.asyncio
async def test_portfolio_composition():
    """Test portfolio composition analysis"""
    intel = AwardPortfolioBuilder()

    result = await intel.execute({
        "available_awards": [
            {"name": f"Award{i}", "prestige_score": 0.70 - i*0.05, "hours_required": 50, "category": "science"}
            for i in range(10)
        ],
        "student_profile": {
            "current_awards": [],
            "gaps": [],
            "interests": ["science"],
            "available_hours_weekly": 20,
            "target_schools": ["Stanford"],
            "gpa": 4.0,
            "grade": 11
        },
        "optimization_strategy": "balanced",
        "target_portfolio_type": "competitive",
        "constraints": {},
        "student_id": "test"
    })

    composition = result["data"]["portfolio_composition"]
    assert composition["total_awards"] >= 6
    assert composition["total_awards"] <= 8
    assert "reach_count" in composition
    assert "target_count" in composition
    assert "safety_count" in composition


@pytest.mark.asyncio
async def test_reach_target_safety_distribution():
    """Test reach/target/safety categorization"""
    intel = AwardPortfolioBuilder()

    result = await intel.execute({
        "available_awards": [
            {"name": "Reach1", "prestige_score": 0.90, "hours_required": 100, "category": "science"},
            {"name": "Reach2", "prestige_score": 0.85, "hours_required": 100, "category": "math"},
            {"name": "Target1", "prestige_score": 0.70, "hours_required": 60, "category": "writing"},
            {"name": "Target2", "prestige_score": 0.65, "hours_required": 60, "category": "research"},
            {"name": "Target3", "prestige_score": 0.60, "hours_required": 50, "category": "leadership"},
            {"name": "Safety1", "prestige_score": 0.40, "hours_required": 30, "category": "service"},
            {"name": "Safety2", "prestige_score": 0.35, "hours_required": 30, "category": "community"}
        ],
        "student_profile": {
            "current_awards": [],
            "gaps": [],
            "interests": ["science"],
            "available_hours_weekly": 25,
            "target_schools": ["Harvard"],
            "gpa": 4.0,
            "grade": 11
        },
        "optimization_strategy": "balanced",
        "target_portfolio_type": "elite",
        "constraints": {},
        "student_id": "test"
    })

    rts = result["data"]["reach_target_safety_distribution"]
    assert "reach" in rts
    assert "target" in rts
    assert "safety" in rts
    assert rts["reach"]["count"] >= 1
    assert rts["target"]["count"] >= 3


@pytest.mark.asyncio
async def test_portfolio_metrics():
    """Test portfolio metrics calculation"""
    intel = AwardPortfolioBuilder()

    result = await intel.execute({
        "available_awards": [
            {"name": "High", "prestige_score": 0.85, "hours_required": 80, "category": "science"},
            {"name": "Med", "prestige_score": 0.65, "hours_required": 60, "category": "math"},
            {"name": "Low", "prestige_score": 0.45, "hours_required": 40, "category": "writing"}
        ],
        "student_profile": {
            "current_awards": [],
            "gaps": [],
            "interests": ["science", "math", "writing"],
            "available_hours_weekly": 20,
            "target_schools": ["Yale"],
            "gpa": 3.9,
            "grade": 11
        },
        "optimization_strategy": "balanced",
        "target_portfolio_type": "solid",
        "constraints": {},
        "student_id": "test"
    })

    metrics = result["data"]["portfolio_metrics"]
    assert "prestige_score" in metrics
    assert "impact_score" in metrics
    assert "balance_score" in metrics
    assert "feasibility_score" in metrics
    assert "diversification_score" in metrics
    assert "overall_score" in metrics
    assert 0.0 <= metrics["overall_score"] <= 1.0


@pytest.mark.asyncio
async def test_timeline_feasibility():
    """Test timeline feasibility assessment"""
    intel = AwardPortfolioBuilder()

    result = await intel.execute({
        "available_awards": [
            {"name": "Award1", "prestige_score": 0.70, "hours_required": 50, "category": "science"},
            {"name": "Award2", "prestige_score": 0.60, "hours_required": 50, "category": "math"}
        ],
        "student_profile": {
            "current_awards": [],
            "gaps": [],
            "interests": ["science"],
            "available_hours_weekly": 20,
            "target_schools": [],
            "gpa": 3.7,
            "grade": 11
        },
        "optimization_strategy": "balanced",
        "target_portfolio_type": "developing",
        "constraints": {},
        "student_id": "test"
    })

    feasibility = result["data"]["timeline_feasibility"]
    assert "utilization" in feasibility
    assert "feasibility" in feasibility
    assert "risk_level" in feasibility


@pytest.mark.asyncio
async def test_optimization_strategies():
    """Test different optimization strategies"""
    intel = AwardPortfolioBuilder()

    available_awards = [
        {"name": "HighPrestige", "prestige_score": 0.90, "hours_required": 200, "category": "science"},
        {"name": "Efficient", "prestige_score": 0.60, "hours_required": 30, "category": "math"},
        {"name": "Balanced", "prestige_score": 0.70, "hours_required": 80, "category": "writing"}
    ]

    student_profile = {
        "current_awards": [],
        "gaps": [{"dimension": "awards", "priority": "P1"}],
        "interests": ["science", "math"],
        "available_hours_weekly": 15,
        "target_schools": ["Princeton"],
        "gpa": 3.8,
        "grade": 11
    }

    result_prestige = await intel.execute({
        "available_awards": available_awards,
        "student_profile": student_profile,
        "optimization_strategy": "prestige_first",
        "target_portfolio_type": "competitive",
        "constraints": {},
        "student_id": "test"
    })

    result_efficiency = await intel.execute({
        "available_awards": available_awards,
        "student_profile": student_profile,
        "optimization_strategy": "efficiency_first",
        "target_portfolio_type": "competitive",
        "constraints": {},
        "student_id": "test"
    })

    assert result_prestige["triggered"] == True
    assert result_efficiency["triggered"] == True
    assert len(result_prestige["data"]["recommended_portfolio"]) > 0
    assert len(result_efficiency["data"]["recommended_portfolio"]) > 0


@pytest.mark.asyncio
async def test_awards_to_add_drop():
    """Test identification of awards to add/drop"""
    intel = AwardPortfolioBuilder()

    result = await intel.execute({
        "available_awards": [
            {"name": "BetterAward", "prestige_score": 0.85, "hours_required": 80, "category": "science"},
            {"name": "GoodAward", "prestige_score": 0.70, "hours_required": 60, "category": "math"}
        ],
        "student_profile": {
            "current_awards": [
                {"name": "OldAward", "prestige_score": 0.30, "hours_required": 40, "category": "other"}
            ],
            "gaps": [],
            "interests": ["science", "math"],
            "available_hours_weekly": 20,
            "target_schools": ["Columbia"],
            "gpa": 3.9,
            "grade": 11
        },
        "optimization_strategy": "balanced",
        "target_portfolio_type": "competitive",
        "constraints": {},
        "student_id": "test"
    })

    awards_to_drop = result["data"]["awards_to_drop"]
    awards_to_add = result["data"]["awards_to_add"]

    assert len(awards_to_drop) > 0 or len(awards_to_add) > 0


@pytest.mark.asyncio
async def test_alternative_portfolios():
    """Test alternative portfolio generation"""
    intel = AwardPortfolioBuilder()

    result = await intel.execute({
        "available_awards": [
            {"name": f"Award{i}", "prestige_score": 0.80 - i*0.05, "hours_required": 60 + i*10, "category": f"cat{i%3}"}
            for i in range(8)
        ],
        "student_profile": {
            "current_awards": [],
            "gaps": [],
            "interests": ["cat0", "cat1"],
            "available_hours_weekly": 20,
            "target_schools": ["Brown"],
            "gpa": 3.8,
            "grade": 11
        },
        "optimization_strategy": "balanced",
        "target_portfolio_type": "competitive",
        "constraints": {},
        "student_id": "test"
    })

    alternatives = result["data"]["alternative_portfolios"]
    assert isinstance(alternatives, list)
    if len(alternatives) > 0:
        assert "name" in alternatives[0]
        assert "portfolio" in alternatives[0]
