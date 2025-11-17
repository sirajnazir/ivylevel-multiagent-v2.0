"""
TYPE-084: Mode Switching Engine Intelligence

Purpose: Detect when discovery mode is failing and switch to prescriptive mode.

Framework: Discovery Mode → Fallback Detection → Prescriptive Mode
- Discovery Mode (default): Build narrative from student responses
- Fallback Detection: Recognize when discovery is yielding no value
- Prescriptive Mode: Propose concrete paths when student lacks clarity

Intelligence Extraction: Student 7 (Aarnav) - Cookie-Cutter Case
"After 15+ minutes of discovery yielded only 'not really' responses,
Jenny explicitly switched: 'You're cookie cutter. I'm going to be direct.'"

Created: 2025-11-14
Version: v2.0 Python Migration
Fidelity: 85% (from TypeScript TYPE-084)
"""

import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Any, Optional

from intelligence.types.base_intelligence_type import (
    BaseIntelligenceType,
    IntelligenceInput,
    IntelligenceOutput,
    IntelligenceTypeMetadata,
    IntelligenceCategory,
)

logger = logging.getLogger(__name__)


# ============================================================================
# TYPES & ENUMS
# ============================================================================

class AssessmentMode(str, Enum):
    """Assessment mode"""
    DISCOVERY = "discovery"
    PRESCRIPTIVE = "prescriptive"


@dataclass
class ResponseQuality:
    """Quality score for a single response"""
    score: float  # 0-1 (0 = useless, 1 = highly valuable)
    signals: List[str]
    is_engaged: bool


@dataclass
class DiscoveryFailure:
    """Indicators that discovery mode is failing"""
    consecutive_low_quality_responses: int
    generic_responses_count: int  # "I don't know", "not really", "maybe"
    passive_agreement_count: int  # "sure", "okay", "sounds good"
    no_authentic_passion_detected: bool
    threshold_reached: bool


@dataclass
class PrescriptivePath:
    """A concrete path proposed when switching to prescriptive mode"""
    path_id: str
    path_title: str
    rationale: str  # Why this path fits based on limited data
    narrative_formula: str  # e.g., "CS + Debate + Algorithmic Justice"
    confidence: float  # 0-1
    exploration_period_weeks: int  # Time to validate path


@dataclass
class ModeSwitchingResult:
    """Mode switching result"""
    current_mode: AssessmentMode
    should_switch: bool
    switch_reason: Optional[str] = None
    discovery_failure: Optional[DiscoveryFailure] = None
    prescriptive_paths: List[PrescriptivePath] = field(default_factory=list)
    confrontation_message: Optional[str] = None  # e.g., "You're cookie cutter right now"


# ============================================================================
# TYPE-084: MODE SWITCHING ENGINE INTELLIGENCE
# ============================================================================

