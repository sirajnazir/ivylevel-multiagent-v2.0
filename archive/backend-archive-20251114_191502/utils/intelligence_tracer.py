"""
Intelligence Type Usage Tracer v2.0

Tracks complete agent execution pipeline with deep bit-by-bit logging:
- 7-step intelligence pipeline per turn
- Input/output for each intelligence type
- Phase transitions and quality scoring
- Fact extraction and gap analysis
- LLM context building and response generation
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
import json
from pathlib import Path
from dataclasses import dataclass, asdict
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class IntelligenceTrace:
    timestamp: str
    student_id: str
    agent: str
    intelligence_id: str
    intelligence_name: str
    category: str
    coaching_attributes: Dict[str, Any]
    confidence: float
    evidence: List[str]
    source_quote: Optional[str]
    reasoning: str
    output_summary: str
    recommendations: List[str]
    next_actions: List[str]
    # NEW: Deep pipeline tracking
    input_data: Optional[Dict[str, Any]] = None
    output_data: Optional[Dict[str, Any]] = None
    execution_time_ms: Optional[float] = None
    step_number: Optional[int] = None
    step_name: Optional[str] = None

@dataclass
class TurnTrace:
    """Complete trace for one conversation turn"""
    turn_number: int
    timestamp: str
    student_id: str
    user_message: str
    agent_response: str
    pipeline_steps: List[Dict[str, Any]]
    facts_before: int
    facts_after: int
    facts_extracted: List[Dict[str, Any]]
    phase_before: int
    phase_after: int
    ivy_score: float
    potential_score: float
    gaps_identified: List[Dict[str, Any]]
    execution_time_ms: float
    llm_context_size: int
    handover_ready: bool

class IntelligenceTracer:
    def __init__(self, db_conn=None):
        self.trace_log: List[IntelligenceTrace] = []
        self.session_intelligences: Dict[str, List[IntelligenceTrace]] = {}
        self.turn_traces: Dict[str, List[TurnTrace]] = {}  # NEW: Turn-level traces
        self.current_turn_data: Dict[str, Dict] = {}  # NEW: Current turn accumulator
        self.enabled = True
        self.db_conn = db_conn  # Database connection for direct logging
        self.student_id = None  # Current student ID

        # Create logs directory if it doesn't exist
        self.logs_dir = Path("/tmp/ivylevel_traces")
        self.logs_dir.mkdir(exist_ok=True)

    def set_student_id(self, student_id: str):
        """Set the current student ID for logging"""
        self.student_id = student_id

    def log(self, category: str, message: str, metadata: Dict[str, Any] = None):
        """
        Simple logging method for assessment agent compatibility

        Writes directly to assessment_debug_traces table
        """
        if not self.enabled:
            return

        if not self.student_id:
            logger.warning("No student_id set for tracer.log()")
            return

        # Log to console
        logger.info(f"[{category}] {message}")

        # Log to database if connection available
        if self.db_conn:
            try:
                cur = self.db_conn.cursor()
                cur.execute("""
                    INSERT INTO assessment_debug_traces (
                        student_id, trace_category, message, metadata, timestamp
                    ) VALUES (%s, %s, %s, %s, NOW())
                """, (
                    self.student_id,
                    category,
                    message,
                    json.dumps(metadata) if metadata else None
                ))
                self.db_conn.commit()
                cur.close()
            except Exception as e:
                logger.error(f"Failed to write trace to database: {e}")

    def start_turn(self, student_id: str, turn_number: int, user_message: str, facts_before: int, phase_before: int):
        """Start tracking a new conversation turn"""
        self.current_turn_data[student_id] = {
            "turn_number": turn_number,
            "timestamp": datetime.utcnow().isoformat(),
            "student_id": student_id,
            "user_message": user_message,
            "facts_before": facts_before,
            "phase_before": phase_before,
            "pipeline_steps": [],
            "start_time": datetime.utcnow().timestamp()
        }

        logger.info(f"\n{'='*80}")
        logger.info(f"🔄 START TURN {turn_number} | Student: {student_id}")
        logger.info(f"📝 User Message: {user_message[:100]}...")
        logger.info(f"📊 Before: {facts_before} facts | Phase {phase_before}")
        logger.info(f"{'='*80}\n")

    def log_pipeline_step(
        self,
        student_id: str,
        step_number: int,
        step_name: str,
        intelligence_id: str,
        input_data: Dict[str, Any],
        output_data: Dict[str, Any],
        execution_time_ms: float
    ):
        """Log a single step in the 7-step pipeline"""
        if student_id not in self.current_turn_data:
            logger.warning(f"No turn started for student {student_id}")
            return

        step_data = {
            "step_number": step_number,
            "step_name": step_name,
            "intelligence_id": intelligence_id,
            "input_data": input_data,
            "output_data": output_data,
            "execution_time_ms": execution_time_ms,
            "timestamp": datetime.utcnow().isoformat()
        }

        self.current_turn_data[student_id]["pipeline_steps"].append(step_data)

        # Print detailed step trace
        logger.info(f"\n{'─'*80}")
        logger.info(f"⚙️  STEP {step_number}: {step_name}")
        logger.info(f"🧠 Intelligence: {intelligence_id}")
        logger.info(f"⏱️  Execution: {execution_time_ms:.2f}ms")
        logger.info(f"📥 Input: {json.dumps(self._truncate_dict(input_data), indent=2)}")
        logger.info(f"📤 Output: {json.dumps(self._truncate_dict(output_data), indent=2)}")
        logger.info(f"{'─'*80}\n")

    def end_turn(
        self,
        student_id: str,
        agent_response: str,
        facts_after: int,
        phase_after: int,
        ivy_score: float,
        potential_score: float,
        gaps_identified: List[Dict],
        facts_extracted: List[Dict],
        llm_context_size: int,
        handover_ready: bool
    ):
        """Complete the turn trace and save it"""
        if student_id not in self.current_turn_data:
            logger.warning(f"No turn data to end for student {student_id}")
            return

        turn_data = self.current_turn_data[student_id]
        end_time = datetime.utcnow().timestamp()
        execution_time_ms = (end_time - turn_data["start_time"]) * 1000

        turn_trace = TurnTrace(
            turn_number=turn_data["turn_number"],
            timestamp=turn_data["timestamp"],
            student_id=student_id,
            user_message=turn_data["user_message"],
            agent_response=agent_response,
            pipeline_steps=turn_data["pipeline_steps"],
            facts_before=turn_data["facts_before"],
            facts_after=facts_after,
            facts_extracted=facts_extracted,
            phase_before=turn_data["phase_before"],
            phase_after=phase_after,
            ivy_score=ivy_score,
            potential_score=potential_score,
            gaps_identified=gaps_identified,
            execution_time_ms=execution_time_ms,
            llm_context_size=llm_context_size,
            handover_ready=handover_ready
        )

        # Store turn trace
        if student_id not in self.turn_traces:
            self.turn_traces[student_id] = []
        self.turn_traces[student_id].append(turn_trace)

        # Save to file
        self._save_turn_trace(turn_trace)

        # Print summary
        logger.info(f"\n{'='*80}")
        logger.info(f"✅ END TURN {turn_data['turn_number']} | Student: {student_id}")
        logger.info(f"📊 After: {facts_after} facts (+{facts_after - turn_data['facts_before']}) | Phase {phase_after}")
        logger.info(f"🎯 Ivy Score: {ivy_score:.2f}/10.0")
        logger.info(f"⭐ Potential: {potential_score:.2f}/1.00")
        logger.info(f"📉 Gaps: {len(gaps_identified)} identified")
        logger.info(f"⏱️  Total Time: {execution_time_ms:.2f}ms")
        logger.info(f"📝 LLM Context: {llm_context_size} chars")
        logger.info(f"🤝 Handover Ready: {handover_ready}")
        logger.info(f"{'='*80}\n")

        # Clean up current turn data
        del self.current_turn_data[student_id]

    def log_intelligence_usage(
        self,
        student_id: str,
        agent: str,
        intelligence_id: str,
        confidence: float,
        evidence: List[str],
        reasoning: str,
        output_summary: str,
        recommendations: List[str] = None,
        next_actions: List[str] = None,
        source_quote: Optional[str] = None,
        coaching_attributes: Optional[Dict] = None,
        input_data: Optional[Dict] = None,
        output_data: Optional[Dict] = None,
        execution_time_ms: Optional[float] = None,
        step_number: Optional[int] = None,
        step_name: Optional[str] = None
    ):
        if not self.enabled:
            return

        trace = IntelligenceTrace(
            timestamp=datetime.utcnow().isoformat(),
            student_id=student_id,
            agent=agent,
            intelligence_id=intelligence_id,
            intelligence_name=f"Intelligence {intelligence_id}",
            category=agent,
            coaching_attributes=coaching_attributes or {},
            confidence=confidence,
            evidence=evidence,
            source_quote=source_quote,
            reasoning=reasoning,
            output_summary=output_summary,
            recommendations=recommendations or [],
            next_actions=next_actions or [],
            input_data=input_data,
            output_data=output_data,
            execution_time_ms=execution_time_ms,
            step_number=step_number,
            step_name=step_name
        )

        self.trace_log.append(trace)

        if student_id not in self.session_intelligences:
            self.session_intelligences[student_id] = []
        self.session_intelligences[student_id].append(trace)

        self._print_trace(trace)

    def _print_trace(self, trace: IntelligenceTrace):
        print(f"""
