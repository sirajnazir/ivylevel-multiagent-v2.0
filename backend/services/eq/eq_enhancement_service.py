"""
IvyLevel EQ Enhancement Service v2.3.0
Central service for all coaching quality enhancement across all agents

This service provides:
- Agent-agnostic EQ enhancement
- Multi-coach support (Jenny, Huda, future coaches)
- Database-backed intelligence
- Real-time calibration
- Full observability
"""

import json
import logging
import re
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict, field
from enum import Enum
import asyncio
from abc import ABC, abstractmethod
from sqlalchemy import text

logger = logging.getLogger(__name__)

# ============================================================================
# DOMAIN MODELS
# ============================================================================

class Coach(str, Enum):
    """Supported coaches"""
    JENNY = "jenny"
    HUDA = "huda"
    SYSTEM = "system"  # For non-coach responses

class AgentType(str, Enum):
    """All IvyLevel agents"""
    ASSESSMENT = "assessment"
    GAMEPLAN = "gameplan"
    EXECUTION = "execution"
    AWARDS = "awards"
    EXTRACURRICULARS = "extracurriculars"
    PROGRAMS = "programs"
    SCHOLARSHIPS = "scholarships"

class SessionType(str, Enum):
    """Session types across all agents"""
    INITIAL_ASSESSMENT = "initial_assessment"
    WEEKLY_CHECKIN = "weekly_checkin"
    CRISIS_NAVIGATION = "crisis_navigation"
    STRATEGY_SESSION = "strategy_session"
    EXECUTION_REVIEW = "execution_review"
    PARENT_UPDATE = "parent_update"
    CELEBRATION_SESSION = "celebration_session"

class EQCue(str, Enum):
    """EQ cues from coaching intelligence"""
    WARMTH = "warmth"
    CELEBRATION = "celebration"
    SPECIFICITY = "specificity"
    IDENTITY_REINFORCEMENT = "identity_reinforcement"
    FUTURE_PACING = "future_pacing"
    NORMALIZATION = "normalization"
    PERMISSIONING = "permissioning"

class MoveType(str, Enum):
    """Coaching move types"""
    CONNECTION_SYNTHESIS = "connection_synthesis"
    CHALLENGE_QUESTION = "challenge_question"
    GAP_IDENTIFICATION = "gap_identification"
    CELEBRATION_MOMENT = "celebration_moment"
    BREAKTHROUGH_CELEBRATION = "breakthrough_celebration"
    VALIDATION_WITHOUT_JUDGMENT = "validation_without_judgment"
    CONSTRAINT_REFRAME = "constraint_reframe"

@dataclass
class EQContext:
    """Context for EQ enhancement decisions"""
    agent_type: AgentType
    session_type: SessionType
    coach: Coach
    student_id: str
    session_id: str
    phase: int
    layer: int
    week: Optional[str] = None
    parent_present: bool = False
    crisis_mode: bool = False
    celebration_due: bool = False
    facts_collected: int = 0
    conversation_turn: int = 0
    last_student_message: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class EQEnhancementRequest:
    """Request for EQ enhancement"""
    base_content: str  # Raw question/response from intelligence
    context: EQContext
    student_message: str
    request_id: Optional[str] = None
    skip_enhancement: bool = False  # For backward compatibility
    force_cues: Optional[List[EQCue]] = None
    avoid_cues: Optional[List[EQCue]] = None

@dataclass
class EQEnhancementResponse:
    """Enhanced response with full telemetry"""
    enhanced_content: str
    original_content: str
    cues_applied: List[EQCue]
    move_type: Optional[MoveType]
    examples_used: List[str]
    celebration_rate: float
    warmth_score: float
    specificity_score: float
    enhancement_time_ms: int
    confidence: float
    metadata: Dict[str, Any]

# ============================================================================
# DATABASE INTERFACE
# ============================================================================

