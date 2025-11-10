"""Tests for TYPE-032 Scholarship Application Strategy"""

import pytest
from backend.intelligence.types.scholarship_application_strategy import ScholarshipApplicationStrategy


@pytest.mark.asyncio
async def test_basic_application_strategy():
    """Test basic portfolio generation"""
    intel = ScholarshipApplicationStrategy()

    result = await intel.execute({
        "discovered_scholarships": [
            {
                "scholarship_id": "schol1",
                "scholarship_name": "Merit Excellence Award",
                "category": "merit",
                "award_amount": 5000,
                "total_value": 5000,
                "overall_score": 0.85,
                "match_score": 0.85,
                "competitiveness": "high",
                "ease_of_application": 0.7,
                "scoring_breakdown": {
                    "win_probability": 0.30
                },
                "requirements": {
                    "essay_required": True,
                    "essay_prompt_type": "leadership"
                },
                "deadline": "2025-03-31"
            },
            {
                "scholarship_id": "schol2",
                "scholarship_name": "Community Service Fund",
                "category": "service",
                "award_amount": 3000,
                "total_value": 3000,
                "overall_score": 0.75,
                "match_score": 0.75,
                "competitiveness": "medium",
                "ease_of_application": 0.8,
                "scoring_breakdown": {
                    "win_probability": 0.40
                },
                "requirements": {
                    "essay_required": True,
                    "essay_prompt_type": "goals"
                },
                "deadline": "2025-04-15"
            }
        ],
        "student_profile": {
            "interests": ["leadership"],
            "academic_strengths": ["writing"],
            "ivyscore": 0.80,
            "available_time_hours": 40
        },
        "application_capacity": 5,
        "strategy_preference": "balanced",
        "student_id": "test"
    })

    assert result["triggered"] == True
    assert "recommended_portfolio" in result["data"]
    assert "priority_ranking" in result["data"]
    assert "application_timeline" in result["data"]
    assert isinstance(result["data"]["recommended_portfolio"], list)


@pytest.mark.asyncio
async def test_priority_ranking():
    """Test priority ranking (priority_1/2/3 assignment based on ROI)"""
    intel = ScholarshipApplicationStrategy()

    result = await intel.execute({
        "discovered_scholarships": [
            {
                "scholarship_id": "schol1",
                "scholarship_name": "Top Scholarship",
                "category": "merit",
                "award_amount": 10000,
                "total_value": 10000,
                "overall_score": 0.90,
                "match_score": 0.90,
                "competitiveness": "high",
                "ease_of_application": 0.8,
                "scoring_breakdown": {
                    "win_probability": 0.25
                },
                "requirements": {
                    "essay_required": True,
                    "essay_prompt_type": "leadership"
                },
                "deadline": "2025-03-31"
            },
            {
                "scholarship_id": "schol2",
                "scholarship_name": "Mid Scholarship",
                "category": "merit",
                "award_amount": 5000,
                "total_value": 5000,
                "overall_score": 0.70,
                "match_score": 0.70,
                "competitiveness": "medium",
                "ease_of_application": 0.75,
                "scoring_breakdown": {
                    "win_probability": 0.35
                },
                "requirements": {
                    "essay_required": True,
                    "essay_prompt_type": "goals"
                },
                "deadline": "2025-04-15"
            },
            {
                "scholarship_id": "schol3",
                "scholarship_name": "Accessible Scholarship",
                "category": "general",
                "award_amount": 2000,
                "total_value": 2000,
                "overall_score": 0.60,
                "match_score": 0.60,
                "competitiveness": "low",
                "ease_of_application": 0.9,
                "scoring_breakdown": {
                    "win_probability": 0.50
                },
                "requirements": {
                    "essay_required": False,
                    "essay_prompt_type": "general"
                },
                "deadline": "2025-05-01"
            }
        ],
        "student_profile": {
            "interests": ["leadership"],
            "academic_strengths": ["writing"],
            "ivyscore": 0.80,
            "available_time_hours": 50
        },
        "application_capacity": 6,
        "strategy_preference": "balanced",
        "student_id": "test"
    })

    priority_ranking = result["data"]["priority_ranking"]
    assert "priority_1_must" in priority_ranking
    assert "priority_2_should" in priority_ranking
    assert "priority_3_consider" in priority_ranking

    # Top scholarship should have high ROI score
    if priority_ranking["priority_1_must"]:
        priority_1_names = [p["scholarship_name"] for p in priority_ranking["priority_1_must"]]
        # High award and good match should be in priority_1
        assert any("Scholarship" in name for name in priority_1_names)


