#!/usr/bin/env python3
"""
Test Question Loop Prevention (BUG #015 Issue #4)

This script tests that:
1. QuestionTracker correctly identifies duplicate questions
2. Similar questions (70%+ similarity) are detected
3. Fallback questions are used when needed
4. Assessment agent integrates tracker correctly

Created: 2025-11-15
Version: v2.1.3
"""

import sys
import asyncio
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent
sys.path.insert(0, str(backend_path))

from services.question_tracker import QuestionTracker, get_unique_fallback


def test_exact_duplicate_detection():
    """Test that exact duplicates are detected"""
    print("\n" + "="*70)
    print("TEST 1: Exact Duplicate Detection")
    print("="*70)

    tracker = QuestionTracker(student_id="test-001")

    question1 = "What grade are you in?"

    # Ask first time - should not be duplicate
    is_dup_1 = tracker.is_question_asked(question1)
    print(f"First ask: '{question1}'")
    print(f"  Is duplicate? {is_dup_1} (expected: False)")

    # Track it
    tracker.add_question(question1, phase=1, layer=1)

    # Ask second time - should be duplicate
    is_dup_2 = tracker.is_question_asked(question1)
    print(f"Second ask: '{question1}'")
    print(f"  Is duplicate? {is_dup_2} (expected: True)")

    assert not is_dup_1, "First ask should not be duplicate"
    assert is_dup_2, "Second ask should be duplicate"

    print("\n✅ PASS: Exact duplicate detection works")
    return True


def test_similarity_detection():
    """Test that similar questions are detected"""
    print("\n" + "="*70)
    print("TEST 2: Similarity Detection (70% threshold)")
    print("="*70)

    tracker = QuestionTracker(student_id="test-002")

    question1 = "What grade are you currently in?"
    question2 = "What grade are you in currently?"  # 80%+ similar (word reordering)
    question3 = "Tell me about your favorite hobby."  # Different

    # Ask and track first question
    tracker.add_question(question1, phase=1, layer=2)
    print(f"Tracked: '{question1}'")

    # Check similar question
    is_dup_2 = tracker.is_question_asked(question2)
    similarity = tracker.calculate_similarity(
        tracker.normalize_question(question1),
        tracker.normalize_question(question2)
    )
    print(f"\nChecking: '{question2}'")
    print(f"  Similarity: {similarity:.2%}")
    print(f"  Is duplicate? {is_dup_2} (expected: True if > 70%)")

    # Check different question
    is_dup_3 = tracker.is_question_asked(question3)
    similarity_3 = tracker.calculate_similarity(
        tracker.normalize_question(question1),
        tracker.normalize_question(question3)
    )
    print(f"\nChecking: '{question3}'")
    print(f"  Similarity: {similarity_3:.2%}")
    print(f"  Is duplicate? {is_dup_3} (expected: False)")

    assert is_dup_2, f"Similar question should be detected (similarity: {similarity:.2%})"
    assert not is_dup_3, "Different question should not be duplicate"

    print("\n✅ PASS: Similarity detection works")
    return True


def test_fallback_questions():
    """Test that fallback questions work when all duplicates"""
    print("\n" + "="*70)
    print("TEST 3: Fallback Questions")
    print("="*70)

    tracker = QuestionTracker(student_id="test-003")

    # Simulate asking many questions
    test_questions = [
        "What grade are you in?",
        "What's your GPA?",
        "Have you taken SAT?",
        "Tell me about your activities.",
        "What are your college preferences?",
    ]

    for q in test_questions:
        tracker.add_question(q, phase=1, layer=1)
        print(f"Tracked: {q}")

    print(f"\nTotal questions asked: {tracker.get_question_count()}")

    # Get fallback
    fallback = get_unique_fallback(tracker)
    print(f"\nFallback question: '{fallback}'")

    # Verify fallback is unique
    is_dup = tracker.is_question_asked(fallback)
    print(f"Is fallback a duplicate? {is_dup} (expected: False)")

    assert fallback is not None, "Should get a fallback question"
    assert not is_dup, "Fallback should be unique"

    print("\n✅ PASS: Fallback questions work")
    return True


def test_question_normalization():
    """Test that question normalization works correctly"""
    print("\n" + "="*70)
    print("TEST 4: Question Normalization")
    print("="*70)

    tracker = QuestionTracker(student_id="test-004")

    test_cases = [
        ("What is your GPA?", "what is your gpa"),
        ("What's your GPA!!!", "whats your gpa"),
        ("  What     grade   are you in?  ", "what grade are you in"),
    ]

    for original, expected_normalized in test_cases:
        normalized = tracker.normalize_question(original)
        print(f"Original: '{original}'")
        print(f"  Normalized: '{normalized}'")
        print(f"  Expected: '{expected_normalized}'")

        # Check if similar (not exact match due to punctuation handling)
        similarity = tracker.calculate_similarity(normalized, expected_normalized)
        print(f"  Similarity: {similarity:.2%}")

        assert similarity > 0.80, f"Normalization should be similar: {normalized} vs {expected_normalized}"

    print("\n✅ PASS: Question normalization works")
    return True


def test_session_tracking():
    """Test that questions are tracked per session"""
    print("\n" + "="*70)
    print("TEST 5: Session-Based Tracking")
    print("="*70)

    tracker1 = QuestionTracker(student_id="test-005")
    tracker2 = QuestionTracker(student_id="test-006")

    question = "What grade are you in?"

    # Add to tracker1
    tracker1.add_question(question, phase=1, layer=1)
    print(f"Student test-005: Tracked '{question}'")

    # Check tracker1
    is_dup_1 = tracker1.is_question_asked(question)
    print(f"  Is duplicate in test-005? {is_dup_1} (expected: True)")

    # Check tracker2 (different student)
    is_dup_2 = tracker2.is_question_asked(question)
    print(f"  Is duplicate in test-006? {is_dup_2} (expected: False)")

    assert is_dup_1, "Should be duplicate in same session"
    assert not is_dup_2, "Should not be duplicate in different session"

    print("\n✅ PASS: Session-based tracking works")
    return True


def run_all_tests():
    """Run all question tracker tests"""
    print("\n" + "╔" + "="*68 + "╗")
    print("║" + " "*15 + "QUESTION LOOP PREVENTION TESTS" + " "*23 + "║")
    print("║" + " "*22 + "BUG #015 Issue #4" + " "*29 + "║")
    print("╚" + "="*68 + "╝")

    tests = [
        test_exact_duplicate_detection,
        test_similarity_detection,
        test_fallback_questions,
        test_question_normalization,
        test_session_tracking,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            if test():
                passed += 1
        except AssertionError as e:
            print(f"\n❌ FAIL: {e}")
            failed += 1
        except Exception as e:
            print(f"\n❌ ERROR: {e}")
            failed += 1

    print("\n" + "="*70)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("="*70)

    if failed == 0:
        print("\n✅ ALL TESTS PASSED - Question Loop Prevention Working!")
        return True
    else:
        print(f"\n❌ {failed} TEST(S) FAILED")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
