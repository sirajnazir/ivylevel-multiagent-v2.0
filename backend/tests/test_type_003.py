"""Tests for TYPE-003 Gap Closing Orchestrator"""

import pytest
from backend.intelligence.types.gap_closing_orchestrator import GapClosingOrchestrator

@pytest.mark.asyncio
async def test_sequential_strategy():
    """Test sequential gap-closing strategy (critical gaps)"""
    intel = GapClosingOrchestrator()

    # Multiple P0 gaps - should use sequential strategy
    gaps = [
        {"dimension": "academic", "gap_type": "gpa_improvement", "description": "Low GPA", "priority": "P0", "closable": True},
        {"dimension": "awards", "gap_type": "competition", "description": "No awards", "priority": "P0", "closable": True},
        {"dimension": "activities", "gap_type": "leadership_role", "description": "No leadership", "priority": "P0", "closable": True}
    ]

    result = await intel.execute({
        "gaps": gaps,
        "deviations": [],
        "current_progress": {},
        "timeline": {"weeks_elapsed": 5, "weeks_remaining": 45},
        "student_workload": {"current_hours_weekly": 20, "max_capacity_weekly": 30},
        "student_id": "test-sequential"
    })

    assert result["data"]["orchestration_plan"]["strategy"] == "sequential"
    assert result["data"]["orchestration_plan"]["total_gaps"] == 3

@pytest.mark.asyncio
async def test_parallel_strategy():
    """Test parallel gap-closing strategy (moderate gaps)"""
    intel = GapClosingOrchestrator()

    # P1 gaps without cascade opportunities - should use parallel
    gaps = [
        {"dimension": "programs", "gap_type": "summer_program", "description": "Few programs", "priority": "P1", "closable": True},
        {"dimension": "scholarships", "gap_type": "scholarship_applications", "description": "Few scholarships", "priority": "P1", "closable": True}
    ]

    result = await intel.execute({
        "gaps": gaps,
        "deviations": [],
        "current_progress": {},
        "timeline": {"weeks_elapsed": 10, "weeks_remaining": 60},
        "student_workload": {"current_hours_weekly": 15, "max_capacity_weekly": 30},  # Plenty of capacity
        "student_id": "test-parallel"
    })

    assert result["data"]["orchestration_plan"]["strategy"] == "parallel"

@pytest.mark.asyncio
async def test_agent_assignment():
    """Test that gaps are assigned to correct specialist agents"""
    intel = GapClosingOrchestrator()

    gaps = [
        {"dimension": "awards", "gap_type": "competition", "description": "Competition gap", "priority": "P1", "closable": True},
        {"dimension": "activities", "gap_type": "leadership", "description": "Leadership gap", "priority": "P1", "closable": True},
        {"dimension": "programs", "gap_type": "summer_program", "description": "Program gap", "priority": "P1", "closable": True}
    ]

    result = await intel.execute({
        "gaps": gaps,
        "deviations": [],
        "current_progress": {},
        "timeline": {"weeks_elapsed": 5, "weeks_remaining": 50},
        "student_workload": {"current_hours_weekly": 20, "max_capacity_weekly": 30},
        "student_id": "test-assignment"
    })

    assignments = result["data"]["gap_assignments"]

    # Verify correct agent assignments
    awards_gap = [a for a in assignments if "competition" in a["description"].lower()][0]
    assert awards_gap["assigned_agent"] == "awards_agent"

    ec_gap = [a for a in assignments if "leadership" in a["description"].lower()][0]
    assert ec_gap["assigned_agent"] == "ecs_agent"

    program_gap = [a for a in assignments if "program" in a["description"].lower()][0]
    assert program_gap["assigned_agent"] == "programs_agent"

@pytest.mark.asyncio
async def test_delegation_creation():
    """Test creation of agent delegation packages"""
    intel = GapClosingOrchestrator()

    gaps = [
        {"dimension": "awards", "gap_type": "competition", "description": "Gap 1", "priority": "P0", "closable": True},
        {"dimension": "awards", "gap_type": "recognition", "description": "Gap 2", "priority": "P1", "closable": True}
    ]

    result = await intel.execute({
        "gaps": gaps,
        "deviations": [],
        "current_progress": {},
        "timeline": {"weeks_elapsed": 5, "weeks_remaining": 50},
        "student_workload": {"current_hours_weekly": 20, "max_capacity_weekly": 30},
        "student_id": "test-delegation"
    })

    delegations = result["data"]["orchestration_plan"]["delegations"]

    # Should have awards_agent delegation
    assert "awards_agent" in delegations
    awards_delegation = delegations["awards_agent"]

    # Should contain both gaps
    assert len(awards_delegation["gaps"]) == 2
    # Should have priority ordering (P0 before P1)
    assert awards_delegation["priority_order"][0]["priority"] == "P0"

