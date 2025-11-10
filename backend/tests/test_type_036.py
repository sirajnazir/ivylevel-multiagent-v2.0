"""Tests for TYPE-036 Essay Draft Review"""

import pytest
from backend.intelligence.types.essay_draft_review import EssayDraftReview


@pytest.mark.asyncio
async def test_basic_draft_review():
    """Test basic draft review functionality"""
    intel = EssayDraftReview()

    draft_text = """
    When I failed my first computer science class, I thought my dream of becoming a software engineer was over. The concepts seemed impossible to grasp, and I felt completely lost. However, that failure became the catalyst for my greatest growth.

    Over the summer, I dedicated myself to learning programming on my own. I started with basic tutorials, practiced every day, and slowly began to understand what had confused me before. I built small projects, made countless mistakes, and learned from each one. By the end of summer, I had created my first working application.

    When I retook the class in fall, everything clicked. Not only did I earn an A, but I also started tutoring other students who struggled like I had. That initial failure taught me that setbacks are opportunities for growth, and now I approach every challenge with resilience and determination.
    """

    result = await intel.execute({
        "draft_text": draft_text,
        "essay_prompt": {
            "prompt_text": "Describe a challenge you faced and how you overcame it.",
            "word_limit": 650,
            "prompt_type": "personal_statement"
        },
        "draft_number": 1
    })

    assert result["triggered"] == True
    assert "overall_score" in result["data"]
    assert "overall_grade" in result["data"]
    assert "dimension_scores" in result["data"]
    assert "strengths" in result["data"]
    assert "areas_for_improvement" in result["data"]


@pytest.mark.asyncio
async def test_dimension_scoring():
    """Test all 6 dimensions are scored"""
    intel = EssayDraftReview()

    result = await intel.execute({
        "draft_text": "I learned a lot from this experience. It was very meaningful to me and helped me grow as a person. I will use what I learned in college.",
        "essay_prompt": {
            "prompt_text": "What matters to you and why?",
            "word_limit": 250,
            "prompt_type": "supplemental"
        },
        "draft_number": 1
    })

    dimension_scores = result["data"]["dimension_scores"]

    # All 6 dimensions present
    assert "content_quality" in dimension_scores
    assert "structure" in dimension_scores
    assert "voice" in dimension_scores
    assert "prompt_response" in dimension_scores
    assert "technical_writing" in dimension_scores
    assert "impact" in dimension_scores

    # All scores 0-1
    for score in dimension_scores.values():
        assert 0 <= score <= 1


@pytest.mark.asyncio
async def test_grade_assignment():
    """Test grade is assigned based on overall score"""
    intel = EssayDraftReview()

    # Strong draft
    strong_draft = """
    I'll never forget the moment I realized I could make a difference. It was 3 AM, and I was debugging code for an app I'd built to help my grandmother manage her medications. She lived alone, often forgot her pills, and I worried about her constantly.

    The app was simple: colorful reminders, large buttons, voice confirmation. But building it taught me that technology isn't about complexity—it's about solving real problems for real people. When I gave her the tablet with my app installed, her face lit up. "Now I won't worry your mother so much," she said.

    That night changed how I think about computer science. It's not just algorithms and data structures; it's a tool for compassion. Now, whether I'm coding or volunteering, I ask myself: who does this help? My grandmother's smile taught me that the best solutions come from understanding people first, technology second.
    """

    result = await intel.execute({
        "draft_text": strong_draft,
        "essay_prompt": {
            "prompt_text": "Tell us about something that is meaningful to you and why.",
            "word_limit": 650,
            "prompt_type": "personal_statement"
        },
        "draft_number": 2
    })

    # Should get a reasonable grade
    assert result["data"]["overall_grade"] in ["A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D", "F"]
    assert 0 <= result["data"]["overall_score"] <= 1


@pytest.mark.asyncio
async def test_strengths_identification():
    """Test strengths are identified"""
    intel = EssayDraftReview()

    good_draft = """
    My hands shook as I stood before 200 students at the school assembly. Public speaking terrified me, but as president of the Debate Club, I had to announce our upcoming tournament. I took a deep breath, remembered my preparation, and began to speak.

    The words came easier than I expected. I had practiced this speech dozens of times, but more importantly, I believed in what I was saying. Our debate tournament would bring together students from across the state, giving them a platform to discuss issues they cared about. That purpose gave me confidence.

    By the end, I wasn't just reading words—I was connecting with my audience. Several students approached me afterward to sign up. That moment taught me that courage isn't the absence of fear; it's acting despite it. Now I seek out opportunities that challenge me, knowing that growth lives just outside my comfort zone.
    """

    result = await intel.execute({
        "draft_text": good_draft,
        "essay_prompt": {
            "prompt_text": "Describe a time you challenged yourself.",
            "word_limit": 650,
            "prompt_type": "personal_statement"
        },
        "draft_number": 1
    })

    strengths = result["data"]["strengths"]
    assert isinstance(strengths, list)
    assert len(strengths) > 0


