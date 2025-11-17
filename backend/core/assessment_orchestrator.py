"""
Assessment Intelligence Orchestrator v2.6.0

Orchestrates execution of all 6 assessment intelligence types:
- TYPE-080: Four-Phase Assessment Flow (always)
- TYPE-081: IvyScore Calculation (when discovery ≥70%)
- TYPE-082: Gap Analysis Engine (after IvyScore)
- TYPE-083: Potential Indicator Extraction (when facts ≥25)
- TYPE-084: Mode-Switching Engine (continuous)
- TYPE-085: Rubric Scoring Engine (when narrative ≥70%)

Fixes BUG #016 by enabling multi-intelligence execution beyond just TYPE-080.
v2.6.0: Uses IntelligenceExecutorRegistry for clean separation of DB metadata and executable code.

Created: 2025-11-16
Version: 2.6.0
"""

import logging
import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime

from intelligence.types.base_intelligence_type import IntelligenceInput, IntelligenceOutput
from intelligence.executor_registry import get_executor_registry

logger = logging.getLogger(__name__)

# ============================================================================
# ORCHESTRATION MODELS
# ============================================================================

@dataclass
class IntelligenceExecution:
    """Record of executing one intelligence type"""
    type_id: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    success: bool = False
    output: Optional[IntelligenceOutput] = None
    error: Optional[str] = None
    duration_ms: float = 0.0


@dataclass
class OrchestrationResult:
    """Combined result from orchestrating multiple intelligence types"""

    # Primary output (from TYPE-080)
    adaptive_questions: List[Any] = field(default_factory=list)
    current_phase: str = "discovery"
    phase_completion: float = 0.0

    # Scoring outputs (TYPE-081, TYPE-085)
    ivy_score: Optional[float] = None
    rubric_score: Optional[float] = None
    competitiveness_tier: Optional[str] = None
    dimension_scores: List[Dict[str, Any]] = field(default_factory=list)

    # Analysis outputs (TYPE-082, TYPE-083)
    gaps: List[Dict[str, Any]] = field(default_factory=list)
    p0_gaps: List[Dict[str, Any]] = field(default_factory=list)
    quick_wins: List[Dict[str, Any]] = field(default_factory=list)
    hidden_strengths: List[Dict[str, Any]] = field(default_factory=list)
    untapped_opportunities: List[Dict[str, Any]] = field(default_factory=list)

    # Mode switching (TYPE-084)
    should_switch_mode: bool = False
    current_mode: str = "discovery"
    prescriptive_message: Optional[str] = None
    prescriptive_paths: List[Dict[str, Any]] = field(default_factory=list)

    # Metadata
    executions: List[IntelligenceExecution] = field(default_factory=list)
    insights: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    total_execution_time_ms: float = 0.0


# ============================================================================
# ORCHESTRATOR
# ============================================================================

