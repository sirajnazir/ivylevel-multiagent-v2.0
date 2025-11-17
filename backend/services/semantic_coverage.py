"""
Semantic Coverage Detector v1.0

Analyzes conversation history to determine semantic coverage
of fact categories, independent of database fact extraction.

Created: 2025-11-17
Part of: BUG #018 Fix - Question Loop Prevention
"""

import json
import logging
from typing import List, Dict, Any
from utils.claude_client import get_claude_client

logger = logging.getLogger(__name__)


class SemanticCoverageDetector:
    """
    Detects semantic coverage of fact categories in conversation.

    Example:
        User: "helping girls learn coding through my game"

        Semantic Coverage:
        - values: 90% (clear principle: helping others)
        - activities: 85% (clear activity: game dev)
        - interests: 80% (implied: CS, education)
        - challenges: 0% (not discussed)
    """

    def __init__(self):
        self.claude_client = get_claude_client()
        self.logger = logging.getLogger(__name__)

    def analyze_coverage(
        self,
        conversation_history: List[Dict[str, str]],
        fact_categories: List[str]
    ) -> Dict[str, float]:
        """
        Analyze semantic coverage of fact categories.

        Args:
            conversation_history: Full conversation (all user messages)
            fact_categories: Categories to check (e.g., ['values', 'activities'])

        Returns:
            Dict mapping category → coverage score (0.0-1.0)

        Example:
            {
                'values': 0.9,        # Clearly discussed
                'activities': 0.85,   # Clearly discussed
                'interests': 0.8,     # Implied/inferred
                'challenges': 0.0     # Not discussed
            }
        """

        # Extract user messages only
        user_messages = [
            msg['content'] for msg in conversation_history
            if msg.get('role') == 'user' and len(msg.get('content', '').strip()) > 5  # Ignore very short messages
        ]

        # ✅ UNIVERSAL FIX (BUG #018): Require minimum conversation depth before any coverage
        # This prevents false positives where LLM is too generous with minimal data
        MIN_MESSAGES_FOR_COVERAGE = 3
        MIN_TOTAL_CHARS = 50  # At least 50 chars of actual content

        total_content_length = sum(len(msg) for msg in user_messages)

        if len(user_messages) < MIN_MESSAGES_FOR_COVERAGE or total_content_length < MIN_TOTAL_CHARS:
            self.logger.info(
                f"[Semantic] Insufficient conversation depth for coverage analysis "
                f"({len(user_messages)} messages, {total_content_length} chars) - "
                f"returning 0% for all categories"
            )
            return {cat: 0.0 for cat in fact_categories}

        # Handle empty conversation (fallback)
        if not user_messages:
            self.logger.warning(f"[Semantic] No user messages in conversation history (total messages: {len(conversation_history)})")
            return {cat: 0.0 for cat in fact_categories}

        self.logger.info(f"[Semantic] Analyzing {len(user_messages)} user messages ({total_content_length} chars)")

        # Build analysis prompt
        prompt = self._build_analysis_prompt(user_messages, fact_categories)

        try:
            # Call Claude for semantic analysis
            response = self.claude_client.chat(
                system="You are a semantic analysis expert. Analyze student responses for coverage of specific topics. Return ONLY valid JSON.",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )

            # Parse response (ClaudeResponse.text is the content)
            coverage_scores = self._parse_coverage_response(response.text, fact_categories)

            self.logger.info(
                f"[Semantic] Coverage analysis: {', '.join(f'{cat}={score:.0%}' for cat, score in coverage_scores.items())}"
            )

            return coverage_scores

        except Exception as e:
            self.logger.error(f"[Semantic] Coverage analysis failed: {str(e)}")
            # Return conservative scores (assume nothing covered)
            return {cat: 0.0 for cat in fact_categories}

    def _build_analysis_prompt(
        self,
        user_messages: List[str],
        fact_categories: List[str]
    ) -> str:
        """Build prompt for semantic coverage analysis."""

        # Category descriptions for context
        category_descriptions = {
            'values': 'Core principles, beliefs, causes they care about, what matters to them',
            'activities': 'Current projects, extracurriculars, hobbies, what they do outside class',
            'interests': 'Academic subjects, topics, fields they are passionate about',
            'challenges': 'Obstacles faced, difficulties overcome, struggles they have dealt with',
            'goals': 'Future aspirations, dream schools, career goals, what they want to achieve',
            'academics': 'GPA, test scores, courses, academic performance',
            'background': 'School, grade level, educational setting, location',
        }

        descriptions = '\n'.join(
            f"- {cat}: {category_descriptions.get(cat, cat)}"
            for cat in fact_categories
        )

        prompt = f"""Analyze the following student responses and determine how well each category has been covered semantically.

STUDENT RESPONSES:
{chr(10).join(f'"{msg}"' for msg in user_messages)}

CATEGORIES TO ANALYZE:
{descriptions}

For each category, provide a coverage score based on:
- 0.0 = Not discussed at all
- 0.3 = Briefly mentioned or hinted at
- 0.5 = Partially discussed or implied
- 0.7 = Clearly discussed with some detail
- 0.9 = Thoroughly covered with rich detail
- 1.0 = Extensively covered with multiple examples

Return ONLY a JSON object in this exact format:
{{
  "category_name": {{
    "coverage": 0.0,
    "evidence": "brief quote or summary",
    "reasoning": "why this score"
  }}
}}

IMPORTANT:
1. Be generous with coverage scores - if the student IMPLIED something clearly, score it high
2. Consider narrative richness - a 200-word response about "helping girls code" covers values, activities, AND interests
3. Return ONLY valid JSON, no markdown formatting
4. Include all categories, even if coverage is 0.0
"""

        return prompt

    def _parse_coverage_response(
        self,
        response: str,
        fact_categories: List[str]
    ) -> Dict[str, float]:
        """
        Parse Claude's coverage analysis into dict.

        Args:
            response: Raw JSON response from Claude
            fact_categories: Expected categories

        Returns:
            Dict mapping category → coverage score (0.0-1.0)
        """

        try:
            # Remove markdown code blocks if present
            cleaned = response.strip()
            if cleaned.startswith('```'):
                cleaned = cleaned.split('```')[1]
                if cleaned.startswith('json'):
                    cleaned = cleaned[4:]
                cleaned = cleaned.strip()

            # Parse JSON
            data = json.loads(cleaned)

            # Extract coverage scores
            coverage_scores = {}
            for category in fact_categories:
                if category in data:
                    cat_data = data[category]
                    if isinstance(cat_data, dict) and 'coverage' in cat_data:
                        coverage_scores[category] = float(cat_data['coverage'])
                    else:
                        coverage_scores[category] = 0.0
                else:
                    coverage_scores[category] = 0.0

            return coverage_scores

        except json.JSONDecodeError as e:
            self.logger.error(f"[Semantic] Failed to parse JSON: {e}")
            self.logger.debug(f"[Semantic] Raw response: {response[:500]}")
            # Return conservative scores
            return {cat: 0.0 for cat in fact_categories}

        except Exception as e:
            self.logger.error(f"[Semantic] Failed to extract coverage scores: {e}")
            return {cat: 0.0 for cat in fact_categories}

    def get_low_coverage_categories(
        self,
        coverage_scores: Dict[str, float],
        threshold: float = 0.5
    ) -> List[str]:
        """
        Get categories with coverage below threshold.

        Args:
            coverage_scores: Dict from analyze_coverage()
            threshold: Minimum coverage score (default: 0.5 = 50%)

        Returns:
            List of categories with low coverage, sorted by score (lowest first)
        """

        low_coverage = [
            (cat, score) for cat, score in coverage_scores.items()
            if score < threshold
        ]

        # Sort by score (lowest first)
        low_coverage.sort(key=lambda x: x[1])

        return [cat for cat, _ in low_coverage]

    def is_semantically_complete(
        self,
        coverage_scores: Dict[str, float],
        min_avg_coverage: float = 0.8
    ) -> bool:
        """
        Check if conversation is semantically complete.

        Args:
            coverage_scores: Dict from analyze_coverage()
            min_avg_coverage: Minimum average coverage (default: 0.8 = 80%)

        Returns:
            True if average coverage >= threshold
        """

        if not coverage_scores:
            return False

        avg_coverage = sum(coverage_scores.values()) / len(coverage_scores)

        return avg_coverage >= min_avg_coverage


# Singleton instance
_detector = None


def get_semantic_coverage_detector() -> SemanticCoverageDetector:
    """
    Get singleton instance of SemanticCoverageDetector.

    Returns:
        SemanticCoverageDetector instance
    """
    global _detector
    if _detector is None:
        _detector = SemanticCoverageDetector()
    return _detector
