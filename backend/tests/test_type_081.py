"""Test TYPE-081: Ivy Score Calculation

Tests the quality scoring algorithm with different fact sets.
"""

import pytest
from backend.intelligence.types.ivy_score_calculation import IvyScoreCalculation


@pytest.mark.asyncio
async def test_zero_facts():
    """Test: Zero facts should return 0.0 score"""
    intel = IvyScoreCalculation()

    result = await intel.execute({
        "facts": [],
        "target_facts": 105,
        "student_id": "test-zero"
    })

    assert result["triggered"] is True
    assert result["data"]["ivy_score"] == 0.0
    assert result["data"]["components"]["fact_count_score"] == 0.0
    assert result["data"]["components"]["tier_distribution_score"] == 0.0
    assert result["data"]["components"]["category_completeness_score"] == 0.0
    assert result["data"]["components"]["confidence_score"] == 0.0

    print("✅ Zero facts → 0.0 score")


@pytest.mark.asyncio
async def test_partial_facts_low_quality():
    """Test: 25 facts with poor distribution should return low score"""
    intel = IvyScoreCalculation()

    # Create 25 facts - all Tier 5, same category, low confidence
    facts = [
        {
            "tier": 5,
            "category": "interests",
            "value": f"Interest {i}",
            "confidence": 0.5
        }
        for i in range(25)
    ]

    result = await intel.execute({
        "facts": facts,
        "target_facts": 105,
        "student_id": "test-partial"
    })

    assert result["triggered"] is True
    ivy_score = result["data"]["ivy_score"]

    # Should be low (0.8-2.5 range) due to poor tier distribution and category imbalance
    assert 0.8 <= ivy_score <= 2.5
    assert len(result["data"]["recommendations"]) > 0

    print(f"✅ 25 facts (poor quality) → {ivy_score}/10.0")


@pytest.mark.asyncio
async def test_partial_facts_good_quality():
    """Test: 50 facts with balanced distribution should return moderate score"""
    intel = IvyScoreCalculation()

    # Create 50 facts with good distribution
    facts = []

    # Tier 1 facts (profile)
    for i in range(10):
        facts.append({
            "tier": 1,
            "category": "profile",
            "value": f"Profile fact {i}",
            "confidence": 0.9
        })

    # Tier 2 facts (activities)
    for i in range(15):
        facts.append({
            "tier": 2,
            "category": "activities",
            "value": f"Activity fact {i}",
            "confidence": 0.85
        })

    # Tier 3 facts (context)
    for i in range(10):
        facts.append({
            "tier": 3,
            "category": "context",
            "value": f"Context fact {i}",
            "confidence": 0.8
        })

    # Tier 4 facts (interests)
    for i in range(8):
        facts.append({
            "tier": 4,
            "category": "interests",
            "value": f"Interest fact {i}",
            "confidence": 0.75
        })

    # Tier 5 facts (psychology)
    for i in range(7):
        facts.append({
            "tier": 5,
            "category": "psychology",
            "value": f"Psychology fact {i}",
            "confidence": 0.7
        })

    result = await intel.execute({
        "facts": facts,
        "target_facts": 105,
        "student_id": "test-good"
    })

    assert result["triggered"] is True
    ivy_score = result["data"]["ivy_score"]

    # Should be moderate (4.5-6.5 range) with good distribution
    assert 4.5 <= ivy_score <= 6.5

    print(f"✅ 50 facts (good quality) → {ivy_score}/10.0")


@pytest.mark.asyncio
async def test_complete_facts_excellent_quality():
    """Test: 105 facts with excellent distribution should return high score"""
    intel = IvyScoreCalculation()

    # Create 105 facts matching ideal distribution
    facts = []

    # Tier 1: 25 profile facts
    for i in range(25):
        facts.append({
            "tier": 1,
            "category": "profile",
            "value": f"Profile fact {i}",
            "confidence": 0.95
        })

    # Tier 2: 30 activities facts
    for i in range(30):
        facts.append({
            "tier": 2,
            "category": "activities",
            "value": f"Activity fact {i}",
            "confidence": 0.9
        })

    # Tier 3: 20 context facts
    for i in range(20):
        facts.append({
            "tier": 3,
            "category": "context",
            "value": f"Context fact {i}",
            "confidence": 0.85
        })

    # Tier 4: 15 interests facts
    for i in range(15):
        facts.append({
            "tier": 4,
            "category": "interests",
            "value": f"Interest fact {i}",
            "confidence": 0.8
        })

    # Tier 5: 15 psychology facts
    for i in range(15):
        facts.append({
            "tier": 5,
            "category": "psychology",
            "value": f"Psychology fact {i}",
            "confidence": 0.75
        })

    result = await intel.execute({
        "facts": facts,
        "target_facts": 105,
        "student_id": "test-excellent"
    })

    assert result["triggered"] is True
    ivy_score = result["data"]["ivy_score"]
    components = result["data"]["components"]

    # Should be high (8.5-10.0 range) with excellent distribution
    assert ivy_score >= 8.5

    # Check all components are strong
    assert components["fact_count_score"] >= 3.5  # Near max 4.0
    assert components["tier_distribution_score"] >= 2.5  # Near max 3.0
    assert components["category_completeness_score"] >= 1.5  # Near max 2.0
    assert components["confidence_score"] >= 0.8  # Near max 1.0

    print(f"✅ 105 facts (excellent quality) → {ivy_score}/10.0")


