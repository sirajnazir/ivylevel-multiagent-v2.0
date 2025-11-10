"""Tests for TYPE-038 Essay Polish & Finalize"""

import pytest
from backend.intelligence.types.essay_polish_finalize import EssayPolishFinalize


@pytest.mark.asyncio
async def test_basic_polish_finalize():
    """Test basic polish and finalize functionality"""
    intel = EssayPolishFinalize()

    polished_essay = """
    The microscope revealed a universe I'd never imagined: paramecia gliding through water droplets, their cilia beating in perfect rhythm. I was eight years old, peering through my grandmother's old microscope in her dusty garage, and at that moment, I knew I wanted to spend my life exploring the invisible world.

    That childhood fascination evolved into serious scientific pursuit during high school. I designed an independent research project studying antibiotic resistance in local water sources, spending months learning proper lab techniques and data analysis. When I presented my findings at the regional science fair, the judges challenged every aspect of my methodology. Rather than feeling defensive, I realized this scrutiny was what I loved about science—the rigor, the demand for evidence, the constant questioning.

    Now, as I prepare for college, I see biology not just as my intended major but as a lens through which I understand the world. Every phenomenon, from my brother's allergies to climate change, becomes a question I want to investigate. My grandmother's microscope still sits on my desk, a reminder that the best discoveries begin with curiosity and the courage to look closer. At your university, I'm ready to transform that childhood wonder into meaningful research that addresses real-world problems.
    """

    result = await intel.execute({
        "final_draft": polished_essay,
        "essay_prompt": {
            "prompt_text": "Why do you want to study biology?",
            "word_limit": 650,
            "prompt_type": "supplemental"
        }
    })

    assert result["triggered"] == True
    assert "polish_score" in result["data"]
    assert "readiness_assessment" in result["data"]
    assert "final_checks" in result["data"]
    assert "submission_checklist" in result["data"]


@pytest.mark.asyncio
async def test_polish_score_calculation():
    """Test polish score is calculated correctly"""
    intel = EssayPolishFinalize()

    result = await intel.execute({
        "final_draft": "Strong opening paragraph with engaging hook.\n\nWell-developed body paragraph with specific details and smooth transitions.\n\nThoughtful conclusion that reflects on significance and looks to the future.",
        "essay_prompt": {
            "prompt_text": "Describe experience.",
            "word_limit": 100,
            "prompt_type": "supplemental"
        }
    })

    polish_score = result["data"]["polish_score"]

    # Polish score should be 0-1
    assert 0 <= polish_score <= 1


@pytest.mark.asyncio
async def test_readiness_assessment():
    """Test readiness assessment is accurate"""
    intel = EssayPolishFinalize()

    # High quality essay
    high_quality = """
    My hands shook as I stood before 200 students at the school assembly. Public speaking terrified me, but as debate club president, I had to announce our upcoming tournament. I took a deep breath, remembered why I cared, and began to speak.

    The words came easier than expected. I had practiced dozens of times, but more importantly, I believed in what I was saying. Our tournament would give students across the state a platform to discuss issues they cared about. That purpose gave me confidence.

    By the end, I wasn't reading words—I was connecting with my audience. Several students approached me afterward to sign up. That moment taught me that courage isn't the absence of fear; it's acting despite it. Now I seek opportunities that challenge me, knowing growth lives just outside my comfort zone.
    """

    result = await intel.execute({
        "final_draft": high_quality,
        "essay_prompt": {
            "prompt_text": "Describe a time you challenged yourself.",
            "word_limit": 650,
            "prompt_type": "personal_statement"
        }
    })

    readiness = result["data"]["readiness_assessment"]

    assert "is_ready" in readiness
    assert "confidence_level" in readiness
    assert "final_grade_estimate" in readiness
    assert "submission_recommendation" in readiness

    assert isinstance(readiness["is_ready"], bool)
    assert readiness["confidence_level"] in ["very_high", "high", "moderate", "low"]


@pytest.mark.asyncio
async def test_word_count_check():
    """Test word count check identifies issues"""
    intel = EssayPolishFinalize()

    # Essay way over limit
    long_essay = " ".join(["word"] * 300)  # 300 words

    result = await intel.execute({
        "final_draft": long_essay,
        "essay_prompt": {
            "prompt_text": "Essay prompt",
            "word_limit": 250,
            "prompt_type": "supplemental"
        }
    })

    wc_check = result["data"]["final_checks"]["word_count_check"]

    assert wc_check["current"] == 300
    assert wc_check["limit"] == 250
    assert wc_check["status"] == "over_limit"
    assert "Cut" in wc_check["action_needed"] or "cut" in wc_check["action_needed"]