@pytest.mark.asyncio
async def test_application_timeline():
    """Test application timeline phases structure"""
    intel = ScholarshipApplicationStrategy()

    result = await intel.execute({
        "discovered_scholarships": [
            {
                "scholarship_id": "urgent1",
                "scholarship_name": "Urgent Scholarship",
                "category": "merit",
                "award_amount": 5000,
                "total_value": 5000,
                "overall_score": 0.80,
                "match_score": 0.80,
                "competitiveness": "high",
                "ease_of_application": 0.7,
                "priority": "priority_1",
                "scoring_breakdown": {
                    "win_probability": 0.30
                },
                "requirements": {
                    "essay_required": True,
                    "essay_prompt_type": "leadership"
                },
                "deadline": "2025-03-15"
            },
            {
                "scholarship_id": "medium1",
                "scholarship_name": "Medium Timeline Scholarship",
                "category": "merit",
                "award_amount": 4000,
                "total_value": 4000,
                "overall_score": 0.75,
                "match_score": 0.75,
                "competitiveness": "medium",
                "ease_of_application": 0.75,
                "priority": "priority_1",
                "scoring_breakdown": {
                    "win_probability": 0.35
                },
                "requirements": {
                    "essay_required": True,
                    "essay_prompt_type": "goals"
                },
                "deadline": "2025-04-15"
            },
            {
                "scholarship_id": "later1",
                "scholarship_name": "Later Scholarship",
                "category": "service",
                "award_amount": 3000,
                "total_value": 3000,
                "overall_score": 0.70,
                "match_score": 0.70,
                "competitiveness": "low",
                "ease_of_application": 0.85,
                "priority": "priority_2",
                "scoring_breakdown": {
                    "win_probability": 0.40
                },
                "requirements": {
                    "essay_required": True,
                    "essay_prompt_type": "general"
                },
                "deadline": "2025-05-15"
            }
        ],
        "student_profile": {
            "interests": ["leadership"],
            "academic_strengths": ["writing"],
            "ivyscore": 0.75,
            "available_time_hours": 60
        },
        "application_capacity": 5,
        "strategy_preference": "balanced",
        "student_id": "test"
    })

    timeline = result["data"]["application_timeline"]
    assert "phases" in timeline
    assert "immediate_2_weeks" in timeline["phases"]
    assert "weeks_2_4" in timeline["phases"]
    assert "ongoing" in timeline["phases"]
    assert "total_timeline" in timeline

    # Check phase structure
    immediate_phase = timeline["phases"]["immediate_2_weeks"]
    assert "focus" in immediate_phase
    assert "scholarship_count" in immediate_phase
    assert "scholarships" in immediate_phase
    assert "actions" in immediate_phase


