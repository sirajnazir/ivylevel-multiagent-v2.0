"""Tests for TYPE-034 Essay Topic Selection"""

import pytest
from backend.intelligence.types.essay_topic_selection import EssayTopicSelection


@pytest.mark.asyncio
async def test_basic_topic_selection():
    """Test basic topic selection functionality"""
    intel = EssayTopicSelection()

    result = await intel.execute({
        "essay_prompt": {
            "prompt_text": "Describe a challenge you faced and how you overcame it.",
            "word_limit": 650,
            "prompt_type": "personal_statement"
        },
        "student_stories": [
            {
                "story_title": "Learning to Code After Failing CS Class",
                "story_summary": "Failed intro CS, taught myself over summer, now tutoring others",
                "category": "challenge",
                "emotional_impact": "high",
                "uniqueness": "unique",
                "details_available": True,
                "time_period": "recent"
            }
        ],
        "student_context": {
            "intended_major": "Computer Science",
            "application_theme": "resilience through failure"
        }
    })

    assert result["triggered"] == True
    assert "recommended_topics" in result["data"]
    assert "prompt_analysis" in result["data"]
    assert "topic_rankings" in result["data"]
    assert len(result["data"]["recommended_topics"]) == 1


@pytest.mark.asyncio
async def test_prompt_analysis():
    """Test prompt analysis extracts requirements correctly"""
    intel = EssayTopicSelection()

    result = await intel.execute({
        "essay_prompt": {
            "prompt_text": "Describe a challenge or obstacle you have faced. How did it affect you, and what did you learn?",
            "word_limit": 650,
            "prompt_type": "personal_statement"
        },
        "student_stories": [
            {
                "story_title": "Test Story",
                "story_summary": "Summary",
                "category": "challenge",
                "emotional_impact": "medium",
                "uniqueness": "common",
                "details_available": True,
                "time_period": "recent"
            }
        ],
        "student_context": {}
    })

    prompt_analysis = result["data"]["prompt_analysis"]
    assert "key_requirements" in prompt_analysis
    assert "implicit_questions" in prompt_analysis
    assert "success_criteria" in prompt_analysis
    assert len(prompt_analysis["key_requirements"]) > 0


@pytest.mark.asyncio
async def test_scoring_criteria():
    """Test that all 6 scoring criteria are evaluated"""
    intel = EssayTopicSelection()

    result = await intel.execute({
        "essay_prompt": {
            "prompt_text": "Tell us about a passion or interest.",
            "word_limit": 500,
            "prompt_type": "supplemental"
        },
        "student_stories": [
            {
                "story_title": "Building Robots for Competition",
                "story_summary": "Founded robotics team, competed nationally",
                "category": "passion",
                "emotional_impact": "high",
                "uniqueness": "very_unique",
                "details_available": True,
                "time_period": "high_school"
            }
        ],
        "student_context": {
            "intended_major": "Engineering"
        }
    })

    topic = result["data"]["recommended_topics"][0]
    criteria_scores = topic["criteria_scores"]

    # Check all 6 criteria are present
    assert "prompt_alignment" in criteria_scores
    assert "uniqueness" in criteria_scores
    assert "impact" in criteria_scores
    assert "authenticity" in criteria_scores
    assert "development_potential" in criteria_scores
    assert "strategic_value" in criteria_scores

    # All scores should be 0-1
    for score in criteria_scores.values():
        assert 0 <= score <= 1


