"""Tests for TYPE-018 EC Strategic Guidance"""

import pytest
from backend.intelligence.types.ec_strategic_guidance import ECStrategicGuidance


@pytest.mark.asyncio
async def test_basic_strategic_guidance():
    """Test basic strategic guidance"""
    intel = ECStrategicGuidance()

    result = await intel.execute({
        "current_ecs": [
            {
                "name": "Math Club",
                "category": "academic_clubs",
                "time_commitment_hours": 5,
                "duration_months": 12,
                "leadership_role": False,
                "impact_score": 0.6
            }
        ],
        "student_profile": {},
        "student_grade": 10,
        "target_colleges": ["MIT"],
        "time_available_hours": 15,
        "goals": ["Get into top engineering school"]
    })

    assert result["triggered"] == True
    assert "development_stage" in result["data"]
    assert "recommended_strategy" in result["data"]
    assert "action_plan" in result["data"]


@pytest.mark.asyncio
async def test_development_stage():
    """Test development stage determination"""
    intel = ECStrategicGuidance()

    # Foundation stage (grade 9-10)
    result_foundation = await intel.execute({
        "current_ecs": [],
        "student_profile": {},
        "student_grade": 9,
        "target_colleges": [],
        "time_available_hours": 10,
        "goals": []
    })
    assert result_foundation["data"]["development_stage"] == "foundation"

    # Growth stage (grade 11)
    result_growth = await intel.execute({
        "current_ecs": [],
        "student_profile": {},
        "student_grade": 11,
        "target_colleges": [],
        "time_available_hours": 10,
        "goals": []
    })
    assert result_growth["data"]["development_stage"] == "growth"

    # Optimization stage (grade 12)
    result_optimization = await intel.execute({
        "current_ecs": [],
        "student_profile": {},
        "student_grade": 12,
        "target_colleges": [],
        "time_available_hours": 10,
        "goals": []
    })
    assert result_optimization["data"]["development_stage"] == "optimization"


@pytest.mark.asyncio
async def test_strategy_recommendation():
    """Test strategy recommendation"""
    intel = ECStrategicGuidance()

    # Should recommend spike creation for 11th grader targeting Harvard
    result = await intel.execute({
        "current_ecs": [
            {
                "name": "Activity 1",
                "category": "academic_clubs",
                "time_commitment_hours": 5,
                "duration_months": 12,
                "leadership_role": False,
                "impact_score": 0.6
            }
        ],
        "student_profile": {},
        "student_grade": 11,
        "target_colleges": ["Harvard"],
        "time_available_hours": 15,
        "goals": []
    })

    strategy = result["data"]["recommended_strategy"]
    assert "strategy" in strategy
    assert "rationale" in strategy


@pytest.mark.asyncio
async def test_action_plan():
    """Test action plan generation"""
    intel = ECStrategicGuidance()

    result = await intel.execute({
        "current_ecs": [],
        "student_profile": {},
        "student_grade": 10,
        "target_colleges": [],
        "time_available_hours": 12,
        "goals": []
    })

    action_plan = result["data"]["action_plan"]
    assert isinstance(action_plan, list)
    assert len(action_plan) > 0
    assert all("action" in a for a in action_plan)
    assert all("timeline" in a for a in action_plan)


@pytest.mark.asyncio
async def test_priority_actions():
    """Test priority action identification"""
    intel = ECStrategicGuidance()

    result = await intel.execute({
        "current_ecs": [
            {
                "name": "Club",
                "category": "academic_clubs",
                "time_commitment_hours": 4,
                "duration_months": 6,
                "leadership_role": False,
                "impact_score": 0.5
            }
        ],
        "student_profile": {},
        "student_grade": 11,
        "target_colleges": ["Stanford"],
        "time_available_hours": 10,
        "goals": []
    })

    priority_actions = result["data"]["priority_actions"]
    assert isinstance(priority_actions, list)
    # Should only include feasible actions (within time available)
    for action in priority_actions:
        assert action["time_required_hours"] <= 10


@pytest.mark.asyncio
async def test_roi_analysis():
    """Test ROI calculation"""
    intel = ECStrategicGuidance()

    result = await intel.execute({
        "current_ecs": [
            {
                "name": "High Impact Activity",
                "category": "research",
                "time_commitment_hours": 10,
                "duration_months": 24,
                "leadership_role": True,
                "impact_score": 0.9
            },
            {
                "name": "Low Impact Activity",
                "category": "other",
                "time_commitment_hours": 3,
                "duration_months": 36,
                "leadership_role": False,
                "impact_score": 0.3
            }
        ],
        "student_profile": {},
        "student_grade": 11,
        "target_colleges": [],
        "time_available_hours": 15,
        "goals": []
    })

    roi = result["data"]["roi_analysis"]
    assert "activity_roi" in roi
    assert "high_roi_activities" in roi
    assert "low_roi_activities" in roi


@pytest.mark.asyncio
async def test_timeline_guidance():
    """Test timeline guidance generation"""
    intel = ECStrategicGuidance()

    result = await intel.execute({
        "current_ecs": [],
        "student_profile": {},
        "student_grade": 11,
        "target_colleges": [],
        "time_available_hours": 10,
        "goals": []
    })

    timeline = result["data"]["timeline_guidance"]
    assert "focus" in timeline
    assert "key_milestones" in timeline
    assert isinstance(timeline["key_milestones"], list)


@pytest.mark.asyncio
async def test_risk_assessment():
    """Test risk assessment"""
    intel = ECStrategicGuidance()

    # Portfolio with risks
    result = await intel.execute({
        "current_ecs": [
            {"name": f"Activity {i}", "category": "academic_clubs", "time_commitment_hours": 5, "duration_months": 6, "leadership_role": False, "impact_score": 0.4}
            for i in range(12)  # Too many activities
        ],
        "student_profile": {},
        "student_grade": 11,
        "target_colleges": [],
        "time_available_hours": 10,  # Overcommitted
        "goals": []
    })

    risks = result["data"]["risk_assessment"]
    assert "risks" in risks
    assert "overall_risk_level" in risks
    assert len(risks["risks"]) > 0


@pytest.mark.asyncio
async def test_strategic_recommendations():
    """Test strategic recommendations"""
    intel = ECStrategicGuidance()

    result = await intel.execute({
        "current_ecs": [
            {
                "name": "Activity",
                "category": "academic_clubs",
                "time_commitment_hours": 3,
                "duration_months": 6,
                "leadership_role": False,
                "impact_score": 0.5
            }
        ],
        "student_profile": {},
        "student_grade": 11,
        "target_colleges": ["Harvard", "MIT"],
        "time_available_hours": 15,
        "goals": []
    })

    recommendations = result["data"]["strategic_recommendations"]
    assert isinstance(recommendations, list)
    assert len(recommendations) > 0
