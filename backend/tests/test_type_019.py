"""Tests for TYPE-019 EC Narrative Development"""

import pytest
from backend.intelligence.types.ec_narrative_development import ECNarrativeDevelopment


@pytest.mark.asyncio
async def test_basic_narrative_development():
    """Test basic narrative development"""
    intel = ECNarrativeDevelopment()

    result = await intel.execute({
        "ec_activity": {
            "name": "Robotics Club",
            "role": "Captain",
            "category": "stem_competitions",
            "time_commitment_hours": 10,
            "duration_months": 24,
            "leadership_role": True,
            "outcomes": ["Won regional championship", "Mentored 15 team members"]
        },
        "student_background": {},
        "target_audience": "college_admissions"
    })

    assert result["triggered"] == True
    assert "core_narrative" in result["data"]
    assert "narrative_elements" in result["data"]
    assert "story_archetype" in result["data"]


@pytest.mark.asyncio
async def test_narrative_elements_extraction():
    """Test narrative elements extraction"""
    intel = ECNarrativeDevelopment()

    result = await intel.execute({
        "ec_activity": {
            "name": "Community Service Project",
            "role": "Founder",
            "time_commitment_hours": 8,
            "duration_months": 30,
            "challenges_overcome": ["Limited funding", "Volunteer recruitment"],
            "outcomes": ["Served 500 families", "Raised $10,000"],
            "skills_developed": ["project management", "fundraising", "team building"],
            "people_impacted": 500,
            "leadership_role": True,
            "team_size_led": 20
        },
        "student_background": {},
        "target_audience": "college_admissions"
    })

    elements = result["data"]["narrative_elements"]
    assert "challenge" in elements
    assert "action" in elements
    assert "impact" in elements
    assert "growth" in elements
    assert "leadership" in elements


@pytest.mark.asyncio
async def test_archetype_identification():
    """Test story archetype identification"""
    intel = ECNarrativeDevelopment()

    # Leader archetype
    result_leader = await intel.execute({
        "ec_activity": {
            "name": "Student Government",
            "role": "President",
            "leadership_role": True,
            "team_size_led": 30,
            "leadership_outcomes": ["Organized 5 major events"],
            "duration_months": 12
        },
        "student_background": {},
        "target_audience": "college_admissions"
    })
    assert result_leader["data"]["story_archetype"] in ["leader", "overcomer", "contributor"]

    # Innovator archetype
    result_innovator = await intel.execute({
        "ec_activity": {
            "name": "Tech Startup",
            "role": "Founder",
            "founded_organization": True,
            "novel_approach": True,
            "innovations": ["Created new app"],
            "duration_months": 18
        },
        "student_background": {},
        "target_audience": "college_admissions"
    })
    assert result_innovator["data"]["story_archetype"] in ["innovator", "leader"]


@pytest.mark.asyncio
async def test_hooks_creation():
    """Test compelling hooks creation"""
    intel = ECNarrativeDevelopment()

    result = await intel.execute({
        "ec_activity": {
            "name": "Research Project",
            "role": "Lead Researcher",
            "people_impacted": 1000,
            "awards": ["National Science Fair Winner"],
            "founded_organization": False,
            "leadership_role": True,
            "team_size_led": 5,
            "duration_months": 24
        },
        "student_background": {},
        "target_audience": "college_admissions"
    })

    hooks = result["data"]["hooks"]
    assert isinstance(hooks, list)
    assert len(hooks) > 0
    # Should have impact or achievement hook
    assert any("1000" in hook or "Winner" in hook for hook in hooks)


@pytest.mark.asyncio
async def test_quantified_impact():
    """Test impact quantification"""
    intel = ECNarrativeDevelopment()

    result = await intel.execute({
        "ec_activity": {
            "name": "Volunteer Program",
            "role": "Coordinator",
            "people_impacted": 500,
            "duration_months": 24,
            "time_commitment_hours": 6,
            "team_size_led": 15,
            "awards": ["Community Service Award", "Youth Leadership Award"],
            "outcomes": ["Served 500 families", "Distributed 1000 meals"]
        },
        "student_background": {},
        "target_audience": "college_admissions"
    })

    impact = result["data"]["quantified_impact"]
    assert impact["people_reached"] == 500
    assert impact["years_committed"] == 2.0
    assert impact["awards_won"] == 2
    assert len(impact["quantified_outcomes"]) > 0