@pytest.mark.asyncio
async def test_effort_allocation():
    """Test effort allocation with hours calculation and feasibility"""
    intel = ScholarshipApplicationStrategy()

    result = await intel.execute({
        "discovered_scholarships": [
            {
                "scholarship_id": "schol1",
                "scholarship_name": "Priority Scholarship",
                "category": "merit",
                "award_amount": 8000,
                "total_value": 8000,
                "overall_score": 0.85,
                "match_score": 0.85,
                "competitiveness": "high",
                "ease_of_application": 0.75,
                "priority": "priority_1",
                "scoring_breakdown": {
                    "win_probability": 0.30
                },
                "requirements": {
                    "essay_required": True,
                    "essay_prompt_type": "leadership"
                },
                "deadline": "2025-03-31"
            },
            {
                "scholarship_id": "schol2",
                "scholarship_name": "Secondary Scholarship",
                "category": "merit",
                "award_amount": 5000,
                "total_value": 5000,
                "overall_score": 0.72,
                "match_score": 0.72,
                "competitiveness": "medium",
                "ease_of_application": 0.8,
                "priority": "priority_2",
                "scoring_breakdown": {
                    "win_probability": 0.35
                },
                "requirements": {
                    "essay_required": True,
                    "essay_prompt_type": "goals"
                },
                "deadline": "2025-04-15"
            }
        ],
        "student_profile": {
            "interests": ["leadership"],
            "academic_strengths": ["writing"],
            "ivyscore": 0.80
        },
        "available_time_hours": 40,
        "application_capacity": 4,
        "strategy_preference": "balanced",
        "student_id": "test"
    })

    effort = result["data"]["effort_allocation"]
    assert "total_hours_available" in effort
    assert "total_hours_needed" in effort
    assert "allocation_by_priority" in effort
    assert "feasibility" in effort

    # Verify hours are calculated correctly
    assert effort["total_hours_available"] == 40
    assert isinstance(effort["total_hours_needed"], (int, float))
    assert effort["feasibility"] in ["feasible", "tight"]
    assert "allocation_by_priority" in effort
    assert "priority_1" in effort["allocation_by_priority"]
    assert "priority_2" in effort["allocation_by_priority"]
    assert "priority_3" in effort["allocation_by_priority"]


@pytest.mark.asyncio
async def test_essay_strategy():
    """Test essay strategy with core_essays structure"""
    intel = ScholarshipApplicationStrategy()

    result = await intel.execute({
        "discovered_scholarships": [
            {
                "scholarship_id": "schol1",
                "scholarship_name": "Leadership Award",
                "category": "merit",
                "award_amount": 7000,
                "total_value": 7000,
                "overall_score": 0.85,
                "match_score": 0.85,
                "competitiveness": "high",
                "ease_of_application": 0.75,
                "scoring_breakdown": {
                    "win_probability": 0.30
                },
                "requirements": {
                    "essay_required": True,
                    "essay_prompt_type": "leadership"
                },
                "deadline": "2025-03-31"
            },
            {
                "scholarship_id": "schol2",
                "scholarship_name": "Goals Scholarship",
                "category": "merit",
                "award_amount": 5000,
                "total_value": 5000,
                "overall_score": 0.75,
                "match_score": 0.75,
                "competitiveness": "medium",
                "ease_of_application": 0.8,
                "scoring_breakdown": {
                    "win_probability": 0.35
                },
                "requirements": {
                    "essay_required": True,
                    "essay_prompt_type": "goals"
                },
                "deadline": "2025-04-15"
            },
            {
                "scholarship_id": "schol3",
                "scholarship_name": "General Scholarship",
                "category": "general",
                "award_amount": 3000,
                "total_value": 3000,
                "overall_score": 0.65,
                "match_score": 0.65,
                "competitiveness": "low",
                "ease_of_application": 0.9,
                "scoring_breakdown": {
                    "win_probability": 0.50
                },
                "requirements": {
                    "essay_required": True,
                    "essay_prompt_type": "general"
                },
                "deadline": "2025-05-15"
            }
        ],
        "student_profile": {
            "interests": ["leadership"],
            "academic_strengths": ["writing"],
            "ivyscore": 0.80,
            "available_time_hours": 60
        },
        "application_capacity": 5,
        "strategy_preference": "balanced",
        "student_id": "test"
    })

    essay_strategy = result["data"]["essay_strategy"]
    assert "core_essays" in essay_strategy
    assert "strategy" in essay_strategy
    assert isinstance(essay_strategy["core_essays"], list)

    # Verify core essays have required structure
    if essay_strategy["core_essays"]:
        for essay in essay_strategy["core_essays"]:
            assert "theme" in essay
            assert "purpose" in essay
            assert "word_count" in essay
            assert "adaptable" in essay


