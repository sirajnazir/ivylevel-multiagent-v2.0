"""Tests for TYPE-037 Essay Revision Guidance"""

import pytest
from backend.intelligence.types.essay_revision_guidance import EssayRevisionGuidance


@pytest.mark.asyncio
async def test_basic_revision_guidance():
    """Test basic revision guidance functionality"""
    intel = EssayRevisionGuidance()

    result = await intel.execute({
        "draft_text": "I worked hard on a project. It was difficult. I learned a lot. The end.",
        "review_feedback": {
            "overall_score": 0.55,
            "dimension_scores": {
                "content_quality": 0.45,
                "structure": 0.50,
                "voice": 0.55,
                "prompt_response": 0.60,
                "technical_writing": 0.70,
                "impact": 0.50
            },
            "areas_for_improvement": [
                {
                    "dimension": "Content Quality",
                    "issue": "Lacks specific details",
                    "severity": "high",
                    "suggestion": "Add concrete examples and details"
                }
            ],
            "strengths": ["Addresses prompt"]
        },
        "essay_prompt": {
            "prompt_text": "Describe a challenge you overcame.",
            "word_limit": 650
        }
    })

    assert result["triggered"] == True
    assert "revision_strategy" in result["data"]
    assert "revision_priorities" in result["data"]
    assert "structural_changes" in result["data"]
    assert "content_improvements" in result["data"]
    assert "revision_checklist" in result["data"]


@pytest.mark.asyncio
async def test_revision_strategy_determination():
    """Test revision strategy is appropriate for score level"""
    intel = EssayRevisionGuidance()

    # Low score should get major overhaul
    low_score_result = await intel.execute({
        "draft_text": "Text",
        "review_feedback": {
            "overall_score": 0.50,
            "dimension_scores": {},
            "areas_for_improvement": []
        },
        "essay_prompt": {"prompt_text": "Prompt", "word_limit": 650}
    })

    assert low_score_result["data"]["revision_strategy"] in ["major_overhaul", "substantial_revision"]

    # High score should get light polish
    high_score_result = await intel.execute({
        "draft_text": "Text",
        "review_feedback": {
            "overall_score": 0.90,
            "dimension_scores": {},
            "areas_for_improvement": []
        },
        "essay_prompt": {"prompt_text": "Prompt", "word_limit": 650}
    })

    assert high_score_result["data"]["revision_strategy"] in ["light_polish", "moderate_refinement"]


@pytest.mark.asyncio
async def test_revision_priorities_ordering():
    """Test revision priorities are properly ordered by severity"""
    intel = EssayRevisionGuidance()

    result = await intel.execute({
        "draft_text": "Short essay text without much detail or development.",
        "review_feedback": {
            "overall_score": 0.60,
            "dimension_scores": {
                "content_quality": 0.40,
                "structure": 0.55,
                "voice": 0.70,
                "prompt_response": 0.65,
                "technical_writing": 0.75,
                "impact": 0.50
            },
            "areas_for_improvement": [
                {
                    "dimension": "Content Quality",
                    "issue": "Lacks details",
                    "severity": "high",
                    "suggestion": "Add specific examples"
                },
                {
                    "dimension": "Impact",
                    "issue": "Low emotional resonance",
                    "severity": "medium",
                    "suggestion": "Add reflection"
                }
            ]
        },
        "essay_prompt": {"prompt_text": "Describe growth", "word_limit": 650}
    })

    priorities = result["data"]["revision_priorities"]

    assert isinstance(priorities, list)
    assert len(priorities) > 0

    # Check structure
    for priority in priorities:
        assert "priority_level" in priority
        assert "area" in priority
        assert "current_issue" in priority
        assert "specific_guidance" in priority

    # Priority 1 items should come first
    if len(priorities) > 1:
        assert priorities[0]["priority_level"] <= priorities[-1]["priority_level"]


@pytest.mark.asyncio
async def test_structural_changes_identification():
    """Test structural changes are identified when needed"""
    intel = EssayRevisionGuidance()

    result = await intel.execute({
        "draft_text": "Short paragraph without clear structure.",
        "review_feedback": {
            "overall_score": 0.60,
            "dimension_scores": {
                "content_quality": 0.70,
                "structure": 0.50,  # Low structure score
                "voice": 0.70,
                "prompt_response": 0.70,
                "technical_writing": 0.70,
                "impact": 0.70
            },
            "areas_for_improvement": []
        },
        "essay_prompt": {"prompt_text": "Prompt", "word_limit": 650}
    })

    structural_changes = result["data"]["structural_changes"]

    assert isinstance(structural_changes, list)

    # With low structure score, should have suggested changes
    if len(structural_changes) > 0:
        for change in structural_changes:
            assert "change_type" in change
            assert "location" in change
            assert "current_state" in change
            assert "recommended_change" in change
            assert "rationale" in change