class AssessmentOrchestrator:
    """
    Orchestrates all 6 assessment intelligence types with conditional execution

    Execution Strategy:
    1. TYPE-080: Always runs (primary adaptive questions)
    2. TYPE-084: Always checks (mode switching detection)
    3. TYPE-083: If facts ≥25 (potential indicators)
    4. TYPE-081: If facts ≥30 and phase ≥2 (IvyScore)
    5. TYPE-082: After TYPE-081 (gap analysis)
    6. TYPE-085: If phase ≥3 (rubric scoring)

    This enables the full hybrid architecture:
    Database → Python → Intelligence → LLM (fallback) → EQ Enhancement
    """

    def __init__(self, intelligence_registry):
        """
        Initialize orchestrator with intelligence registry

        v2.6.0: Uses IntelligenceExecutorRegistry instead of manual registration

        Args:
            intelligence_registry: IntelligenceRegistry instance from database
        """
        self.registry = intelligence_registry

        # ✅ v2.6.0: Use executor registry instead of manual mapping
        self.executor_registry = get_executor_registry()

        available_types = self.executor_registry.get_available_types()
        logger.info(
            f"[ORCHESTRATOR] Registered {len(available_types)} intelligence types: {available_types}"
        )

    async def orchestrate(
        self,
        student_id: str,
        message: str,
        facts: Any,  # FactSet
        phase: int,
        layer: int,
        context: Dict[str, Any]
    ) -> OrchestrationResult:
        """
        Orchestrate multiple intelligence types based on conditions

        Args:
            student_id: Student identifier
            message: Current user message
            facts: FactSet with all collected facts
            phase: Current assessment phase (1-4)
            layer: Current conversation layer (1-27)
            context: Additional context (conversation history, etc.)

        Returns:
            OrchestrationResult with outputs from all executed types
        """

        start_time = time.time()
        result = OrchestrationResult()

        # Build base intelligence input
        facts_dict = {}
        if hasattr(facts, 'facts'):
            for fact in facts.facts:
                facts_dict[fact.kind] = fact.value

        facts_count = len(facts_dict)

        base_input = IntelligenceInput(
            student_id=student_id,
            query=message,
            facts=facts_dict,
            context={
                'phase': phase,
                'layer': layer,
                'facts_count': facts_count,
                'conversation_history': context.get('conversation_history', [])
            }
        )

        logger.info(
            f"[ORCHESTRATE] Starting for student {student_id} - "
            f"Phase {phase}, Layer {layer}, Facts: {facts_count}"
        )

        # ========================================================================
        # STEP 1: TYPE-080 (Always Execute - Primary Questions)
        # ========================================================================

        type_080_exec = await self._execute_type('TYPE-080', base_input)
        result.executions.append(type_080_exec)

        if type_080_exec.success and type_080_exec.output:
            result.adaptive_questions = type_080_exec.output.next_questions or []
            result.insights.extend(type_080_exec.output.insights or [])
            result.recommendations.extend(type_080_exec.output.recommendations or [])

            # Extract TYPE-080 metadata
            if type_080_exec.output.metadata:
                result.current_phase = type_080_exec.output.metadata.get('current_phase', 'discovery')
                result.phase_completion = type_080_exec.output.metadata.get('overall_completion', 0.0)

            logger.info(
                f"[ORCHESTRATE] TYPE-080 ✓ - "
                f"Questions: {len(result.adaptive_questions)}, "
                f"Phase: {result.current_phase}, "
                f"Completion: {result.phase_completion:.0f}%"
            )
        else:
            logger.warning(f"[ORCHESTRATE] TYPE-080 failed: {type_080_exec.error}")

        # ========================================================================
        # STEP 2: TYPE-084 (Mode-Switching - Always Check)
        # ========================================================================

        if self._should_check_mode_switch(context):
            logger.info("[ORCHESTRATE] Checking for mode switch (TYPE-084)...")
            type_084_exec = await self._execute_type('TYPE-084', base_input)
            result.executions.append(type_084_exec)

            if type_084_exec.success and type_084_exec.output:
                if type_084_exec.output.metadata.get('should_switch'):
                    result.should_switch_mode = True
                    result.current_mode = type_084_exec.output.metadata.get('current_mode', 'prescriptive')
                    result.prescriptive_message = type_084_exec.output.response
                    result.prescriptive_paths = type_084_exec.output.metadata.get('prescriptive_paths', [])

                    logger.warning(
                        f"[ORCHESTRATE] TYPE-084 ✓ - MODE SWITCH to {result.current_mode}: "
                        f"{type_084_exec.output.metadata.get('switch_reason', 'unknown')}"
                    )

        # ========================================================================
        # STEP 3: TYPE-083 (Potential Indicators - If Facts ≥25)
        # ========================================================================

        if facts_count >= 25:
            logger.info("[ORCHESTRATE] Executing TYPE-083 (Potential Indicators)...")
            type_083_exec = await self._execute_type('TYPE-083', base_input)
            result.executions.append(type_083_exec)

            if type_083_exec.success and type_083_exec.output:
                result.hidden_strengths = type_083_exec.output.metadata.get('hidden_strengths', [])
                result.untapped_opportunities = type_083_exec.output.metadata.get('untapped_opportunities', [])
                result.insights.extend(type_083_exec.output.insights or [])

                logger.info(
                    f"[ORCHESTRATE] TYPE-083 ✓ - "
                    f"Hidden Strengths: {len(result.hidden_strengths)}, "
                    f"Opportunities: {len(result.untapped_opportunities)}"
                )

        # ========================================================================
        # STEP 4: TYPE-081 (IvyScore - If Facts ≥30 and Phase ≥2)
        # ========================================================================

        discovery_completion = 0
        if type_080_exec.success and type_080_exec.output:
            phase_statuses = type_080_exec.output.metadata.get('phase_statuses', {})
            if 'discovery' in phase_statuses:
                discovery_completion = phase_statuses['discovery'].get('completion', 0)

        if discovery_completion >= 70:
            logger.info("[ORCHESTRATE] Executing TYPE-081 (IvyScore Calculation)...")
            type_081_exec = await self._execute_type('TYPE-081', base_input)
            result.executions.append(type_081_exec)

            if type_081_exec.success and type_081_exec.output:
                result.ivy_score = type_081_exec.output.metadata.get('ivy_score')
                result.competitiveness_tier = type_081_exec.output.metadata.get('competitiveness_tier')
                result.dimension_scores = type_081_exec.output.metadata.get('dimension_scores', [])
                result.insights.extend(type_081_exec.output.insights or [])

                logger.info(
                    f"[ORCHESTRATE] TYPE-081 ✓ - "
                    f"IvyScore: {result.ivy_score}/100 ({result.competitiveness_tier})"
                )

                # ================================================================
                # STEP 5: TYPE-082 (Gap Analysis - After IvyScore)
                # ================================================================

                logger.info("[ORCHESTRATE] Executing TYPE-082 (Gap Analysis)...")

                # Build input with IvyScore context
                input_with_ivyscore = IntelligenceInput(
                    student_id=student_id,
                    query=message,
                    facts=facts_dict,
                    context={
                        **base_input.context,
                        'ivy_score': result.ivy_score,
                        'dimension_scores': result.dimension_scores
                    }
                )

                type_082_exec = await self._execute_type('TYPE-082', input_with_ivyscore)
                result.executions.append(type_082_exec)

                if type_082_exec.success and type_082_exec.output:
                    result.gaps = type_082_exec.output.metadata.get('gaps', [])
                    result.p0_gaps = type_082_exec.output.metadata.get('p0_gaps', [])
                    result.quick_wins = type_082_exec.output.metadata.get('quick_wins', [])
                    result.recommendations.extend(type_082_exec.output.recommendations or [])

                    logger.info(
                        f"[ORCHESTRATE] TYPE-082 ✓ - "
                        f"P0 Gaps: {len(result.p0_gaps)}, "
                        f"Quick Wins: {len(result.quick_wins)}"
                    )

        # ========================================================================
        # STEP 6: TYPE-085 (Rubric Scoring - If Narrative ≥70%)
        # ========================================================================

        narrative_completion = 0
        if type_080_exec.success and type_080_exec.output:
            phase_statuses = type_080_exec.output.metadata.get('phase_statuses', {})
            if 'narrative' in phase_statuses:
                narrative_completion = phase_statuses['narrative'].get('completion', 0)

        if narrative_completion >= 70:
            logger.info("[ORCHESTRATE] Executing TYPE-085 (Rubric Scoring)...")
            type_085_exec = await self._execute_type('TYPE-085', base_input)
            result.executions.append(type_085_exec)

            if type_085_exec.success and type_085_exec.output:
                result.rubric_score = type_085_exec.output.metadata.get('total_score')
                result.insights.extend(type_085_exec.output.insights or [])

                logger.info(
                    f"[ORCHESTRATE] TYPE-085 ✓ - "
                    f"Rubric Score: {result.rubric_score}/50"
                )

        # ========================================================================
        # FINALIZE
        # ========================================================================

        result.total_execution_time_ms = (time.time() - start_time) * 1000

        logger.info(
            f"[ORCHESTRATE] Complete - "
            f"Executed {len(result.executions)} types in {result.total_execution_time_ms:.0f}ms"
        )

        return result

    def _should_check_mode_switch(self, context: Dict[str, Any]) -> bool:
        """
        Determine if we should check for mode switching

        Checks conversation history for low-quality response patterns
        """
        history = context.get('conversation_history', [])
        if len(history) < 5:
            return False

        # Check recent messages for low-quality indicators
        low_quality_count = 0
        low_quality_phrases = [
            'not really', "don't know", 'idk', 'maybe', 'i guess',
            'sure', 'okay', 'fine', 'whatever'
        ]

        for msg in history[-5:]:
            msg_lower = str(msg).lower()
            if len(msg_lower) < 20 or any(phrase in msg_lower for phrase in low_quality_phrases):
                low_quality_count += 1

        return low_quality_count >= 3

    async def _execute_type(
        self,
        type_id: str,
        input_data: IntelligenceInput
    ) -> IntelligenceExecution:
        """
        Execute a single intelligence type

        v2.6.0: Uses executor registry for clean separation between
        database metadata and executable Python classes.

        Args:
            type_id: Intelligence type ID (e.g., 'TYPE-080')
            input_data: Intelligence input

        Returns:
            IntelligenceExecution record
        """

        execution = IntelligenceExecution(
            type_id=type_id,
            started_at=datetime.now()
        )

        try:
            # ✅ v3.3.3 FIX: Execute using executor registry WITHOUT metadata
            # The executor_registry doesn't need metadata - implementation classes
            # have fallback defaults (see TYPE080 lines 92-104)
            # Previously this was loading implementation instances as "metadata" which crashed
            output = await self.executor_registry.execute(
                type_id=type_id,
                input_data=input_data,
                metadata=None  # v3.3.3: Always None - implementations have defaults
            )

            if output:
                execution.output = output
                execution.success = True
                logger.debug(f"[EXECUTE] {type_id} executed successfully")
            else:
                execution.error = "No output returned (type may not be implemented)"
                execution.success = False
                logger.debug(f"[EXECUTE] {type_id} returned no output")

        except Exception as e:
            logger.error(f"[EXECUTE] {type_id} error: {e}", exc_info=True)
            execution.error = str(e)
            execution.success = False

        execution.completed_at = datetime.now()
        execution.duration_ms = (
            (execution.completed_at - execution.started_at).total_seconds() * 1000
        )

        return execution