class EQDatabaseInterface:
    """Interface to EQ database tables"""

    def __init__(self, db_conn):
        self.db_conn = db_conn
        self.cache = {}
        self._initialize_cache()

    def _initialize_cache(self):
        """Pre-load frequently used data"""
        try:
            # Cache warmth phrases by coach
            for coach in [Coach.JENNY, Coach.HUDA]:
                self.cache[f"{coach.value}_warmth"] = self._load_utterances(
                    coach=coach.value,
                    cue="warmth",
                    limit=100
                )
                self.cache[f"{coach.value}_celebration"] = self._load_utterances(
                    coach=coach.value,
                    cue="celebration",
                    limit=50
                )
            logger.info(f"[EQ_DB] Cache initialized with {len(self.cache)} entries")
        except Exception as e:
            logger.error(f"[EQ_DB] Failed to initialize cache: {e}")
            self.cache = {}

    def _load_utterances(self, coach: str, cue: str, limit: int) -> List[Dict]:
        """Load utterances from database"""
        try:
            query = text("""
                SELECT u.text, u.move_type, u.cues, s.phase, s.week
                FROM eq_utterances u
                JOIN eq_signal_sets s ON u.set_id = s.id
                WHERE LOWER(u.speaker) = LOWER(:coach)
                AND u.cues->>:cue = 'true'
                ORDER BY RANDOM()
                LIMIT :limit
            """)
            result = self.db_conn.execute(query, {"coach": coach, "cue": cue, "limit": limit})
            results = []
            for row in result:
                cues_data = row[2]
                if isinstance(cues_data, str):
                    cues_data = json.loads(cues_data)
                results.append({
                    "text": row[0],
                    "move_type": row[1],
                    "cues": cues_data,
                    "phase": row[3],
                    "week": row[4]
                })
            return results
        except Exception as e:
            logger.error(f"[EQ_DB] Failed to load utterances: {e}")
            return []

    def get_celebration_stats(self, student_id: str, session_id: str) -> Dict:
        """Get current celebration statistics"""
        try:
            query = text("""
                SELECT response_count, celebration_count, celebration_rate
                FROM eq_calibration_stats
                WHERE student_id = :student_id AND session_id = :session_id
            """)
            result = self.db_conn.execute(query, {"student_id": student_id, "session_id": session_id}).fetchone()

            if result:
                return {
                    "response_count": result[0],
                    "celebration_count": result[1],
                    "celebration_rate": float(result[2])
                }
            return {"response_count": 0, "celebration_count": 0, "celebration_rate": 0.0}
        except Exception as e:
            logger.error(f"[EQ_DB] Failed to get celebration stats: {e}")
            return {"response_count": 0, "celebration_count": 0, "celebration_rate": 0.0}

    def update_celebration_stats(
        self,
        student_id: str,
        session_id: str,
        celebrated: bool
    ):
        """Update celebration tracking"""
        try:
            # Ensure record exists
            insert_query = text("""
                INSERT INTO eq_calibration_stats
                (student_id, session_id, response_count, celebration_count, celebration_rate)
                VALUES (:student_id, :session_id, 0, 0, 0.000)
                ON CONFLICT (student_id, session_id) DO NOTHING
            """)
            self.db_conn.execute(insert_query, {"student_id": student_id, "session_id": session_id})

            # Update stats
            celebration_inc = 1 if celebrated else 0
            update_query = text("""
                UPDATE eq_calibration_stats
                SET response_count = response_count + 1,
                    celebration_count = celebration_count + :celebration_inc,
                    celebration_rate = (celebration_count + :celebration_inc)::float / (response_count + 1),
                    last_updated = CURRENT_TIMESTAMP
                WHERE student_id = :student_id AND session_id = :session_id
            """)
            self.db_conn.execute(update_query, {
                "celebration_inc": celebration_inc,
                "student_id": student_id,
                "session_id": session_id
            })

            self.db_conn.commit()
            logger.debug(f"[EQ_DB] Updated celebration stats: {student_id}/{session_id} celebrated={celebrated}")
        except Exception as e:
            logger.error(f"[EQ_DB] Failed to update celebration stats: {e}")
            self.db_conn.rollback()

    def get_utterances_by_phase(
        self,
        coach: str,
        phase: str,
        limit: int = 10
    ) -> List[Dict]:
        """Get phase-appropriate utterances"""
        try:
            query = text("""
                SELECT u.text, u.move_type, u.cues
                FROM eq_utterances u
                JOIN eq_signal_sets s ON u.set_id = s.id
                WHERE LOWER(u.speaker) = LOWER(:coach)
                AND s.phase = :phase
                ORDER BY RANDOM()
                LIMIT :limit
            """)
            result = self.db_conn.execute(query, {"coach": coach, "phase": phase, "limit": limit})
            results = []
            for row in result:
                cues_data = row[2]
                if isinstance(cues_data, str):
                    cues_data = json.loads(cues_data)
                results.append({"text": row[0], "move_type": row[1], "cues": cues_data})
            return results
        except Exception as e:
            logger.error(f"[EQ_DB] Failed to get utterances by phase: {e}")
            return []

