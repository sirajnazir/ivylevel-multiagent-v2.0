"""Tests for TYPE-001 GamePlan Synthesis (Dynamic Timeline)"""

import pytest
from backend.intelligence.types.gameplan_synthesis import GamePlanSynthesis
from datetime import datetime

@pytest.mark.asyncio
async def test_freshman_timeline():
    """Test timeline calculation for freshman"""
    intel = GamePlanSynthesis()

    result = await intel.execute({
        "handover_package": {
            "facts": [],
            "gaps": [],
            "ivy_score": 5.0,
            "potential": {},
            "current_grade": 9,
            "target_tier": "t20",
            "start_date": "2024-09-01"
        },
        "student_id": "test-freshman"
    })

    timeline = result["data"]["timeline"]

    # Freshman has ~3 years (Sept to Jan 3 years later)
    assert timeline["total_weeks"] >= 160
    assert timeline["total_weeks"] <= 180
    assert timeline["quarters_total"] >= 12
    assert timeline["current_grade"] == 9

@pytest.mark.asyncio
async def test_sophomore_timeline():
    """Test timeline calculation for sophomore"""
    intel = GamePlanSynthesis()

    result = await intel.execute({
        "handover_package": {
            "facts": [],
            "gaps": [],
            "ivy_score": 5.0,
            "potential": {},
            "current_grade": 10,
            "target_tier": "t20",
            "start_date": "2024-09-01"
        },
        "student_id": "test-soph"
    })

    timeline = result["data"]["timeline"]

    # Sophomore has ~2 years (Sept to Jan 2 years later)
    assert timeline["total_weeks"] >= 110
    assert timeline["total_weeks"] <= 130
    assert timeline["quarters_total"] >= 8
    assert timeline["quarters_total"] <= 10

@pytest.mark.asyncio
async def test_junior_timeline():
    """Test timeline calculation for junior"""
    intel = GamePlanSynthesis()

    result = await intel.execute({
        "handover_package": {
            "facts": [],
            "gaps": [],
            "ivy_score": 5.0,
            "potential": {},
            "current_grade": 11,
            "target_tier": "t20",
            "start_date": "2024-09-01"
        },
        "student_id": "test-junior"
    })

    timeline = result["data"]["timeline"]

    # Junior has ~1 year (Sept to Jan next year)
    assert timeline["total_weeks"] >= 60
    assert timeline["total_weeks"] <= 75
    assert timeline["quarters_total"] >= 4
    assert timeline["quarters_total"] <= 6

@pytest.mark.asyncio
async def test_senior_timeline():
    """Test timeline calculation for senior"""
    intel = GamePlanSynthesis()

    result = await intel.execute({
        "handover_package": {
            "facts": [],
            "gaps": [],
            "ivy_score": 5.0,
            "potential": {},
            "current_grade": 12,
            "target_tier": "t20",
            "start_date": "2024-09-01"
        },
        "student_id": "test-senior"
    })

    timeline = result["data"]["timeline"]

    # Senior has only fall semester
    assert timeline["total_weeks"] >= 12
    assert timeline["total_weeks"] <= 20
    assert timeline["quarters_total"] <= 2

@pytest.mark.asyncio
async def test_season_detection():
    """Test season detection from start date"""
    intel = GamePlanSynthesis()

    # Test different start dates
    fall_result = await intel.execute({
        "handover_package": {
            "current_grade": 11,
            "start_date": "2024-09-15",
            "facts": [],
            "gaps": [],
            "ivy_score": 5.0
        },
        "student_id": "test-fall"
    })

    spring_result = await intel.execute({
        "handover_package": {
            "current_grade": 11,
            "start_date": "2024-03-15",
            "facts": [],
            "gaps": [],
            "ivy_score": 5.0
        },
        "student_id": "test-spring"
    })

    assert fall_result["data"]["timeline"]["current_season"] == "Fall"
    assert spring_result["data"]["timeline"]["current_season"] == "Spring"

@pytest.mark.asyncio
async def test_grade_appropriate_milestones():
    """Test that milestones adapt to grade level"""
    intel = GamePlanSynthesis()

    # Freshman milestones
    fresh_result = await intel.execute({
        "handover_package": {
            "current_grade": 9,
            "start_date": "2024-09-01",
            "facts": [],
            "gaps": [],
            "ivy_score": 5.0
        },
        "student_id": "test-fresh"
    })

    # Senior milestones
    senior_result = await intel.execute({
        "handover_package": {
            "current_grade": 12,
            "start_date": "2024-09-01",
            "facts": [],
            "gaps": [],
            "ivy_score": 5.0
        },
        "student_id": "test-senior"
    })

    fresh_milestones = fresh_result["data"]["roadmap"]["quarters"][1]["milestones"]
    senior_milestones = senior_result["data"]["roadmap"]["quarters"][1]["milestones"]

    # Freshman should NOT have application milestones
    assert not any("application" in m.lower() for m in fresh_milestones)

    # Senior SHOULD have application milestones
    assert any("application" in m.lower() or "essay" in m.lower() for m in senior_milestones)

