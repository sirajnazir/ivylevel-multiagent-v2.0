"""Tests for TYPE-041 Application Checklist Generation"""

import pytest
from datetime import datetime, timedelta
from backend.intelligence.types.application_checklist_generation import ApplicationChecklistGeneration

@pytest.mark.asyncio
async def test_basic_checklist_generation():
    """Test basic checklist generation"""
    intel = ApplicationChecklistGeneration()
    
    current_date = datetime.now()
    deadline = current_date + timedelta(days=30)
    
    result = await intel.execute({
        "application": {
            "school_name": "MIT",
            "application_type": "RD",
            "deadline": deadline.strftime("%Y-%m-%d"),
            "essays_required": 2,
            "recommendations_required": 2,
            "requires_financial_aid": True
        },
        "student_profile": {},
        "current_date": current_date.strftime("%Y-%m-%d"),
        "student_id": "test"
    })
    
    assert result["triggered"] == True
    assert "checklist_overview" in result["data"]
    assert "all_tasks" in result["data"]
    assert len(result["data"]["all_tasks"]) > 0

@pytest.mark.asyncio
async def test_task_categories():
    """Test task categorization"""
    intel = ApplicationChecklistGeneration()
    
    result = await intel.execute({
        "application": {
            "school_name": "Stanford",
            "essays_required": 1,
            "recommendations_required": 2,
            "deadline": "2025-01-01"
        },
        "student_profile": {},
        "current_date": datetime.now().strftime("%Y-%m-%d"),
        "student_id": "test"
    })
    
    categories = result["data"]["task_categories"]
    assert "essays" in categories
    assert "recommendations" in categories

@pytest.mark.asyncio
async def test_critical_items_identification():
    """Test critical items identification"""
    intel = ApplicationChecklistGeneration()
    
    current_date = datetime.now()
    urgent_deadline = current_date + timedelta(days=5)
    
    result = await intel.execute({
        "application": {
            "school_name": "Harvard",
            "deadline": urgent_deadline.strftime("%Y-%m-%d"),
            "essays_required": 2
        },
        "student_profile": {},
        "current_date": current_date.strftime("%Y-%m-%d"),
        "student_id": "test"
    })
    
    critical_items = result["data"]["critical_items"]
    assert isinstance(critical_items, list)