@pytest.mark.asyncio
async def test_workload_assessment():
    """Test workload assessment and overload detection"""
    intel = GapClosingOrchestrator()

    # Many gaps that will overload student
    gaps = [
        {"dimension": f"dimension_{i}", "gap_type": "type", "description": f"Gap {i}",
         "priority": "P1", "closable": True}
        for i in range(5)
    ]

    result = await intel.execute({
        "gaps": gaps,
        "deviations": [],
        "current_progress": {},
        "timeline": {"weeks_elapsed": 5, "weeks_remaining": 50},
        "student_workload": {"current_hours_weekly": 25, "max_capacity_weekly": 30},  # Already near capacity
        "student_id": "test-workload"
    })

    workload = result["data"]["workload_assessment"]

    # Should detect high workload
    assert workload["overload_risk"] in ["medium", "high"]
    # Should suggest adjustments
    assert len(workload["adjustments"]) > 0

@pytest.mark.asyncio
async def test_progress_tracking():
    """Test tracking of gap-closing progress"""
    intel = GapClosingOrchestrator()

    gaps = [
        {"dimension": "awards", "gap_type": "competition", "description": "Gap 1", "priority": "P0", "closable": True},
        {"dimension": "activities", "gap_type": "leadership", "description": "Gap 2", "priority": "P1", "closable": True}
    ]

    current_progress = {
        "Gap 1": {
            "status": "in_progress",
            "progress_percentage": 60,
            "weeks_active": 4,
            "blockers": []
        },
        "Gap 2": {
            "status": "in_progress",
            "progress_percentage": 5,  # Stalled
            "weeks_active": 3,
            "blockers": ["Waiting for teacher recommendation"]
        }
    }

    result = await intel.execute({
        "gaps": gaps,
        "deviations": [],
        "current_progress": current_progress,
        "timeline": {"weeks_elapsed": 10, "weeks_remaining": 50},
        "student_workload": {"current_hours_weekly": 20, "max_capacity_weekly": 30},
        "student_id": "test-progress"
    })

    progress = result["data"]["progress_tracking"]

    # Should track statuses
    assert progress["gaps_by_status"]["in_progress"] == 2
    # Should detect stalled gap
    assert len(progress["stalled_gaps"]) == 1
    # Should identify blockers
    assert "Waiting for teacher recommendation" in progress["blockers"]

@pytest.mark.asyncio
async def test_strategy_adjustments():
    """Test identification of needed strategy adjustments"""
    intel = GapClosingOrchestrator()

    gaps = [
        {"dimension": "awards", "gap_type": "competition", "description": "Gap 1", "priority": "P0", "closable": True},
        {"dimension": "activities", "gap_type": "leadership", "description": "Gap 2", "priority": "P1", "closable": True}
    ]

    # Stalled progress scenario
    current_progress = {
        "Gap 1": {"status": "in_progress", "progress_percentage": 5, "weeks_active": 4, "blockers": []},
        "Gap 2": {"status": "in_progress", "progress_percentage": 3, "weeks_active": 3, "blockers": []}
    }

    result = await intel.execute({
        "gaps": gaps,
        "deviations": [],
        "current_progress": current_progress,
        "timeline": {"weeks_elapsed": 10, "weeks_remaining": 50},
        "student_workload": {"current_hours_weekly": 20, "max_capacity_weekly": 30},
        "student_id": "test-adjustments"
    })

    adjustments = result["data"]["strategy_adjustments"]

    # Should detect low velocity and stalled gaps
    assert len(adjustments) > 0
    assert any("velocity" in adj["trigger"].lower() or "stalled" in adj["trigger"].lower() for adj in adjustments)

@pytest.mark.asyncio
async def test_merge_gaps_and_deviations():
    """Test merging of gaps from TYPE-086 and deviations from TYPE-002"""
    intel = GapClosingOrchestrator()

    gaps = [
        {"dimension": "awards", "gap_type": "competition", "description": "No competitions", "priority": "P1", "closable": True}
    ]

    deviations = [
        {"dimension": "academic", "severity": "critical", "notes": "GPA dropped to 3.0"}
    ]

    result = await intel.execute({
        "gaps": gaps,
        "deviations": deviations,
        "current_progress": {},
        "timeline": {"weeks_elapsed": 5, "weeks_remaining": 50},
        "student_workload": {"current_hours_weekly": 20, "max_capacity_weekly": 30},
        "student_id": "test-merge"
    })

    # Should have both gaps and deviations
    assert result["data"]["orchestration_plan"]["total_gaps"] == 2

    # Deviation should be converted to P0 gap
    assignments = result["data"]["gap_assignments"]
    academic_gap = [a for a in assignments if a["dimension"] == "academic"][0]
    assert academic_gap["priority"] == "P0"
