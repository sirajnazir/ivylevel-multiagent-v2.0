"""Tests for TYPE-029 Program Application Strategy"""

import pytest
from backend.intelligence.types.program_application_strategy import ProgramApplicationStrategy


@pytest.mark.asyncio
async def test_basic_application_strategy():
    """Test basic application strategy generation"""
    intel = ProgramApplicationStrategy()

    result = await intel.execute({
        "discovered_programs": [
            {
                "program_id": "prog1",
                "program_name": "Elite Research Program",
                "selectivity_tier": "elite",
                "cost": 0,
                "duration_weeks": 8,
                "application_deadline_weeks": 6,
                "recommendation_score": 0.85,
                "acceptance_rate": 0.05
            },
            {
                "program_id": "prog2",
                "program_name": "Selective Workshop",
                "selectivity_tier": "selective",
                "cost": 3000,
                "duration_weeks": 4,
                "application_deadline_weeks": 8,
                "recommendation_score": 0.75,
                "acceptance_rate": 0.30
            }
        ],
        "student_profile": {
            "interests": ["science"],
            "academic_strengths": ["research"],
            "ivyscore": 0.80,
            "budget": 5000,
            "available_summer_weeks": 10,
            "application_time_available_hours": 40
        },
        "application_capacity": 5,
        "strategy_preference": "balanced",
        "student_id": "test"
    })

    assert result["triggered"] == True
    assert "recommended_portfolio" in result["data"]
    assert "priority_ranking" in result["data"]
    assert "application_timeline" in result["data"]


@pytest.mark.asyncio
async def test_priority_ranking():
    """Test priority ranking (must/should/consider)"""
    intel = ProgramApplicationStrategy()

    result = await intel.execute({
        "discovered_programs": [
            {
                "program_id": "prog1",
                "program_name": "Top Match Program",
                "selectivity_tier": "highly_selective",
                "cost": 2000,
                "duration_weeks": 6,
                "application_deadline_weeks": 8,
                "recommendation_score": 0.90,
                "acceptance_rate": 0.15,
                "overall_score": 0.90,
                "scoring_breakdown": {
                    "interest_alignment": 0.95,
                    "strategic_value": 0.90,
                    "selectivity_fit": 0.85
                }
            },
            {
                "program_id": "prog2",
                "program_name": "Good Match Program",
                "selectivity_tier": "selective",
                "cost": 3000,
                "duration_weeks": 4,
                "application_deadline_weeks": 10,
                "recommendation_score": 0.75,
                "acceptance_rate": 0.30,
                "overall_score": 0.75,
                "scoring_breakdown": {
                    "interest_alignment": 0.80,
                    "strategic_value": 0.70,
                    "selectivity_fit": 0.75
                }
            },
            {
                "program_id": "prog3",
                "program_name": "Possible Match Program",
                "selectivity_tier": "accessible",
                "cost": 1500,
                "duration_weeks": 3,
                "application_deadline_weeks": 12,
                "recommendation_score": 0.60,
                "acceptance_rate": 0.60,
                "overall_score": 0.60,
                "scoring_breakdown": {
                    "interest_alignment": 0.60,
                    "strategic_value": 0.55,
                    "selectivity_fit": 0.60
                }
            }
        ],
        "student_profile": {
            "interests": ["science"],
            "academic_strengths": ["research"],
            "ivyscore": 0.80,
            "budget": 6000,
            "available_summer_weeks": 10,
            "application_time_available_hours": 50
        },
        "application_capacity": 6,
        "strategy_preference": "balanced",
        "student_id": "test"
    })

    priority_ranking = result["data"]["priority_ranking"]
    assert "must_apply" in priority_ranking
    assert "should_apply" in priority_ranking
    assert "consider_apply" in priority_ranking

    # Top match should be must_apply
    must_apply_ids = [p["program_id"] for p in priority_ranking["must_apply"]]
    assert "prog1" in must_apply_ids


