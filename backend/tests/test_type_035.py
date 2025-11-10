"""Tests for TYPE-035 Essay Outline Development"""

import pytest
from backend.intelligence.types.essay_outline_development import EssayOutlineDevelopment


@pytest.mark.asyncio
async def test_basic_outline_development():
    """Test basic outline development functionality"""
    intel = EssayOutlineDevelopment()

    result = await intel.execute({
        "selected_topic": {
            "story_title": "Overcoming Coding Challenge",
            "story_summary": "Failed CS, self-taught, now tutoring",
            "category": "challenge",
            "key_moments": ["Initial failure", "Summer learning", "First success", "Teaching others"],
            "theme": "resilience through failure",
            "intended_message": "Growth through perseverance"
        },
        "essay_prompt": {
            "prompt_text": "Describe a challenge you faced.",
            "word_limit": 650,
            "prompt_type": "personal_statement"
        }
    })

    assert result["triggered"] == True
    assert "recommended_structure" in result["data"]
    assert "outline" in result["data"]
    assert "word_allocation" in result["data"]


@pytest.mark.asyncio
async def test_structure_selection():
    """Test narrative structure is selected appropriately"""
    intel = EssayOutlineDevelopment()

    # Challenge story should get chronological
    result_challenge = await intel.execute({
        "selected_topic": {
            "story_title": "Test",
            "story_summary": "Summary",
            "category": "challenge",
            "key_moments": [],
            "theme": "resilience",
            "intended_message": "Growth"
        },
        "essay_prompt": {
            "prompt_text": "Describe a challenge.",
            "word_limit": 650,
            "prompt_type": "personal_statement"
        },
        "narrative_preference": "auto"
    })

    assert result_challenge["data"]["recommended_structure"] == "chronological"

    # Identity story should get flashback
    result_identity = await intel.execute({
        "selected_topic": {
            "story_title": "Test",
            "story_summary": "Summary",
            "category": "identity",
            "key_moments": [],
            "theme": "cultural identity",
            "intended_message": "Who I am"
        },
        "essay_prompt": {
            "prompt_text": "Tell us about your background.",
            "word_limit": 650,
            "prompt_type": "personal_statement"
        },
        "narrative_preference": "auto"
    })

    assert result_identity["data"]["recommended_structure"] == "flashback"


@pytest.mark.asyncio
async def test_word_allocation():
    """Test word count is allocated appropriately"""
    intel = EssayOutlineDevelopment()

    result = await intel.execute({
        "selected_topic": {
            "story_title": "Test",
            "story_summary": "Summary",
            "category": "growth",
            "key_moments": [],
            "theme": "learning",
            "intended_message": "Development"
        },
        "essay_prompt": {
            "prompt_text": "Describe growth.",
            "word_limit": 650,
            "prompt_type": "personal_statement"
        }
    })

    word_allocation = result["data"]["word_allocation"]

    # Check all sections present
    assert "opening" in word_allocation
    assert "body" in word_allocation
    assert "conclusion" in word_allocation
    assert "total" in word_allocation

    # Total should match word limit
    assert word_allocation["total"] == 650

    # Sum should equal total
    assert word_allocation["opening"] + word_allocation["body"] + word_allocation["conclusion"] == 650

    # All allocations should be positive
    assert word_allocation["opening"] > 0
    assert word_allocation["body"] > 0
    assert word_allocation["conclusion"] > 0