@pytest.mark.asyncio
async def test_delegation_by_grade():
    """Test that delegations adapt to grade level"""
    intel = GamePlanSynthesis()

    # Freshman should get programs agent (for summer programs)
    fresh_result = await intel.execute({
        "handover_package": {
            "current_grade": 9,
            "start_date": "2024-09-01",
            "facts": [],
            "gaps": [],
            "ivy_score": 5.0
        },
        "student_id": "test-fresh-delegate"
    })

    # Senior should NOT get programs agent, should get scholarships agent
    senior_result = await intel.execute({
        "handover_package": {
            "current_grade": 12,
            "start_date": "2024-09-01",
            "facts": [],
            "gaps": [],
            "ivy_score": 5.0
        },
        "student_id": "test-senior-delegate"
    })

    fresh_delegations = fresh_result["data"]["delegations"]
    senior_delegations = senior_result["data"]["delegations"]

    # Freshman should have programs agent (Fall season)
    assert "programs_agent" in fresh_delegations

    # Senior should have scholarships agent
    assert "scholarships_agent" in senior_delegations

@pytest.mark.asyncio
async def test_next_12_weeks_generation():
    """Test that 12-week plan is generated"""
    intel = GamePlanSynthesis()

    result = await intel.execute({
        "handover_package": {
            "current_grade": 11,
            "start_date": "2024-09-01",
            "facts": [],
            "gaps": [
                {
                    "dimension": "academic",
                    "gap_type": "gpa_improvement",
                    "priority": "P0",
                    "description": "GPA gap",
                    "action_plan": "(1) targeted tutoring (2) grade recovery"
                }
            ],
            "ivy_score": 5.0
        },
        "student_id": "test-12-weeks"
    })

    next_12_weeks = result["data"]["roadmap"]["next_12_weeks"]

    # Should have 12 weeks
    assert len(next_12_weeks) == 12

    # Each week should have required fields
    for week_num in range(1, 13):
        week_plan = next_12_weeks[week_num]
        assert "week_number" in week_plan
        assert "focus" in week_plan
        assert "priority_tasks" in week_plan
        assert "time_allocation" in week_plan

@pytest.mark.asyncio
async def test_priorities_identification():
    """Test priority identification from gaps"""
    intel = GamePlanSynthesis()

    gaps = [
        {
            "dimension": "academic",
            "gap_type": "gpa_improvement",
            "priority": "P0",
            "description": "Critical GPA gap",
            "time_required_months": 6
        },
        {
            "dimension": "activities",
            "gap_type": "leadership_role",
            "priority": "P1",
            "description": "Leadership gap",
            "time_required_months": 6
        },
        {
            "dimension": "academic",
            "gap_type": "test_score",
            "priority": "P1",
            "description": "Test score gap",
            "time_required_months": 3
        }
    ]

    result = await intel.execute({
        "handover_package": {
            "current_grade": 11,
            "start_date": "2024-09-01",
            "facts": [],
            "gaps": gaps,
            "ivy_score": 5.0
        },
        "student_id": "test-priorities"
    })

    priorities = result["data"]["priorities"]

    # Should identify P0 gaps
    assert len(priorities["p0_focus"]) >= 1
    assert "Critical GPA gap" in priorities["p0_focus"][0]

    # Should identify P1 gaps
    assert len(priorities["p1_focus"]) >= 1

    # Should identify quick wins (< 3 months)
    assert len(priorities["quick_wins"]) >= 1
    assert "Test score gap" in priorities["quick_wins"][0]

@pytest.mark.asyncio
async def test_execution_handoff():
    """Test execution handoff package"""
    intel = GamePlanSynthesis()

    result = await intel.execute({
        "handover_package": {
            "current_grade": 11,
            "start_date": "2024-09-01",
            "facts": [],
            "gaps": [],
            "ivy_score": 5.0
        },
        "student_id": "test-handoff"
    })

    handoff = result["data"]["execution_handoff"]

    # Should have required fields
    assert "weekly_plans" in handoff
    assert "current_week" in handoff
    assert "priorities" in handoff
    assert "timeline_context" in handoff
    assert "execution_mode" in handoff

    # Execution mode should be strategic for junior (52 weeks remaining)
    assert handoff["execution_mode"] == "strategic"