@pytest.mark.asyncio
async def test_application_timeline():
    """Test application timeline generation"""
    intel = ProgramApplicationStrategy()

    result = await intel.execute({
        "discovered_programs": [
            {
                "program_id": "urgent",
                "program_name": "Urgent Deadline Program",
                "selectivity_tier": "selective",
                "cost": 2000,
                "duration_weeks": 6,
                "application_deadline_weeks": 1,
                "recommendation_score": 0.80,
                "acceptance_rate": 0.25
            },
            {
                "program_id": "medium",
                "program_name": "Medium Deadline Program",
                "selectivity_tier": "selective",
                "cost": 3000,
                "duration_weeks": 4,
                "application_deadline_weeks": 5,
                "recommendation_score": 0.75,
                "acceptance_rate": 0.30
            },
            {
                "program_id": "later",
                "program_name": "Later Deadline Program",
                "selectivity_tier": "accessible",
                "cost": 1500,
                "duration_weeks": 3,
                "application_deadline_weeks": 10,
                "recommendation_score": 0.70,
                "acceptance_rate": 0.50
            }
        ],
        "student_profile": {
            "interests": ["science"],
            "academic_strengths": ["research"],
            "ivyscore": 0.75,
            "budget": 6000,
            "available_summer_weeks": 10,
            "application_time_available_hours": 60
        },
        "application_capacity": 5,
        "strategy_preference": "balanced",
        "student_id": "test"
    })

    timeline = result["data"]["application_timeline"]
    assert "phases" in timeline
    assert "immediate_2_weeks" in timeline["phases"]
    assert "weeks_2_4" in timeline["phases"]
    assert "weeks_4_8" in timeline["phases"]
    assert "total_timeline" in timeline

    # Check that programs are categorized into timeline phases
    immediate_phase = timeline["phases"]["immediate_2_weeks"]
    assert "programs" in immediate_phase
    assert "focus" in immediate_phase
    assert "actions" in immediate_phase


@pytest.mark.asyncio
async def test_resource_allocation():
    """Test time and resource allocation"""
    intel = ProgramApplicationStrategy()

    result = await intel.execute({
        "discovered_programs": [
            {
                "program_id": "prog1",
                "program_name": "Must Apply Program",
                "selectivity_tier": "highly_selective",
                "cost": 2000,
                "duration_weeks": 6,
                "application_deadline_weeks": 8,
                "recommendation_score": 0.90,
                "acceptance_rate": 0.15,
                "application_difficulty": "high"
            },
            {
                "program_id": "prog2",
                "program_name": "Should Apply Program",
                "selectivity_tier": "selective",
                "cost": 3000,
                "duration_weeks": 4,
                "application_deadline_weeks": 10,
                "recommendation_score": 0.75,
                "acceptance_rate": 0.30,
                "application_difficulty": "medium"
            }
        ],
        "student_profile": {
            "interests": ["science"],
            "academic_strengths": ["research"],
            "ivyscore": 0.80,
            "budget": 6000,
            "available_summer_weeks": 10,
            "application_time_available_hours": 40
        },
        "application_capacity": 4,
        "strategy_preference": "balanced",
        "student_id": "test"
    })

    resource_allocation = result["data"]["resource_allocation"]
    assert "total_hours_needed" in resource_allocation
    assert "total_hours_available" in resource_allocation
    assert "allocation_by_priority" in resource_allocation
    assert "feasibility" in resource_allocation


@pytest.mark.asyncio
async def test_essay_strategy():
    """Test essay strategy generation"""
    intel = ProgramApplicationStrategy()

    result = await intel.execute({
        "discovered_programs": [
            {
                "program_id": "prog1",
                "program_name": "Research Program A",
                "selectivity_tier": "highly_selective",
                "cost": 2000,
                "duration_weeks": 6,
                "application_deadline_weeks": 8,
                "recommendation_score": 0.85,
                "acceptance_rate": 0.15,
                "category": "research",
                "essay_prompts": ["Why research?", "Your goals"]
            },
            {
                "program_id": "prog2",
                "program_name": "Research Program B",
                "selectivity_tier": "selective",
                "cost": 3000,
                "duration_weeks": 4,
                "application_deadline_weeks": 10,
                "recommendation_score": 0.80,
                "acceptance_rate": 0.25,
                "category": "research",
                "essay_prompts": ["Why research?", "Your experience"]
            },
            {
                "program_id": "prog3",
                "program_name": "Leadership Program",
                "selectivity_tier": "selective",
                "cost": 2500,
                "duration_weeks": 3,
                "application_deadline_weeks": 12,
                "recommendation_score": 0.75,
                "acceptance_rate": 0.30,
                "category": "leadership",
                "essay_prompts": ["Leadership style", "Community impact"]
            }
        ],
        "student_profile": {
            "interests": ["science", "leadership"],
            "academic_strengths": ["research"],
            "ivyscore": 0.80,
            "budget": 8000,
            "available_summer_weeks": 10,
            "application_time_available_hours": 60
        },
        "application_capacity": 5,
        "strategy_preference": "balanced",
        "student_id": "test"
    })

    essay_strategy = result["data"]["essay_strategy"]
    assert "core_essays" in essay_strategy
    assert "strategy" in essay_strategy
    assert "customization_level" in essay_strategy


