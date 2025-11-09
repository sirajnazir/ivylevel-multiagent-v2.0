"""Tests for TYPE-044 Application Submission Verification"""

import pytest
from datetime import datetime, timedelta
from backend.intelligence.types.application_submission_verification import ApplicationSubmissionVerification

@pytest.mark.asyncio
async def test_basic_verification():
    """Test basic submission verification"""
    intel = ApplicationSubmissionVerification()
    
    result = await intel.execute({
        "application": {
            "school_name": "Cornell",
            "submission_status": "submitted",
            "submission_date": datetime.now().strftime("%Y-%m-%d"),
            "application_form_status": "complete",
            "essays_status": "complete",
            "test_scores_status": "complete",
            "recommendations_status": "complete",
            "transcripts_status": "complete"
        },
        "current_date": datetime.now().strftime("%Y-%m-%d"),
        "student_id": "test"
    })
    
    assert result["triggered"] == True
    assert "verification_level" in result["data"]
    assert "completeness_checklist" in result["data"]

@pytest.mark.asyncio
async def test_verification_levels():
    """Test 4-level verification system"""
    intel = ApplicationSubmissionVerification()
    
    # Level 1: Submitted
    result_l1 = await intel.execute({
        "application": {
            "submission_status": "submitted",
            "receipt_confirmed": False
        },
        "current_date": datetime.now().strftime("%Y-%m-%d"),
        "student_id": "test"
    })
    assert result_l1["data"]["verification_level"] == "level_1_submitted"
    
    # Level 2: Received
    result_l2 = await intel.execute({
        "application": {
            "submission_status": "submitted",
            "receipt_confirmed": True
        },
        "current_date": datetime.now().strftime("%Y-%m-%d"),
        "student_id": "test"
    })
    assert result_l2["data"]["verification_level"] == "level_2_received"
    
    # Level 3: Complete
    result_l3 = await intel.execute({
        "application": {
            "submission_status": "complete",
            "materials_verified_complete": True
        },
        "current_date": datetime.now().strftime("%Y-%m-%d"),
        "student_id": "test"
    })
    assert result_l3["data"]["verification_level"] == "level_3_complete"
    
    # Level 4: Under Review
    result_l4 = await intel.execute({
        "application": {
            "submission_status": "under_review"
        },
        "current_date": datetime.now().strftime("%Y-%m-%d"),
        "student_id": "test"
    })
    assert result_l4["data"]["verification_level"] == "level_4_under_review"

@pytest.mark.asyncio
async def test_issue_identification():
    """Test issue identification"""
    intel = ApplicationSubmissionVerification()
    
    result = await intel.execute({
        "application": {
            "school_name": "Dartmouth",
            "submission_status": "in_progress",
            "application_form_status": "complete",
            "essays_status": "pending",
            "deadline": (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d")
        },
        "current_date": datetime.now().strftime("%Y-%m-%d"),
        "student_id": "test"
    })
    
    issues = result["data"]["identified_issues"]
    assert len(issues) > 0
    assert any(issue["severity"] == "critical" for issue in issues)