@pytest.mark.asyncio
async def test_prompt_alignment_check():
    """Test prompt alignment is checked"""
    intel = EssayPolishFinalize()

    result = await intel.execute({
        "final_draft": "I like science. It's interesting. I want to study it.",
        "essay_prompt": {
            "prompt_text": "Describe a challenge you overcame and what you learned.",
            "word_limit": 250,
            "prompt_type": "personal_statement"
        }
    })

    prompt_check = result["data"]["final_checks"]["prompt_alignment_check"]

    assert "fully_addresses_prompt" in prompt_check
    assert "missing_elements" in prompt_check
    assert isinstance(prompt_check["fully_addresses_prompt"], bool)
    assert isinstance(prompt_check["missing_elements"], list)


@pytest.mark.asyncio
async def test_opening_closing_strength():
    """Test opening and closing strength are assessed"""
    intel = EssayPolishFinalize()

    essay_with_weak_opening = """Short.

Longer body paragraph with more development and details here.

Good conclusion with reflection and forward-looking perspective."""

    result = await intel.execute({
        "final_draft": essay_with_weak_opening,
        "essay_prompt": {
            "prompt_text": "Tell us about yourself.",
            "word_limit": 500,
            "prompt_type": "personal_statement"
        }
    })

    opening_check = result["data"]["final_checks"]["opening_strength_check"]
    closing_check = result["data"]["final_checks"]["closing_strength_check"]

    # Opening checks
    assert "score" in opening_check
    assert "assessment" in opening_check
    assert "suggestion" in opening_check
    assert 0 <= opening_check["score"] <= 1

    # Closing checks
    assert "score" in closing_check
    assert "assessment" in closing_check
    assert "suggestion" in closing_check
    assert 0 <= closing_check["score"] <= 1


@pytest.mark.asyncio
async def test_flow_and_voice_checks():
    """Test flow and voice consistency checks"""
    intel = EssayPolishFinalize()

    result = await intel.execute({
        "final_draft": "My essay. I write about myself. I like things. I do activities. The end.",
        "essay_prompt": {
            "prompt_text": "About you",
            "word_limit": 250,
            "prompt_type": "personal_statement"
        }
    })

    flow_check = result["data"]["final_checks"]["flow_check"]
    voice_check = result["data"]["final_checks"]["voice_consistency_check"]

    # Flow checks
    assert "score" in flow_check
    assert "issues" in flow_check
    assert 0 <= flow_check["score"] <= 1
    assert isinstance(flow_check["issues"], list)

    # Voice checks
    assert "score" in voice_check
    assert "issues" in voice_check
    assert 0 <= voice_check["score"] <= 1
    assert isinstance(voice_check["issues"], list)


@pytest.mark.asyncio
async def test_polish_opportunities_identification():
    """Test polish opportunities are identified"""
    intel = EssayPolishFinalize()

    essay_with_issues = "I was very really quite nervous. It was very important to me. I really just wanted to succeed."

    result = await intel.execute({
        "final_draft": essay_with_issues,
        "essay_prompt": {
            "prompt_text": "Describe experience",
            "word_limit": 250,
            "prompt_type": "supplemental"
        }
    })

    polish_opportunities = result["data"]["polish_opportunities"]

    assert isinstance(polish_opportunities, list)

    if len(polish_opportunities) > 0:
        for opportunity in polish_opportunities:
            assert "location" in opportunity
            assert "current_text" in opportunity
            assert "suggested_improvement" in opportunity
            assert "improvement_type" in opportunity


@pytest.mark.asyncio
async def test_final_proofreading():
    """Test final proofreading checks"""
    intel = EssayPolishFinalize()

    result = await intel.execute({
        "final_draft": "Essay with  double spaces and other potential issues",
        "essay_prompt": {
            "prompt_text": "Prompt",
            "word_limit": 250,
            "prompt_type": "supplemental"
        }
    })

    proofreading = result["data"]["final_proofreading"]

    assert "potential_issues" in proofreading
    assert "proofreading_checklist" in proofreading

    assert isinstance(proofreading["potential_issues"], list)
    assert isinstance(proofreading["proofreading_checklist"], list)

    # Checklist should have items
    assert len(proofreading["proofreading_checklist"]) > 0


@pytest.mark.asyncio
async def test_submission_checklist():
    """Test submission checklist is comprehensive"""
    intel = EssayPolishFinalize()

    result = await intel.execute({
        "final_draft": "Essay text here.",
        "essay_prompt": {
            "prompt_text": "Prompt",
            "word_limit": 250,
            "prompt_type": "personal_statement"
        }
    })

    checklist = result["data"]["submission_checklist"]

    assert isinstance(checklist, list)
    assert len(checklist) > 0

    # Each item should have proper structure
    for item in checklist:
        assert "item" in item
        assert "checked" in item
        assert "critical" in item
        assert isinstance(item["checked"], bool)
        assert isinstance(item["critical"], bool)

    # Should have critical items
    critical_items = [item for item in checklist if item["critical"]]
    assert len(critical_items) > 0