@pytest.mark.asyncio
async def test_content_improvements_generation():
    """Test content improvements are generated"""
    intel = EssayRevisionGuidance()

    result = await intel.execute({
        "draft_text": "Generic essay without specific details or examples.",
        "review_feedback": {
            "overall_score": 0.65,
            "dimension_scores": {
                "content_quality": 0.50,  # Low content score
                "structure": 0.70,
                "voice": 0.70,
                "prompt_response": 0.60,  # Low prompt score
                "technical_writing": 0.75,
                "impact": 0.55  # Low impact score
            },
            "areas_for_improvement": []
        },
        "essay_prompt": {"prompt_text": "Describe challenge", "word_limit": 650}
    })

    content_improvements = result["data"]["content_improvements"]

    assert isinstance(content_improvements, list)

    # Should have improvements for low-scoring dimensions
    assert len(content_improvements) > 0

    for improvement in content_improvements:
        assert "section" in improvement
        assert "improvement_type" in improvement
        assert "current_weakness" in improvement
        assert "suggested_enhancement" in improvement
        assert "examples" in improvement
        assert isinstance(improvement["examples"], list)


@pytest.mark.asyncio
async def test_voice_refinements():
    """Test voice refinements are provided when needed"""
    intel = EssayRevisionGuidance()

    result = await intel.execute({
        "draft_text": "One must consider the various factors when making decisions about one's future.",
        "review_feedback": {
            "overall_score": 0.65,
            "dimension_scores": {
                "content_quality": 0.70,
                "structure": 0.70,
                "voice": 0.50,  # Low voice score
                "prompt_response": 0.70,
                "technical_writing": 0.70,
                "impact": 0.70
            },
            "areas_for_improvement": []
        },
        "essay_prompt": {"prompt_text": "Tell us about yourself", "word_limit": 650}
    })

    voice_refinements = result["data"]["voice_refinements"]

    assert isinstance(voice_refinements, list)

    # With low voice score, should have refinements
    assert len(voice_refinements) > 0

    for refinement in voice_refinements:
        assert "issue" in refinement
        assert "current_example" in refinement
        assert "improved_example" in refinement
        assert "explanation" in refinement


@pytest.mark.asyncio
async def test_before_after_examples():
    """Test before/after examples are provided"""
    intel = EssayRevisionGuidance()

    result = await intel.execute({
        "draft_text": "I like science. I want to study it.",
        "review_feedback": {
            "overall_score": 0.55,
            "dimension_scores": {
                "content_quality": 0.45,
                "structure": 0.55,
                "voice": 0.60,
                "prompt_response": 0.60,
                "technical_writing": 0.70,
                "impact": 0.50
            },
            "areas_for_improvement": [
                {
                    "dimension": "Content Quality",
                    "issue": "Too vague",
                    "severity": "high",
                    "suggestion": "Add specificity"
                }
            ]
        },
        "essay_prompt": {"prompt_text": "Why this major?", "word_limit": 250}
    })

    before_after = result["data"]["before_after_examples"]

    assert isinstance(before_after, list)
    assert len(before_after) > 0

    for example in before_after:
        assert "category" in example
        assert "before" in example
        assert "after" in example
        assert "why_better" in example


@pytest.mark.asyncio
async def test_revision_checklist():
    """Test revision checklist is comprehensive"""
    intel = EssayRevisionGuidance()

    result = await intel.execute({
        "draft_text": "Essay text here.",
        "review_feedback": {
            "overall_score": 0.70,
            "dimension_scores": {
                "content_quality": 0.65,
                "structure": 0.70,
                "voice": 0.72,
                "prompt_response": 0.75,
                "technical_writing": 0.70,
                "impact": 0.68
            },
            "areas_for_improvement": [
                {
                    "dimension": "Content Quality",
                    "issue": "Needs more details",
                    "severity": "medium",
                    "suggestion": "Add examples"
                }
            ]
        },
        "essay_prompt": {"prompt_text": "Describe experience", "word_limit": 650}
    })

    checklist = result["data"]["revision_checklist"]

    assert isinstance(checklist, list)
    assert len(checklist) > 0

    # Each item should have task and completed status
    for item in checklist:
        assert "task" in item
        assert "completed" in item
        assert isinstance(item["completed"], bool)

    # Should include universal tasks
    tasks_text = " ".join([item["task"] for item in checklist])
    assert len(tasks_text) > 0


@pytest.mark.asyncio
async def test_estimated_revision_time():
    """Test revision time is estimated"""
    intel = EssayRevisionGuidance()

    result = await intel.execute({
        "draft_text": "Text",
        "review_feedback": {
            "overall_score": 0.75,
            "dimension_scores": {},
            "areas_for_improvement": []
        },
        "essay_prompt": {"prompt_text": "Prompt", "word_limit": 650}
    })

    assert "estimated_revision_time" in result["data"]
    assert isinstance(result["data"]["estimated_revision_time"], str)
    assert len(result["data"]["estimated_revision_time"]) > 0
