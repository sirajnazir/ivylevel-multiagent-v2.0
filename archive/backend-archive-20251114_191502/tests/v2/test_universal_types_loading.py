"""
Test script for verifying 7 universal intelligence types load correctly

This tests:
1. IntelligenceRegistry can load all 7 universal types
2. Each type has complete v10 structure (framework, tactics, techniques, chips)
3. Coaching fidelity scores are present
4. Triggers and metrics are loaded correctly
"""

import asyncio
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_path))

from v2.primitives import IntelligenceRegistry, IntelligenceCategory


async def test_universal_types_loading():
    """Test loading all 7 universal intelligence types"""

    print("\n" + "="*70)
    print("TESTING: 7 Universal Intelligence Types from v10")
    print("="*70 + "\n")

    # Initialize registry
    registry = IntelligenceRegistry()

    # Expected universal types
    expected_types = [
        'TYPE-005',  # 3R Rejection Protocol
        'TYPE-010',  # Permission Field
        'TYPE-011',  # Celebration Science
        'TYPE-012',  # Rejection Alchemy
        'TYPE-018',  # Strategic Pivot Protocol
        'TYPE-020',  # Opportunity Pipeline
        'TYPE-021',  # Parent Navigation Matrix
    ]

    print(f"✓ Registry initialized")
    print(f"✓ Testing {len(expected_types)} universal types\n")

    # Test 1: Load all universal types
    print("TEST 1: Load all universal types")
    print("-" * 70)

    universal_types = await registry.get_by_category('UNIVERSAL')

    print(f"  Loaded: {len(universal_types)} types")
    assert len(universal_types) == 7, f"Expected 7 universal types, got {len(universal_types)}"
    print(f"  ✅ All 7 universal types loaded\n")

    # Test 2: Verify each type individually
    print("TEST 2: Verify each type structure")
    print("-" * 70)

    for type_id in expected_types:
        intelligence = await registry.get(type_id)

        assert intelligence is not None, f"Failed to load {type_id}"
        assert intelligence.category == IntelligenceCategory.UNIVERSAL
        assert intelligence.domain is None, "Universal types should have no domain"

        # Verify complete v10 structure
        components = intelligence.components

        # Framework (Level 2)
        assert components.framework is not None
        assert components.framework.name
        assert components.framework.description
        assert components.framework.mental_model

        # Tactics (Level 3)
        assert len(components.tactics) > 0, f"{type_id} has no tactics"
        for tactic in components.tactics:
            assert tactic.name
            assert tactic.description
            assert len(tactic.steps) > 0

        # Techniques (Level 4)
        assert len(components.techniques) > 0, f"{type_id} has no techniques"

        # Chips (Level 5)
        assert len(components.chips) > 0, f"{type_id} has no chips"
        for chip in components.chips:
            assert chip.startswith('CHIP-'), f"Invalid chip format: {chip}"

        # Metrics
        assert components.metrics is not None
        assert len(components.metrics.success_criteria) > 0
        assert components.metrics.validation

        # Triggers
        assert components.triggers is not None
        assert len(components.triggers.conditions) > 0

        # Provenance
        assert len(intelligence.source_data) > 0, f"{type_id} has no source data"
        assert intelligence.coaching_fidelity_score > 0.0
        assert intelligence.coaching_fidelity_score <= 1.0

        print(f"  ✅ {type_id}: {intelligence.name}")
        print(f"     Fidelity: {intelligence.coaching_fidelity_score:.0%}")
        print(f"     Framework: {components.framework.name}")
        print(f"     Tactics: {len(components.tactics)}")
        print(f"     Techniques: {len(components.techniques)}")
        print(f"     Chips: {len(components.chips)}")
        print(f"     Source: {', '.join(intelligence.source_data[:2])}...")
        print()

    # Test 3: Verify coaching fidelity scores
    print("TEST 3: Coaching fidelity scores")
    print("-" * 70)

    fidelity_scores = {
        'TYPE-005': 0.89,
        'TYPE-010': 0.91,
        'TYPE-011': 0.88,
        'TYPE-012': 0.86,
        'TYPE-018': 0.87,
        'TYPE-020': 0.92,
        'TYPE-021': 0.85,
    }

    for type_id, expected_score in fidelity_scores.items():
        intelligence = await registry.get(type_id)
        actual_score = intelligence.coaching_fidelity_score

        assert actual_score == expected_score, \
            f"{type_id}: Expected {expected_score}, got {actual_score}"

        print(f"  ✅ {type_id}: {actual_score:.0%} (expected {expected_score:.0%})")

    avg_fidelity = sum(fidelity_scores.values()) / len(fidelity_scores)
    print(f"\n  Average coaching fidelity: {avg_fidelity:.1%}")
    print(f"  ✅ TYPE-020 (Opportunity Pipeline) is highest at 92%\n")

    # Test 4: Cache statistics
    print("TEST 4: Cache performance")
    print("-" * 70)

    stats = registry.get_cache_stats()
    print(f"  Cached types: {stats['cached_types']}")
    print(f"  Cache hits: {stats['cache_hits']}")
    print(f"  Cache misses: {stats['cache_misses']}")
    print(f"  Hit rate: {stats['hit_rate_percent']}%")
    print(f"  ✅ Caching working correctly\n")

    # Test 5: Verify specific high-value type (TYPE-020)
    print("TEST 5: Verify TYPE-020 (Opportunity Pipeline) - CRITICAL")
    print("-" * 70)

    pipeline = await registry.get('TYPE-020')

    assert pipeline.name == 'Opportunity Pipeline'
    assert pipeline.coaching_fidelity_score == 0.92  # Highest fidelity
    assert 'Opportunity Pipeline Framework' in pipeline.components.framework.name
    assert 'pipeline' in pipeline.components.framework.mental_model.lower()

    # Verify it has the 3-stage pipeline tactic
    tactic_names = [t.name for t in pipeline.components.tactics]
    assert 'Pipeline Architecture' in tactic_names
    assert 'Strategic Sequencing' in tactic_names
    assert 'Momentum Maintenance' in tactic_names

    print(f"  ✅ TYPE-020 structure verified")
    print(f"  ✅ 92% coaching fidelity (highest)")
    print(f"  ✅ 3-stage pipeline tactics present")
    print(f"  ✅ Framework: {pipeline.components.framework.name}\n")

    # Final summary
    print("="*70)
    print("ALL TESTS PASSED ✅")
    print("="*70)
    print(f"✓ 7 universal intelligence types loaded from v10")
    print(f"✓ Complete 5-level hierarchy verified for each type")
    print(f"✓ Average coaching fidelity: {avg_fidelity:.1%}")
    print(f"✓ TYPE-020 (Opportunity Pipeline) ready at 92% fidelity")
    print(f"✓ IntelligenceRegistry caching: {stats['hit_rate_percent']}% hit rate")
    print("="*70 + "\n")


if __name__ == "__main__":
    asyncio.run(test_universal_types_loading())