@pytest.mark.asyncio
async def test_tier_distribution_affects_score():
    """Test: Tier 1 facts should increase score more than Tier 5"""
    intel = IvyScoreCalculation()

    # Create two sets of 30 facts each

    # Set 1: All Tier 1 facts
    tier_1_facts = [
        {
            "tier": 1,
            "category": "profile",
            "value": f"Tier 1 fact {i}",
            "confidence": 0.8
        }
        for i in range(30)
    ]

    result_tier_1 = await intel.execute({
        "facts": tier_1_facts,
        "target_facts": 105,
        "student_id": "test-tier-1"
    })

    # Set 2: All Tier 5 facts
    tier_5_facts = [
        {
            "tier": 5,
            "category": "psychology",
            "value": f"Tier 5 fact {i}",
            "confidence": 0.8
        }
        for i in range(30)
    ]

    result_tier_5 = await intel.execute({
        "facts": tier_5_facts,
        "target_facts": 105,
        "student_id": "test-tier-5"
    })

    score_tier_1 = result_tier_1["data"]["ivy_score"]
    score_tier_5 = result_tier_5["data"]["ivy_score"]

    # Tier 1 facts should result in higher score
    assert score_tier_1 > score_tier_5

    print(f"✅ Tier weighting works: Tier 1 ({score_tier_1:.2f}) > Tier 5 ({score_tier_5:.2f})")


@pytest.mark.asyncio
async def test_category_completeness_affects_score():
    """Test: Balanced categories should score higher than imbalanced"""
    intel = IvyScoreCalculation()

    # Set 1: Balanced across categories (10 facts each in 5 categories = 50 total)
    balanced_facts = []
    categories = ["profile", "activities", "context", "interests", "psychology"]

    for category in categories:
        for i in range(10):
            balanced_facts.append({
                "tier": 2,
                "category": category,
                "value": f"{category} fact {i}",
                "confidence": 0.8
            })

    result_balanced = await intel.execute({
        "facts": balanced_facts,
        "target_facts": 105,
        "student_id": "test-balanced"
    })

    # Set 2: Imbalanced (all 50 facts in one category)
    imbalanced_facts = [
        {
            "tier": 2,
            "category": "profile",
            "value": f"Profile fact {i}",
            "confidence": 0.8
        }
        for i in range(50)
    ]

    result_imbalanced = await intel.execute({
        "facts": imbalanced_facts,
        "target_facts": 105,
        "student_id": "test-imbalanced"
    })

    score_balanced = result_balanced["data"]["ivy_score"]
    score_imbalanced = result_imbalanced["data"]["ivy_score"]

    # Balanced distribution should score higher
    assert score_balanced > score_imbalanced

    print(f"✅ Category balance works: Balanced ({score_balanced:.2f}) > Imbalanced ({score_imbalanced:.2f})")


@pytest.mark.asyncio
async def test_recommendations_generated():
    """Test: Recommendations should be generated based on gaps"""
    intel = IvyScoreCalculation()

    # Create minimal facts (10 total)
    facts = [
        {
            "tier": 3,
            "category": "profile",
            "value": f"Fact {i}",
            "confidence": 0.6
        }
        for i in range(10)
    ]

    result = await intel.execute({
        "facts": facts,
        "target_facts": 105,
        "student_id": "test-recs"
    })

    recommendations = result["data"]["recommendations"]

    # Should have recommendations
    assert len(recommendations) > 0

    # Should mention needing more facts
    recs_text = " ".join(recommendations).lower()
    assert "fact" in recs_text or "profile" in recs_text or "collect" in recs_text

    print(f"✅ Recommendations generated: {len(recommendations)} recommendations")
    for rec in recommendations[:3]:
        print(f"   - {rec}")


@pytest.mark.asyncio
async def test_breakdown_accuracy():
    """Test: Breakdown should match actual fact counts"""
    intel = IvyScoreCalculation()

    # Create specific distribution
    facts = []

    # 15 profile facts
    for i in range(15):
        facts.append({"tier": 1, "category": "profile", "value": f"P{i}", "confidence": 0.9})

    # 10 activities facts
    for i in range(10):
        facts.append({"tier": 2, "category": "activities", "value": f"A{i}", "confidence": 0.8})

    result = await intel.execute({
        "facts": facts,
        "target_facts": 105,
        "student_id": "test-breakdown"
    })

    breakdown = result["data"]["breakdown"]

    # Verify counts
    assert breakdown["total_facts"] == 25
    assert breakdown["target_facts"] == 105
    assert breakdown["tier_distribution"][1] == 15
    assert breakdown["tier_distribution"][2] == 10
    assert breakdown["category_distribution"]["profile"] == 15
    assert breakdown["category_distribution"]["activities"] == 10

    print(f"✅ Breakdown accurate: {breakdown['total_facts']} facts counted correctly")
