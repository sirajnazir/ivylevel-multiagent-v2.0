"""Tests for TYPE-086 Gap Priority Analyzer"""

import pytest
from backend.intelligence.types.gap_priority_analyzer import GapPriorityAnalyzer

@pytest.mark.asyncio
async def test_no_gaps():
    """Test with no gaps"""
    intel = GapPriorityAnalyzer()

    result = await intel.execute({
        "gaps": [],
        "student_context": {"grade": 11, "target_tier": "t20"},
        "current_profile": {"gpa": 3.9, "test_score": 1500, "activities": 5},
        "target_tier": "t20",
        "student_id": "test-no-gaps"
    })

    assert result["triggered"] == True
    assert result["data"]["total_gaps"] == 0
    assert len(result["data"]["prioritized_gaps"]) == 0
    assert len(result["data"]["p0_gaps"]) == 0

@pytest.mark.asyncio
async def test_critical_gap_prioritization():
    """Test critical gap gets P0 priority"""
    intel = GapPriorityAnalyzer()

    gaps = [
        {
            "dimension": "academic",
            "gap_type": "gpa_improvement",
            "severity": "critical",
            "current": 3.2,
            "target": 3.8,
            "gap": 0.6,
            "description": "GPA gap: 3.2 → 3.8"
        }
    ]

    result = await intel.execute({
        "gaps": gaps,
        "student_context": {"grade": 11, "target_tier": "ivy"},
        "current_profile": {"gpa": 3.2, "test_score": 1400, "activities": 3},
        "target_tier": "ivy",
        "student_id": "test-critical"
    })

    data = result["data"]
    prioritized = data["prioritized_gaps"][0]

    # Should be P0 (critical)
    assert prioritized["priority"] == "P0"
    assert prioritized["closable"] == True  # 11th grade has 12 months, needs 6
    assert prioritized["impact"] > 0.7  # High impact for ivy tier
    assert len(data["p0_gaps"]) == 1

@pytest.mark.asyncio
async def test_unclosable_gap_detection():
    """Test gap that cannot be closed due to insufficient time"""
    intel = GapPriorityAnalyzer()

    gaps = [
        {
            "dimension": "activities",
            "gap_type": "activity_depth",
            "severity": "high",
            "current": 2,
            "target": 5,
            "gap": 3,
            "description": "Activity depth gap"
        }
    ]

    # Senior (12th grade) has only 3 months, but activity_depth needs 12 months
    result = await intel.execute({
        "gaps": gaps,
        "student_context": {"grade": 12, "target_tier": "t20"},
        "current_profile": {"gpa": 3.8, "test_score": 1450, "activities": 2},
        "target_tier": "t20",
        "student_id": "test-unclosable"
    })

    data = result["data"]
    prioritized = data["prioritized_gaps"][0]

    # Should be UNCLOSABLE
    assert prioritized["priority"] == "UNCLOSABLE"
    assert prioritized["closable"] == False
    assert prioritized["time_required_months"] == 12
    assert data["months_remaining"] == 3
    assert len(data["unclosable_gaps"]) == 1

@pytest.mark.asyncio
async def test_quick_wins_identification():
    """Test identification of quick win gaps (< 3 months)"""
    intel = GapPriorityAnalyzer()

    gaps = [
        {
            "dimension": "academic",
            "gap_type": "test_score",
            "severity": "medium",
            "current": 1400,
            "target": 1450,
            "gap": 50,
            "description": "SAT gap"
        },
        {
            "dimension": "academic",
            "gap_type": "gpa_improvement",
            "severity": "high",
            "current": 3.5,
            "target": 3.8,
            "gap": 0.3,
            "description": "GPA gap"
        }
    ]

    result = await intel.execute({
        "gaps": gaps,
        "student_context": {"grade": 11, "target_tier": "t20"},
        "current_profile": {"gpa": 3.5, "test_score": 1400, "activities": 4},
        "target_tier": "t20",
        "student_id": "test-quick-wins"
    })

    data = result["data"]
    quick_wins = data["quick_wins"]

    # Test score (3 months) should be a quick win
    # GPA (6 months) should NOT be a quick win
    assert len(quick_wins) == 1
    assert quick_wins[0]["gap_type"] == "test_score"
    assert quick_wins[0]["time_required_months"] == 3

