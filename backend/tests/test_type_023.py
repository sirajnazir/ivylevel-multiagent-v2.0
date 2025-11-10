"""Tests for TYPE-023 Award Essay Guidance"""

import pytest
from backend.intelligence.types.award_essay_guidance import AwardEssayGuidance


@pytest.mark.asyncio
async def test_basic_essay_guidance():
    """Test basic essay guidance generation"""
    intel = AwardEssayGuidance()

    result = await intel.execute({
        "essay_prompt": "Describe a challenge you overcame and what you learned from it.",
        "word_limit": 650,
        "student_profile": {
            "achievements": ["science_fair_winner", "research_project"],
            "interests": ["biology", "research"],
            "experiences": [
                {"title": "Lab Research", "description": "Independent study"}
            ],
            "grade": 11
        },
        "award_context": {
            "name": "Science Research Award",
            "category": "science_research",
            "evaluation_criteria": ["resilience", "problem_solving", "scientific_thinking"]
        },
        "student_id": "test"
    })

    assert result["triggered"] == True
    assert "prompt_analysis" in result["data"]
    assert "essay_outline" in result["data"]
    assert "opening_hooks" in result["data"]
    assert "paragraph_guidance" in result["data"]


@pytest.mark.asyncio
async def test_prompt_analysis():
    """Test prompt type identification"""
    intel = AwardEssayGuidance()

    # Test challenge_overcome prompt
    result = await intel.execute({
        "essay_prompt": "Tell us about a significant challenge or obstacle you faced and how you addressed it.",
        "word_limit": 650,
        "student_profile": {
            "achievements": [],
            "interests": ["math"],
            "experiences": [],
            "grade": 10
        },
        "award_context": {
            "name": "Award",
            "category": "general",
            "evaluation_criteria": []
        },
        "student_id": "test"
    })

    prompt_analysis = result["data"]["prompt_analysis"]
    assert prompt_analysis["prompt_type"] == "challenge_overcome"
    assert "resilience" in prompt_analysis["evaluation_focus"]
    assert "recommended_approach" in prompt_analysis

    # Test leadership_impact prompt
    result_leadership = await intel.execute({
        "essay_prompt": "Describe a time when you demonstrated leadership and the impact you made.",
        "word_limit": 650,
        "student_profile": {
            "achievements": [],
            "interests": ["leadership"],
            "experiences": [],
            "grade": 11
        },
        "award_context": {
            "name": "Leadership Award",
            "category": "leadership",
            "evaluation_criteria": []
        },
        "student_id": "test"
    })

    prompt_analysis_leadership = result_leadership["data"]["prompt_analysis"]
    assert prompt_analysis_leadership["prompt_type"] == "leadership_impact"


@pytest.mark.asyncio
async def test_essay_outline_generation():
    """Test essay outline with word allocations"""
    intel = AwardEssayGuidance()

    result = await intel.execute({
        "essay_prompt": "What passion drives you and how have you pursued it?",
        "word_limit": 650,
        "student_profile": {
            "achievements": ["coding_project", "hackathon_winner"],
            "interests": ["computer_science", "programming"],
            "experiences": [],
            "grade": 11
        },
        "award_context": {
            "name": "STEM Award",
            "category": "technology",
            "evaluation_criteria": ["passion", "initiative"]
        },
        "student_id": "test"
    })

    outline = result["data"]["essay_outline"]
    assert outline["total_words"] == 650
    assert len(outline["sections"]) >= 4

    # Check sections have proper structure
    for section in outline["sections"]:
        assert "section" in section
        assert "word_allocation" in section
        assert "percentage" in section
        assert "purpose" in section
        assert "key_elements" in section

    # Check word allocations sum to approximately the limit
    total_allocated = sum(s["word_allocation"] for s in outline["sections"])
    assert abs(total_allocated - 650) < 50  # Allow small rounding differences


@pytest.mark.asyncio
async def test_opening_hooks():
    """Test opening hook generation"""
    intel = AwardEssayGuidance()

    result = await intel.execute({
        "essay_prompt": "Describe your most significant achievement.",
        "word_limit": 650,
        "student_profile": {
            "achievements": ["national_award", "published_research"],
            "interests": ["science"],
            "experiences": [],
            "grade": 12
        },
        "award_context": {
            "name": "Achievement Award",
            "category": "science_research",
            "evaluation_criteria": []
        },
        "student_id": "test"
    })

    hooks = result["data"]["opening_hooks"]
    assert len(hooks) >= 4

    # Check hook structure
    for hook in hooks:
        assert "hook_type" in hook
        assert "example" in hook
        assert "why_effective" in hook
        assert len(hook["example"]) > 20  # Substantive examples

    # Check for variety of hook types
    hook_types = [h["hook_type"] for h in hooks]
    assert "action" in hook_types
    assert "sensory" in hook_types


