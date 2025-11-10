"""Tests for TYPE-007 Plan Adjustment Engine"""

import pytest
from backend.intelligence.types.plan_adjustment_engine import PlanAdjustmentEngine

@pytest.mark.asyncio
async def test_minor_adjustment():
    """Test minor plan adjustment (small timeline shift)"""
    intel = PlanAdjustmentEngine()

    result = await intel.execute({
        "current_gameplan": {
            "timeline": {"weeks_remaining": 50},
            "strategy": "parallel"
        },
        "triggers": [
            {"trigger_type": "minor_setback", "urgency": "medium"}
        ],
        "changes": [
            {"category": "setback", "urgency": "medium", "description": "Minor GPA dip"}
        ],
        "deviations": [],
        "gap_progress": {},
        "student_id": "test"
    })

    assert result["triggered"] == True
    assert result["data"]["adjustment_type"] == "minor"

@pytest.mark.asyncio
async def test_major_adjustment():
    """Test major plan adjustment (multiple critical issues)"""
    intel = PlanAdjustmentEngine()

    result = await intel.execute({
        "current_gameplan": {
            "timeline": {"weeks_remaining": 50},
            "strategy": "parallel"
        },
        "triggers": [
            {"trigger_type": "critical_change", "urgency": "critical"},
            {"trigger_type": "workload_overload", "urgency": "high"}
        ],
        "changes": [
            {"category": "setback", "urgency": "critical", "dimension": "academic"},
            {"category": "setback", "urgency": "high", "dimension": "extracurriculars"}
        ],
        "deviations": [
            {"severity": "critical", "dimension": "academic"}
        ],
        "gap_progress": {"stalled_gaps": ["gap1", "gap2"]},
        "student_id": "test"
    })

    assert result["triggered"] == True
    assert result["data"]["adjustment_type"] in ["major", "moderate"]
    assert result["data"]["adjustment_scope"]["priorities"] == True

@pytest.mark.asyncio
async def test_no_adjustment_needed():
    """Test when no adjustment is needed"""
    intel = PlanAdjustmentEngine()

    result = await intel.execute({
        "current_gameplan": {
            "timeline": {"weeks_remaining": 50}
        },
        "triggers": [],
        "changes": [],
        "deviations": [],
        "gap_progress": {},
        "student_id": "test"
    })

    assert result["triggered"] == False
    assert result["data"]["adjustment_needed"] == False

@pytest.mark.asyncio
async def test_timeline_adjustment():
    """Test timeline-specific adjustment"""
    intel = PlanAdjustmentEngine()

    result = await intel.execute({
        "current_gameplan": {
            "timeline": {"weeks_remaining": 50, "shift_weeks": 0},
            "strategy": "parallel"
        },
        "triggers": [
            {"trigger_type": "deadline_pressure", "urgency": "high"}
        ],
        "changes": [
            {"category": "setback", "urgency": "high", "dimension": "academic"}
        ],
        "deviations": [],
        "gap_progress": {},
        "student_id": "test"
    })

    assert result["data"]["adjustment_scope"]["timeline"] == True
    adjusted_timeline = result["data"]["adjusted_gameplan"].get("timeline", {})
    assert "shift_weeks" in adjusted_timeline

@pytest.mark.asyncio
async def test_strategy_change():
    """Test strategy adjustment from parallel to sequential"""
    intel = PlanAdjustmentEngine()

    result = await intel.execute({
        "current_gameplan": {
            "strategy": "parallel"
        },
        "triggers": [
            {"trigger_type": "critical_change", "urgency": "critical"},
            {"trigger_type": "critical_change", "urgency": "critical"}
        ],
        "changes": [],
        "deviations": [],
        "gap_progress": {},
        "student_id": "test"
    })

    assert result["data"]["adjustment_scope"]["strategy"] == True
    assert result["data"]["adjusted_gameplan"]["strategy"] == "sequential"

@pytest.mark.asyncio
async def test_workload_adjustment():
    """Test workload reduction"""
    intel = PlanAdjustmentEngine()

    result = await intel.execute({
        "current_gameplan": {
            "workload": {"target_hours_weekly": 25}
        },
        "triggers": [
            {"trigger_type": "workload_overload", "urgency": "high"}
        ],
        "changes": [],
        "deviations": [],
        "gap_progress": {},
        "student_id": "test"
    })

    assert result["data"]["adjustment_scope"]["workload"] == True
    adjusted_workload = result["data"]["adjusted_gameplan"]["workload"]
    assert adjusted_workload["target_hours_weekly"] < 25

@pytest.mark.asyncio
async def test_rationale_generation():
    """Test that clear rationale is generated"""
    intel = PlanAdjustmentEngine()

    result = await intel.execute({
        "current_gameplan": {"strategy": "parallel"},
        "triggers": [
            {"trigger_type": "critical_change", "urgency": "critical"}
        ],
        "changes": [
            {"category": "setback", "urgency": "critical"}
        ],
        "deviations": [
            {"severity": "critical"}
        ],
        "gap_progress": {},
        "student_id": "test"
    })

    assert "rationale" in result["data"]
    assert len(result["data"]["rationale"]) > 0
    assert "adjustment" in result["data"]["rationale"].lower()

@pytest.mark.asyncio
async def test_implementation_steps():
    """Test that implementation steps are generated"""
    intel = PlanAdjustmentEngine()

    result = await intel.execute({
        "current_gameplan": {"strategy": "parallel"},
        "triggers": [
            {"trigger_type": "high_urgency_change", "urgency": "high"}
        ],
        "changes": [
            {"category": "setback", "urgency": "high"}
        ],
        "deviations": [],
        "gap_progress": {},
        "student_id": "test"
    })

    steps = result["data"]["implementation_steps"]
    assert len(steps) > 0
    assert steps[0]["action"] == "Communicate changes to student"
