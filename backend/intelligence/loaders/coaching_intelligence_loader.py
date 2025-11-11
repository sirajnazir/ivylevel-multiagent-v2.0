"""
CoachingIntelligenceLoader - Unified Interface to All IvyLevel Intelligence

This loader combines:
1. KB Chips (281 files, 930+ intelligence chips)
2. EQ Chips (102 files, Jenny's coaching DNA)
3. Coaching Frameworks (extracted from both sources)

Provides high-level access to:
- Silver bullets by topic/phase
- Coaching techniques by situation
- Jenny's tone profile
- Phase-specific guidance
- Response patterns

CRITICAL: THIS is what makes IvyLevel different from generic AI tutors.
All agents should use this loader to access coaching intelligence.
"""

import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

from .chip_loader import ChipLoader, get_chip_loader, SilverBullet
from .eq_chip_loader import EQChipLoader, get_eq_chip_loader, Utterance

logger = logging.getLogger(__name__)


@dataclass
class CoachingFramework:
    """A reusable coaching framework extracted from chips"""
    framework_name: str
    description: str
    when_to_use: str
    steps: List[str]
    exemplars: List[str]
    source_weeks: List[int]
    category: str  # "assessment", "motivation", "decision_making", etc.


@dataclass
class PhaseGuidance:
    """Phase-specific coaching guidance"""
    phase: str
    phase_name: str
    key_focus: str
    common_challenges: List[str]
    coaching_approaches: List[str]
    silver_bullets: List[SilverBullet]
    example_utterances: List[Utterance]


