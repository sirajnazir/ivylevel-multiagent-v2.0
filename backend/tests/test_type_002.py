"""Tests for TYPE-002 Student State Evaluation"""

import pytest
from backend.intelligence.types.student_state_evaluation import StudentStateEvaluation

@pytest.mark.asyncio
async def test_excellent_state():
    """Test student in excellent state across all dimensions"""
    intel = StudentStateEvaluation()

    result = await intel.execute({
        "current_state": {
            "grade": 11,
            "academic": {
                "gpa": 4.0,
                "test_score_sat": 1550,
                "ap_courses": 6
            },
            "extracurriculars": {
                "activities_count": 4,
                "hours_weekly": 15,
                "leadership_roles": 2,
                "impact_score": 0.9
            },
            "awards": {
                "applications_submitted": 3,
                "wins": 2,
                "rankings": [1, 3]
            }
        },
        "expected_state": {
            "academic": {"gpa": 3.8},
            "extracurriculars": {"hours_weekly": 12},
            "awards": {"applications_submitted": 3, "wins": 1}
        },
        "gameplan": {"timeline": {"weeks_elapsed": 10}},
        "student_id": "test-excellent"
    })

    assert result["data"]["overall_state_score"] >= 0.80
    # Student is doing well overall
    assert result["data"]["dimension_scores"]["academic"]["status"] == "excellent"
    assert result["data"]["dimension_scores"]["extracurriculars"]["status"] in ["excellent", "on_track"]

@pytest.mark.asyncio
async def test_critical_deviation():
    """Test student with critical academic deviation"""
    intel = StudentStateEvaluation()

    result = await intel.execute({
        "current_state": {
            "grade": 11,
            "academic": {
                "gpa": 3.0,  # Well below expected
                "test_score_sat": 1200,
                "ap_courses": 2
            },
            "extracurriculars": {
                "activities_count": 2,
                "hours_weekly": 5,
                "leadership_roles": 0
            }
        },
        "expected_state": {
            "academic": {"gpa": 3.8},
            "extracurriculars": {"hours_weekly": 15}
        },
        "gameplan": {"timeline": {"weeks_elapsed": 20}},
        "student_id": "test-critical"
    })

    assert result["data"]["overall_state_score"] < 0.65
    assert result["data"]["re_planning_required"] == True
    assert result["data"]["re_planning_urgency"] in ["critical", "high"]
    assert len(result["data"]["deviations"]) > 0

@pytest.mark.asyncio
async def test_senior_application_progress():
    """Test senior with application progress tracking"""
    intel = StudentStateEvaluation()

    result = await intel.execute({
        "current_state": {
            "grade": 12,
            "applications": {
                "apps_submitted": 10,
                "essays_completed": 12,
                "deadlines_met": 8,
                "deadlines_total": 10
            }
        },
        "expected_state": {
            "applications": {
                "apps_submitted": 12,
                "essays_completed": 10
            }
        },
        "gameplan": {"timeline": {"weeks_elapsed": 8}},
        "student_id": "test-senior"
    })

    apps_eval = result["data"]["dimension_scores"]["applications"]
    assert apps_eval["status"] in ["excellent", "on_track"]
    assert apps_eval["components"]["deadlines"]["percentage"] == 80.0

@pytest.mark.asyncio
async def test_freshman_appropriate_evaluation():
    """Test that freshman is not evaluated on senior metrics"""
    intel = StudentStateEvaluation()

    result = await intel.execute({
        "current_state": {
            "grade": 9,
            "academic": {
                "gpa": 3.7,
                "test_score_sat": 0,  # No test yet
                "ap_courses": 1
            },
            "extracurriculars": {
                "activities_count": 3,
                "hours_weekly": 8,
                "leadership_roles": 0  # Not expected yet
            }
        },
        "expected_state": {
            "academic": {"gpa": 3.6}
        },
        "gameplan": {"timeline": {"weeks_elapsed": 5}},
        "student_id": "test-freshman"
    })

    # Applications should be N/A for freshman
    apps_eval = result["data"]["dimension_scores"]["applications"]
    assert apps_eval["status"] == "not_applicable"

    # Academic should be good even without test score
    academic_eval = result["data"]["dimension_scores"]["academic"]
    assert academic_eval["status"] in ["excellent", "on_track"]

@pytest.mark.asyncio
async def test_deviation_detection():
    """Test detection of multiple deviation types"""
    intel = StudentStateEvaluation()

    result = await intel.execute({
        "current_state": {
            "grade": 11,
            "academic": {
                "gpa": 3.5,  # Medium deviation
                "test_score_sat": 1300,
                "ap_courses": 4
            },
            "extracurriculars": {
                "activities_count": 2,  # Low deviation
                "hours_weekly": 6,  # High deviation
                "leadership_roles": 0  # High deviation
            },
            "awards": {
                "applications_submitted": 1,  # High deviation
                "wins": 0
            }
        },
        "expected_state": {
            "academic": {"gpa": 3.9},
            "extracurriculars": {"hours_weekly": 15},
            "awards": {"applications_submitted": 5}
        },
        "gameplan": {"timeline": {"weeks_elapsed": 15}},
        "student_id": "test-deviations"
    })

    deviations = result["data"]["deviations"]
    assert len(deviations) >= 2
    assert any(d["dimension"] == "extracurriculars" for d in deviations)
    assert any(d["dimension"] == "awards" for d in deviations)

@pytest.mark.asyncio
async def test_recommendations_generation():
    """Test that appropriate recommendations are generated"""
    intel = StudentStateEvaluation()

    result = await intel.execute({
        "current_state": {
            "grade": 11,
            "academic": {
                "gpa": 3.2,  # Critical
                "test_score_sat": 0,
                "ap_courses": 2
            },
            "awards": {
                "applications_submitted": 0,
                "wins": 0
            }
        },
        "expected_state": {
            "academic": {"gpa": 3.8},
            "awards": {"applications_submitted": 5}
        },
        "gameplan": {"timeline": {"weeks_elapsed": 12}},
        "student_id": "test-recommendations"
    })

    recommendations = result["data"]["recommendations"]
    assert len(recommendations) > 0
    assert any("academic" in r.lower() or "tutor" in r.lower() for r in recommendations)
    assert any("competition" in r.lower() or "award" in r.lower() for r in recommendations)