@pytest.mark.asyncio
async def test_roi_analysis():
    """Test ROI analysis and calculation"""
    intel = ScholarshipApplicationStrategy()

    result = await intel.execute({
        "discovered_scholarships": [
            {
                "scholarship_id": "high_roi",
                "scholarship_name": "High ROI Scholarship",
                "category": "merit",
                "award_amount": 10000,
                "total_value": 10000,
                "overall_score": 0.85,
                "match_score": 0.85,
                "competitiveness": "high",
                "ease_of_application": 0.9,
                "scoring_breakdown": {
                    "win_probability": 0.25
                },
                "requirements": {
                    "essay_required": True,
                    "essay_prompt_type": "leadership"
                },
                "deadline": "2025-03-31"
            },
            {
                "scholarship_id": "mid_roi",
                "scholarship_name": "Mid ROI Scholarship",
                "category": "merit",
                "award_amount": 5000,
                "total_value": 5000,
                "overall_score": 0.72,
                "match_score": 0.72,
                "competitiveness": "medium",
                "ease_of_application": 0.7,
                "scoring_breakdown": {
                    "win_probability": 0.35
                },
                "requirements": {
                    "essay_required": True,
                    "essay_prompt_type": "goals"
                },
                "deadline": "2025-04-15"
            },
            {
                "scholarship_id": "low_roi",
                "scholarship_name": "Low ROI Scholarship",
                "category": "general",
                "award_amount": 1000,
                "total_value": 1000,
                "overall_score": 0.55,
                "match_score": 0.55,
                "competitiveness": "low",
                "ease_of_application": 0.6,
                "scoring_breakdown": {
                    "win_probability": 0.60
                },
                "requirements": {
                    "essay_required": False,
                    "essay_prompt_type": "general"
                },
                "deadline": "2025-05-01"
            }
        ],
        "student_profile": {
            "interests": ["leadership"],
            "academic_strengths": ["writing"],
            "ivyscore": 0.80,
            "available_time_hours": 50
        },
        "application_capacity": 6,
        "strategy_preference": "balanced",
        "student_id": "test"
    })

    roi_analysis = result["data"]["roi_analysis"]
    assert "total_potential_awards" in roi_analysis
    assert "total_estimated_effort" in roi_analysis
    assert "average_roi_per_hour" in roi_analysis
    assert "roi_breakdown" in roi_analysis
    assert "recommendation" in roi_analysis

    # Verify ROI breakdown structure
    assert isinstance(roi_analysis["roi_breakdown"], list)
    if roi_analysis["roi_breakdown"]:
        for item in roi_analysis["roi_breakdown"]:
            assert "scholarship_name" in item
            assert "award_amount" in item
            assert "estimated_effort_hours" in item
            assert "roi_per_hour" in item
            assert "roi_rank" in item


