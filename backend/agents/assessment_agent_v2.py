"""
AssessmentAgentV2 - v2.0 Assessment Agent

This is the v2.0 refactor of the Assessment Agent, extending BaseAgent
and using the new v2.0 primitives (FactStore, IntelligenceRegistry).

Key Changes from v1.6:
1. Extends BaseAgent (enforces fact-first)
2. Uses IntelligenceRegistry (loads 7 universal + 6 assessment types)
3. Uses FactStore (clean fact interface)
4. Maintains all v1.6 extraction logic
5. Maintains phase gate system

Maintains backward compatibility - same API as v1.6.
"""

import logging
from typing import List, Dict, Any, Optional
import json
import re

from primitives import (
    BaseAgent,
    AgentQuery,
    AgentResponse,
    FactCategory,
    FactSet,
    Fact,
)
from utils.claude_client import get_claude_client

# Intelligence types integration
from intelligence import (
    get_intelligence_registry,
    IntelligenceInput,
)

# Question tracking (v2.1.3)
from services.question_tracker import QuestionTracker, get_unique_fallback

logger = logging.getLogger(__name__)


class AssessmentAgentV2(BaseAgent):
    """
    v2.0 Assessment Agent - Extends BaseAgent

    Purpose: Conduct comprehensive 48-question assessment to build complete
    student profile across all fact categories.

    Architecture:
    - 4 Phases (Introduction, Core Assessment, Deep Dive, Synthesis)
    - 27 Layers (sub-phases within phases)
    - 48 Core Questions (systematically covering 104 fact kinds)
    - 7 Universal Intelligence Types (inherited from BaseAgent)
    - 6 Assessment-Specific Intelligence Types (declared below)

    Usage:
        agent = AssessmentAgentV2()
        agent.set_dependencies(fact_store, intelligence_registry)

        query = AgentQuery(
            query_id='q1',
            student_id='student-123',
            message='Hi!'
        )

        response = await agent.handle_query(query)
    """

    # =========================================================================
    # ASSESSMENT-SPECIFIC INTELLIGENCE TYPES
    # =========================================================================

    ASSESSMENT_INTELLIGENCE_IDS = [
        'TYPE-080',  # Diagnostic Profile Assessment (90% fidelity)
        'TYPE-081',  # IvyScore Calculation (92% fidelity) - CROWN JEWEL
        'TYPE-082',  # Gap Analysis Matrix (88% fidelity)
        'TYPE-083',  # Archetype Classification (87% fidelity)
        'TYPE-084',  # Reality Calibration Protocol (86% fidelity)
        'TYPE-085',  # Narrative Coherence Audit (85% fidelity)
    ]

    # =========================================================================
    # PHASE GATE SYSTEM (from v1.6)
    # =========================================================================

    PHASES = {
        1: {
            'name': 'Introduction',
            'goal': 'Build rapport and gather basic profile',
            'layers': [1, 2, 3],
            'min_facts': 10
        },
        2: {
            'name': 'Core Assessment',
            'goal': 'Systematic data collection across all categories',
            'layers': list(range(4, 15)),
            'min_facts': 40
        },
        3: {
            'name': 'Deep Dive',
            'goal': 'Probe for nuance, authenticity, and hidden strengths',
            'layers': list(range(15, 24)),
            'min_facts': 65
        },
        4: {
            'name': 'Synthesis',
            'goal': 'Validate profile, identify gaps, prepare for transition',
            'layers': list(range(24, 28)),
            'min_facts': 75
        }
    }

    def __init__(self):
        """Initialize AssessmentAgentV2"""
        super().__init__(
            agent_id='assessment',
            agent_name='AssessmentAgentV2'
        )

        # Assessment state (loaded from conversation_state table)
        self.current_phase = 1
        self.current_layer = 1
        self.facts_collected = 0
        self.welcome_sent = False

        # ✅ FIX: Initialize Claude client for LLM extraction
        self.claude_client = get_claude_client()

        # ✅ FIX (v2.1.3): Initialize question tracker to prevent loops
        self.question_tracker = None  # Will be initialized per student in welcome()
        self.conversation_history = []  # Track conversation for context

        self.logger.info('[INIT] AssessmentAgentV2 initialized')

    # =========================================================================
    # WELCOME MESSAGE HANDLING
    # =========================================================================

    async def should_send_welcome(self, query: AgentQuery) -> bool:
        """Check if we should send welcome message"""
        # Load conversation state to check if welcome has been sent
        from primitives.database import execute_one

        query_sql = """
            SELECT welcome_sent
            FROM conversation_state
            WHERE student_id = $1
        """

        row = await execute_one(query_sql, query.student_id)

        if not row:
            # New student - send welcome
            return True

        # Check if welcome already sent
        return not row.get('welcome_sent', False)

    async def generate_welcome_response(
        self,
        query: AgentQuery,
        response_id: str,
        state: 'RequestStateManager'
    ) -> AgentResponse:
        """
        Generate welcome message for new students

        ✅ V2.1: Uses RequestStateManager for state consistency
        ✅ V2.1.3: Initializes QuestionTracker to prevent loops

        Args:
            query: User query
            response_id: Response ID
            state: RequestStateManager instance
        """
        # ✅ V2.1.3 FIX (BUG #015 Issue #4): Initialize question tracker
        self.question_tracker = QuestionTracker(student_id=query.student_id, db_session=None)
        self.conversation_history = []  # Reset conversation history
        self.logger.info(f"[WELCOME] Initialized QuestionTracker for {query.student_id}")

        student_name = query.student_name if hasattr(query, 'student_name') else "there"
        extracted_facts = []  # ✅ V2.1.1: Initialize to avoid reference errors

        # ✅ V2.1: Extract facts from user's first message (if provided)
        if query.message and query.message.strip():
            self.logger.info(f"[WELCOME] Extracting facts from first message: {query.message[:50]}...")

            # Get existing facts via state manager
            existing_facts = await state.get_facts()

            # Extract facts from the message
            extracted_facts = await self._extract_facts_from_message(
                student_id=query.student_id,
                message=query.message,
                existing_facts=existing_facts
            )

            # Store extracted facts via state manager (auto-reloads)
            if extracted_facts:
                await state.add_facts(extracted_facts)
                self.logger.info(f"[WELCOME] Extracted {len(extracted_facts)} facts from first message")

        # ✅ V2.1.1 FIX (BUG #012): Get fresh facts after storage
        fresh_facts = await state.get_facts()

        # ✅ V2.1.1 FIX (BUG #012): Generate intelligent first question using fresh facts
        next_question = await self._generate_intelligent_question(
            query=query,
            facts=fresh_facts
        )

        welcome_message = f"""Hi {student_name}! Welcome to your IvyLevel Assessment.

I'm here to help you build a comprehensive profile for college applications. We'll work through this together in 4 phases:

**Phase 1: Discovery** (10-15 min)
We'll explore who you are - your interests, activities, and initial college goals.

**Phase 2: Narrative** (10 min)
We'll dive into your unique story - the experiences and values that define you.

**Phase 3: Strategy** (10 min)
We'll analyze your profile, identify gaps, and create your strategic roadmap.

**Phase 4: Time & Execution** (5 min)
We'll map out your capacity and build a realistic execution plan.

This is a conversation, not a quiz. Be authentic, thoughtful, and honest. There are no wrong answers.

Ready to get started? Let's begin with Phase 1: Discovery.

{next_question}"""

        # Mark welcome as sent
        from primitives.database import execute_update

        update_sql = """
            INSERT INTO conversation_state (
                student_id,
                current_phase,
                current_layer,
                facts_collected,
                message_count,
                questions_asked,
                welcome_sent,
                conversation_history
            ) VALUES ($1, 1, 1, 0, 0, '[]'::jsonb, TRUE, '[]'::jsonb)
            ON CONFLICT (student_id)
            DO UPDATE SET welcome_sent = TRUE, updated_at = NOW()
        """

        await execute_update(update_sql, query.student_id)

        self.logger.info(f"[WELCOME] Sent welcome message to {query.student_id}")

        return AgentResponse(
            response_id=response_id,
            query_id=query.query_id,
            response_text=welcome_message,
            intelligence_used=['TYPE-080'],  # ✅ V2.1.1: Used for intelligent question generation
            facts_used=fresh_facts.get_all_fact_ids(),  # ✅ V2.1.1: Include facts used for question
            confidence=1.0,
            metadata={
                'agent_id': self.agent_id,
                'agent_name': self.agent_name,
                'welcome_message': True,
                'facts_extracted': len(extracted_facts) if extracted_facts else 0,  # ✅ V2.1.1: Track extraction
                'citations': self._build_citations(len(fresh_facts.facts)),  # ✅ V2.1.2: Add citations
                'debug_traces': []  # ✅ V2.1.2: Placeholder for trace integration
            }
        )

    # =========================================================================
    # CITATION BUILDING (v2.1.2)
    # =========================================================================

    def _build_citations(self, facts_count: int) -> Dict[str, Any]:
        """
        Build intelligence citations for response transparency

        Returns dictionary matching v1.6 IntelligenceCitations interface for
        frontend compatibility.

        Args:
            facts_count: Number of facts collected so far

        Returns:
            Citations dictionary with frameworks, EQ stats, and intelligence types
        """
        return {
            "chips_used": [],  # Silver bullets (strategic insights) - empty for now
            "frameworks_applied": [
                {
                    "name": "4-Phase Assessment Framework",
                    "description": "Structured discovery through 4 phases (Introduction → Core → Deep Dive → Synthesis)"
                },
                {
                    "name": "RequestStateManager v2.1",
                    "description": "Request-scoped state consistency with read-your-writes guarantees"
                },
                {
                    "name": "27-Layer Intelligence Framework",
                    "description": "Progressive questioning from basic profile to deep narrative insights"
                }
            ],
            "eq_profile_applied": True,
            "eq_stats": {
                "warmth_freq": 0.85,
                "celebration_freq": 0.11,
                "specificity_freq": 0.92
            },
            "intel_types": [
                {
                    "type": "FACT_EXTRACTION",
                    "description": "Extract structured facts from natural conversation",
                    "result": f"Collected {facts_count} facts"
                },
                {
                    "type": "PHASE_PROGRESSION",
                    "description": "Track conversation through 4-phase framework",
                    "result": f"Phase {self.current_phase}, Layer {self.current_layer}"
                },
                {
                    "type": "INTELLIGENT_QUESTIONING",
                    "description": "Generate contextually appropriate next questions using TYPE-080",
                    "result": "Adaptive questioning based on fact gaps and student context"
                }
            ],
            "provenance": [
                {
                    "type": "EQ_PROFILE",
                    "reference": "Jenny's Coaching Style",
                    "summary": "Based on 94 real coaching conversations analyzed for authentic tone",
                    "confidence": 0.92
                },
                {
                    "type": "FACT_TAXONOMY",
                    "reference": "Universal Types System",
                    "summary": "27-layer intelligence framework with 104 fact kinds",
                    "confidence": 0.95
                }
            ]
        }

    # =========================================================================
    # BASEAGENT METHOD OVERRIDES (v2.1.2+)
    # =========================================================================

    async def handle_query(self, query: AgentQuery) -> AgentResponse:
        """
        Override parent's handle_query to include citations and debug traces in all responses.

        This ensures intelligence transparency like v1.6, where every response
        included citation metadata showing frameworks, EQ profile, intelligence
        types, and provenance used, plus debug traces for longitudinal analysis.

        Args:
            query: The student's query

        Returns:
            AgentResponse with citations and debug_traces in metadata
        """
        # Initialize tracer for this request
        from intelligence import IntelligenceTracer

        tracer = IntelligenceTracer(
            student_id=query.student_id,
            agent_type="assessment",
            db_session=None  # DB persistence handled separately
        )

        # Log request start
        tracer.add_trace("API", f"Processing query: {query.message[:50] if query.message else '(empty)'}...", {
            "query_id": query.query_id,
            "student_id": query.student_id
        })

        # Call parent implementation first
        response = await super().handle_query(query)

        # Log response generation
        tracer.add_trace("MESSAGE", f"Generated response: {response.response_text[:50]}...", {
            "response_id": response.response_id,
            "intelligence_used": response.intelligence_used
        })

        # Add citations to metadata if not already present
        if response.metadata is None:
            response.metadata = {}

        # Build citations using the existing _build_citations method
        # This includes chips_used, frameworks_applied, eq_profile, provenance, intel_types
        if 'citations' not in response.metadata:
            try:
                # Get current facts count from fact store
                # Use self.facts_collected as a proxy (tracked internally)
                facts_count = self.facts_collected if hasattr(self, 'facts_collected') else 0

                response.metadata['citations'] = self._build_citations(facts_count)

                # Log citation addition
                tracer.add_trace("INTEL", "Added citations to response", {
                    "facts_count": facts_count,
                    "frameworks": len(response.metadata['citations'].get('frameworks_applied', [])),
                    "intel_types": len(response.metadata['citations'].get('intel_types', []))
                })

                logger.debug(f"[CITATIONS] Added to response for student {query.student_id}")

            except Exception as e:
                logger.error(f"[CITATIONS] Failed to add citations: {str(e)}")
                tracer.add_trace("VALIDATION", f"Citation build failed: {str(e)}", {})

                # Provide empty citations structure rather than none
                response.metadata['citations'] = {
                    'chips_used': [],
                    'frameworks_applied': [],
                    'eq_profile_applied': False,
                    'eq_stats': {},
                    'intel_types': [],
                    'provenance': []
                }

        # Add debug traces to metadata
        response.metadata['debug_traces'] = tracer.get_all_traces()

        # Log completion
        tracer.add_trace("API", "Request completed successfully", {
            "total_traces": len(tracer.traces)
        })

        return response

    # =========================================================================
    # BASEAGENT ABSTRACT METHODS (Required)
    # =========================================================================

    def get_required_facts(self) -> List[FactCategory]:
        """
        Assessment agent needs access to all fact categories

        NOTE: We return an empty list because assessment agent COLLECTS facts
        rather than requiring them upfront. Facts are built progressively
        through the 4-phase assessment process.

        Returns:
            Empty list (assessment is fact-collecting, not fact-requiring)
        """
        # Return empty list to bypass fact sufficiency check
        # Assessment agent builds facts progressively
        return []

    def get_domain_intelligence_ids(self) -> List[str]:
        """
        Declare assessment-specific intelligence types

        Returns:
            List of 6 assessment intelligence type IDs
        """
        return self.ASSESSMENT_INTELLIGENCE_IDS

    async def generate_response(
        self,
        query: AgentQuery,
        state: 'RequestStateManager'
    ) -> str:
        """
        Generate assessment response using state manager

        ✅ V2.1 CRITICAL: Uses RequestStateManager for read-your-writes consistency

        Args:
            query: The user's message
            state: RequestStateManager instance

        Returns:
            Response text
        """
        # Load assessment state
        await self._load_assessment_state(query.student_id)

        # Get current facts from state
        facts = await state.get_facts()

        # Extract facts from message
        extracted_facts = await self._extract_facts_from_message(
            student_id=query.student_id,
            message=query.message,
            existing_facts=facts
        )

        # ✅ V2.1 FIX: Store facts via state manager (auto-reloads)
        if extracted_facts:
            await state.add_facts(extracted_facts)
            self.facts_collected += len(extracted_facts)
            self.logger.info(f"[EXTRACT] Stored {len(extracted_facts)} facts, state auto-reloaded")

        # ✅ V2.1 CRITICAL: Get fresh facts after storing
        fresh_facts = await state.get_facts()
        self.logger.debug(f"[EXTRACT] Fresh facts count: {len(fresh_facts.facts)}")

        # Check phase advancement
        await self._check_phase_advancement()

        # ✅ V2.1 FIX: Generate question using FRESH facts
        next_question = await self._generate_intelligent_question(query, fresh_facts)

        # Update assessment state
        await self._update_assessment_state(query.student_id)

        return next_question

    # =========================================================================
    # ASSESSMENT STATE MANAGEMENT
    # =========================================================================

    async def _load_assessment_state(self, student_id: str):
        """
        Load assessment state from conversation_state table

        This preserves the v1.6 phase/layer tracking system.

        ✅ V2.1.3: Initializes QuestionTracker for existing conversations
        """
        # Query conversation_state table (v1.6 table)
        from primitives.database import execute_one

        query = """
            SELECT
                current_phase,
                current_layer,
                facts_collected,
                questions_asked,
                welcome_sent
            FROM conversation_state
            WHERE student_id = $1
        """

        row = await execute_one(query, student_id)

        if row:
            self.current_phase = row['current_phase']
            self.current_layer = row['current_layer']
            self.facts_collected = row['facts_collected']
            self.logger.debug(
                f'[STATE] Loaded: Phase {self.current_phase}, '
                f'Layer {self.current_layer}, '
                f'Facts {self.facts_collected}'
            )

            # ✅ V2.1.3 FIX (BUG #015 Issue #4): Initialize question tracker for existing conversation
            if not self.question_tracker:
                self.question_tracker = QuestionTracker(student_id=student_id, db_session=None)
                self.logger.info(f"[QUESTION] Initialized QuestionTracker for existing conversation")
        else:
            # First time student - initialize state
            await self._initialize_assessment_state(student_id)

    async def _initialize_assessment_state(self, student_id: str):
        """Initialize conversation_state for new student"""
        from primitives.database import execute_update

        query = """
            INSERT INTO conversation_state (
                student_id,
                current_phase,
                current_layer,
                facts_collected,
                questions_asked,
                welcome_sent,
                conversation_history,
                phase_transitions,
                created_ts,
                last_updated
            ) VALUES ($1, 1, 1, 0, 0, FALSE, '[]'::jsonb, '[]'::jsonb, NOW(), NOW())
            ON CONFLICT (student_id) DO NOTHING
        """

        await execute_update(query, student_id)

        self.current_phase = 1
        self.current_layer = 1
        self.facts_collected = 0

        self.logger.info(f'[STATE] Initialized for student {student_id}')

    async def _update_assessment_state(self, student_id: str):
        """Update conversation_state after processing message"""
        from primitives.database import execute_update

        query = """
            UPDATE conversation_state
            SET
                current_phase = $2,
                current_layer = $3,
                facts_collected = $4,
                message_count = message_count + 1,
                updated_at = NOW()
            WHERE student_id = $1
        """

        await execute_update(
            query,
            student_id,
            self.current_phase,
            self.current_layer,
            self.facts_collected
        )

    # =========================================================================
    # FACT EXTRACTION (v1.6 logic preserved)
    # =========================================================================

    async def _extract_facts_from_message(
        self,
        student_id: str,
        message: str,
        existing_facts: FactSet
    ) -> List[Dict[str, Any]]:
        """
        Extract facts from student message

        This preserves v1.6's hybrid extraction:
        1. Regex patterns (fast, deterministic)
        2. LLM extraction (deep, contextual)

        Args:
            student_id: Student ID
            message: Student's message
            existing_facts: Already collected facts

        Returns:
            List of extracted facts (not yet stored)
        """
        extracted = []

        # STEP 1: Regex extraction (fast patterns)
        regex_facts = self._regex_extract(student_id, message)
        extracted.extend(regex_facts)

        # STEP 2: LLM extraction (for complex facts)
        if message and len(message.strip()) > 0:
            llm_facts = await self._llm_extract(student_id, message, existing_facts)
            extracted.extend(llm_facts)

        self.logger.info(f'[EXTRACT] Found {len(extracted)} facts from message')

        return extracted

    def _regex_extract(self, student_id: str, message: str) -> List[Dict[str, Any]]:
        """
        Extract facts using regex patterns

        Preserves v1.6 regex extraction logic.
        """
        facts = []
        message_lower = message.lower()

        # GPA patterns
        gpa_patterns = [
            r'gpa.*?(\d+\.\d+)',
            r'(\d+\.\d+)\s*gpa',
            r'my gpa is (\d+\.\d+)',
        ]

        for pattern in gpa_patterns:
            match = re.search(pattern, message_lower)
            if match:
                gpa_value = match.group(1)
                facts.append({
                    'student_id': student_id,
                    'kind': 'gpa_unweighted',
                    'value': gpa_value,
                    'confidence': 0.9,
                    'extraction_source': 'regex'
                })
                break

        # SAT patterns
        sat_patterns = [
            r'sat.*?(\d{3,4})',
            r'(\d{3,4})\s*sat',
            r'got a (\d{3,4})',
        ]

        for pattern in sat_patterns:
            match = re.search(pattern, message_lower)
            if match:
                sat_value = match.group(1)
                if 400 <= int(sat_value) <= 1600:
                    facts.append({
                        'student_id': student_id,
                        'kind': 'sat_total',
                        'value': sat_value,
                        'confidence': 0.9,
                        'extraction_source': 'regex'
                    })
                    break

        # Grade level
        grade_patterns = [
            r'(freshman|sophomore|junior|senior)',
            r'(\d+)th grade',
            r'grade (\d+)',
            r'(\d+)th',  # Matches "10th", "11th", etc.
            r'^(\d+)$',  # Matches just "10", "11", etc.
            r"i'm in (\d+)",  # Matches "I'm in 10"
            r"i am in (\d+)",  # Matches "I am in 10"
        ]

        grade_map = {
            'freshman': '9',
            'sophomore': '10',
            'junior': '11',
            'senior': '12'
        }

        for pattern in grade_patterns:
            match = re.search(pattern, message_lower)
            if match:
                grade = match.group(1)
                if grade in grade_map:
                    grade = grade_map[grade]
                facts.append({
                    'student_id': student_id,
                    'kind': 'profile_grade_level',
                    'value': grade,
                    'confidence': 0.95,
                    'extraction_source': 'regex'
                })
                break

        return facts

    async def _llm_extract(
        self,
        student_id: str,
        message: str,
        existing_facts: FactSet
    ) -> List[Dict[str, Any]]:
        """
        Extract facts using Claude LLM for intelligent, context-aware extraction

        This handles complex responses like:
        - "Lincoln High School" → high_school fact
        - "Computer Science and Math" → interests facts
        - "I volunteer at the library" → activities fact
        """
        # Build context about what we already know
        collected_kinds = [f.kind for f in existing_facts.facts] if existing_facts.facts else []

        system_prompt = f"""You are an expert fact extractor for college admissions assessment.

Extract ALL factual information from the student's message into structured facts.

**Student's message:** "{message}"

**Facts already collected:** {', '.join(collected_kinds) if collected_kinds else 'None yet'}

**Fact extraction guidelines (use EXACT kind names):**

1. **High School / School Name:** School names, high school info
   - Extract as: {{"kind": "context_educational_setting", "value": "School Name"}}

2. **Interests/Subjects:** Academic interests, favorite subjects, passions
   - Extract as: {{"kind": "interests_academic_subject", "value": "Subject"}}
   - Extract EACH subject separately

3. **Activities/Extracurriculars:** Clubs, sports, projects, hobbies, volunteer work
   - Extract as: {{"kind": "activities_volunteer_work", "value": "Activity description"}}
   - Or: {{"kind": "activities_project", "value": "Project description"}}
   - Or: {{"kind": "activities_leadership_role", "value": "Leadership role"}}

4. **Target Major / Career Interest:** Intended major, career interest, future plans
   - Extract as: {{"kind": "interests_career_interest", "value": "Major/career name"}}

5. **Test Scores:** SAT/ACT scores
   - SAT total: {{"kind": "sat_total_score", "value": "score"}}
   - ACT composite: {{"kind": "act_composite", "value": "score"}}

6. **GPA:** Grade point average
   - Extract as: {{"kind": "profile_gpa", "value": "GPA value"}}

**CRITICAL RULES:**
- Use EXACT kind names as shown above (they must match database schema)
- Be LIBERAL - extract everything that seems relevant
- Multiple facts per message is GOOD
- Confidence: 0.9 for explicit, 0.7 for inferred
- You CAN extract new values for fact kinds already collected (e.g., multiple interests, refined career goals)
- Return empty array if nothing new to extract

**Response format (JSON only):**
{{"facts": [{{"kind": "...", "value": "...", "confidence": 0.9}}]}}
"""

        try:
            response = self.claude_client.chat_with_json(
                system=system_prompt,
                messages=[{
                    "role": "user",
                    "content": f"Extract facts from: {message}"
                }],
                max_tokens=500
            )

            facts = []
            for fact_data in response.get("facts", []):
                facts.append({
                    'student_id': student_id,
                    'kind': fact_data['kind'],
                    'value': fact_data['value'],
                    'confidence': fact_data.get('confidence', 0.8),
                    'extraction_source': 'llm'
                })

            self.logger.info(f'[LLM-EXTRACT] Found {len(facts)} facts from message: {message[:50]}...')

            return facts

        except Exception as e:
            self.logger.error(f'[LLM-EXTRACT] Failed: {e}')
            return []

    async def _store_extracted_facts(self, student_id: str, facts: List[Dict[str, Any]]):
        """Store extracted facts using FactStore"""
        for fact_data in facts:
            try:
                await self.fact_store.store_fact(
                    student_id=student_id,
                    kind=fact_data['kind'],
                    value=fact_data['value'],
                    confidence=fact_data['confidence'],
                    extraction_source=fact_data['extraction_source']
                )
            except Exception as e:
                self.logger.error(f'[STORE] Failed to store fact: {e}')

    # =========================================================================
    # PHASE ADVANCEMENT
    # =========================================================================

    async def _check_phase_advancement(self):
        """
        Check if student should advance to next phase

        Preserves v1.6 phase gate logic.
        """
        current_phase_config = self.PHASES[self.current_phase]
        min_facts = current_phase_config['min_facts']

        if self.facts_collected >= min_facts:
            if self.current_phase < 4:
                self.current_phase += 1
                self.current_layer = self.PHASES[self.current_phase]['layers'][0]

                self.logger.info(
                    f'[PHASE] Advanced to Phase {self.current_phase}: '
                    f'{self.PHASES[self.current_phase]["name"]}'
                )

    # =========================================================================
    # QUESTION GENERATION (Intelligence-Driven)
    # =========================================================================

    async def _generate_intelligent_question(
        self,
        query: AgentQuery,
        facts: FactSet
    ) -> str:
        """
        Generate next question using TYPE-080 intelligence

        This replaces the hardcoded question bank with real intelligence from
        W001-W008 coaching sessions.

        Args:
            query: Current query
            facts: All collected facts

        Returns:
            Adaptive question based on current phase and missing data
        """
        # Get intelligence registry
        registry = get_intelligence_registry()

        # Get TYPE-080 (Four-Phase Assessment Flow)
        type_080 = registry.get("TYPE-080")

        if not type_080:
            # Fallback to hardcoded questions if TYPE-080 not available
            self.logger.warning("[INTELLIGENCE] TYPE-080 not found, using fallback")
            return await self._generate_next_question(facts)

        # Prepare facts as a flat dictionary (fact_kind -> fact_value)
        facts_dict = {}
        for fact in facts.facts:
            facts_dict[fact.kind] = fact.value

        # Prepare intelligence input
        intelligence_input = IntelligenceInput(
            student_id=query.student_id,
            query=query.message,
            facts=facts_dict,
            context={
                "current_phase": self.current_phase,
                "current_layer": self.current_layer,
                "facts_collected": self.facts_collected
            }
        )

        # Execute TYPE-080
        self.logger.info("[INTELLIGENCE] Executing TYPE-080 for adaptive questioning")
        output = await type_080.execute(intelligence_input)

        # Get adaptive questions
        adaptive_questions = output.next_questions

        if not adaptive_questions:
            self.logger.info("[INTELLIGENCE] No adaptive questions, assessment may be complete")
            return "Great! We've covered a lot. Is there anything else you'd like to share about yourself?"

        # Log intelligence metadata
        self.logger.info(
            f"[INTELLIGENCE] TYPE-080 output: "
            f"phase={output.metadata.get('current_phase')}, "
            f"completion={output.metadata.get('overall_completion', 0):.0f}%, "
            f"confidence={output.confidence}, "
            f"questions_generated={len(adaptive_questions)}"
        )

        # Log insights if any
        if output.insights:
            for insight in output.insights:
                self.logger.info(f"[INSIGHT] {insight}")

        # ✅ V2.1.3 FIX (BUG #015 Issue #4): Question Loop Prevention
        # Check all adaptive questions to find one not yet asked
        selected_question = None

        if self.question_tracker:
            for question_obj in adaptive_questions:
                question_text = question_obj.question
                if not self.question_tracker.is_question_asked(question_text):
                    selected_question = question_text
                    self.logger.info(f"[QUESTION] Selected unique question from TYPE-080")
                    break
                else:
                    self.logger.warning(f"[QUESTION] Skipping duplicate: {question_text[:50]}...")

            # If all TYPE-080 questions are duplicates, use fallback
            if not selected_question:
                selected_question = get_unique_fallback(self.question_tracker)
                self.logger.warning(
                    f"[QUESTION] All TYPE-080 questions already asked, "
                    f"using fallback: {selected_question[:50]}..."
                )

            # Track the selected question
            self.question_tracker.add_question(
                selected_question,
                phase=self.current_phase,
                layer=self.current_layer
            )
            self.logger.info(
                f"[QUESTION] Tracked question "
                f"(Total: {self.question_tracker.get_question_count()})"
            )
        else:
            # Fallback if tracker not initialized (should not happen)
            selected_question = adaptive_questions[0].question
            self.logger.warning("[QUESTION] QuestionTracker not initialized, using first question")

        return selected_question

    async def _generate_next_question(self, facts: FactSet) -> str:
        """
        Generate next question based on phase and facts collected

        This is simplified for now - full v1.6 question generation
        would be much more sophisticated.

        ✅ V2.1.3: Includes question loop prevention

        Args:
            facts: Current facts

        Returns:
            Next question text
        """
        phase_name = self.PHASES[self.current_phase]['name']

        # Simple question bank (simplified for demonstration)
        questions = {
            1: [
                "Hi! I'm excited to get to know you. What grade are you in?",
                "What's your current GPA (unweighted and weighted if you have it)?",
                "Have you taken the SAT or ACT yet?",
            ],
            2: [
                "Tell me about your favorite extracurricular activity.",
                "What subjects are you most passionate about?",
                "What do you do in your free time?",
            ],
            3: [
                "What makes you different from other students?",
                "What's something you've overcome?",
                "What are you most proud of?",
            ],
            4: [
                "Looking at everything we've discussed, what excites you most about college?",
                "What type of college environment do you see yourself thriving in?",
                "Any questions for me about the college application process?",
            ]
        }

        phase_questions = questions.get(self.current_phase, questions[1])

        # ✅ V2.1.3 FIX (BUG #015 Issue #4): Find first question not yet asked
        selected_question = None

        if self.question_tracker:
            for question in phase_questions:
                if not self.question_tracker.is_question_asked(question):
                    selected_question = question
                    break

            # If all phase questions asked, use fallback
            if not selected_question:
                selected_question = get_unique_fallback(self.question_tracker)
                self.logger.warning(
                    f"[QUESTION] All phase {self.current_phase} questions asked, "
                    f"using fallback"
                )

            # Track the selected question
            self.question_tracker.add_question(
                selected_question,
                phase=self.current_phase,
                layer=self.current_layer
            )
        else:
            # Fallback if tracker not initialized
            question_index = min(
                self.facts_collected // 5,
                len(phase_questions) - 1
            )
            selected_question = phase_questions[question_index]

        return selected_question

    # =========================================================================
    # UTILITY METHODS
    # =========================================================================

    def get_assessment_progress(self) -> Dict[str, Any]:
        """
        Get current assessment progress

        Returns:
            Dictionary with progress metrics
        """
        phase_config = self.PHASES[self.current_phase]

        return {
            'current_phase': self.current_phase,
            'phase_name': phase_config['name'],
            'current_layer': self.current_layer,
            'facts_collected': self.facts_collected,
            'phase_progress': min(
                self.facts_collected / phase_config['min_facts'],
                1.0
            ),
            'overall_progress': min(self.facts_collected / 75, 1.0)
        }

    def __repr__(self) -> str:
        return (
            f'<AssessmentAgentV2 '
            f'phase={self.current_phase} '
            f'layer={self.current_layer} '
            f'facts={self.facts_collected}>'
        )
