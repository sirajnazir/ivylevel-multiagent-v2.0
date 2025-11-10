"""Tests for TYPE-027 Award Recommendation Engine"""

import pytest
from backend.intelligence.types.award_recommendation_engine import AwardRecommendationEngine


@pytest.mark.asyncio
async def test_basic_recommendations():
    """Test basic recommendation generation"""
    intel = AwardRecommendationEngine()

    result = await intel.execute({
        "available_awards": [
            {"name": "Science Fair", "prestige_score": 0.75, "hours_required": 80, "category": "science"},
            {"name": "Writing Contest", "prestige_score": 0.60, "hours_required": 40, "category": "writing"},
            {"name": "Math Olympiad", "prestige_score": 0.85, "hours_required": 120, "category": "math"}
        ],
        "student_profile": {
            "current_awards": [],
            "gaps": [],
            "interests": ["science", "math"],
            "available_hours_weekly": 15,
            "target_schools": ["MIT"],
            "gpa": 3.9,
            "grade": 11
        },
        "filters": {}
    })

    assert result["triggered"] == True
    assert "recommendations" in result["data"]
    assert len(result["data"]["recommendations"]) == 3
    assert result["data"]["total_recommended"] == 3


@pytest.mark.asyncio
async def test_recommendation_scoring():
    """Test recommendation scoring system"""
    intel = AwardRecommendationEngine()

    result = await intel.execute({
        "available_awards": [
            {"name": "Perfect Fit", "prestige_score": 0.80, "hours_required": 60, "category": "science"},
            {"name": "Poor Fit", "prestige_score": 0.30, "hours_required": 200, "category": "other"}
        ],
        "student_profile": {
            "current_awards": [],
            "gaps": [{"dimension": "science", "priority": "P1"}],
            "interests": ["science"],
            "available_hours_weekly": 20,
            "target_schools": ["Stanford"],
            "gpa": 4.0,
            "grade": 11
        },
        "filters": {}
    })

    recommendations = result["data"]["recommendations"]
    assert recommendations[0]["award"]["name"] == "Perfect Fit"  # Should rank higher
    assert recommendations[0]["recommendation_score"] > recommendations[1]["recommendation_score"]
    assert "score_breakdown" in recommendations[0]


@pytest.mark.asyncio
async def test_recommendation_levels():
    """Test recommendation level categorization"""
    intel = AwardRecommendationEngine()

    result = await intel.execute({
        "available_awards": [
            {"name": "Must Apply", "prestige_score": 0.90, "hours_required": 50, "category": "science"},
            {"name": "Consider", "prestige_score": 0.55, "hours_required": 80, "category": "writing"},
            {"name": "Skip", "prestige_score": 0.20, "hours_required": 200, "category": "other"}
        ],
        "student_profile": {
            "current_awards": [],
            "gaps": [{"dimension": "science", "priority": "P1"}],
            "interests": ["science"],
            "available_hours_weekly": 20,
            "target_schools": ["Harvard"],
            "gpa": 4.0,
            "grade": 11
        },
        "filters": {}
    })

    by_level = result["data"]["recommendations_by_level"]
    assert "must_apply" in by_level or "highly_recommended" in by_level
    assert len(by_level["must_apply"]) + len(by_level["highly_recommended"]) >= 1


@pytest.mark.asyncio
async def test_filters():
    """Test award filtering"""
    intel = AwardRecommendationEngine()

    result = await intel.execute({
        "available_awards": [
            {"name": "High Prestige", "prestige_score": 0.90, "hours_required": 150, "category": "science"},
            {"name": "Quick Win", "prestige_score": 0.50, "hours_required": 40, "category": "math"},
            {"name": "Wrong Category", "prestige_score": 0.70, "hours_required": 60, "category": "writing"}
        ],
        "student_profile": {
            "current_awards": [],
            "gaps": [],
            "interests": ["science", "math"],
            "available_hours_weekly": 15,
            "target_schools": [],
            "gpa": 3.7,
            "grade": 11
        },
        "filters": {
            "min_prestige": 0.60,
            "max_hours": 100,
            "categories": ["science", "math"]
        }
    })

    recommendations = result["data"]["recommendations"]
    # Should exclude "Quick Win" (prestige too low) and "High Prestige" (hours too high)
    # Should only include awards meeting all criteria
    for rec in recommendations:
        award = rec["award"]
        assert award["prestige_score"] >= 0.60
        assert award["hours_required"] <= 100
        assert award["category"] in ["science", "math"]