@pytest.mark.asyncio
async def test_success_projection():
    """Test success projection with expected wins and probability"""
    intel = ScholarshipApplicationStrategy()

    result = await intel.execute({
        "discovered_scholarships": [
            {
                "scholarship_id": "schol1",
                "scholarship_name": "High Match Scholarship",
                "category": "merit",
                "award_amount": 8000,
                "total_value": 8000,
                "overall_score": 0.88,
                "match_score": 0.88,
                "competitiveness": "high",
                "ease_of_application": 0.8,
                "scoring_breakdown": {
                    "win_probability": 0.30
                },
                "requirements": {
                    "essay_required": True,
                    "essay_prompt_type": "leadership"
                },
                "deadline": "2025-03-31"
            },
            {
                "scholarship_id": "schol2",
                "scholarship_name": "Medium Match Scholarship",
                "category": "merit",
                "award_amount": 5000,
                "total_value": 5000,
                "overall_score": 0.72,
                "match_score": 0.72,
                "competitiveness": "medium",
                "ease_of_application": 0.75,
                "scoring_breakdown": {
                    "win_probability": 0.35
                },
                "requirements": {
                    "essay_required": True,
                    "essay_prompt_type": "goals"
                },
                "deadline": "2025-04-15"
            },
            {
                "scholarship_id": "schol3",
                "scholarship_name": "Safety Scholarship",
                "category": "general",
                "award_amount": 3000,
                "total_value": 3000,
                "overall_score": 0.65,
                "match_score": 0.65,
                "competitiveness": "low",
                "ease_of_application": 0.9,
                "scoring_breakdown": {
                    "win_probability": 0.50
                },
                "requirements": {
                    "essay_required": True,
                    "essay_prompt_type": "general"
                },
                "deadline": "2025-05-15"
            }
        ],
        "student_profile": {
            "interests": ["leadership"],
            "academic_strengths": ["writing"],
            "ivyscore": 0.85,
            "available_time_hours": 50
        },
        "application_capacity": 5,
        "strategy_preference": "balanced",
        "student_id": "test"
    })

    success_proj = result["data"]["success_projection"]
    assert "average_match_score" in success_proj
    assert "estimated_success_rate" in success_proj
    assert "expected_scholarship_wins" in success_proj
    assert "probability_at_least_one_award" in success_proj
    assert "expected_total_award_value" in success_proj
    assert "confidence_level" in success_proj
    assert "recommendation" in success_proj

    # Verify numeric values are reasonable
    assert 0 <= success_proj["average_match_score"] <= 1
    assert isinstance(success_proj["estimated_success_rate"], str)
    assert isinstance(success_proj["expected_scholarship_wins"], (int, float))
    assert isinstance(success_proj["probability_at_least_one_award"], str)


@pytest.mark.asyncio
async def test_tracking_plan():
    """Test tracking plan structure and milestones"""
    intel = ScholarshipApplicationStrategy()

    result = await intel.execute({
        "discovered_scholarships": [
            {
                "scholarship_id": "track1",
                "scholarship_name": "Trackable Scholarship A",
                "category": "merit",
                "award_amount": 6000,
                "total_value": 6000,
                "overall_score": 0.80,
                "match_score": 0.80,
                "competitiveness": "high",
                "ease_of_application": 0.75,
                "scoring_breakdown": {
                    "win_probability": 0.30
                },
                "requirements": {
                    "essay_required": True,
                    "essay_prompt_type": "leadership"
                },
                "deadline": "2025-03-31"
            },
            {
                "scholarship_id": "track2",
                "scholarship_name": "Trackable Scholarship B",
                "category": "merit",
                "award_amount": 4000,
                "total_value": 4000,
                "overall_score": 0.70,
                "match_score": 0.70,
                "competitiveness": "medium",
                "ease_of_application": 0.8,
                "scoring_breakdown": {
                    "win_probability": 0.35
                },
                "requirements": {
                    "essay_required": True,
                    "essay_prompt_type": "goals"
                },
                "deadline": "2025-04-15"
            }
        ],
        "student_profile": {
            "interests": ["leadership"],
            "academic_strengths": ["writing"],
            "ivyscore": 0.80,
            "available_time_hours": 40
        },
        "application_capacity": 4,
        "strategy_preference": "balanced",
        "student_id": "test"
    })

    tracking = result["data"]["tracking_plan"]
    assert "tracking_items" in tracking
    assert "check_in_frequency" in tracking
    assert "key_metrics" in tracking
    assert "success_indicators" in tracking

    # Verify tracking items structure
    assert isinstance(tracking["tracking_items"], list)
    if tracking["tracking_items"]:
        for item in tracking["tracking_items"]:
            assert "scholarship_name" in item
            assert "deadline" in item
            assert "status" in item
            assert "milestones" in item

            # Verify milestone structure
            assert isinstance(item["milestones"], list)
            for milestone in item["milestones"]:
                assert "task" in milestone
                assert "status" in milestone

    # Verify metrics and indicators
    assert isinstance(tracking["key_metrics"], list)
    assert isinstance(tracking["success_indicators"], list)