@pytest.mark.asyncio
async def test_paragraph_guidance():
    """Test paragraph-by-paragraph guidance"""
    intel = AwardEssayGuidance()

    result = await intel.execute({
        "essay_prompt": "How have you contributed to your community?",
        "word_limit": 650,
        "student_profile": {
            "achievements": ["volunteer_leader"],
            "interests": ["community_service"],
            "experiences": [
                {"title": "Food Bank Volunteer", "description": "Weekly service"}
            ],
            "grade": 11
        },
        "award_context": {
            "name": "Service Award",
            "category": "community_service",
            "evaluation_criteria": ["impact", "commitment"]
        },
        "student_id": "test"
    })

    guidance = result["data"]["paragraph_guidance"]

    # Should have guidance for multiple sections
    assert len(guidance) >= 4

    # Check each section has complete guidance
    for section_name, section_guidance in guidance.items():
        assert "word_target" in section_guidance
        assert "key_goals" in section_guidance
        assert "writing_tips" in section_guidance
        assert "what_to_avoid" in section_guidance
        assert len(section_guidance["writing_tips"]) > 0
        assert len(section_guidance["what_to_avoid"]) > 0


@pytest.mark.asyncio
async def test_essay_quality_assessment():
    """Test essay quality assessment with rubric"""
    intel = AwardEssayGuidance()

    # Sample essay with existing draft
    sample_essay = """
    The circuit board sparked, and I jerked my hand back. Three months of work, gone.
    I had been developing a low-cost water sensor for my community. When my initial
    design failed, I spent weeks redesigning the circuit. I tested five different
    configurations, each time learning from failures. Eventually, I succeeded in
    creating a sensor that costs 80% less than commercial alternatives. This project
    taught me that failure is just data—each setback revealed new insights about
    circuit design and problem-solving. Now I approach challenges differently, seeing
    obstacles as opportunities to learn rather than reasons to quit.
    """

    result = await intel.execute({
        "essay_prompt": "Describe a challenge you overcame.",
        "word_limit": 650,
        "student_profile": {
            "achievements": ["engineering_project"],
            "interests": ["engineering"],
            "experiences": [],
            "grade": 11
        },
        "award_context": {
            "name": "Engineering Award",
            "category": "engineering",
            "evaluation_criteria": []
        },
        "existing_draft": sample_essay,
        "student_id": "test"
    })

    # Should include quality assessment when draft provided
    assert "essay_quality_assessment" in result["data"]

    quality = result["data"]["essay_quality_assessment"]
    assert "overall_score" in quality
    assert "overall_level" in quality
    assert "criteria_scores" in quality

    # Check all rubric criteria assessed
    criteria = quality["criteria_scores"]
    assert "authenticity" in criteria
    assert "specificity" in criteria
    assert "impact" in criteria
    assert "insight" in criteria
    assert "craft" in criteria

    # Each criterion should have score and feedback
    for criterion_name, criterion_data in criteria.items():
        assert "score" in criterion_data
        assert "feedback" in criterion_data
        assert 0.0 <= criterion_data["score"] <= 1.0

    # Overall score should be 0-1
    assert 0.0 <= quality["overall_score"] <= 1.0

    # Overall level should be valid
    assert quality["overall_level"] in [
        "excellent", "strong", "acceptable", "weak", "needs_work"
    ]


@pytest.mark.asyncio
async def test_revision_suggestions():
    """Test revision suggestion generation"""
    intel = AwardEssayGuidance()

    # Weak essay that needs improvement
    weak_essay = """
    I have always been interested in science. Science is very important to me.
    I did a science project and it was good. I learned many things from this project.
    The project taught me to never give up. I worked hard and it paid off.
    This experience will help me in college.
    """

    result = await intel.execute({
        "essay_prompt": "Describe a significant achievement.",
        "word_limit": 650,
        "student_profile": {
            "achievements": ["science_project"],
            "interests": ["science"],
            "experiences": [],
            "grade": 10
        },
        "award_context": {
            "name": "Science Award",
            "category": "science",
            "evaluation_criteria": []
        },
        "existing_draft": weak_essay,
        "student_id": "test"
    })

    assert "revision_suggestions" in result["data"]

    suggestions = result["data"]["revision_suggestions"]
    assert len(suggestions) > 0

    # Check suggestion structure
    for suggestion in suggestions:
        assert "priority" in suggestion
        assert "category" in suggestion
        assert "suggestion" in suggestion
        assert suggestion["priority"] in ["high", "medium", "low"]

    # Should identify multiple issues with weak essay
    high_priority_count = sum(
        1 for s in suggestions if s["priority"] == "high"
    )
    assert high_priority_count > 0  # Weak essay should have high-priority issues


@pytest.mark.asyncio
async def test_example_excerpts():
    """Test example excerpt generation"""
    intel = AwardEssayGuidance()

    result = await intel.execute({
        "essay_prompt": "Tell us about a challenge you overcame.",
        "word_limit": 650,
        "student_profile": {
            "achievements": [],
            "interests": ["science"],
            "experiences": [],
            "grade": 11
        },
        "award_context": {
            "name": "Award",
            "category": "general",
            "evaluation_criteria": []
        },
        "student_id": "test"
    })

    examples = result["data"]["example_excerpts"]

    # Should have examples for different sections
    assert "strong_opening" in examples
    assert "weak_opening" in examples
    assert "strong_body" in examples
    assert "weak_body" in examples
    assert "strong_conclusion" in examples
    assert "weak_conclusion" in examples

    # Examples should be substantive
    assert len(examples["strong_opening"]) > 50
    assert len(examples["weak_opening"]) > 30
    assert len(examples["strong_body"]) > 50
    assert len(examples["weak_body"]) > 30

    # Strong examples should differ from weak examples
    assert examples["strong_opening"] != examples["weak_opening"]
    assert examples["strong_body"] != examples["weak_body"]
