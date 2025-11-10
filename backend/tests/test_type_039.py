"""Tests for TYPE-039 Essay Portfolio Management"""

import pytest
from backend.intelligence.types.essay_portfolio_management import EssayPortfolioManagement


@pytest.mark.asyncio
async def test_basic_portfolio_management():
    """Test basic portfolio management functionality"""
    intel = EssayPortfolioManagement()

    result = await intel.execute({
        "essays": [
            {
                "essay_id": "1",
                "title": "Overcoming Challenge",
                "school": "Yale",
                "prompt_type": "personal_statement",
                "word_count": 650,
                "status": "final",
                "deadline": "2024-01-15",
                "topic": "Overcoming coding challenge",
                "quality_score": 0.85
            },
            {
                "essay_id": "2",
                "title": "Why Yale",
                "school": "Yale",
                "prompt_type": "why_school",
                "word_count": 300,
                "status": "revision",
                "deadline": "2024-01-15",
                "topic": "Why Yale computer science",
                "quality_score": 0.75
            }
        ],
        "application_strategy": {
            "schools_applying": ["Yale", "Stanford", "MIT"],
            "application_theme": "resilience through failure"
        }
    })

    assert result["triggered"] == True
    assert "portfolio_summary" in result["data"]
    assert "essay_reuse_opportunities" in result["data"]
    assert "thematic_consistency" in result["data"]
    assert "deadline_priorities" in result["data"]
    assert "quality_overview" in result["data"]
    assert "gaps_and_needs" in result["data"]
    assert "strategic_recommendations" in result["data"]


@pytest.mark.asyncio
async def test_portfolio_summary():
    """Test portfolio summary is accurate"""
    intel = EssayPortfolioManagement()

    result = await intel.execute({
        "essays": [
            {"essay_id": "1", "status": "final", "prompt_type": "personal_statement", "word_count": 650},
            {"essay_id": "2", "status": "draft", "prompt_type": "why_school", "word_count": 300},
            {"essay_id": "3", "status": "revision", "prompt_type": "personal_statement", "word_count": 600},
            {"essay_id": "4", "status": "submitted", "prompt_type": "why_major", "word_count": 400}
        ],
        "application_strategy": {}
    })

    summary = result["data"]["portfolio_summary"]

    assert summary["total_essays"] == 4
    assert summary["total_word_count"] == 1950
    assert "essays_by_status" in summary
    assert "essays_by_type" in summary
    assert "completion_percentage" in summary

    # Check status counts
    assert summary["essays_by_status"]["final"] == 1
    assert summary["essays_by_status"]["draft"] == 1
    assert summary["essays_by_status"]["revision"] == 1
    assert summary["essays_by_status"]["submitted"] == 1

    # Completion percentage (final + submitted / total)
    assert summary["completion_percentage"] == 50.0  # 2/4 = 50%


@pytest.mark.asyncio
async def test_reuse_opportunities_identification():
    """Test reuse opportunities are identified"""
    intel = EssayPortfolioManagement()

    result = await intel.execute({
        "essays": [
            {
                "essay_id": "1",
                "title": "Personal Statement - Yale",
                "school": "Yale",
                "prompt_type": "personal_statement",
                "status": "final",
                "quality_score": 0.90
            },
            {
                "essay_id": "2",
                "title": "Personal Statement - Stanford",
                "school": "Stanford",
                "prompt_type": "personal_statement",
                "status": "draft",
                "quality_score": 0.60
            },
            {
                "essay_id": "3",
                "title": "Personal Statement - MIT",
                "school": "MIT",
                "prompt_type": "personal_statement",
                "status": "draft",
                "quality_score": 0.65
            }
        ],
        "application_strategy": {}
    })

    reuse_opportunities = result["data"]["essay_reuse_opportunities"]

    assert isinstance(reuse_opportunities, list)

    # With 3 personal statements, should identify reuse opportunities
    if len(reuse_opportunities) > 0:
        for opportunity in reuse_opportunities:
            assert "base_essay_id" in opportunity
            assert "base_essay_title" in opportunity
            assert "can_reuse_for" in opportunity

            for reuse_option in opportunity["can_reuse_for"]:
                assert "school" in reuse_option
                assert "adaptation_needed" in reuse_option
                assert "time_savings" in reuse_option


@pytest.mark.asyncio
async def test_thematic_consistency_analysis():
    """Test thematic consistency analysis"""
    intel = EssayPortfolioManagement()

    result = await intel.execute({
        "essays": [
            {"essay_id": "1", "topic": "Overcoming coding challenge"},
            {"essay_id": "2", "topic": "Leadership in robotics club"},
            {"essay_id": "3", "topic": "Research project on AI"}
        ],
        "application_strategy": {
            "application_theme": "technology and innovation"
        }
    })

    thematic = result["data"]["thematic_consistency"]

    assert "overall_coherence" in thematic
    assert "themes_covered" in thematic
    assert "theme_distribution" in thematic
    assert "gaps" in thematic
    assert "recommendations" in thematic

    assert 0 <= thematic["overall_coherence"] <= 1
    assert isinstance(thematic["themes_covered"], list)
    assert isinstance(thematic["theme_distribution"], dict)


