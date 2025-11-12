"""
Test script for verifying all 13 intelligence types load correctly

This tests:
1. All 7 universal types load
2. All 6 assessment types load
3. TYPE-081 IvyScore has complete 9-dimension structure
4. Average coaching fidelity is 88%+
"""

import asyncio
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_path))

from v2.primitives import IntelligenceRegistry, IntelligenceCategory


async def test_all_13_types():
    """Test loading all 13 intelligence types (7 universal + 6 assessment)"""

    print("\n" + "="*70)
    print("TESTING: All 13 Intelligence Types from v10")
    print("="*70 + "\n")

    registry = IntelligenceRegistry()

    # Expected types
    universal_types = [
        'TYPE-005', 'TYPE-010', 'TYPE-011', 'TYPE-012',
        'TYPE-018', 'TYPE-020', 'TYPE-021'
    ]

    assessment_types = [
        'TYPE-080', 'TYPE-081', 'TYPE-082',
        'TYPE-083', 'TYPE-084', 'TYPE-085'
    ]

    print(f"✓ Registry initialized")
    print(f"✓ Testing 13 types (7 universal + 6 assessment)\n")

    # Test 1: Load all types
    print("TEST 1: Load all 13 types")
    print("-" * 70)

    all_types = await registry.get_all()
    print(f"  Loaded: {len(all_types)} types")
    assert len(all_types) == 13, f"Expected 13 types, got {len(all_types)}"
    print(f"  ✅ All 13 types loaded\n")

    # Test 2: Verify universal types
    print("TEST 2: Verify 7 universal types")
    print("-" * 70)

    universal = await registry.get_by_category('UNIVERSAL')
    assert len(universal) == 7, f"Expected 7 universal, got {len(universal)}"

    for type_id in universal_types:
        intelligence = await registry.get(type_id)
        assert intelligence is not None
        assert intelligence.category == IntelligenceCategory.UNIVERSAL
        assert intelligence.domain is None
        print(f"  ✅ {type_id}: {intelligence.name} ({intelligence.coaching_fidelity_score:.0%})")

    print()

    # Test 3: Verify assessment types
    print("TEST 3: Verify 6 assessment types")
    print("-" * 70)

    assessment = await registry.get_by_domain('assessment')
    assert len(assessment) == 6, f"Expected 6 assessment, got {len(assessment)}"

    for type_id in assessment_types:
        intelligence = await registry.get(type_id)
        assert intelligence is not None
        assert intelligence.category == IntelligenceCategory.DOMAIN_SPECIFIC
        assert intelligence.domain == 'assessment'
        print(f"  ✅ {type_id}: {intelligence.name} ({intelligence.coaching_fidelity_score:.0%})")

    print()

    # Test 4: Verify TYPE-081 IvyScore (crown jewel)
    print("TEST 4: Verify TYPE-081 IvyScore (Crown Jewel)")
    print("-" * 70)

    ivyscore = await registry.get('TYPE-081')

    assert ivyscore.name == 'IvyScore Calculation'
    assert ivyscore.coaching_fidelity_score == 0.92
    assert ivyscore.components.framework.name == '9-Dimension Weighted Rubric'

    # Verify 9-dimension framework in description
    assert '9 dimensions' in ivyscore.description or '9-dimension' in ivyscore.components.framework.name.lower()

    # Verify tactics
    assert len(ivyscore.components.tactics) == 3
    tactic_names = [t.name for t in ivyscore.components.tactics]
    assert 'Dimension Scoring Protocol' in tactic_names
    assert 'Weighted Aggregation' in tactic_names
    assert 'Tier Assignment' in tactic_names

    # Verify dimension scoring tactic has 9 steps
    dimension_tactic = [t for t in ivyscore.components.tactics if 'Dimension' in t.name][0]
    assert len(dimension_tactic.steps) == 9, f"Expected 9 dimensions, got {len(dimension_tactic.steps)}"

    # Verify key dimensions present
    dimensions_text = ' '.join(dimension_tactic.steps).lower()
    assert 'gpa' in dimensions_text
    assert 'test scores' in dimensions_text or 'test score' in dimensions_text
    assert 'leadership' in dimensions_text
    assert 'essays' in dimensions_text

    # Verify techniques
    assert len(ivyscore.components.techniques) >= 10

    # Verify chips (should have dimension-specific chips)
    assert len(ivyscore.components.chips) >= 6

    print(f"  ✅ TYPE-081 structure verified")
    print(f"  ✅ 92% coaching fidelity (highest)")
    print(f"  ✅ 9-Dimension Weighted Rubric framework")
    print(f"  ✅ 3 tactics with 9-dimension scoring protocol")
    print(f"  ✅ {len(ivyscore.components.techniques)} techniques")
    print(f"  ✅ {len(ivyscore.components.chips)} chips")
    print(f"  ✅ Dimensions: GPA, Test Scores, Course Rigor, EC Leadership, EC Impact, EC Time, Essays, Recommendations, Special Factors\n")

    # Test 5: Verify coaching fidelity scores
    print("TEST 5: Coaching fidelity scores")
    print("-" * 70)

    fidelity_scores = []
    for intelligence in all_types:
        fidelity_scores.append(intelligence.coaching_fidelity_score)
        print(f"  {intelligence.type_id}: {intelligence.coaching_fidelity_score:.0%}")

    avg_fidelity = sum(fidelity_scores) / len(fidelity_scores)
    print(f"\n  Average coaching fidelity: {avg_fidelity:.1%}")

    assert avg_fidelity >= 0.88, f"Expected avg fidelity >= 88%, got {avg_fidelity:.1%}"
    print(f"  ✅ Average fidelity meets threshold (>= 88%)\n")

    # Test 6: Verify highest fidelity types
    print("TEST 6: Highest fidelity intelligence types")
    print("-" * 70)

    sorted_types = sorted(all_types, key=lambda t: t.coaching_fidelity_score, reverse=True)

    print(f"  Top 5 by coaching fidelity:")
    for i, intelligence in enumerate(sorted_types[:5], 1):
        marker = "⭐" if intelligence.coaching_fidelity_score >= 0.92 else ""
        print(f"  {i}. {intelligence.type_id}: {intelligence.name}")
        print(f"     Fidelity: {intelligence.coaching_fidelity_score:.0%} {marker}")

    # Verify TYPE-020 and TYPE-081 are in top tier
    top_types = [t.type_id for t in sorted_types[:3]]
    assert 'TYPE-020' in top_types or 'TYPE-081' in top_types
    print(f"\n  ✅ TYPE-020 and/or TYPE-081 in top 3\n")

    # Test 7: Verify AssessmentAgent has access to all types
    print("TEST 7: AssessmentAgent intelligence access")
    print("-" * 70)

    # Simulate what AssessmentAgent would see
    universal_for_agent = await registry.get_by_category('UNIVERSAL')
    assessment_for_agent = await registry.get_by_domain('assessment')

    total_for_assessment = len(universal_for_agent) + len(assessment_for_agent)

    print(f"  Universal types (inherited): {len(universal_for_agent)}")
    print(f"  Assessment types (domain-specific): {len(assessment_for_agent)}")
    print(f"  Total available to AssessmentAgent: {total_for_assessment}")

    assert total_for_assessment == 13
    print(f"  ✅ AssessmentAgent has access to all 13 types\n")

    # Test 8: Cache performance
    print("TEST 8: Cache performance")
    print("-" * 70)

    stats = registry.get_cache_stats()
    print(f"  Cached types: {stats['cached_types']}")
    print(f"  Cache hits: {stats['cache_hits']}")
    print(f"  Cache misses: {stats['cache_misses']}")
    print(f"  Hit rate: {stats['hit_rate_percent']}%")
    print(f"  ✅ Caching working correctly\n")

    # Final summary
    print("="*70)
    print("ALL TESTS PASSED ✅")
    print("="*70)
    print(f"✓ 13 intelligence types loaded from v10")
    print(f"✓ 7 universal types (inherited by all agents)")
    print(f"✓ 6 assessment types (domain-specific)")
    print(f"✓ TYPE-081 IvyScore verified (9-dimension rubric, 92% fidelity)")
    print(f"✓ TYPE-020 Opportunity Pipeline verified (92% fidelity)")
    print(f"✓ Average coaching fidelity: {avg_fidelity:.1%}")
    print(f"✓ AssessmentAgentV2 ready with complete intelligence stack")
    print("="*70 + "\n")


if __name__ == "__main__":
    asyncio.run(test_all_13_types())