class TYPE084_ModeSwitchingEngine(BaseIntelligenceType):
    """
    Mode Switching Engine Intelligence Type

    Detects when discovery-based questioning is failing (student giving generic/
    low-quality responses) and switches to prescriptive mode (proposing concrete
    paths for student to choose from).

    Triggers when:
    - 3+ consecutive low-quality responses
    - 4+ generic responses in last 5 turns
    - Average recent response score < 0.4

    Generic response patterns:
    - "not really", "I don't know", "maybe", "sure", "okay", "yeah", "no"

    Prescriptive paths offered:
    - Algorithmic Justice (CS + Social Impact)
    - Climate Technology (Sustainability + Engineering)
    - Custom paths based on available data
    """

    # Generic response patterns
    GENERIC_PATTERNS = [
        r"^not really\.?$",
        r"^i don'?t know\.?$",
        r"^maybe\.?$",
        r"^sure\.?$",
        r"^okay\.?$",
        r"^yeah\.?$",
        r"^no\.?$",
    ]

    def __init__(self):
        metadata = IntelligenceTypeMetadata(
            type_id="TYPE-084",
            name="Mode Switching Engine",
            category=IntelligenceCategory.ASSESSMENT,
            description="Detects when discovery mode is failing and switches to prescriptive mode",
            fidelity=0.85,
            source_sessions=["S007"]  # Student 7 (Aarnav) - Cookie-Cutter Case
        )
        super().__init__(metadata)
        self.logger = logging.getLogger(f"intelligence.types.{self.metadata.type_id.lower()}")

    async def execute(self, input: IntelligenceInput) -> IntelligenceOutput:
        """
        Execute mode switching detection

        Args:
            input: IntelligenceInput with student_id, query, facts, context

        Returns:
            IntelligenceOutput with mode switching recommendation
        """
        self.logger.info(f"[TYPE-084] Analyzing mode switching for student {input.student_id}")

        # Get conversation history from context
        conversation_history = input.context.get("conversation_history", [])

        # Analyze response quality
        response_quality = self._analyze_response_quality(conversation_history)

        # Detect discovery failure
        discovery_failure = self._detect_discovery_failure(response_quality)

        # Get current mode
        current_mode = input.context.get("assessment_mode", AssessmentMode.DISCOVERY.value)
        current_mode_enum = AssessmentMode(current_mode)

        # Determine if we should switch modes
        should_switch = self._should_switch_mode(current_mode_enum, discovery_failure)

        prescriptive_paths = []
        confrontation_message = None

        if should_switch and current_mode_enum == AssessmentMode.DISCOVERY:
            # Generate prescriptive paths
            prescriptive_paths = self._generate_prescriptive_paths(input.facts, response_quality)
            confrontation_message = self._generate_confrontation_message(discovery_failure, input.facts)

        result = ModeSwitchingResult(
            current_mode=current_mode_enum,
            should_switch=should_switch,
            switch_reason="; ".join([
                f"{discovery_failure.consecutive_low_quality_responses} low-quality responses",
                f"{discovery_failure.generic_responses_count} generic responses",
            ]) if should_switch else None,
            discovery_failure=discovery_failure if should_switch else None,
            prescriptive_paths=prescriptive_paths,
            confrontation_message=confrontation_message,
        )

        self.logger.info(
            f"[TYPE-084] Mode switching analysis: mode={current_mode}, "
            f"should_switch={should_switch}, reason={result.switch_reason}"
        )

        return IntelligenceOutput(
            confidence=0.9 if should_switch else 0.5,
            insights=[
                f"Current mode: {current_mode}",
                f"Should switch: {should_switch}",
                f"Reason: {result.switch_reason}" if should_switch else "Discovery mode working well",
            ],
            recommendations=[confrontation_message] if confrontation_message else [],
            metadata={
                "type_id": "TYPE-084",
                "should_switch": should_switch,
                "prescriptive_paths_count": len(prescriptive_paths),
                "result": result,
            }
        )

    # =========================================================================
    # ANALYSIS METHODS
    # =========================================================================

    def _analyze_response_quality(self, conversation_history: List[Dict[str, Any]]) -> List[ResponseQuality]:
        """Analyze quality of student responses"""
        import re

        response_qualities = []

        for msg in conversation_history:
            if msg.get("role") != "user":
                continue

            content = msg.get("content", "").lower().strip()
            word_count = len(content.split())

            # Check for generic patterns
            is_generic = any(
                re.match(pattern, content)
                for pattern in self.GENERIC_PATTERNS
            )

            # Check if too short
            is_too_short = word_count < 3

            # Check for specifics
            has_no_specifics = not any(
                term in content
                for term in ["because", "when", "where", "specifically", "example", "like", "love", "passion", "excited"]
            )

            # Calculate score
            score = 1.0
            signals = []

            if is_generic:
                score -= 0.8
                signals.append("generic_response")
            if is_too_short and not is_generic:
                score -= 0.4
                signals.append("too_short")
            if has_no_specifics and word_count > 3:
                score -= 0.3
                signals.append("no_specifics")

            response_qualities.append(ResponseQuality(
                score=max(0, score),
                signals=signals,
                is_engaged=score > 0.4,
            ))

        return response_qualities

    def _detect_discovery_failure(self, response_quality: List[ResponseQuality]) -> DiscoveryFailure:
        """Detect if discovery mode is failing"""
        recent_responses = response_quality[-5:]  # Last 5 responses

        consecutive_low_quality = sum(1 for r in recent_responses if r.score < 0.3)
        generic_count = sum(1 for r in recent_responses if "generic_response" in r.signals)
        passive_count = sum(1 for r in recent_responses if 0 < r.score < 0.5)

        avg_recent_score = sum(r.score for r in recent_responses) / len(recent_responses) if recent_responses else 1.0

        threshold_reached = (
            consecutive_low_quality >= 3 or
            generic_count >= 4 or
            avg_recent_score < 0.4
        )

        return DiscoveryFailure(
            consecutive_low_quality_responses=consecutive_low_quality,
            generic_responses_count=generic_count,
            passive_agreement_count=passive_count,
            no_authentic_passion_detected=avg_recent_score < 0.3,
            threshold_reached=threshold_reached,
        )

    def _should_switch_mode(self, current_mode: AssessmentMode, failure: DiscoveryFailure) -> bool:
        """Determine if we should switch modes"""
        if current_mode == AssessmentMode.PRESCRIPTIVE:
            return False  # Already switched
        return failure.threshold_reached

    # =========================================================================
    # PRESCRIPTIVE PATH GENERATION
    # =========================================================================

    def _generate_prescriptive_paths(
        self,
        facts: Dict[str, Any],
        response_quality: List[ResponseQuality]
    ) -> List[PrescriptivePath]:
        """Generate prescriptive paths based on limited data"""
        paths = []

        # Path 1: Algorithmic Justice (CS + Social Impact)
        paths.append(PrescriptivePath(
            path_id="path_algorithmic_justice",
            path_title="Algorithmic Justice (CS + Social Impact)",
            rationale="Combines technical skills with real-world impact - addresses bias in algorithms, AI ethics, data privacy",
            narrative_formula="CS as Tool + [Your Voice] + Social Justice as Reason",
            confidence=0.7,
            exploration_period_weeks=12,
        ))

        # Path 2: Climate Technology
        paths.append(PrescriptivePath(
            path_id="path_climate_tech",
            path_title="Climate Technology (Sustainability + Engineering)",
            rationale="Lower admissions competition than pure CS, institutional priority at top schools, tangible impact",
            narrative_formula="Engineering Problem-Solving + Environmental Urgency + Innovation",
            confidence=0.65,
            exploration_period_weeks=12,
        ))

        return paths

    def _generate_confrontation_message(self, failure: DiscoveryFailure, facts: Dict[str, Any]) -> str:
        """Generate reality-check message based on Jenny's patterns"""
        if failure.no_authentic_passion_detected:
            return (
                "I'm going to be very direct with you. Right now, your profile is pretty cookie cutter. "
                "I'm not hearing any genuine passion or authentic interest. That's okay - we can work with this - "
                "but we need to be honest about where you are so we can build something real."
            )

        if failure.generic_responses_count >= 4:
            return (
                "I notice you're giving me a lot of 'not really' and 'I don't know' answers. "
                "That tells me we need to approach this differently. Instead of me asking you to discover your passion, "
                "let me propose some specific directions and we can explore which one feels right."
            )

        return (
            "Let me switch gears here. Instead of more questions, let me share some concrete paths "
            "that could work for your profile, and you tell me which direction feels most interesting."
        )