@pytest.mark.asyncio
async def test_financial_aid_strategy():
    """Test financial aid strategy"""
    intel = ProgramApplicationStrategy()

    result = await intel.execute({
        "discovered_programs": [
            {
                "program_id": "expensive",
                "program_name": "Expensive Program",
                "selectivity_tier": "selective",
                "cost": 8000,
                "duration_weeks": 6,
                "application_deadline_weeks": 8,
                "recommendation_score": 0.85,
                "acceptance_rate": 0.20,
                "financial_aid_available": True,
                "financial_aid_deadline_weeks": 6
            },
            {
                "program_id": "moderate",
                "program_name": "Moderate Cost Program",
                "selectivity_tier": "selective",
                "cost": 3000,
                "duration_weeks": 4,
                "application_deadline_weeks": 10,
                "recommendation_score": 0.80,
                "acceptance_rate": 0.30,
                "financial_aid_available": True,
                "financial_aid_deadline_weeks": 8
            },
            {
                "program_id": "free",
                "program_name": "Free Program",
                "selectivity_tier": "highly_selective",
                "cost": 0,
                "duration_weeks": 8,
                "application_deadline_weeks": 6,
                "recommendation_score": 0.90,
                "acceptance_rate": 0.10,
                "financial_aid_available": False
            }
        ],
        "student_profile": {
            "interests": ["science"],
            "academic_strengths": ["research"],
            "ivyscore": 0.75,
            "budget": 4000,
            "available_summer_weeks": 10,
            "application_time_available_hours": 50
        },
        "application_capacity": 5,
        "strategy_preference": "balanced",
        "student_id": "test"
    })

    financial_aid = result["data"]["financial_aid_strategy"]
    assert "budget" in financial_aid
    assert "aid_strategy" in financial_aid
    assert "action_items" in financial_aid


@pytest.mark.asyncio
async def test_risk_assessment():
    """Test risk assessment"""
    intel = ProgramApplicationStrategy()

    result = await intel.execute({
        "discovered_programs": [
            {
                "program_id": "reach1",
                "program_name": "Reach Program 1",
                "selectivity_tier": "elite",
                "cost": 0,
                "duration_weeks": 8,
                "application_deadline_weeks": 6,
                "recommendation_score": 0.90,
                "acceptance_rate": 0.05
            },
            {
                "program_id": "reach2",
                "program_name": "Reach Program 2",
                "selectivity_tier": "highly_selective",
                "cost": 2000,
                "duration_weeks": 6,
                "application_deadline_weeks": 8,
                "recommendation_score": 0.85,
                "acceptance_rate": 0.12
            },
            {
                "program_id": "target",
                "program_name": "Target Program",
                "selectivity_tier": "selective",
                "cost": 3000,
                "duration_weeks": 4,
                "application_deadline_weeks": 10,
                "recommendation_score": 0.75,
                "acceptance_rate": 0.30
            },
            {
                "program_id": "safety",
                "program_name": "Safety Program",
                "selectivity_tier": "accessible",
                "cost": 1500,
                "duration_weeks": 3,
                "application_deadline_weeks": 12,
                "recommendation_score": 0.65,
                "acceptance_rate": 0.70
            }
        ],
        "student_profile": {
            "interests": ["science"],
            "academic_strengths": ["research"],
            "ivyscore": 0.75,
            "budget": 6000,
            "available_summer_weeks": 10,
            "application_time_available_hours": 60
        },
        "application_capacity": 6,
        "strategy_preference": "balanced",
        "student_id": "test"
    })

    risk_assessment = result["data"]["risk_assessment"]
    assert "risks" in risk_assessment
    assert "overall_risk_level" in risk_assessment
    assert "risk_mitigation_plan" in risk_assessment


@pytest.mark.asyncio
async def test_success_probability():
    """Test success probability calculation"""
    intel = ProgramApplicationStrategy()

    result = await intel.execute({
        "discovered_programs": [
            {
                "program_id": "reach",
                "program_name": "Reach Program",
                "selectivity_tier": "elite",
                "cost": 0,
                "duration_weeks": 8,
                "application_deadline_weeks": 6,
                "recommendation_score": 0.90,
                "acceptance_rate": 0.05
            },
            {
                "program_id": "target",
                "program_name": "Target Program",
                "selectivity_tier": "selective",
                "cost": 3000,
                "duration_weeks": 4,
                "application_deadline_weeks": 10,
                "recommendation_score": 0.75,
                "acceptance_rate": 0.30
            },
            {
                "program_id": "safety",
                "program_name": "Safety Program",
                "selectivity_tier": "accessible",
                "cost": 1500,
                "duration_weeks": 3,
                "application_deadline_weeks": 12,
                "recommendation_score": 0.65,
                "acceptance_rate": 0.70
            }
        ],
        "student_profile": {
            "interests": ["science"],
            "academic_strengths": ["research"],
            "ivyscore": 0.80,
            "budget": 5000,
            "available_summer_weeks": 10,
            "application_time_available_hours": 50
        },
        "application_capacity": 5,
        "strategy_preference": "balanced",
        "student_id": "test"
    })

    success_prob = result["data"]["success_probability"]
    assert "by_tier" in success_prob
    assert "expected_total_acceptances" in success_prob
    assert "probability_at_least_one" in success_prob

    # Should have high probability of at least one acceptance
    assert success_prob["probability_at_least_one"] >= 0.80