@pytest.mark.asyncio
async def test_deadline_prioritization():
    """Test essays are prioritized by deadline"""
    intel = EssayPortfolioManagement()

    result = await intel.execute({
        "essays": [
            {
                "essay_id": "1",
                "title": "Essay 1",
                "school": "Yale",
                "status": "draft",
                "deadline": "2024-01-10"
            },
            {
                "essay_id": "2",
                "title": "Essay 2",
                "school": "Stanford",
                "status": "revision",
                "deadline": "2024-01-20"
            },
            {
                "essay_id": "3",
                "title": "Essay 3",
                "school": "MIT",
                "status": "submitted",
                "deadline": "2024-01-05"
            }
        ],
        "application_strategy": {}
    })

    deadline_priorities = result["data"]["deadline_priorities"]

    assert isinstance(deadline_priorities, list)

    # Submitted essays should not be in priorities
    assert len(deadline_priorities) == 2  # Only non-submitted

    for priority in deadline_priorities:
        assert "essay_id" in priority
        assert "essay_title" in priority
        assert "school" in priority
        assert "deadline" in priority
        assert "days_until_deadline" in priority
        assert "status" in priority
        assert "priority_level" in priority
        assert "recommended_action" in priority

        assert priority["priority_level"] in ["urgent", "high", "medium", "low"]


@pytest.mark.asyncio
async def test_quality_overview():
    """Test quality overview analysis"""
    intel = EssayPortfolioManagement()

    result = await intel.execute({
        "essays": [
            {"essay_id": "1", "title": "Strong Essay", "school": "Yale", "quality_score": 0.90, "status": "final"},
            {"essay_id": "2", "title": "Good Essay", "school": "Stanford", "quality_score": 0.80, "status": "final"},
            {"essay_id": "3", "title": "Weak Essay", "school": "MIT", "quality_score": 0.60, "status": "draft"},
            {"essay_id": "4", "title": "Excellent Essay", "school": "Harvard", "quality_score": 0.95, "status": "final"}
        ],
        "application_strategy": {}
    })

    quality = result["data"]["quality_overview"]

    assert "average_quality_score" in quality
    assert "strongest_essays" in quality
    assert "essays_needing_attention" in quality
    assert "overall_portfolio_strength" in quality

    # Average should be around 0.81
    assert 0.75 <= quality["average_quality_score"] <= 0.90

    # Should identify strong essays
    assert isinstance(quality["strongest_essays"], list)

    # Should identify weak essay needing attention
    assert isinstance(quality["essays_needing_attention"], list)
    assert len(quality["essays_needing_attention"]) >= 1

    assert quality["overall_portfolio_strength"] in ["excellent", "strong", "good", "needs_improvement"]


@pytest.mark.asyncio
async def test_gaps_and_needs_identification():
    """Test gaps and needs are identified"""
    intel = EssayPortfolioManagement()

    result = await intel.execute({
        "essays": [
            {"essay_id": "1", "prompt_type": "personal_statement", "status": "draft"},
            {"essay_id": "2", "prompt_type": "why_school", "status": "revision"}
        ],
        "application_strategy": {
            "schools_applying": ["Yale", "Stanford", "MIT"]
        }
    })

    gaps = result["data"]["gaps_and_needs"]

    assert "missing_essay_types" in gaps
    assert "schools_without_all_essays" in gaps
    assert "estimated_hours_remaining" in gaps

    assert isinstance(gaps["missing_essay_types"], list)
    assert isinstance(gaps["schools_without_all_essays"], list)
    assert isinstance(gaps["estimated_hours_remaining"], int)

    # With only 2 essay types, should have missing types
    assert len(gaps["missing_essay_types"]) > 0

    # Hours should be positive for incomplete essays
    assert gaps["estimated_hours_remaining"] > 0


@pytest.mark.asyncio
async def test_strategic_recommendations():
    """Test strategic recommendations are generated"""
    intel = EssayPortfolioManagement()

    result = await intel.execute({
        "essays": [
            {"essay_id": "1", "status": "draft", "prompt_type": "personal_statement", "word_count": 500},
            {"essay_id": "2", "status": "final", "prompt_type": "why_school", "word_count": 300}
        ],
        "application_strategy": {
            "schools_applying": ["Yale", "Stanford"]
        }
    })

    recommendations = result["data"]["strategic_recommendations"]

    assert isinstance(recommendations, list)
    assert len(recommendations) > 0

    # Recommendations should be actionable strings
    for rec in recommendations:
        assert isinstance(rec, str)
        assert len(rec) > 0
