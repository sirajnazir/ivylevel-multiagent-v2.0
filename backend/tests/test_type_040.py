"""Tests for TYPE-040 Application Timeline Management"""

import pytest
from datetime import datetime, timedelta
from backend.intelligence.types.application_timeline_management import ApplicationTimelineManagement

@pytest.mark.asyncio
async def test_basic_timeline_management():
    """Test basic timeline management"""
    intel = ApplicationTimelineManagement()
    
    current_date = datetime.now()
    deadline = current_date + timedelta(days=30)
    
    result = await intel.execute({
        "applications": [
            {
                "school_name": "Stanford",
                "application_type": "RD",
                "deadline": deadline.strftime("%Y-%m-%d"),
                "essays_required": 2,
                "current_status": "not_started"
            }
        ],
        "current_date": current_date.strftime("%Y-%m-%d"),
        "student_capacity": {"weekly_hours": 10},
        "student_id": "test"
    })
    
    assert result["triggered"] == True
    assert "timeline_overview" in result["data"]

@pytest.mark.asyncio
async def test_timeline_overview():
    """Test timeline overview"""
    intel = ApplicationTimelineManagement()
    
    result = await intel.execute({
        "applications": [
            {"application_type": "EA", "current_status": "not_started", "deadline": "2025-11-01"},
            {"application_type": "RD", "current_status": "in_progress", "deadline": "2025-01-01"}
        ],
        "current_date": datetime.now().strftime("%Y-%m-%d"),
        "student_capacity": {},
        "student_id": "test"
    })
    
    overview = result["data"]["timeline_overview"]
    assert overview["total_applications"] == 2

@pytest.mark.asyncio
async def test_prioritized_schedule():
    """Test prioritized schedule"""
    intel = ApplicationTimelineManagement()
    
    current_date = datetime.now()
    
    result = await intel.execute({
        "applications": [
            {
                "school_name": "Urgent",
                "deadline": (current_date + timedelta(days=5)).strftime("%Y-%m-%d"),
                "current_status": "not_started",
                "essays_required": 3
            }
        ],
        "current_date": current_date.strftime("%Y-%m-%d"),
        "student_capacity": {},
        "student_id": "test"
    })
    
    schedule = result["data"]["prioritized_schedule"]
    assert schedule[0]["priority_level"] in ["critical", "high"]