# ============================================================================
# COACH STRATEGIES
# ============================================================================

class CoachStrategy(ABC):
    """Abstract base for coach-specific strategies"""

    @abstractmethod
    def select_cues(self, context: EQContext, student_message: str) -> List[EQCue]:
        """Select which EQ cues to apply"""
        pass

    @abstractmethod
    def get_prompt_instructions(self, context: EQContext) -> str:
        """Get coach-specific prompt instructions"""
        pass

    @abstractmethod
    def get_celebration_threshold(self, context: EQContext) -> float:
        """Get celebration threshold for this coach"""
        pass

class JennyStrategy(CoachStrategy):
    """Jenny's coaching strategy"""

    def select_cues(self, context: EQContext, student_message: str) -> List[EQCue]:
        """Jenny's EQ cue selection logic"""
        cues = []

        # Always warm (85% baseline)
        if context.conversation_turn > 0 or context.phase > 0:
            cues.append(EQCue.WARMTH)

        # Celebration logic
        if self._should_celebrate(context, student_message):
            cues.append(EQCue.CELEBRATION)

        # Specificity (92% baseline)
        if context.facts_collected > 0:
            cues.append(EQCue.SPECIFICITY)

        # Identity reinforcement for passion discoveries
        if any(word in student_message.lower() for word in ['love', 'passion', 'excited', 'dream']):
            cues.append(EQCue.IDENTITY_REINFORCEMENT)

        # Crisis mode adjustments
        if context.crisis_mode:
            cues.append(EQCue.NORMALIZATION)
            if EQCue.CELEBRATION in cues:
                cues.remove(EQCue.CELEBRATION)

        return cues

    def _should_celebrate(self, context: EQContext, student_message: str) -> bool:
        """Determine if celebration is appropriate"""
        achievement_indicators = [
            'accepted', 'won', 'selected', 'achieved', 'raised',
            'grew', 'increased', 'launched', 'published', 'scored'
        ]

        has_achievement = any(word in student_message.lower() for word in achievement_indicators)

        # Always celebrate major achievements
        if has_achievement and context.celebration_due:
            return True

        # Check celebration rate from context
        if context.metadata and 'celebration_rate' in context.metadata:
            current_rate = context.metadata['celebration_rate']
            if current_rate < 0.08:  # Under 8%, increase celebration
                return has_achievement or context.conversation_turn % 10 == 0
            elif current_rate > 0.15:  # Over 15%, reduce celebration
                return False

        return has_achievement

    def get_prompt_instructions(self, context: EQContext) -> str:
        """Jenny's specific prompt instructions"""
        base = """You are Jenny, a warm Stanford college admissions coach.

JENNY'S CORE TRAITS:
- Always acknowledges what student shared before asking next question
- Uses 3-5 sentences (not 1-2)
- References specific details from conversation
- Warm but professional tone
- Celebrates genuinely but not excessively (11% target)"""

        if context.crisis_mode:
            base += "\n- Show understanding and normalization (this is hard, others struggle too)"

        if context.parent_present:
            base += "\n- Address both student and parent naturally"

        return base

    def get_celebration_threshold(self, context: EQContext) -> float:
        """Jenny's celebration threshold"""
        return 0.11  # 11% target

# ============================================================================
# MAIN EQ ENHANCEMENT SERVICE
# ============================================================================