@pytest.mark.asyncio
async def test_topic_rankings():
    """Test topics are properly ranked by fit"""
    intel = EssayTopicSelection()

    result = await intel.execute({
        "essay_prompt": {
            "prompt_text": "Describe an achievement you are proud of.",
            "word_limit": 650,
            "prompt_type": "personal_statement"
        },
        "student_stories": [
            {
                "story_title": "Perfect Story",
                "story_summary": "Great achievement",
                "category": "achievement",
                "emotional_impact": "high",
                "uniqueness": "very_unique",
                "details_available": True,
                "time_period": "recent"
            },
            {
                "story_title": "Mediocre Story",
                "story_summary": "Average achievement",
                "category": "achievement",
                "emotional_impact": "medium",
                "uniqueness": "common",
                "details_available": False,
                "time_period": "childhood"
            },
            {
                "story_title": "Poor Story",
                "story_summary": "Weak achievement",
                "category": "identity",
                "emotional_impact": "low",
                "uniqueness": "cliche",
                "details_available": False,
                "time_period": "childhood"
            }
        ],
        "student_context": {}
    })

    topic_rankings = result["data"]["topic_rankings"]

    # Check structure
    assert "excellent_fit" in topic_rankings
    assert "good_fit" in topic_rankings
    assert "possible_fit" in topic_rankings
    assert "not_recommended" in topic_rankings

    # Perfect story should rank high
    assert "Perfect Story" in topic_rankings["excellent_fit"] or "Perfect Story" in topic_rankings["good_fit"]

    # Poor story should rank low
    assert "Poor Story" in topic_rankings["not_recommended"] or "Poor Story" in topic_rankings["possible_fit"]


@pytest.mark.asyncio
async def test_red_flags_detection():
    """Test red flags are identified"""
    intel = EssayTopicSelection()

    result = await intel.execute({
        "essay_prompt": {
            "prompt_text": "Tell us about yourself.",
            "word_limit": 650,
            "prompt_type": "personal_statement"
        },
        "student_stories": [
            {
                "story_title": "Generic Sports Story",
                "story_summary": "Won championship",
                "category": "achievement",
                "emotional_impact": "low",
                "uniqueness": "cliche",
                "details_available": False,
                "time_period": "childhood"
            }
        ],
        "student_context": {}
    })

    red_flags = result["data"]["red_flags"]

    # Should have red flags for cliche, low impact, and insufficient detail
    assert len(red_flags) > 0

    flag_types = [flag["flag_type"] for flag in red_flags]
    assert "cliche" in flag_types


@pytest.mark.asyncio
async def test_alternative_angles():
    """Test alternative angles are suggested for moderate topics"""
    intel = EssayTopicSelection()

    result = await intel.execute({
        "essay_prompt": {
            "prompt_text": "Describe an experience that shaped you.",
            "word_limit": 650,
            "prompt_type": "personal_statement"
        },
        "student_stories": [
            {
                "story_title": "Moderate Fit Topic",
                "story_summary": "Common experience",
                "category": "growth",
                "emotional_impact": "medium",
                "uniqueness": "common",
                "details_available": True,
                "time_period": "recent"
            },
            {
                "story_title": "Good Uniqueness Low Fit",
                "story_summary": "Unique but doesn't fit prompt well",
                "category": "identity",
                "emotional_impact": "high",
                "uniqueness": "common",
                "details_available": True,
                "time_period": "recent"
            }
        ],
        "student_context": {}
    })

    alternative_angles = result["data"]["alternative_angles"]

    # Should have some alternative suggestions
    assert isinstance(alternative_angles, list)

    if len(alternative_angles) > 0:
        for alt in alternative_angles:
            assert "story_title" in alt
            assert "alternative_approach" in alt
            assert "rationale" in alt


@pytest.mark.asyncio
async def test_strategic_insights():
    """Test strategic insights are generated"""
    intel = EssayTopicSelection()

    result = await intel.execute({
        "essay_prompt": {
            "prompt_text": "Why do you want to attend this school?",
            "word_limit": 300,
            "prompt_type": "why_school",
            "school": "MIT"
        },
        "student_stories": [
            {
                "story_title": "Research Interest",
                "story_summary": "Passionate about AI research",
                "category": "passion",
                "emotional_impact": "high",
                "uniqueness": "unique",
                "details_available": True,
                "time_period": "recent"
            }
        ],
        "student_context": {
            "intended_major": "Computer Science",
            "application_theme": "research and innovation",
            "other_essays_topics": ["Leadership in robotics club"]
        }
    })

    strategic_insights = result["data"]["strategic_insights"]

    # Should have insights
    assert len(strategic_insights) > 0
    assert isinstance(strategic_insights, list)

    # For why_school prompts, should have specific guidance
    insights_text = " ".join(strategic_insights)
    assert len(insights_text) > 0
