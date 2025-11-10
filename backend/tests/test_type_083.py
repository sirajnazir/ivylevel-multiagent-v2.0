"""Tests for TYPE-083 Potential Indicator Extraction"""

import pytest
from backend.intelligence.types.potential_indicator_extraction import PotentialIndicatorExtraction

@pytest.mark.asyncio
async def test_no_data():
    """Test with no facts or conversation"""
    intel = PotentialIndicatorExtraction()

    result = await intel.execute({
        "facts": [],
        "conversation_history": [],
        "student_id": "test-empty"
    })

    assert result["triggered"] == True
    assert result["data"]["overall_potential"] == 0.0
    assert result["data"]["confidence"] == 0.0

@pytest.mark.asyncio
async def test_curiosity_detection():
    """Test intellectual curiosity detection"""
    intel = PotentialIndicatorExtraction()

    conversation = [
        {
            "user": "I taught myself Python by taking online courses on Coursera and Khan Academy. I was fascinated by how algorithms work and wanted to understand them deeply."
        }
    ]

    result = await intel.execute({
        "facts": [],
        "conversation_history": conversation,
        "student_id": "test-curiosity"
    })

    curiosity = result["data"]["indicators"]["intellectual_curiosity"]

    # Should detect "taught myself", "online courses", "fascinated", "understand deeply"
    assert curiosity["score"] > 0.3
    assert curiosity["signal_count"] >= 3

@pytest.mark.asyncio
async def test_growth_trajectory_detection():
    """Test growth trajectory detection"""
    intel = PotentialIndicatorExtraction()

    conversation = [
        {
            "user": "I improved my GPA from 3.2 to 3.9 over two years. I quickly learned effective study methods and got better at time management."
        }
    ]

    result = await intel.execute({
        "facts": [],
        "conversation_history": conversation,
        "student_id": "test-growth"
    })

    growth = result["data"]["indicators"]["growth_trajectory"]

    # Should detect "improved from", "quickly", "got better"
    assert growth["score"] > 0.2
    assert growth["signal_count"] >= 2

@pytest.mark.asyncio
async def test_resilience_detection():
    """Test resilience detection"""
    intel = PotentialIndicatorExtraction()

    conversation = [
        {
            "user": "I failed to make varsity soccer my sophomore year, which was devastating. But I didn't give up - I trained harder and came back junior year to earn a starting position."
        }
    ]

    result = await intel.execute({
        "facts": [],
        "conversation_history": conversation,
        "student_id": "test-resilience"
    })

    resilience = result["data"]["indicators"]["resilience"]

    # Should detect setback ("failed") AND recovery ("didn't give up", "came back")
    assert resilience["score"] > 0.4
    assert resilience["setback_mentions"] >= 1
    assert resilience["recovery_mentions"] >= 1

@pytest.mark.asyncio
async def test_leadership_detection():
    """Test leadership potential detection"""
    intel = PotentialIndicatorExtraction()

    facts = [
        {
            "category": "activities",
            "value": "Founded school's first AI club and recruited 30 members"
        },
        {
            "category": "activities",
            "value": "President of debate team, led team to state finals"
        }
    ]

    conversation = [
        {
            "user": "I started the AI club because I saw a need. I organized weekly meetings and taught other students about machine learning."
        }
    ]

    result = await intel.execute({
        "facts": facts,
        "conversation_history": conversation,
        "student_id": "test-leadership"
    })

    leadership = result["data"]["indicators"]["leadership_potential"]

    # Should detect "founded", "president", "started", "organized", "taught"
    assert leadership["score"] > 0.4
    assert leadership["facts_supporting"] == 2

@pytest.mark.asyncio
async def test_authenticity_detection():
    """Test authenticity vs performative detection"""
    intel = PotentialIndicatorExtraction()

    # Authentic passion
    conversation_authentic = [
        {
            "user": "I genuinely love robotics - I spend hours working on projects just because I find it exciting. I've been building things since childhood."
        }
    ]

    result1 = await intel.execute({
        "facts": [],
        "conversation_history": conversation_authentic,
        "student_id": "test-authentic"
    })

    # Performative behavior
    conversation_performative = [
        {
            "user": "I joined debate club for my college resume. My parents wanted me to do more extracurriculars to look good."
        }
    ]

    result2 = await intel.execute({
        "facts": [],
        "conversation_history": conversation_performative,
        "student_id": "test-performative"
    })

    auth1 = result1["data"]["indicators"]["authenticity"]
    auth2 = result2["data"]["indicators"]["authenticity"]

    # Authentic should score higher
    assert auth1["score"] > auth2["score"]
    assert auth1["authenticity_level"] in ["High", "Medium"]
    assert auth2["performative_signals"] > 0

@pytest.mark.asyncio
async def test_narrative_hooks_extraction():
    """Test narrative hook extraction"""
    intel = PotentialIndicatorExtraction()

    conversation = [
        {
            "user": "I taught myself coding at age 12 because I was fascinated by how games worked. I failed my first hackathon but persevered and eventually won state-level competitions. I founded my school's first CS club."
        }
    ]

    result = await intel.execute({
        "facts": [],
        "conversation_history": conversation,
        "student_id": "test-hooks"
    })

    hooks = result["data"]["narrative_hooks"]

    # Should detect at least one narrative hook
    assert len(hooks) >= 1
    # Should include either curiosity or resilience hooks
    has_curiosity_or_resilience = any("curiosity" in hook.lower() or "adversity" in hook.lower() or "resilience" in hook.lower() for hook in hooks)
    assert has_curiosity_or_resilience

@pytest.mark.asyncio
async def test_red_flags_detection():
    """Test red flag detection"""
    intel = PotentialIndicatorExtraction()

    conversation = [
        {
            "user": "I only joined student government for college applications. My parents told me to do debate even though I don't really like it."
        }
    ]

    result = await intel.execute({
        "facts": [],
        "conversation_history": conversation,
        "student_id": "test-flags"
    })

    red_flags = result["data"]["red_flags"]

    assert len(red_flags) > 0

@pytest.mark.asyncio
async def test_confidence_calculation():
    """Test confidence increases with more data"""
    intel = PotentialIndicatorExtraction()

    # Little data
    result1 = await intel.execute({
        "facts": [{"value": "test"} for _ in range(5)],
        "conversation_history": [{"user": "test"}],
        "student_id": "test-low-conf"
    })

    # Lots of data
    result2 = await intel.execute({
        "facts": [{"value": "test"} for _ in range(60)],
        "conversation_history": [{"user": f"turn {i}"} for i in range(25)],
        "student_id": "test-high-conf"
    })

    conf1 = result1["data"]["confidence"]
    conf2 = result2["data"]["confidence"]

    # More data = higher confidence
    assert conf2 > conf1
    assert conf2 >= 0.9  # Should be near max with 60 facts + 25 turns