class EQEnhancementService:
    """
    Central EQ Enhancement Service for all IvyLevel agents

    This service provides:
    - Agent-agnostic EQ enhancement
    - Coach-specific strategies
    - Database-backed intelligence
    - Full observability and tracking
    - Backward compatibility
    """

    def __init__(self, db_conn, claude_client=None):
        self.db_conn = db_conn
        self.db_interface = EQDatabaseInterface(db_conn)
        self.claude_client = claude_client

        # Initialize coach strategies
        self.strategies = {
            Coach.JENNY: JennyStrategy(),
            Coach.SYSTEM: JennyStrategy()  # Default to Jenny for system
        }

        # Metrics tracking
        self.metrics = {
            "total_enhancements": 0,
            "cache_hits": 0,
            "avg_enhancement_time_ms": 0
        }

        logger.info("[EQ_SERVICE] EQ Enhancement Service v2.3.0 initialized")

    async def enhance(self, request: EQEnhancementRequest) -> EQEnhancementResponse:
        """
        Main enhancement method - called by all agents

        Args:
            request: EQEnhancementRequest with context and content

        Returns:
            EQEnhancementResponse with enhanced content and telemetry
        """
        start_time = datetime.now()

        # Skip enhancement if requested (backward compatibility)
        if request.skip_enhancement:
            return self._create_passthrough_response(request, start_time)

        try:
            # 1. Load celebration stats
            stats = self.db_interface.get_celebration_stats(
                request.context.student_id,
                request.context.session_id
            )
            request.context.metadata = request.context.metadata or {}
            request.context.metadata['celebration_rate'] = stats['celebration_rate']

            # 2. Select coach strategy
            strategy = self.strategies.get(
                request.context.coach,
                self.strategies[Coach.JENNY]
            )

            # 3. Determine EQ cues to apply
            cues_to_apply = request.force_cues or strategy.select_cues(
                request.context,
                request.student_message
            )

            # Remove avoided cues
            if request.avoid_cues:
                cues_to_apply = [c for c in cues_to_apply if c not in request.avoid_cues]

            # 4. Get examples from database
            examples = self._get_examples(
                request.context.coach,
                cues_to_apply,
                request.context
            )

            # 5. Build enhancement prompt
            prompt = self._build_enhancement_prompt(
                request,
                strategy,
                cues_to_apply,
                examples
            )

            # 6. Enhance with LLM
            enhanced_content = await self._enhance_with_llm(prompt)

            # 7. Calibrate celebration if needed
            if EQCue.CELEBRATION in cues_to_apply:
                enhanced_content = self._calibrate_celebration(
                    enhanced_content,
                    stats['celebration_rate'],
                    strategy.get_celebration_threshold(request.context)
                )

            # 8. Update stats
            celebrated = self._contains_celebration(enhanced_content)
            self.db_interface.update_celebration_stats(
                request.context.student_id,
                request.context.session_id,
                celebrated
            )

            # 9. Calculate scores
            scores = self._calculate_eq_scores(enhanced_content, request.student_message)

            # 10. Build response
            enhancement_time = int((datetime.now() - start_time).total_seconds() * 1000)

            response = EQEnhancementResponse(
                enhanced_content=enhanced_content,
                original_content=request.base_content,
                cues_applied=cues_to_apply,
                move_type=self._detect_move_type(enhanced_content),
                examples_used=[ex["text"][:50] + "..." for ex in examples],
                celebration_rate=stats['celebration_rate'],
                warmth_score=scores['warmth'],
                specificity_score=scores['specificity'],
                enhancement_time_ms=enhancement_time,
                confidence=scores['confidence'],
                metadata={
                    "agent": request.context.agent_type.value,
                    "session_type": request.context.session_type.value,
                    "coach": request.context.coach.value,
                    "phase": request.context.phase,
                    "examples_count": len(examples)
                }
            )

            logger.info(f"[EQ_SERVICE] Enhanced response in {enhancement_time}ms, warmth={scores['warmth']:.2f}, celebration_rate={stats['celebration_rate']:.2f}")

            # 11. Log telemetry to database
            self._log_telemetry(request, response)

            return response

        except Exception as e:
            logger.error(f"[EQ_SERVICE] Enhancement failed: {e}", exc_info=True)
            # Fallback to original content
            return self._create_fallback_response(request, start_time, str(e))

    def _get_examples(
        self,
        coach: Coach,
        cues: List[EQCue],
        context: EQContext
    ) -> List[Dict]:
        """Get relevant examples from database"""
        examples = []

        # Get cached examples first
        if cues and len(cues) > 0:
            cache_key = f"{coach.value}_{cues[0].value}"
            if cache_key in self.db_interface.cache:
                examples = self.db_interface.cache[cache_key][:3]
                self.metrics['cache_hits'] += 1

        # Get phase-specific examples if available
        if context.phase and not examples:
            phase_map = {
                1: "P1-FOUNDATION",
                2: "P2-SOPHOMORE",
                3: "P3-JUNIOR",
                4: "P4-SUMMER"
            }
            phase_str = phase_map.get(context.phase, "P1-FOUNDATION")
            examples = self.db_interface.get_utterances_by_phase(
                coach.value,
                phase_str,
                limit=3
            )

        return examples

    def _build_enhancement_prompt(
        self,
        request: EQEnhancementRequest,
        strategy: CoachStrategy,
        cues: List[EQCue],
        examples: List[Dict]
    ) -> str:
        """Build the enhancement prompt for LLM"""

        # Get coach-specific instructions
        coach_instructions = strategy.get_prompt_instructions(request.context)

        # Format examples
        examples_text = ""
        if examples:
            examples_text = "\n\nREAL EXAMPLES FROM COACHING SESSIONS:\n"
            for ex in examples[:3]:
                examples_text += f'- "{ex["text"][:200]}"\n'

        # Build cue instructions
        cue_instructions = self._get_cue_instructions(cues)

        prompt = f"""{coach_instructions}

CURRENT CONTEXT:
- Student just said: "{request.student_message}"
- You need to deliver this content: "{request.base_content}"
- Phase: {request.context.phase}, Session type: {request.context.session_type.value}
- Facts collected so far: {request.context.facts_collected}

{cue_instructions}
{examples_text}

REQUIREMENTS:
1. First acknowledge what the student shared (1-2 sentences)
2. Show appropriate emotional tone based on context
3. Then deliver your content naturally
4. Total response should be 3-5 sentences (60-100 words)
5. Sound conversational and authentic

Write your complete response:"""

        return prompt

    def _get_cue_instructions(self, cues: List[EQCue]) -> str:
        """Get specific instructions for EQ cues"""
        instructions = "\nEQ CUES TO APPLY:\n"

        cue_map = {
            EQCue.WARMTH: "- Show genuine warmth and interest",
            EQCue.CELEBRATION: "- Include authentic celebration/excitement",
            EQCue.SPECIFICITY: "- Reference specific details they mentioned",
            EQCue.IDENTITY_REINFORCEMENT: "- Reinforce their identity/strengths",
            EQCue.NORMALIZATION: "- Normalize their struggles (others face this too)",
            EQCue.FUTURE_PACING: "- Connect to their future goals",
            EQCue.PERMISSIONING: "- Give permission to feel/think/act"
        }

        for cue in cues:
            if cue in cue_map:
                instructions += cue_map[cue] + "\n"

        return instructions

    async def _enhance_with_llm(self, prompt: str) -> str:
        """Call LLM for enhancement"""
        if not self.claude_client:
            from utils.claude_client import get_claude_client
            self.claude_client = get_claude_client()

        response = self.claude_client.chat(
            system="You are a college admissions coach providing warm, specific guidance.",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300
        )

        return response.text.strip()

    def _calibrate_celebration(
        self,
        content: str,
        current_rate: float,
        target_rate: float
    ) -> str:
        """Calibrate celebration level"""
        if current_rate > target_rate + 0.04:  # More than 4% over target
            # Remove excessive celebration
            overcelebration_words = ['amazing', 'incredible', 'fantastic', 'wow']
            for word in overcelebration_words:
                content = content.replace(word.capitalize(), 'Great')
                content = content.replace(word, 'good')

        return content

    def _contains_celebration(self, content: str) -> bool:
        """Check if content contains celebration"""
        celebration_indicators = [
            'congratulations', 'amazing', 'incredible', 'wow',
            'fantastic', 'excellent', 'outstanding', 'proud'
        ]
        content_lower = content.lower()
        return any(word in content_lower for word in celebration_indicators)

    def _detect_move_type(self, content: str) -> Optional[MoveType]:
        """Detect coaching move type from content"""
        content_lower = content.lower()

        if 'connection' in content_lower or 'i see' in content_lower:
            return MoveType.CONNECTION_SYNTHESIS
        elif '?' in content and 'why' in content_lower:
            return MoveType.CHALLENGE_QUESTION
        elif any(word in content_lower for word in ['missing', 'need', 'gap']):
            return MoveType.GAP_IDENTIFICATION
        elif self._contains_celebration(content):
            return MoveType.CELEBRATION_MOMENT

        return None

    def _calculate_eq_scores(
        self,
        enhanced_content: str,
        student_message: str
    ) -> Dict[str, float]:
        """Calculate EQ quality scores"""
        scores = {}

        # Warmth score (presence of warm language)
        warmth_words = ['love', 'excited', 'great', 'wonderful', 'appreciate']
        warmth_count = sum(1 for w in warmth_words if w in enhanced_content.lower())
        scores['warmth'] = min(warmth_count / 3.0, 1.0)

        # Specificity score (references to student's message)
        student_words = student_message.lower().split()
        referenced = sum(1 for w in student_words if len(w) > 4 and w in enhanced_content.lower())
        scores['specificity'] = min(referenced / max(len(student_words), 1), 1.0)

        # Overall confidence
        scores['confidence'] = (scores['warmth'] + scores['specificity']) / 2

        return scores

    def _log_telemetry(
        self,
        request: EQEnhancementRequest,
        response: EQEnhancementResponse
    ):
        """Log enhancement telemetry to database"""
        try:
            insert_query = text("""
                INSERT INTO eq_enhancement_telemetry (
                    request_id, agent_type, session_type, coach,
                    student_id, session_id,
                    original_content, enhanced_content,
                    original_length, enhanced_length,
                    cues_applied, move_type, examples_used,
                    warmth_score, specificity_score,
                    celebration_detected, celebration_rate,
                    enhancement_time_ms, confidence, metadata
                ) VALUES (
                    :request_id, :agent_type, :session_type, :coach,
                    :student_id, :session_id,
                    :original_content, :enhanced_content,
                    :original_length, :enhanced_length,
                    :cues_applied, :move_type, :examples_used,
                    :warmth_score, :specificity_score,
                    :celebration_detected, :celebration_rate,
                    :enhancement_time_ms, :confidence, :metadata
                )
            """)

            self.db_conn.execute(insert_query, {
                "request_id": request.request_id or None,
                "agent_type": request.context.agent_type.value,
                "session_type": request.context.session_type.value,
                "coach": request.context.coach.value,
                "student_id": request.context.student_id,
                "session_id": request.context.session_id,
                "original_content": request.base_content[:1000],  # Truncate for storage
                "enhanced_content": response.enhanced_content[:1000],
                "original_length": len(request.base_content),
                "enhanced_length": len(response.enhanced_content),
                "cues_applied": json.dumps([c.value for c in response.cues_applied]),
                "move_type": response.move_type.value if response.move_type else None,
                "examples_used": json.dumps(response.examples_used),
                "warmth_score": response.warmth_score,
                "specificity_score": response.specificity_score,
                "celebration_detected": self._contains_celebration(response.enhanced_content),
                "celebration_rate": response.celebration_rate,
                "enhancement_time_ms": response.enhancement_time_ms,
                "confidence": response.confidence,
                "metadata": json.dumps(response.metadata)
            })
            self.db_conn.commit()
            logger.debug(f"[EQ_TELEMETRY] Logged enhancement for {request.context.student_id}")
        except Exception as e:
            logger.error(f"[EQ_TELEMETRY] Failed to log telemetry: {e}")
            # Don't fail the request if telemetry fails
            pass

    def _create_passthrough_response(
        self,
        request: EQEnhancementRequest,
        start_time: datetime
    ) -> EQEnhancementResponse:
        """Create response without enhancement (backward compatibility)"""
        return EQEnhancementResponse(
            enhanced_content=request.base_content,
            original_content=request.base_content,
            cues_applied=[],
            move_type=None,
            examples_used=[],
            celebration_rate=0.0,
            warmth_score=0.0,
            specificity_score=0.0,
            enhancement_time_ms=int((datetime.now() - start_time).total_seconds() * 1000),
            confidence=1.0,
            metadata={"skip_enhancement": True}
        )

    def _create_fallback_response(
        self,
        request: EQEnhancementRequest,
        start_time: datetime,
        error: str
    ) -> EQEnhancementResponse:
        """Create fallback response on error"""
        # Add basic warmth even in fallback
        fallback_content = f"I understand. {request.base_content}"

        return EQEnhancementResponse(
            enhanced_content=fallback_content,
            original_content=request.base_content,
            cues_applied=[EQCue.WARMTH],
            move_type=None,
            examples_used=[],
            celebration_rate=0.0,
            warmth_score=0.3,
            specificity_score=0.0,
            enhancement_time_ms=int((datetime.now() - start_time).total_seconds() * 1000),
            confidence=0.5,
            metadata={"error": error, "fallback": True}
        )

# ============================================================================
# SERVICE FACTORY
# ============================================================================

_service_instance = None

def get_eq_enhancement_service(db_conn=None, claude_client=None) -> EQEnhancementService:
    """
    Get singleton instance of EQ Enhancement Service

    Args:
        db_conn: Database connection
        claude_client: Claude client for LLM enhancement

    Returns:
        EQEnhancementService singleton
    """
    global _service_instance

    if _service_instance is None:
        if db_conn is None:
            from database.session import SessionLocal
            db_conn = SessionLocal()

        _service_instance = EQEnhancementService(db_conn, claude_client)

    return _service_instance