class CoachingIntelligenceLoader:
    """
    Unified access to all IvyLevel coaching intelligence

    Usage:
        loader = CoachingIntelligenceLoader()

        # Get coaching for a specific situation
        guidance = loader.get_coaching_for_situation("student_stuck_on_essay")

        # Get Jenny's tone profile
        tone = loader.get_jenny_tone_profile()

        # Get phase-specific guidance
        p1_guidance = loader.get_phase_guidance("P1-FOUNDATION")

        # Search for specific coaching
        results = loader.search_coaching("SAT retake")
    """

    def __init__(
        self,
        chip_loader: Optional[ChipLoader] = None,
        eq_loader: Optional[EQChipLoader] = None
    ):
        """
        Initialize coaching intelligence loader

        Args:
            chip_loader: ChipLoader instance (uses global singleton if None)
            eq_loader: EQChipLoader instance (uses global singleton if None)
        """
        self.chip_loader = chip_loader or get_chip_loader()
        self.eq_loader = eq_loader or get_eq_chip_loader()

        self.frameworks: Dict[str, CoachingFramework] = {}
        self.phase_guidance: Dict[str, PhaseGuidance] = {}

        self._extract_frameworks()
        self._build_phase_guidance()

        logger.info("[COACHING_INTEL] CoachingIntelligenceLoader initialized")

    def _extract_frameworks(self):
        """Extract reusable coaching frameworks from chips"""
        # Common coaching frameworks discovered in v10 data

        # Framework 1: SAT/Test Strategy Decision Framework
        sat_framework = CoachingFramework(
            framework_name="test_retake_decision",
            description="Framework for deciding whether to retake SAT/ACT",
            when_to_use="Student or parent wants to retake test despite good score",
            steps=[
                "1. Acknowledge the good score",
                "2. Apply the '3 times rule' (3 = prepared, 4+ = desperate)",
                "3. Calculate improvement threshold (need 50-60 points to matter)",
                "4. Show tier analysis (same tier vs different tier)",
                "5. Redirect to 'amazing story > higher score'"
            ],
            exemplars=[
                "For USC, UCI, UCLA - 1500 will be really good",
                "Stanford test optional, average was 1505",
                "More tests = diminishing returns"
            ],
            source_weeks=[44],
            category="decision_making"
        )
        self.frameworks["test_retake_decision"] = sat_framework

        # Framework 2: Passion Discovery Framework
        passion_framework = CoachingFramework(
            framework_name="passion_discovery",
            description="Framework for uncovering student's true interests",
            when_to_use="Initial assessment, student uncertain about interests",
            steps=[
                "1. Ask about multiple interests separately",
                "2. Listen for the 'light up' moment",
                "3. Find the connection between seemingly disparate interests",
                "4. Reflect back the unified theme",
                "5. Reinforce identity around that theme"
            ],
            exemplars=[
                "I see the connection between film and CS. You like to bring things to life.",
                "Code can be a medium for sharing stories.",
                "You like to share stories."
            ],
            source_weeks=[1],
            category="assessment"
        )
        self.frameworks["passion_discovery"] = passion_framework

        # Framework 3: Challenge Question Redirect
        challenge_framework = CoachingFramework(
            framework_name="challenge_question_redirect",
            description="Use questions to challenge assumptions and redirect",
            when_to_use="Student pursuing wrong path, need to redirect without saying 'no'",
            steps=[
                "1. Don't say 'no' directly",
                "2. Ask a challenging question",
                "3. Let student arrive at conclusion",
                "4. Provide alternative path",
                "5. Show why alternative is better"
            ],
            exemplars=[
                "Do you have to go to an entrepreneurship program to be a leader?",
                "What if you could show leadership through your film project instead?"
            ],
            source_weeks=[1],
            category="redirection"
        )
        self.frameworks["challenge_question_redirect"] = challenge_framework

        # Framework 4: Gap Identification
        gap_framework = CoachingFramework(
            framework_name="gap_identification",
            description="Identify missing components in student profile",
            when_to_use="After assessing current activities, need to find gaps",
            steps=[
                "1. Acknowledge strengths first",
                "2. Identify specific missing element",
                "3. Explain why it matters",
                "4. Show how to fill the gap",
                "5. Connect to student's existing interests"
            ],
            exemplars=[
                "Looking at your extracurricular profile, it's very strong.",
                "But the component you're missing is this element of community service.",
                "Colleges want to see you giving back."
            ],
            source_weeks=[1],
            category="assessment"
        )
        self.frameworks["gap_identification"] = gap_framework

        logger.info(f"[COACHING_INTEL] Extracted {len(self.frameworks)} coaching frameworks")

    def _build_phase_guidance(self):
        """Build phase-specific coaching guidance"""

        # Phase 1: Foundation
        p1_bullets = self.chip_loader.get_silver_bullets_by_phase("P1-FOUNDATION")
        p1_utterances = [u for u in self.eq_loader.all_utterances
                         if u.turn <= 200]  # Early weeks

        self.phase_guidance["P1-FOUNDATION"] = PhaseGuidance(
            phase="P1-FOUNDATION",
            phase_name="Foundation & Assessment",
            key_focus="Diagnostic assessment, passion discovery, gap identification",
            common_challenges=[
                "Student unsure of interests",
                "Profile gaps not obvious",
                "Parent-student misalignment",
                "Time constraints not visible yet"
            ],
            coaching_approaches=[
                "Use rapid assessment framework",
                "Listen for 'light up' moments",
                "Find connections between interests",
                "Identify profile gaps early",
                "Set realistic timeline expectations"
            ],
            silver_bullets=p1_bullets,
            example_utterances=p1_utterances[:50]
        )

        # Phase 3: Junior (most data available)
        p3_bullets = self.chip_loader.get_silver_bullets_by_phase("P3-JUNIOR")
        p3_utterances = [u for u in self.eq_loader.all_utterances
                         if 200 <= u.turn <= 600]

        self.phase_guidance["P3-JUNIOR"] = PhaseGuidance(
            phase="P3-JUNIOR",
            phase_name="Test Completion & Awards Focus",
            key_focus="Test strategy, award applications, summer programs",
            common_challenges=[
                "Test retake decisions",
                "Award application overload",
                "Summer program choices",
                "Time pressure mounting",
                "Parent anxiety increasing"
            ],
            coaching_approaches=[
                "Apply test retake framework",
                "Prioritize high-ROI awards",
                "Focus on narrative over numbers",
                "Manage parent expectations",
                "Strategic consolidation"
            ],
            silver_bullets=p3_bullets,
            example_utterances=p3_utterances[:50]
        )

        logger.info(f"[COACHING_INTEL] Built guidance for {len(self.phase_guidance)} phases")

    def get_jenny_tone_profile(self) -> Dict[str, Any]:
        """
        Get Jenny's aggregate tone profile from EQ chips

        Returns:
            Dictionary with:
            - warmth_frequency: How often Jenny uses warmth
            - celebration_frequency: How often she celebrates
            - top_move_types: Her most common coaching moves
            - example_phrases: Actual phrases Jenny uses
        """
        return self.eq_loader.get_jenny_tone_profile()

    def get_phase_guidance(self, phase: str) -> Optional[PhaseGuidance]:
        """Get coaching guidance for a specific phase"""
        return self.phase_guidance.get(phase)

    def get_coaching_framework(self, framework_name: str) -> Optional[CoachingFramework]:
        """Get a specific coaching framework"""
        return self.frameworks.get(framework_name)

    def get_all_frameworks(self) -> List[CoachingFramework]:
        """Get all available coaching frameworks"""
        return list(self.frameworks.values())

    def get_frameworks_by_category(self, category: str) -> List[CoachingFramework]:
        """Get frameworks for a specific category (assessment, decision_making, etc.)"""
        return [f for f in self.frameworks.values() if f.category == category]

    def search_coaching(self, query: str) -> Dict[str, Any]:
        """
        Search across all coaching intelligence

        Args:
            query: Search term (e.g., "SAT", "essay", "awards")

        Returns:
            Dictionary with:
            - silver_bullets: Matching silver bullets
            - frameworks: Matching frameworks
            - utterances: Matching example utterances
        """
        query_lower = query.lower()

        # Search silver bullets
        matching_bullets = self.chip_loader.search_silver_bullets(query)

        # Search frameworks
        matching_frameworks = [
            f for f in self.frameworks.values()
            if query_lower in f.framework_name.lower() or
               query_lower in f.description.lower()
        ]

        # Search utterances
        matching_utterances = [
            u for u in self.eq_loader.all_utterances
            if query_lower in u.text.lower() and u.speaker == "Jenny"
        ][:20]  # Limit to 20

        return {
            "silver_bullets": matching_bullets,
            "frameworks": matching_frameworks,
            "utterances": matching_utterances,
            "total_results": len(matching_bullets) + len(matching_frameworks) + len(matching_utterances)
        }

    def get_warmth_examples(self) -> List[str]:
        """Get example utterances demonstrating Jenny's warmth"""
        warmth_utterances = self.eq_loader.get_utterances_with_cue("warmth")
        return [u.text for u in warmth_utterances[:20] if u.speaker == "Jenny"]

    def get_celebration_examples(self) -> List[str]:
        """Get example utterances demonstrating Jenny's celebration style"""
        celebration_utterances = self.eq_loader.get_utterances_with_cue("celebration")
        return [u.text for u in celebration_utterances[:20] if u.speaker == "Jenny"]

    def get_challenge_question_examples(self) -> List[str]:
        """Get examples of Jenny's challenge questions"""
        challenge_utterances = self.eq_loader.get_utterances_by_move_type("challenge_question")
        return [u.text for u in challenge_utterances if u.speaker == "Jenny"]

    def get_connection_synthesis_examples(self) -> List[str]:
        """Get examples of Jenny synthesizing connections"""
        synthesis_utterances = self.eq_loader.get_utterances_by_move_type("connection_synthesis")
        return [u.text for u in synthesis_utterances if u.speaker == "Jenny"]

    def get_coaching_for_situation(self, situation: str) -> Dict[str, Any]:
        """
        Get coaching guidance for a specific situation

        Args:
            situation: E.g., "student_stuck_on_essay", "test_retake_decision",
                      "parent_pressure", "time_management"

        Returns:
            Dictionary with relevant frameworks, examples, and guidance
        """
        situation_map = {
            "student_stuck_on_essay": ["essay", "writing"],
            "test_retake_decision": ["SAT", "test", "retake"],
            "parent_pressure": ["parent", "pressure", "expectation"],
            "time_management": ["time", "deadline", "schedule"],
            "passion_unclear": ["passion", "interest", "discover"],
            "award_selection": ["award", "competition"],
            "college_list": ["college", "university", "application"],
        }

        # Get search queries for this situation
        queries = situation_map.get(situation, [situation])

        # Search across all queries
        all_results = {
            "silver_bullets": [],
            "frameworks": [],
            "utterances": []
        }

        for query in queries:
            results = self.search_coaching(query)
            all_results["silver_bullets"].extend(results["silver_bullets"])
            all_results["frameworks"].extend(results["frameworks"])
            all_results["utterances"].extend(results["utterances"])

        # Deduplicate
        all_results["silver_bullets"] = list(set(all_results["silver_bullets"]))
        all_results["frameworks"] = list(set(all_results["frameworks"]))

        return all_results

    def get_stats(self) -> Dict[str, Any]:
        """Get comprehensive statistics"""
        chip_stats = self.chip_loader.get_stats()
        eq_stats = self.eq_loader.get_stats()

        return {
            "kb_chips": chip_stats,
            "eq_chips": eq_stats,
            "frameworks": len(self.frameworks),
            "phase_guidance": len(self.phase_guidance),
            "total_intelligence": {
                "silver_bullets": chip_stats["silver_bullets"],
                "coaching_techniques": chip_stats["coaching_techniques"],
                "eq_utterances": eq_stats["total_utterances"],
                "frameworks": len(self.frameworks)
            }
        }


# Global singleton
_coaching_intelligence_loader: Optional[CoachingIntelligenceLoader] = None


def get_coaching_intelligence_loader() -> CoachingIntelligenceLoader:
    """Get global CoachingIntelligenceLoader singleton"""
    global _coaching_intelligence_loader
    if _coaching_intelligence_loader is None:
        _coaching_intelligence_loader = CoachingIntelligenceLoader()
    return _coaching_intelligence_loader