╔══════════════════════════════════════════════════════════════════════
║ 🧠 JENNY'S INTELLIGENCE INVOKED
║
║ Type: {trace.intelligence_id} - {trace.intelligence_name}
║ Agent: {trace.agent}
║ Confidence: {trace.confidence:.2f}
║
║ 💡 Coaching DNA:
║   KB: {trace.coaching_attributes.get('kb', 'N/A')}
║   EQ: {trace.coaching_attributes.get('eq', 'N/A')}
║
║ 📊 Evidence: {len(trace.evidence)} items
║ 🎯 Output: {trace.output_summary[:80]}...
╚══════════════════════════════════════════════════════════════════════
        """)

    def _truncate_dict(self, d: Dict, max_len: int = 200) -> Dict:
        """Truncate dictionary values for logging"""
        result = {}
        for k, v in d.items():
            if isinstance(v, str) and len(v) > max_len:
                result[k] = v[:max_len] + f"... ({len(v)} chars total)"
            elif isinstance(v, list) and len(v) > 5:
                result[k] = v[:5] + [f"... ({len(v)} items total)"]
            elif isinstance(v, dict):
                result[k] = self._truncate_dict(v, max_len)
            else:
                result[k] = v
        return result

    def _save_turn_trace(self, turn_trace: TurnTrace):
        """Save turn trace to JSON file"""
        try:
            filename = f"turn_{turn_trace.student_id}_{turn_trace.turn_number}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
            filepath = self.logs_dir / filename

            with open(filepath, 'w') as f:
                json.dump(asdict(turn_trace), f, indent=2, default=str)

            logger.info(f"💾 Saved turn trace to: {filepath}")
        except Exception as e:
            logger.error(f"Failed to save turn trace: {e}")

    def get_session_summary(self, student_id: str) -> Dict:
        """Get summary of all intelligence invocations for a student"""
        if student_id not in self.session_intelligences:
            return {'error': 'No data'}

        traces = self.session_intelligences[student_id]

        return {
            'total_intelligences_invoked': len(traces),
            'avg_confidence': sum(t.confidence for t in traces) / len(traces) if traces else 0,
            'full_trace': [asdict(t) for t in traces]
        }

    def get_turn_summary(self, student_id: str, turn_number: Optional[int] = None) -> Dict:
        """Get detailed turn trace"""
        if student_id not in self.turn_traces:
            return {'error': 'No turn data'}

        turns = self.turn_traces[student_id]

        if turn_number is not None:
            # Get specific turn
            for turn in turns:
                if turn.turn_number == turn_number:
                    return asdict(turn)
            return {'error': f'Turn {turn_number} not found'}

        # Get all turns
        return {
            'total_turns': len(turns),
            'turns': [asdict(t) for t in turns]
        }

    def get_pipeline_analysis(self, student_id: str) -> Dict:
        """Analyze pipeline performance across all turns"""
        if student_id not in self.turn_traces:
            return {'error': 'No data'}

        turns = self.turn_traces[student_id]

        total_time = sum(t.execution_time_ms for t in turns)
        avg_time_per_turn = total_time / len(turns)

        # Analyze each step
        step_times = {}
        for turn in turns:
            for step in turn.pipeline_steps:
                step_name = step['step_name']
                if step_name not in step_times:
                    step_times[step_name] = []
                step_times[step_name].append(step['execution_time_ms'])

        step_analysis = {}
        for step_name, times in step_times.items():
            step_analysis[step_name] = {
                'avg_time_ms': sum(times) / len(times),
                'min_time_ms': min(times),
                'max_time_ms': max(times),
                'invocations': len(times)
            }

        return {
            'total_turns': len(turns),
            'total_time_ms': total_time,
            'avg_time_per_turn_ms': avg_time_per_turn,
            'step_analysis': step_analysis,
            'facts_progression': [
                {'turn': t.turn_number, 'facts': t.facts_after, 'extracted': len(t.facts_extracted)}
                for t in turns
            ],
            'phase_progression': [
                {'turn': t.turn_number, 'phase': t.phase_after}
                for t in turns
            ],
            'quality_progression': [
                {'turn': t.turn_number, 'ivy_score': t.ivy_score, 'potential': t.potential_score}
                for t in turns
            ]
        }

# Global tracer instance
tracer = IntelligenceTracer()