@pytest.mark.asyncio
async def test_action_timeline_generation():
    """Test month-by-month action timeline generation"""
    intel = GapPriorityAnalyzer()

    gaps = [
        {
            "dimension": "academic",
            "gap_type": "gpa_improvement",
            "severity": "critical",
            "current": 3.3,
            "target": 3.8,
            "gap": 0.5,
            "description": "GPA gap: 3.3 → 3.8"
        },
        {
            "dimension": "academic",
            "gap_type": "test_score",
            "severity": "high",
            "current": 1350,
            "target": 1450,
            "gap": 100,
            "description": "SAT gap: 1350 → 1450"
        }
    ]

    result = await intel.execute({
        "gaps": gaps,
        "student_context": {"grade": 11, "target_tier": "ivy"},
        "current_profile": {"gpa": 3.3, "test_score": 1350, "activities": 3},
        "target_tier": "ivy",
        "student_id": "test-timeline"
    })

    data = result["data"]
    timeline = data["action_timeline"]

    # Should have timeline entries
    assert len(timeline) > 0
    # Should have Month 1, Month 2, etc.
    assert any("Month" in key for key in timeline.keys())
    # Each month should have actions
    for month_key, actions in timeline.items():
        assert isinstance(actions, list)

@pytest.mark.asyncio
async def test_priority_scoring():
    """Test priority score calculation (impact + urgency + blocking)"""
    intel = GapPriorityAnalyzer()

    gaps = [
        {
            "dimension": "activities",
            "gap_type": "activity_depth",
            "severity": "medium",
            "current": 3,
            "target": 5,
            "gap": 2,
            "description": "Activity depth gap"
        },
        {
            "dimension": "academic",
            "gap_type": "gpa_improvement",
            "severity": "critical",
            "current": 3.2,
            "target": 3.8,
            "gap": 0.6,
            "description": "Critical GPA gap"
        }
    ]

    result = await intel.execute({
        "gaps": gaps,
        "student_context": {"grade": 11, "target_tier": "ivy"},
        "current_profile": {"gpa": 3.2, "test_score": 1450, "activities": 3},
        "target_tier": "ivy",
        "student_id": "test-scoring"
    })

    data = result["data"]
    prioritized = data["prioritized_gaps"]

    # Critical GPA gap should score higher than activity gap
    gpa_gap = [g for g in prioritized if g["gap_type"] == "gpa_improvement"][0]
    activity_gap = [g for g in prioritized if g["gap_type"] == "activity_depth"][0]

    # Critical GPA gap should have higher priority score
    assert gpa_gap["priority_score"] > activity_gap["priority_score"]
    # GPA gap should be P0 (critical + high impact)
    assert gpa_gap["priority"] == "P0"
    # Activity gap should be P1 or P2 (lower priority)
    assert activity_gap["priority"] in ["P1", "P2"]

@pytest.mark.asyncio
async def test_blocking_gap_detection():
    """Test detection of blocking gaps (gaps that prevent other progress)"""
    intel = GapPriorityAnalyzer()

    gaps = [
        {
            "dimension": "academic",
            "gap_type": "gpa_improvement",
            "severity": "critical",
            "current": 3.0,
            "target": 3.8,
            "gap": 0.8,
            "description": "Low GPA blocks everything"
        },
        {
            "dimension": "activities",
            "gap_type": "leadership_role",
            "severity": "medium",
            "current": 0,
            "target": 2,
            "gap": 2,
            "description": "No leadership roles"
        }
    ]

    result = await intel.execute({
        "gaps": gaps,
        "student_context": {"grade": 10, "target_tier": "ivy"},
        "current_profile": {"gpa": 3.0, "test_score": 1400, "activities": 3},
        "target_tier": "ivy",
        "student_id": "test-blocking"
    })

    data = result["data"]
    blocking_gaps = data["blocking_gaps"]

    # Low GPA (< 3.5) should be detected as blocking
    assert len(blocking_gaps) >= 1
    blocking_gpa = [g for g in blocking_gaps if g["gap_type"] == "gpa_improvement"]
    assert len(blocking_gpa) == 1
    assert blocking_gpa[0]["is_blocking"] == True
    # Blocking gaps should get P0 priority
    assert blocking_gpa[0]["priority"] == "P0"
