"""Tests for TYPE-015 EC Timeline Management"""

import pytest
from datetime import datetime, timedelta
from backend.intelligence.types.ec_timeline_management import ECTimelineManagement


@pytest.mark.asyncio
async def test_basic_timeline_management():
    """Test basic timeline management"""
    intel = ECTimelineManagement()

    result = await intel.execute({
        "ec_activity": {
            "name": "Debate Club",
            "duration_months": 12,
            "time_commitment_hours": 6,
            "leadership_role": False
        },
        "current_date": datetime.now(),
        "student_grade": 10,
        "college_deadlines": []
    })

    assert result["triggered"] == True
    assert "current_lifecycle_stage" in result["data"]
    assert "time_invested" in result["data"]
    assert "future_milestones" in result["data"]


@pytest.mark.asyncio
async def test_lifecycle_stage_determination():
    """Test lifecycle stage determination"""
    intel = ECTimelineManagement()

    # Discovery stage (new activity)
    result_discovery = await intel.execute({
        "ec_activity": {
            "name": "New Club",
            "duration_months": 0,
            "time_commitment_hours": 3
        },
        "current_date": datetime.now(),
        "student_grade": 9,
        "college_deadlines": []
    })
    assert result_discovery["data"]["current_lifecycle_stage"] == "discovery"

    # Active participation stage
    result_active = await intel.execute({
        "ec_activity": {
            "name": "Active Club",
            "duration_months": 8,
            "time_commitment_hours": 5
        },
        "current_date": datetime.now(),
        "student_grade": 10,
        "college_deadlines": []
    })
    assert result_active["data"]["current_lifecycle_stage"] == "active_participation"

    # Leadership stage
    result_leadership = await intel.execute({
        "ec_activity": {
            "name": "Led Club",
            "duration_months": 20,
            "time_commitment_hours": 8,
            "leadership_role": True
        },
        "current_date": datetime.now(),
        "student_grade": 11,
        "college_deadlines": []
    })
    assert result_leadership["data"]["current_lifecycle_stage"] in ["leadership_transition", "mastery"]


@pytest.mark.asyncio
async def test_time_invested_calculation():
    """Test time invested calculation"""
    intel = ECTimelineManagement()

    result = await intel.execute({
        "ec_activity": {
            "name": "Sport Team",
            "duration_months": 12,
            "time_commitment_hours": 10
        },
        "current_date": datetime.now(),
        "student_grade": 10,
        "college_deadlines": []
    })

    time_invested = result["data"]["time_invested"]
    assert time_invested["duration_months"] == 12
    assert time_invested["hours_per_week"] == 10
    assert time_invested["total_hours"] == 12 * 4 * 10


@pytest.mark.asyncio
async def test_milestone_projection():
    """Test future milestone projection"""
    intel = ECTimelineManagement()

    result = await intel.execute({
        "ec_activity": {
            "name": "Research Project",
            "duration_months": 6,
            "time_commitment_hours": 8
        },
        "current_date": datetime.now(),
        "student_grade": 11,
        "college_deadlines": []
    })

    milestones = result["data"]["future_milestones"]
    assert len(milestones) > 0
    assert all("milestone" in m for m in milestones)
    assert all("target_date" in m for m in milestones)


@pytest.mark.asyncio
async def test_progression_rate():
    """Test progression rate calculation"""
    intel = ECTimelineManagement()

    # Accelerated progression
    result_fast = await intel.execute({
        "ec_activity": {
            "name": "Fast Track",
            "duration_months": 12,
            "time_commitment_hours": 10,
            "leadership_role": True,
            "achievements": ["Award 1", "Award 2", "Award 3"]
        },
        "current_date": datetime.now(),
        "student_grade": 10,
        "college_deadlines": []
    })

    progression = result_fast["data"]["progression_rate"]
    assert progression["pace"] in ["accelerated", "on_track"]

    # Slow progression
    result_slow = await intel.execute({
        "ec_activity": {
            "name": "Slow Track",
            "duration_months": 24,
            "time_commitment_hours": 3,
            "leadership_role": False,
            "achievements": []
        },
        "current_date": datetime.now(),
        "student_grade": 11,
        "college_deadlines": []
    })

    progression_slow = result_slow["data"]["progression_rate"]
    assert progression_slow["pace"] in ["slow", "moderate"]


@pytest.mark.asyncio
async def test_critical_deadlines():
    """Test critical deadline identification"""
    intel = ECTimelineManagement()

    current = datetime.now()
    deadline1 = current + timedelta(days=90)

    result = await intel.execute({
        "ec_activity": {
            "name": "College Prep Activity",
            "duration_months": 12,
            "time_commitment_hours": 5
        },
        "current_date": current,
        "student_grade": 12,
        "college_deadlines": [{"date": deadline1, "type": "early_decision"}]
    })

    deadlines = result["data"]["critical_deadlines"]
    assert len(deadlines) > 0


@pytest.mark.asyncio
async def test_next_stage_readiness():
    """Test next stage readiness assessment"""
    intel = ECTimelineManagement()

    result = await intel.execute({
        "ec_activity": {
            "name": "Progressing Activity",
            "duration_months": 6,
            "time_commitment_hours": 5,
            "achievements": ["Achievement 1"],
            "skills_developed": ["Skill 1", "Skill 2"]
        },
        "current_date": datetime.now(),
        "student_grade": 10,
        "college_deadlines": []
    })

    readiness = result["data"]["next_stage_readiness"]
    assert "ready" in readiness
    assert "next_stage" in readiness
    assert "readiness_score" in readiness
    assert 0 <= readiness["readiness_score"] <= 1.0


@pytest.mark.asyncio
async def test_timeline_recommendations():
    """Test timeline recommendations"""
    intel = ECTimelineManagement()

    result = await intel.execute({
        "ec_activity": {
            "name": "Activity",
            "duration_months": 6,
            "time_commitment_hours": 4
        },
        "current_date": datetime.now(),
        "student_grade": 11,
        "college_deadlines": []
    })

    recommendations = result["data"]["recommendations"]
    assert isinstance(recommendations, list)
    assert len(recommendations) > 0