@pytest.mark.asyncio
async def test_unique_angles():
    """Test unique angle identification"""
    intel = ECNarrativeDevelopment()

    result = await intel.execute({
        "ec_activity": {
            "name": "Rural Education Initiative",
            "role": "Founder",
            "founded_organization": True,
            "duration_months": 36,
            "challenges_overcome": ["Limited resources", "Geographic isolation"]
        },
        "student_background": {
            "first_generation": True,
            "rural": True
        },
        "target_audience": "college_admissions"
    })

    angles = result["data"]["unique_angles"]
    assert isinstance(angles, list)
    assert len(angles) > 0


@pytest.mark.asyncio
async def test_narrative_variants():
    """Test narrative variant generation"""
    intel = ECNarrativeDevelopment()

    result = await intel.execute({
        "ec_activity": {
            "name": "Math Club",
            "role": "President",
            "leadership_role": True,
            "duration_months": 20,
            "outcomes": ["Led team to state championship"]
        },
        "student_background": {},
        "target_audience": "college_admissions"
    })

    variants = result["data"]["narrative_variants"]
    assert "short" in variants
    assert "medium" in variants
    assert "long" in variants
    assert "resume_bullet" in variants
    # Short version should be 150 chars or less
    assert len(variants["short"]) <= 150


@pytest.mark.asyncio
async def test_theme_extraction():
    """Test theme extraction"""
    intel = ECNarrativeDevelopment()

    result = await intel.execute({
        "ec_activity": {
            "name": "Innovation Lab",
            "role": "Founder",
            "leadership_role": True,
            "founded_organization": True,
            "people_impacted": 200,
            "duration_months": 30,
            "skills_developed": ["coding", "design thinking", "project management", "teaching"],
            "challenges_overcome": ["Funding constraints"]
        },
        "student_background": {},
        "target_audience": "college_admissions"
    })

    themes = result["data"]["themes"]
    assert isinstance(themes, list)
    assert len(themes) > 0
    # Should include relevant themes
    assert any(theme in ["Leadership and Initiative", "Innovation and Entrepreneurship", "Community Impact"] for theme in themes)


@pytest.mark.asyncio
async def test_narrative_strength():
    """Test narrative strength assessment"""
    intel = ECNarrativeDevelopment()

    # Strong narrative
    result_strong = await intel.execute({
        "ec_activity": {
            "name": "Award-Winning Project",
            "role": "Founder",
            "leadership_role": True,
            "founded_organization": True,
            "people_impacted": 1000,
            "duration_months": 36,
            "challenges_overcome": ["Major obstacle"],
            "outcomes": ["Impacted 1000+ people", "Won 3 awards"],
            "awards": ["Award 1", "Award 2", "Award 3"]
        },
        "student_background": {
            "first_generation": True
        },
        "target_audience": "college_admissions"
    })

    strength = result_strong["data"]["narrative_strength"]
    assert strength["strength_level"] in ["exceptional", "strong"]
    assert strength["strength_score"] >= 0.6


@pytest.mark.asyncio
async def test_soundbites():
    """Test soundbite creation"""
    intel = ECNarrativeDevelopment()

    result = await intel.execute({
        "ec_activity": {
            "name": "Community Program",
            "role": "Director",
            "people_impacted": 750,
            "duration_months": 30,
            "time_commitment_hours": 10,
            "outcomes": ["Served 750 families"]
        },
        "student_background": {},
        "target_audience": "college_admissions"
    })

    soundbites = result["data"]["soundbites"]
    assert isinstance(soundbites, list)
    assert len(soundbites) > 0
