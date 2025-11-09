"""Tests for TYPE-042 Application Status Tracking"""

import pytest
from datetime import datetime, timedelta
from backend.intelligence.types.application_status_tracking import ApplicationStatusTracking

@pytest.mark.asyncio
async def test_basic_status_tracking():
    """Test basic status tracking"""
    intel = ApplicationStatusTracking()
    
    result = await intel.execute({
        "applications": [
            {
                "school_name": "Yale",
                "submission_status": "submitted",
                "application_form_status": "complete",
                "essays_status": "complete",
                "test_scores_status": "complete",
                "recommendations_status": "complete",
                "transcripts_status": "complete"
            },
            {
                "school_name": "Princeton",
                "submission_status": "in_progress",
                "application_form_status": "complete",
                "essays_status": "pending"
            }
        ],
        "current_date": datetime.now().strftime("%Y-%m-%d"),
        "student_id": "test"
    })
    
    assert result["triggered"] == True
    assert "status_overview" in result["data"]
    assert result["data"]["status_overview"]["total_applications"] == 2

@pytest.mark.asyncio
async def test_materials_tracking():
    """Test materials tracking"""
    intel = ApplicationStatusTracking()
    
    result = await intel.execute({
        "applications": [
            {
                "school_name": "Columbia",
                "essays_status": "complete",
                "test_scores_status": "pending",
                "recommendations_status": "complete"
            }
        ],
        "current_date": datetime.now().strftime("%Y-%m-%d"),
        "student_id": "test"
    })
    
    materials = result["data"]["materials_tracking"]
    assert "essays" in materials
    assert materials["essays"]["complete"] == 1

@pytest.mark.asyncio
async def test_missing_items_identification():
    """Test missing items identification"""
    intel = ApplicationStatusTracking()
    
    result = await intel.execute({
        "applications": [
            {
                "school_name": "Brown",
                "application_form_status": "complete",
                "essays_status": "pending",
                "test_scores_status": "pending",
                "submission_status": "in_progress"
            }
        ],
        "current_date": datetime.now().strftime("%Y-%m-%d"),
        "student_id": "test"
    })
    
    missing_items = result["data"]["missing_items"]
    assert len(missing_items) > 0
    assert any(item["material_type"] == "Essays" for item in missing_items)
