"""Tests for TYPE-045 Application Portfolio Overview"""

import pytest
from datetime import datetime, timedelta
from backend.intelligence.types.application_portfolio_overview import ApplicationPortfolioOverview

@pytest.mark.asyncio
async def test_basic_portfolio_overview():
    """Test basic portfolio overview"""
    intel = ApplicationPortfolioOverview()
    
    result = await intel.execute({
        "applications": [
            {
                "school_name": "MIT",
                "school_category": "reach",
                "submission_status": "submitted",
                "application_form_status": "complete"
            },
            {
                "school_name": "UC Berkeley",
                "school_category": "target",
                "submission_status": "in_progress",
                "application_form_status": "complete"
            }
        ],
        "student_profile": {},
        "current_date": datetime.now().strftime("%Y-%m-%d"),
        "student_id": "test"
    })
    
    assert result["triggered"] == True
    assert "portfolio_summary" in result["data"]
    assert result["data"]["portfolio_summary"]["total_applications"] == 2

@pytest.mark.asyncio
async def test_school_distribution():
    """Test school distribution analysis"""
    intel = ApplicationPortfolioOverview()
    
    result = await intel.execute({
        "applications": [
            {"school_category": "safety"},
            {"school_category": "safety"},
            {"school_category": "target"},
            {"school_category": "target"},
            {"school_category": "target"},
            {"school_category": "reach"},
            {"school_category": "reach"},
            {"school_category": "dream"}
        ],
        "student_profile": {},
        "current_date": datetime.now().strftime("%Y-%m-%d"),
        "student_id": "test"
    })
    
    distribution = result["data"]["school_distribution"]
    assert distribution["distribution_counts"]["safety"] == 2
    assert distribution["distribution_counts"]["target"] == 3
    assert distribution["distribution_counts"]["reach"] == 2
    assert distribution["distribution_counts"]["dream"] == 1

@pytest.mark.asyncio
async def test_timeline_health():
    """Test timeline health assessment"""
    intel = ApplicationPortfolioOverview()
    
    current_date = datetime.now()
    
    result = await intel.execute({
        "applications": [
            {
                "school_name": "Harvard",
                "deadline": (current_date + timedelta(days=30)).strftime("%Y-%m-%d"),
                "submission_status": "in_progress"
            },
            {
                "school_name": "Yale",
                "deadline": (current_date + timedelta(days=5)).strftime("%Y-%m-%d"),
                "submission_status": "not_started"
            }
        ],
        "student_profile": {},
        "current_date": current_date.strftime("%Y-%m-%d"),
        "student_id": "test"
    })
    
    timeline_health = result["data"]["timeline_health"]
    assert "timeline_status" in timeline_health
    assert timeline_health["critical_attention_needed"] > 0