@pytest.mark.asyncio
async def test_improvements_identification():
    """Test areas for improvement are identified with severity"""
    intel = EssayDraftReview()

    weak_draft = "This is my essay about a challenge. I faced a hard time but overcame it. The end."

    result = await intel.execute({
        "draft_text": weak_draft,
        "essay_prompt": {
            "prompt_text": "Describe a challenge you faced and overcame.",
            "word_limit": 650,
            "prompt_type": "personal_statement"
        },
        "draft_number": 1
    })

    improvements = result["data"]["areas_for_improvement"]

    assert isinstance(improvements, list)
    # Weak draft should have multiple improvement areas
    assert len(improvements) > 0

    # Check structure
    for improvement in improvements:
        assert "dimension" in improvement
        assert "issue" in improvement
        assert "severity" in improvement
        assert "suggestion" in improvement
        assert improvement["severity"] in ["high", "medium", "low"]


@pytest.mark.asyncio
async def test_prompt_alignment_analysis():
    """Test prompt alignment is analyzed"""
    intel = EssayDraftReview()

    result = await intel.execute({
        "draft_text": "I like science because it's interesting. I want to study biology in college. I enjoy learning about cells and DNA.",
        "essay_prompt": {
            "prompt_text": "Why do you want to study biology?",
            "word_limit": 250,
            "prompt_type": "supplemental"
        },
        "draft_number": 1
    })

    prompt_alignment = result["data"]["prompt_alignment"]

    assert "addresses_prompt" in prompt_alignment
    assert "coverage" in prompt_alignment
    assert "missing_elements" in prompt_alignment
    assert isinstance(prompt_alignment["addresses_prompt"], bool)
    assert prompt_alignment["coverage"] in ["complete", "partial", "minimal"]


@pytest.mark.asyncio
async def test_structure_analysis():
    """Test structure analysis provides detailed feedback"""
    intel = EssayDraftReview()

    multi_paragraph_draft = """The lab smelled like copper and formaldehyde, but I didn't care. Under the microscope, I could see the cells I had cultured myself—alive, dividing, beautiful.

For months, I had worked on this project, trying to understand how certain proteins affected cell growth. There were failures: contaminated cultures, incorrect procedures, late nights redoing work. But each failure taught me something.

This moment, seeing my cells thriving, made it all worthwhile. Science isn't just about success—it's about persistence, curiosity, and the thrill of discovery. That's what I want to spend my life doing."""

    result = await intel.execute({
        "draft_text": multi_paragraph_draft,
        "essay_prompt": {
            "prompt_text": "Describe your passion.",
            "word_limit": 500,
            "prompt_type": "supplemental"
        },
        "draft_number": 1
    })

    structure_analysis = result["data"]["structure_analysis"]

    assert "opening_strength" in structure_analysis
    assert "body_organization" in structure_analysis
    assert "conclusion_strength" in structure_analysis
    assert "transitions" in structure_analysis


@pytest.mark.asyncio
async def test_word_count_analysis():
    """Test word count analysis and recommendations"""
    intel = EssayDraftReview()

    # Very short draft (under limit)
    short_result = await intel.execute({
        "draft_text": "I like to code. It's fun. I want to study computer science.",
        "essay_prompt": {
            "prompt_text": "Why this major?",
            "word_limit": 250,
            "prompt_type": "supplemental"
        },
        "draft_number": 1
    })

    wc_analysis = short_result["data"]["word_count_analysis"]

    assert "current_count" in wc_analysis
    assert "target" in wc_analysis
    assert "status" in wc_analysis
    assert "recommendation" in wc_analysis

    # Should flag as under
    assert wc_analysis["status"] in ["significantly_under", "under_target"]

    # Long draft (over limit)
    long_text = " ".join(["word"] * 300)  # 300 words
    long_result = await intel.execute({
        "draft_text": long_text,
        "essay_prompt": {
            "prompt_text": "Essay prompt",
            "word_limit": 250,
            "prompt_type": "supplemental"
        },
        "draft_number": 1
    })

    assert long_result["data"]["word_count_analysis"]["status"] in ["over_limit", "slightly_over"]


@pytest.mark.asyncio
async def test_readiness_determination():
    """Test readiness level is determined appropriately"""
    intel = EssayDraftReview()

    result = await intel.execute({
        "draft_text": "Short weak draft with no detail or development. Just a placeholder.",
        "essay_prompt": {
            "prompt_text": "Tell us about yourself.",
            "word_limit": 650,
            "prompt_type": "personal_statement"
        },
        "draft_number": 1
    })

    readiness = result["data"]["readiness_level"]

    assert readiness in [
        "ready_for_polish",
        "needs_minor_revision",
        "needs_moderate_revision",
        "needs_major_revision",
        "needs_substantial_rework"
    ]

    # Weak draft should not be ready for polish
    assert readiness != "ready_for_polish"