@pytest.mark.asyncio
async def test_outline_structure():
    """Test outline has all required sections"""
    intel = EssayOutlineDevelopment()

    result = await intel.execute({
        "selected_topic": {
            "story_title": "Research Project",
            "story_summary": "Led independent research",
            "category": "achievement",
            "key_moments": ["Starting research", "Challenges", "Breakthrough", "Presentation"],
            "theme": "scientific discovery",
            "intended_message": "Curiosity and persistence"
        },
        "essay_prompt": {
            "prompt_text": "Describe an achievement.",
            "word_limit": 650,
            "prompt_type": "personal_statement"
        }
    })

    outline = result["data"]["outline"]

    # Opening section
    assert "opening" in outline
    assert "purpose" in outline["opening"]
    assert "word_count" in outline["opening"]
    assert "key_elements" in outline["opening"]
    assert "hook_suggestions" in outline["opening"]
    assert "guidance" in outline["opening"]

    # Body sections
    assert "body_sections" in outline
    assert len(outline["body_sections"]) > 0
    for section in outline["body_sections"]:
        assert "section_number" in section
        assert "purpose" in section
        assert "word_count" in section
        assert "key_points" in section
        assert "details_to_include" in section
        assert "guidance" in section

    # Conclusion
    assert "conclusion" in outline
    assert "purpose" in outline["conclusion"]
    assert "word_count" in outline["conclusion"]
    assert "key_elements" in outline["conclusion"]
    assert "guidance" in outline["conclusion"]


@pytest.mark.asyncio
async def test_transition_guidance():
    """Test transition guidance is provided"""
    intel = EssayOutlineDevelopment()

    result = await intel.execute({
        "selected_topic": {
            "story_title": "Test",
            "story_summary": "Summary",
            "category": "passion",
            "key_moments": [],
            "theme": "dedication",
            "intended_message": "Commitment"
        },
        "essay_prompt": {
            "prompt_text": "What are you passionate about?",
            "word_limit": 500,
            "prompt_type": "supplemental"
        }
    })

    assert "transition_guidance" in result["data"]
    transition_guidance = result["data"]["transition_guidance"]

    assert isinstance(transition_guidance, list)
    assert len(transition_guidance) > 0


@pytest.mark.asyncio
async def test_development_tips():
    """Test development tips are included"""
    intel = EssayOutlineDevelopment()

    result = await intel.execute({
        "selected_topic": {
            "story_title": "Leadership Experience",
            "story_summary": "Led team to success",
            "category": "leadership",
            "key_moments": ["Taking charge", "Facing conflict", "Team building", "Success"],
            "theme": "collaborative leadership",
            "intended_message": "Leadership is about empowering others"
        },
        "essay_prompt": {
            "prompt_text": "Describe a leadership experience.",
            "word_limit": 650,
            "prompt_type": "personal_statement"
        }
    })

    assert "development_tips" in result["data"]
    development_tips = result["data"]["development_tips"]

    assert isinstance(development_tips, list)
    assert len(development_tips) > 0

    # Should include general writing tips
    tips_text = " ".join(development_tips)
    assert len(tips_text) > 0


@pytest.mark.asyncio
async def test_timeline_suggestions():
    """Test timeline suggestions are provided"""
    intel = EssayOutlineDevelopment()

    result = await intel.execute({
        "selected_topic": {
            "story_title": "Test",
            "story_summary": "Summary",
            "category": "growth",
            "key_moments": [],
            "theme": "development",
            "intended_message": "Progress"
        },
        "essay_prompt": {
            "prompt_text": "Tell us about growth.",
            "word_limit": 650,
            "prompt_type": "personal_statement"
        }
    })

    assert "timeline_suggestions" in result["data"]
    timeline = result["data"]["timeline_suggestions"]

    assert "draft_by" in timeline
    assert "revision_cycles" in timeline
    assert "estimated_hours" in timeline

    # Verify reasonable values
    assert timeline["revision_cycles"] >= 2
    assert timeline["estimated_hours"] > 0


@pytest.mark.asyncio
async def test_custom_narrative_preference():
    """Test custom narrative preference is respected"""
    intel = EssayOutlineDevelopment()

    result = await intel.execute({
        "selected_topic": {
            "story_title": "Test",
            "story_summary": "Summary",
            "category": "challenge",
            "key_moments": [],
            "theme": "perseverance",
            "intended_message": "Never give up"
        },
        "essay_prompt": {
            "prompt_text": "Describe a challenge.",
            "word_limit": 650,
            "prompt_type": "personal_statement"
        },
        "narrative_preference": "montage"
    })

    # Should use specified preference
    assert result["data"]["recommended_structure"] == "montage"

    # Should still provide structure rationale
    assert "structure_rationale" in result["data"]
    assert len(result["data"]["structure_rationale"]) > 0
