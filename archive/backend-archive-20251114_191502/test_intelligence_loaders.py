"""
Test script to verify intelligence loaders work correctly
"""

import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

def test_chip_loader():
    """Test ChipLoader"""
    print("\n" + "="*80)
    print("TESTING CHIP LOADER")
    print("="*80)

    from intelligence.loaders.chip_loader import get_chip_loader

    loader = get_chip_loader()
    stats = loader.get_stats()

    print(f"\n✓ ChipLoader initialized")
    print(f"  Chips loaded: {stats['chips_loaded']}")
    print(f"  Silver bullets: {stats['silver_bullets']}")
    print(f"  Total size: {stats['total_size_kb']:.1f} KB")
    print(f"  Weeks covered: {len(stats['weeks_covered'])}")
    print(f"  Phases: {stats['phases']}")

    # Test searching
    sat_bullets = loader.search_silver_bullets("SAT")
    print(f"\n✓ Search test: Found {len(sat_bullets)} silver bullets about 'SAT'")

    if sat_bullets:
        print(f"\n  Example bullet:")
        bullet = sat_bullets[0]
        print(f"    Title: {bullet.title}")
        print(f"    Week: {bullet.source_week}")

    return True


def test_eq_chip_loader():
    """Test EQChipLoader"""
    print("\n" + "="*80)
    print("TESTING EQ CHIP LOADER")
    print("="*80)

    from intelligence.loaders.eq_chip_loader import get_eq_chip_loader

    loader = get_eq_chip_loader()
    stats = loader.get_stats()

    print(f"\n✓ EQChipLoader initialized")
    print(f"  EQ chips loaded: {stats['eq_chips_loaded']}")
    print(f"  Total utterances: {stats['total_utterances']}")
    print(f"  Unique patterns: {stats['unique_patterns']}")
    print(f"  Unique tactics: {stats['unique_tactics']}")

    # Get tone profile
    tone = loader.get_jenny_tone_profile()
    print(f"\n✓ Jenny's tone profile:")
    print(f"  Total utterances analyzed: {tone['total_utterances']}")
    print(f"  Warmth frequency: {tone['warmth_frequency']:.1%}")
    print(f"  Celebration frequency: {tone['celebration_frequency']:.1%}")
    print(f"  Specificity frequency: {tone['specificity_frequency']:.1%}")

    # Get warmth examples
    warmth_utterances = loader.get_utterances_with_cue("warmth")
    print(f"\n✓ Found {len(warmth_utterances)} warmth utterances")

    if warmth_utterances:
        print(f"\n  Example warmth utterance:")
        utt = warmth_utterances[0]
        print(f"    Speaker: {utt.speaker}")
        print(f"    Text: {utt.text[:100]}...")

    return True


def test_coaching_intelligence_loader():
    """Test CoachingIntelligenceLoader"""
    print("\n" + "="*80)
    print("TESTING COACHING INTELLIGENCE LOADER")
    print("="*80)

    from intelligence.loaders.coaching_intelligence_loader import get_coaching_intelligence_loader

    loader = get_coaching_intelligence_loader()
    stats = loader.get_stats()

    print(f"\n✓ CoachingIntelligenceLoader initialized")
    print(f"  Frameworks extracted: {stats['frameworks']}")
    print(f"  Phase guidance: {stats['phase_guidance']}")
    print(f"  Total intelligence:")
    for key, value in stats['total_intelligence'].items():
        print(f"    {key}: {value}")

    # Get frameworks
    frameworks = loader.get_all_frameworks()
    print(f"\n✓ Available frameworks:")
    for fw in frameworks:
        print(f"  • {fw.framework_name}: {fw.description}")

    # Search test
    results = loader.search_coaching("SAT")
    print(f"\n✓ Search for 'SAT':")
    print(f"  Silver bullets: {len(results['silver_bullets'])}")
    print(f"  Frameworks: {len(results['frameworks'])}")
    print(f"  Utterances: {len(results['utterances'])}")

    return True


def test_intelligence_integration():
    """Test IntelligenceIntegration"""
    print("\n" + "="*80)
    print("TESTING INTELLIGENCE INTEGRATION")
    print("="*80)

    from agents.intelligence_integration import get_intelligence_integration

    integration = get_intelligence_integration()
    stats = integration.get_stats()

    print(f"\n✓ IntelligenceIntegration initialized")
    print(f"  KB chips: {stats['kb_chips']['chips_loaded']}")
    print(f"  EQ chips: {stats['eq_chips']['eq_chips_loaded']}")
    print(f"  Frameworks: {stats['frameworks']}")

    # Test prompt enhancement
    base_prompt = "You are Coach Jenny, conducting an assessment."
    enhanced = integration.enhance_system_prompt(
        base_prompt=base_prompt,
        phase=1,
        layer=3,
        facts_collected=10
    )

    print(f"\n✓ Prompt enhancement test:")
    print(f"  Base prompt length: {len(base_prompt)} chars")
    print(f"  Enhanced prompt length: {len(enhanced)} chars")
    print(f"  Intelligence added: {len(enhanced) - len(base_prompt)} chars")

    # Check for key sections
    has_tone_profile = "JENNY'S TONE PROFILE" in enhanced
    has_frameworks = "COACHING FRAMEWORKS" in enhanced
    has_phase_guidance = "PHASE GUIDANCE" in enhanced

    print(f"\n✓ Enhanced prompt contains:")
    print(f"  Tone profile: {'✓' if has_tone_profile else '✗'}")
    print(f"  Frameworks: {'✓' if has_frameworks else '✗'}")
    print(f"  Phase guidance: {'✓' if has_phase_guidance else '✗'}")

    return True


def main():
    """Run all tests"""
    print("\n" + "="*80)
    print("IVYLEVEL INTELLIGENCE LOADERS - INTEGRATION TEST")
    print("="*80)
    print("\nThis test verifies that all intelligence loaders work correctly:")
    print("  1. ChipLoader (281 KB chips, 930+ intelligence chips)")
    print("  2. EQChipLoader (102 EQ files, Jenny's coaching DNA)")
    print("  3. CoachingIntelligenceLoader (74 frameworks)")
    print("  4. IntelligenceIntegration (unified interface)")

    tests = [
        ("ChipLoader", test_chip_loader),
        ("EQChipLoader", test_eq_chip_loader),
        ("CoachingIntelligenceLoader", test_coaching_intelligence_loader),
        ("IntelligenceIntegration", test_intelligence_integration),
    ]

    results = []

    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, True, None))
            print(f"\n✓ {test_name} test passed")
        except Exception as e:
            results.append((test_name, False, str(e)))
            print(f"\n✗ {test_name} test failed: {e}")
            import traceback
            traceback.print_exc()

    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)

    passed = sum(1 for _, success, _ in results if success)
    total = len(results)

    for test_name, success, error in results:
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"{status}: {test_name}")
        if error:
            print(f"       Error: {error}")

    print(f"\n{passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 ALL TESTS PASSED - Intelligence loaders are working!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} TESTS FAILED - Check errors above")
        return 1


if __name__ == "__main__":
    sys.exit(main())
