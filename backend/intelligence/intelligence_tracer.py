"""
IntelligenceTracer v2.0 - Comprehensive Debug Tracing for v2 Agents

Provides comprehensive debug tracing for v2 agents, ported from v1.6 with
enhancements for the new architecture.

Features:
- 18 trace categories (STATE, INTEL, PHASE, DB, LLM, QUESTION, FACT, WELCOME, MESSAGE, API,
  LOOP, TRANSITION, VALIDATION, CHIP, FRAMEWORK, EQPROFILE, PROVENANCE, INTEL_TYPE)
- Automatic timestamp tracking
- Metadata support for detailed debugging
- Database persistence for longitudinal analysis
- Session-based accumulation for frontend display

Usage:
    tracer = IntelligenceTracer(student_id="new-huda", agent_type="assessment", db_session=db)
    tracer.add_trace("STATE", "Phase transition", {"from": 1, "to": 2})
    tracer.log_fact_extraction([{"kind": "grade", "value": "10th"}])
    traces = tracer.get_all_traces()
"""

import json
import time
from datetime import datetime
from typing import Any, Dict, List, Optional
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class TraceCategory(Enum):
    """Trace categories matching v1.6"""
    STATE = "STATE"
    INTEL = "INTEL"
    PHASE = "PHASE"
    DB = "DB"
    LLM = "LLM"
    QUESTION = "QUESTION"
    FACT = "FACT"
    WELCOME = "WELCOME"
    MESSAGE = "MESSAGE"
    API = "API"
    LOOP = "LOOP"
    TRANSITION = "TRANSITION"
    VALIDATION = "VALIDATION"
    CHIP = "CHIP"
    FRAMEWORK = "FRAMEWORK"
    EQPROFILE = "EQPROFILE"
    PROVENANCE = "PROVENANCE"
    INTEL_TYPE = "INTEL_TYPE"


