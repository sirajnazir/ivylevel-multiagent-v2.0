"""Tests for TYPE-006 State Change Detector"""

import pytest
from backend.intelligence.types.state_change_detector import StateChangeDetector

@pytest.mark.asyncio
async def test_gpa_improvement_detection():
    """Test detection of GPA improvement"""
    intel = StateChangeDetector()

    result = await intel.execute({
        "current_state": {
            "academic": {"gpa": 3.8, "test_score_sat": 1400}
        },
        "previous_state": {
            "academic": {"gpa": 3.5, "test_score_sat": 1400}
        },
        "baseline_state": {
            "academic": {"gpa": 3.5}
        },
        "timeline": {},
        "student_id": "test"
    })

    assert result["triggered"] == True
    achievements = result["data"]["achievements"]
    assert len(achievements) > 0
    assert any("GPA improved" in c["description"] for c in achievements)

@pytest.mark.asyncio
async def test_gpa_drop_detection():
    """Test detection of GPA drop (setback)"""
    intel = StateChangeDetector()

    result = await intel.execute({
        "current_state": {
            "academic": {"gpa": 3.2}
        },
        "previous_state": {
            "academic": {"gpa": 3.7}
        },
        "baseline_state": {
            "academic": {"gpa": 3.7}
        },
        "timeline": {},
        "student_id": "test"
    })

    assert result["triggered"] == True
    setbacks = result["data"]["setbacks"]
    assert len(setbacks) > 0
    assert any("GPA dropped" in c["description"] for c in setbacks)
    # Should recommend intervention
    assert any(r["response_type"] == "intervene"
               for r in result["data"]["response_recommendations"])

@pytest.mark.asyncio
async def test_activity_dropped_detection():
    """Test detection of dropped activity"""
    intel = StateChangeDetector()

    result = await intel.execute({
        "current_state": {
            "extracurriculars": {"activities_count": 2, "hours_weekly": 10}
        },
        "previous_state": {
            "extracurriculars": {"activities_count": 3, "hours_weekly": 15}
        },
        "baseline_state": {
            "extracurriculars": {"activities_count": 3}
        },
        "timeline": {},
        "student_id": "test"
    })

    assert result["triggered"] == True
    setbacks = result["data"]["setbacks"]
    assert len(setbacks) > 0
    assert any("Dropped" in c["description"] and "activity" in c["description"]
               for c in setbacks)

@pytest.mark.asyncio
async def test_award_won_detection():
    """Test detection of new award"""
    intel = StateChangeDetector()

    result = await intel.execute({
        "current_state": {
            "awards": {"wins": 2, "applications_submitted": 5}
        },
        "previous_state": {
            "awards": {"wins": 1, "applications_submitted": 5}
        },
        "baseline_state": {
            "awards": {"wins": 0}
        },
        "timeline": {},
        "student_id": "test"
    })

    assert result["triggered"] == True
    achievements = result["data"]["achievements"]
    assert len(achievements) > 0
    assert any("award" in c["description"].lower() for c in achievements)
    # Should celebrate
    assert any(r["response_type"] == "celebrate"
               for r in result["data"]["response_recommendations"])

@pytest.mark.asyncio
async def test_deadline_missed_detection():
    """Test detection of missed deadline (critical)"""
    intel = StateChangeDetector()

    result = await intel.execute({
        "current_state": {
            "applications": {"deadlines_missed": 1}
        },
        "previous_state": {
            "applications": {"deadlines_missed": 0}
        },
        "baseline_state": {
            "applications": {"deadlines_missed": 0}
        },
        "timeline": {},
        "student_id": "test"
    })

    assert result["triggered"] == True
    setbacks = result["data"]["setbacks"]
    assert len(setbacks) > 0

    # Should be critical urgency
    deadline_change = [c for c in setbacks if "deadline" in c["description"].lower()][0]
    assert deadline_change["urgency"] == "critical"

@pytest.mark.asyncio
async def test_urgency_summary():
    """Test urgency summary with mixed changes"""
    intel = StateChangeDetector()

    result = await intel.execute({
        "current_state": {
            "academic": {"gpa": 3.2},  # Drop (high urgency)
            "awards": {"wins": 2},      # Win (low urgency)
            "applications": {"deadlines_missed": 1}  # Critical urgency
        },
        "previous_state": {
            "academic": {"gpa": 3.7},
            "awards": {"wins": 1},
            "applications": {"deadlines_missed": 0}
        },
        "baseline_state": {},
        "timeline": {},
        "student_id": "test"
    })

    urgency_summary = result["data"]["urgency_summary"]

    assert urgency_summary["critical"]["count"] > 0
    assert urgency_summary["high"]["count"] > 0
    assert urgency_summary["low"]["count"] > 0

@pytest.mark.asyncio
async def test_pattern_detection():
    """Test detection of patterns (consistent improvement)"""
    intel = StateChangeDetector()

    result = await intel.execute({
        "current_state": {
            "academic": {"gpa": 3.8},
            "extracurriculars": {"activities_count": 4, "leadership_roles": 2},
            "awards": {"wins": 2}
        },
        "previous_state": {
            "academic": {"gpa": 3.6},
            "extracurriculars": {"activities_count": 3, "leadership_roles": 1},
            "awards": {"wins": 1}
        },
        "baseline_state": {
            "academic": {"gpa": 3.5}
        },
        "timeline": {},
        "student_id": "test"
    })

    patterns = result["data"]["patterns"]
    assert len(patterns) > 0
    # Should detect consistent improvement
    assert any("improvement" in p["pattern"] or "growth" in p["pattern"]
               for p in patterns)

@pytest.mark.asyncio
async def test_no_changes():
    """Test when no significant changes detected"""
    intel = StateChangeDetector()

    result = await intel.execute({
        "current_state": {
            "academic": {"gpa": 3.7}
        },
        "previous_state": {
            "academic": {"gpa": 3.7}  # Same GPA
        },
        "baseline_state": {
            "academic": {"gpa": 3.7}
        },
        "timeline": {},
        "student_id": "test"
    })

    assert result["triggered"] == False
    assert result["data"]["total_changes"] == 0
