"""
Unit tests for SemanticCoverageDetector

Created: 2025-11-17
Part of: BUG #018 Fix - Question Loop Prevention
"""

import pytest
from services.semantic_coverage import SemanticCoverageDetector, get_semantic_coverage_detector


class TestSemanticCoverageDetector:
    """Test suite for SemanticCoverageDetector"""

    @pytest.fixture
    def detector(self):
        """Create detector instance"""
        return SemanticCoverageDetector()

    def test_empty_conversation(self, detector):
        """Test: Empty conversation returns 0.0 for all categories"""

        conversation_history = []
        categories = ['values', 'activities', 'interests']

        coverage = detector.analyze_coverage(conversation_history, categories)

        assert coverage == {
            'values': 0.0,
            'activities': 0.0,
            'interests': 0.0
        }

    def test_rich_narrative_coverage(self, detector):
        """Test: Rich narrative provides high coverage across multiple categories"""

        conversation_history = [
            {"role": "user", "content": "I'm in 10th grade at Lincoln High"},
            {
                "role": "user",
                "content": "I'm really passionate about helping young girls learn coding through game development. "
                           "I've been building an educational game that teaches programming concepts."
            }
        ]

        categories = ['values', 'activities', 'interests']

        coverage = detector.analyze_coverage(conversation_history, categories)

        # Rich narrative should provide high coverage
        assert coverage['values'] >= 0.7, "Should detect 'helping' as a value"
        assert coverage['activities'] >= 0.7, "Should detect 'game development' as activity"
        assert coverage['interests'] >= 0.7, "Should detect 'coding' as interest"

    def test_partial_coverage(self, detector):
        """Test: Partial answers provide medium coverage"""

        conversation_history = [
            {"role": "user", "content": "I like computer science"},
            {"role": "user", "content": "I'm in 10th grade"}
        ]

        categories = ['values', 'activities', 'interests', 'background']

        coverage = detector.analyze_coverage(conversation_history, categories)

        # Should have coverage for mentioned topics (may be conservative)
        assert coverage['interests'] >= 0.3, "Mentioned interests"
        assert coverage['background'] >= 0.3, "Mentioned grade"

        # Should have lower coverage for unmentioned topics
        assert coverage['values'] < coverage['interests'], "Values less than interests"
        assert coverage['activities'] < coverage['interests'], "Activities less than interests"

    def test_get_low_coverage_categories(self, detector):
        """Test: Correctly identifies categories with low coverage"""

        coverage_scores = {
            'values': 0.9,
            'activities': 0.8,
            'interests': 0.3,
            'challenges': 0.1
        }

        low_coverage = detector.get_low_coverage_categories(coverage_scores, threshold=0.5)

        # Should return categories below 0.5, sorted by score (lowest first)
        assert low_coverage == ['challenges', 'interests']

    def test_is_semantically_complete(self, detector):
        """Test: Correctly determines if conversation is semantically complete"""

        # High average coverage (complete)
        high_coverage = {
            'values': 0.9,
            'activities': 0.85,
            'interests': 0.8,
            'challenges': 0.75
        }

        assert detector.is_semantically_complete(high_coverage, min_avg_coverage=0.8) is True

        # Low average coverage (incomplete)
        low_coverage = {
            'values': 0.5,
            'activities': 0.3,
            'interests': 0.4,
            'challenges': 0.2
        }

        assert detector.is_semantically_complete(low_coverage, min_avg_coverage=0.8) is False

    def test_parse_valid_json_response(self, detector):
        """Test: Correctly parses valid JSON response from Claude"""

        response = """
        {
            "values": {
                "coverage": 0.9,
                "evidence": "helping girls learn coding",
                "reasoning": "Clear value of helping others"
            },
            "activities": {
                "coverage": 0.85,
                "evidence": "building educational game",
                "reasoning": "Clear activity mentioned"
            }
        }
        """

        categories = ['values', 'activities']
        coverage = detector._parse_coverage_response(response, categories)

        assert coverage['values'] == 0.9
        assert coverage['activities'] == 0.85

    def test_parse_json_with_markdown(self, detector):
        """Test: Correctly parses JSON with markdown code blocks"""

        response = """
        ```json
        {
            "values": {"coverage": 0.8},
            "activities": {"coverage": 0.7}
        }
        ```
        """

        categories = ['values', 'activities']
        coverage = detector._parse_coverage_response(response, categories)

        assert coverage['values'] == 0.8
        assert coverage['activities'] == 0.7

    def test_parse_invalid_json_returns_zeros(self, detector):
        """Test: Returns 0.0 for all categories on invalid JSON"""

        response = "This is not valid JSON"

        categories = ['values', 'activities']
        coverage = detector._parse_coverage_response(response, categories)

        assert coverage == {'values': 0.0, 'activities': 0.0}

    def test_singleton_instance(self):
        """Test: get_semantic_coverage_detector returns singleton instance"""

        detector1 = get_semantic_coverage_detector()
        detector2 = get_semantic_coverage_detector()

        assert detector1 is detector2, "Should return same instance"

    def test_ignores_assistant_messages(self, detector):
        """Test: Only analyzes user messages, not assistant messages"""

        conversation_history = [
            {"role": "assistant", "content": "What are your interests?"},
            {"role": "user", "content": "I like computer science"},
            {"role": "assistant", "content": "What values guide you?"},
            {"role": "user", "content": "helping others"}
        ]

        categories = ['interests', 'values']

        coverage = detector.analyze_coverage(conversation_history, categories)

        # Should analyze user messages only
        assert coverage['interests'] >= 0.5, "Should detect interests from user message"
        assert coverage['values'] >= 0.5, "Should detect values from user message"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
