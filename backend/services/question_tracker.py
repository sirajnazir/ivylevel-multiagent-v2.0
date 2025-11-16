"""
Question Tracker - Prevents duplicate questions in assessment flow

This module provides question tracking and deduplication to prevent
the assessment agent from asking the same questions repeatedly.

Features:
- In-memory and database persistence
- Similarity checking (70% threshold)
- Question normalization
- Session-based tracking

Created: 2025-11-15
Version: v2.1.3
"""

import logging
import hashlib
from difflib import SequenceMatcher
from datetime import datetime
from typing import List, Dict, Optional, Set
import json

logger = logging.getLogger(__name__)


class QuestionTracker:
    """
    Tracks questions asked to prevent duplicates

    Uses both exact matching and similarity checking to detect
    when questions are being repeated.
    """

    def __init__(self, student_id: str, db_session=None):
        """
        Initialize question tracker

        Args:
            student_id: Student identifier
            db_session: Database session for persistence (optional)
        """
        self.student_id = student_id
        self.db = db_session
        self.asked_questions: List[Dict[str, any]] = []
        self.normalized_cache: Set[str] = set()

        # Load previous questions if database available
        if self.db:
            self._load_previous_questions()

        logger.info(f"QuestionTracker initialized for student {student_id} with {len(self.asked_questions)} previous questions")

    def _load_previous_questions(self):
        """Load previously asked questions from database"""
        try:
            # For now, just initialize empty
            # Database integration can be added later
            logger.info("Database persistence not yet implemented, using in-memory only")

        except Exception as e:
            logger.error(f"Failed to load question history: {e}")

    def normalize_question(self, question: str) -> str:
        """
        Normalize question for comparison

        Args:
            question: Question text

        Returns:
            Normalized text (lowercase, no punctuation, sorted words)
        """
        # Convert to lowercase
        normalized = question.lower().strip()

        # Remove punctuation
        normalized = ''.join(c for c in normalized if c.isalnum() or c.isspace())

        # Normalize whitespace
        normalized = ' '.join(normalized.split())

        return normalized

    def calculate_similarity(self, q1: str, q2: str) -> float:
        """
        Calculate similarity between two questions

        Args:
            q1: First question (normalized)
            q2: Second question (normalized)

        Returns:
            Similarity score (0.0 to 1.0)
        """
        return SequenceMatcher(None, q1, q2).ratio()

    def is_question_asked(self, question: str, threshold: float = 0.70) -> bool:
        """
        Check if a question has been asked before

        Args:
            question: Question to check
            threshold: Similarity threshold (default 0.70)

        Returns:
            True if similar question was asked before
        """
        normalized = self.normalize_question(question)

        # Quick exact match check
        if normalized in self.normalized_cache:
            logger.warning(f"Exact match found for question: {question[:50]}...")
            return True

        # Similarity check
        for asked in self.asked_questions:
            similarity = self.calculate_similarity(normalized, asked['normalized'])
            if similarity > threshold:
                logger.warning(
                    f"Similar question detected (similarity: {similarity:.2%})\n"
                    f"  New: {question[:50]}...\n"
                    f"  Previous: {asked['text'][:50]}..."
                )
                return True

        return False

    def add_question(self, question: str, phase: int = None, layer: int = None):
        """
        Add a question to the tracking history

        Args:
            question: Question that was asked
            phase: Current assessment phase
            layer: Current assessment layer
        """
        normalized = self.normalize_question(question)

        # Add to in-memory cache
        question_record = {
            'text': question,
            'normalized': normalized,
            'asked_at': datetime.now(),
            'phase': phase,
            'layer': layer
        }

        self.asked_questions.append(question_record)
        self.normalized_cache.add(normalized)

        logger.debug(f"Added question to history: {question[:50]}... (Total: {len(self.asked_questions)})")

    def get_all_questions(self) -> List[str]:
        """
        Get all questions asked in this session

        Returns:
            List of question texts
        """
        return [q['text'] for q in self.asked_questions]

    def get_question_count(self) -> int:
        """
        Get count of questions asked

        Returns:
            Number of questions
        """
        return len(self.asked_questions)

    def clear_history(self):
        """Clear question history (for testing)"""
        self.asked_questions.clear()
        self.normalized_cache.clear()
        logger.info(f"Cleared question history for student {self.student_id}")

    def get_recent_questions(self, count: int = 5) -> List[str]:
        """
        Get most recent questions asked

        Args:
            count: Number of recent questions

        Returns:
            List of recent question texts
        """
        return [q['text'] for q in self.asked_questions[-count:]]

    def export_history(self) -> Dict:
        """
        Export question history as dictionary

        Returns:
            Dictionary with question history
        """
        return {
            'student_id': self.student_id,
            'total_questions': len(self.asked_questions),
            'questions': [
                {
                    'text': q['text'],
                    'phase': q.get('phase'),
                    'layer': q.get('layer'),
                    'asked_at': q['asked_at'].isoformat() if isinstance(q['asked_at'], datetime) else q['asked_at']
                }
                for q in self.asked_questions
            ]
        }


# Fallback questions for when all generated questions are duplicates
FALLBACK_QUESTIONS = [
    "Tell me more about your interests outside of academics.",
    "What are you most proud of accomplishing recently?",
    "Describe a challenge you've overcome this year.",
    "What motivates you to pursue your goals?",
    "How do you spend your free time when not studying?",
    "What skills would you like to develop further?",
    "Tell me about a project or activity you're passionate about.",
    "What are your thoughts on your college preferences?",
    "Describe your ideal learning environment.",
    "What impact do you want to make in your community?",
    "What's something unique about your perspective or experiences?",
    "How do you handle stress or pressure?",
    "What would your friends say makes you stand out?",
    "Tell me about a time you took initiative.",
    "What questions do you have about the college process?",
    "How has your background shaped your goals?",
    "What excites you most about your future?",
    "Describe a moment when you felt truly engaged in learning.",
    "What values guide your decisions?",
    "How do you define success for yourself?"
]


def get_unique_fallback(tracker: QuestionTracker) -> Optional[str]:
    """
    Get a fallback question that hasn't been asked

    Args:
        tracker: QuestionTracker instance

    Returns:
        Unique fallback question or None if all used
    """
    for question in FALLBACK_QUESTIONS:
        if not tracker.is_question_asked(question):
            return question

    # If all fallbacks used, generate a generic one
    return "What else would you like to share about your journey so far?"