class IntelligenceTracer:
    """
    Tracks all intelligence operations for transparency and debugging.
    Accumulates traces throughout request lifecycle.
    """

    def __init__(self, student_id: str, agent_type: str, db_session=None):
        """
        Initialize intelligence tracer.

        Args:
            student_id: ID of student being assessed
            agent_type: Type of agent (e.g., "assessment", "gameplan")
            db_session: Optional database session for persistence
        """
        self.student_id = student_id
        self.agent_type = agent_type
        self.db_session = db_session
        self.traces: List[Dict[str, Any]] = []
        self.start_time = time.time()

        # Track current response intelligence (for citations)
        self.current_chips = []
        self.current_frameworks = []
        self.current_eq_stats = {}
        self.current_provenance = []
        self.current_intel_types = []

    def add_trace(self, category: str, message: str, metadata: Optional[Dict] = None):
        """
        Add a trace event.

        Args:
            category: Trace category (see TraceCategory enum)
            message: Human-readable message
            metadata: Optional metadata dictionary

        Returns:
            The created trace dictionary
        """
        trace = {
            "timestamp": datetime.utcnow().isoformat(),
            "elapsed_ms": int((time.time() - self.start_time) * 1000),
            "category": category,
            "message": message,
            "metadata": metadata or {}
        }

        self.traces.append(trace)

        # Also persist to database if session available
        if self.db_session:
            self._persist_trace(trace)

        return trace

    def log_state_transition(self, from_phase: int, from_layer: int,
                            to_phase: int, to_layer: int, reason: str):
        """Log state transition"""
        self.add_trace(
            TraceCategory.STATE.value,
            f"State transition: Phase {from_phase} Layer {from_layer} → Phase {to_phase} Layer {to_layer}",
            {
                "from": {"phase": from_phase, "layer": from_layer},
                "to": {"phase": to_phase, "layer": to_layer},
                "reason": reason
            }
        )

    def log_fact_extraction(self, facts: List[Dict], source: str = "user_message"):
        """Log fact extraction"""
        if not facts:
            return

        self.add_trace(
            TraceCategory.FACT.value,
            f"Extracted {len(facts)} facts from {source}",
            {
                "count": len(facts),
                "facts": facts,
                "source": source
            }
        )

    def log_question_generation(self, question: str, phase: int, layer: int):
        """Log question generation"""
        self.add_trace(
            TraceCategory.QUESTION.value,
            f"Generated question for Phase {phase} Layer {layer}",
            {
                "question": question,
                "phase": phase,
                "layer": layer
            }
        )

    def log_chip_usage(self, chip_id: str, title: str, source_week: str):
        """Log knowledge chip usage (for citations)"""
        chip_data = {
            "chip_id": chip_id,
            "title": title,
            "source_week": source_week
        }

        self.current_chips.append(chip_data)

        self.add_trace(
            TraceCategory.CHIP.value,
            f"Applied chip: {title} from {source_week}",
            chip_data
        )

    def log_framework_application(self, name: str, description: str):
        """Log framework application (for citations)"""
        framework_data = {
            "name": name,
            "description": description
        }

        self.current_frameworks.append(framework_data)

        self.add_trace(
            TraceCategory.FRAMEWORK.value,
            f"Applied framework: {name}",
            framework_data
        )

    def log_eq_profile_application(self, warmth_freq: float, celebration_freq: float,
                                   specificity_freq: float):
        """Log EQ profile application (for citations)"""
        self.current_eq_stats = {
            "warmth_freq": warmth_freq,
            "celebration_freq": celebration_freq,
            "specificity_freq": specificity_freq
        }

        self.add_trace(
            TraceCategory.EQPROFILE.value,
            f"Applied EQ profile: Warmth {warmth_freq:.1%}, Celebration {celebration_freq:.1%}, Specificity {specificity_freq:.1%}",
            self.current_eq_stats
        )

    def log_provenance(self, source_type: str, reference: str, summary: str):
        """Log source provenance (for citations)"""
        provenance_data = {
            "type": source_type,
            "reference": reference,
            "summary": summary
        }

        self.current_provenance.append(provenance_data)

        self.add_trace(
            TraceCategory.PROVENANCE.value,
            f"Source: {source_type} - {reference}",
            provenance_data
        )

    def log_intelligence_type(self, intel_type: str, description: str, result: str):
        """Log intelligence type operation (for citations)"""
        intel_data = {
            "type": intel_type,
            "description": description,
            "result": result
        }

        self.current_intel_types.append(intel_data)

        self.add_trace(
            TraceCategory.INTEL_TYPE.value,
            f"Intelligence operation: {intel_type}",
            intel_data
        )

    def log_db_operation(self, operation: str, table: str, details: Dict = None):
        """Log database operation"""
        self.add_trace(
            TraceCategory.DB.value,
            f"DB {operation} on {table}",
            {"operation": operation, "table": table, "details": details or {}}
        )

    def log_llm_call(self, model: str, tokens_in: int, tokens_out: int,
                     duration_ms: int):
        """Log LLM API call"""
        self.add_trace(
            TraceCategory.LLM.value,
            f"LLM call to {model}: {tokens_in} in, {tokens_out} out, {duration_ms}ms",
            {
                "model": model,
                "tokens_in": tokens_in,
                "tokens_out": tokens_out,
                "duration_ms": duration_ms
            }
        )

    def log_loop_detection(self, question: str, similarity: float, previous: str):
        """Log question loop detection"""
        self.add_trace(
            TraceCategory.LOOP.value,
            f"Loop detected: {similarity:.0%} similarity to previous question",
            {
                "current_question": question,
                "previous_question": previous,
                "similarity": similarity
            }
        )

    def get_current_response_intelligence(self) -> Dict:
        """Get intelligence used in current response (for citations)"""
        return {
            "chips_used": self.current_chips,
            "frameworks_applied": self.current_frameworks,
            "eq_profile_applied": bool(self.current_eq_stats),
            "eq_stats": self.current_eq_stats,
            "provenance": self.current_provenance,
            "intel_types": self.current_intel_types
        }

    def get_all_traces(self) -> List[Dict]:
        """Get all traces for this session"""
        return self.traces

    def _persist_trace(self, trace: Dict):
        """
        Persist trace to database.

        Note: Actual DB persistence would require SQLAlchemy models.
        This is a placeholder for the migration-based implementation.
        """
        if not self.db_session:
            return

        try:
            # This would insert into assessment_debug_traces_v2 table
            # For now, just log that we would persist
            logger.debug(f"[TRACER] Would persist trace: {trace['category']} - {trace['message']}")

            # Actual implementation would be:
            # self.db_session.execute(
            #     """
            #     INSERT INTO assessment_debug_traces_v2
            #     (student_id, agent_type, category, message, metadata, created_ts)
            #     VALUES (%s, %s, %s, %s, %s, %s)
            #     """,
            #     (self.student_id, self.agent_type, trace["category"],
            #      trace["message"], json.dumps(trace["metadata"]), datetime.utcnow())
            # )

        except Exception as e:
            logger.error(f"[TRACER] Failed to persist trace: {e}")

    def export_to_json(self) -> str:
        """Export all traces as JSON"""
        return json.dumps({
            "student_id": self.student_id,
            "agent_type": self.agent_type,
            "session_duration_ms": int((time.time() - self.start_time) * 1000),
            "trace_count": len(self.traces),
            "traces": self.traces
        }, indent=2)