@pytest.mark.asyncio
async def test_quick_wins_identification():
    """Test quick wins identification"""
    intel = AwardRecommendationEngine()

    result = await intel.execute({
        "available_awards": [
            {"name": "Quick Win", "prestige_score": 0.60, "hours_required": 50, "category": "writing"},
            {"name": "Long Shot", "prestige_score": 0.95, "hours_required": 200, "category": "science"}
        ],
        "student_profile": {
            "current_awards": [],
            "gaps": [],
            "interests": ["writing"],
            "available_hours_weekly": 15,
            "target_schools": [],
            "gpa": 3.8,
            "grade": 11
        },
        "filters": {}
    })

    quick_wins = result["data"]["quick_wins"]
    assert isinstance(quick_wins, list)
    if len(quick_wins) > 0:
        assert "hours_required" in quick_wins[0]
        assert "win_probability" in quick_wins[0]


@pytest.mark.asyncio
async def test_reach_opportunities():
    """Test reach opportunities identification"""
    intel = AwardRecommendationEngine()

    result = await intel.execute({
        "available_awards": [
            {"name": "Reach Award", "prestige_score": 0.95, "hours_required": 150, "category": "science"},
            {"name": "Safe Award", "prestige_score": 0.40, "hours_required": 40, "category": "writing"}
        ],
        "student_profile": {
            "current_awards": [],
            "gaps": [],
            "interests": ["science"],
            "available_hours_weekly": 15,
            "target_schools": ["MIT"],
            "gpa": 3.7,
            "grade": 11
        },
        "filters": {}
    })

    reach_opportunities = result["data"]["reach_opportunities"]
    assert isinstance(reach_opportunities, list)
    if len(reach_opportunities) > 0:
        assert "prestige_score" in reach_opportunities[0]
        assert reach_opportunities[0]["prestige_score"] >= 0.80


@pytest.mark.asyncio
async def test_category_breakdown():
    """Test category breakdown"""
    intel = AwardRecommendationEngine()

    result = await intel.execute({
        "available_awards": [
            {"name": "Science1", "prestige_score": 0.70, "hours_required": 80, "category": "science"},
            {"name": "Science2", "prestige_score": 0.65, "hours_required": 70, "category": "science"},
            {"name": "Math1", "prestige_score": 0.60, "hours_required": 60, "category": "math"},
            {"name": "Writing1", "prestige_score": 0.55, "hours_required": 50, "category": "writing"}
        ],
        "student_profile": {
            "current_awards": [],
            "gaps": [],
            "interests": ["science", "math"],
            "available_hours_weekly": 20,
            "target_schools": [],
            "gpa": 3.8,
            "grade": 11
        },
        "filters": {}
    })

    category_breakdown = result["data"]["category_breakdown"]
    assert isinstance(category_breakdown, dict)
    assert len(category_breakdown) > 0
    # Science should have highest count due to profile
    assert "science" in category_breakdown


@pytest.mark.asyncio
async def test_personalization_notes():
    """Test personalized notes generation"""
    intel = AwardRecommendationEngine()

    result = await intel.execute({
        "available_awards": [
            {"name": "Award1", "prestige_score": 0.70, "hours_required": 80, "category": "science"}
        ],
        "student_profile": {
            "current_awards": [],
            "gaps": [],
            "interests": ["science"],
            "available_hours_weekly": 15,
            "target_schools": ["Yale"],
            "gpa": 4.0,
            "grade": 10
        },
        "filters": {}
    })

    personalization_notes = result["data"]["personalization_notes"]
    assert isinstance(personalization_notes, list)
    assert len(personalization_notes) > 0
    # Should mention GPA or grade
    notes_text = " ".join(personalization_notes).lower()
    assert "gpa" in notes_text or "grade" in notes_text or "time" in notes_text
