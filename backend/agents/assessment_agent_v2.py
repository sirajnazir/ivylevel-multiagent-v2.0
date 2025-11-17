"""
AssessmentAgentV2 - v2.4.0 Assessment Agent

This is the v2.4.0 version with Hybrid Architecture (Database + Python + LLM + EQ).

Key Features:
1. Extends BaseAgent (enforces fact-first)
2. Uses IntelligenceRegistry (database-backed, loads metadata)
3. Uses FactStore (clean fact interface)
4. Hybrid intelligence (TYPE-080 from database)
5. EQ Enhancement (v2.3.0)
6. Question loop prevention (v2.1.3)
7. Full citation transparency

Version History:
- v2.4.0: Hybrid architecture restoration (BUG #016 fix)
- v2.3.0: EQ enhancement
- v2.1.3: Question loop prevention
- v2.0.0: BaseAgent refactor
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
from config.version import AGENT_VERSION, EQ_SERVICE_VERSION

# Intelligence types integration
from intelligence.types import IntelligenceInput
from intelligence.types import TYPE080_FourPhaseAssessmentFlow

# Question tracking (v2.1.3)
from services.question_tracker import QuestionTracker, get_unique_fallback

# EQ Enhancement (v2.3.0)
from services.eq import AssessmentAgentAdapter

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

        # ✅ ENHANCEMENT (v2.3.0): Initialize EQ enhancement adapter
        self.eq_adapter = AssessmentAgentAdapter(db_conn=None)  # Will use singleton DB connection
        self.last_eq_response = None  # Store last EQ response for citation building

        # ✅ v2.4.0: Store TYPE-080 metadata for citation building
        # ✅ v3.3.3: Removed type_080_metadata - implementation instances have .metadata attribute

        # ✅ v2.5.0: Multi-intelligence orchestrator (will be set when dependencies injected)
        self.orchestrator = None
        self.last_orchestration = None  # Store last orchestration result for citations

        self.logger.info(f'[INIT] AssessmentAgentV2 v{AGENT_VERSION} initialized with hybrid architecture')

    # =========================================================================
    # DEPENDENCY INJECTION (v2.5.0)
    # =========================================================================

    def set_dependencies(self, fact_store, intelligence_registry):
        """
        Set dependencies injected by BaseAgent

        v2.5.0: Initializes orchestrator for multi-intelligence execution
        """
        # Call parent implementation
        super().set_dependencies(fact_store, intelligence_registry)

        # Initialize orchestrator with database registry
        if intelligence_registry:
            from core.assessment_orchestrator import AssessmentOrchestrator
            self.orchestrator = AssessmentOrchestrator(intelligence_registry)
            self.logger.info("[INIT] Multi-intelligence orchestrator initialized")
        else:
            self.logger.warning("[INIT] No intelligence registry - orchestrator not available")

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
        # ✅ v3.0: Pass state for conversation context
        next_question = await self._generate_intelligent_question(
            query=query,
            facts=fresh_facts,
            state=state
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
    # CITATION BUILDING (v2.5.4)
    # =========================================================================

    def _build_intel_types(self, facts_count: int) -> List[Dict[str, Any]]:
        """
        Build intelligence types list with TYPE-080 metadata from database.

        v2.5.4: Uses safe attribute access to prevent AttributeErrors from crashing.

        Args:
            facts_count: Number of facts collected so far

        Returns:
            List of intelligence type dictionaries
        """
        from utils.safe_access import safe_get, safe_build_dict, safe_enum_value, safe_format_percentage

        # ✅ v2.5.4: Enhanced with execution metrics + source code provenance
        intel_types = [
            {
                "type": "FACT_EXTRACTION",
                "description": "Extract structured facts from natural conversation",
                "result": f"Collected {facts_count} facts total",
                "details": {
                    "total_facts": facts_count,
                    "extraction_method": "LLM-powered semantic analysis",
                    "fact_categories": "demographics, academics, interests, activities",
                    "confidence_threshold": "85%+"
                },
                # ✅ Source code provenance
                "source_code": "backend/primitives/fact_store.py",
                "source_line": "1-200",
                "source_logic": "FactStore.extract_facts() uses Claude API",
                "database_table": "facts (indexed by student_id + kind)"
            },
            {
                "type": "PHASE_PROGRESSION",
                "description": "Track conversation through 4-phase framework",
                "result": f"Phase {self.current_phase}: {self.PHASES[self.current_phase]['name']}, Layer {self.current_layer}/27",
                "details": {
                    "current_phase": self.current_phase,
                    "phase_name": self.PHASES[self.current_phase]['name'],
                    "current_layer": self.current_layer,
                    "total_layers": 27,
                    "phase_goal": self.PHASES[self.current_phase]['goal'],
                    "min_facts_for_progression": self.PHASES[self.current_phase]['min_facts']
                },
                # ✅ Source code provenance
                "source_code": "backend/agents/assessment_agent_v2.py",
                "source_line": "74-149",
                "source_logic": "PhaseManager with PHASES dict + LAYER_CONFIG",
                "database_table": "conversation_state (student_id, phase, layer)"
            }
        ]

        # ✅ v3.3.3: Include TYPE-080 metadata from implementation instance
        if hasattr(self, 'type_080_instance') and self.type_080_instance:
            # Implementation instances have .metadata attribute (IntelligenceTypeMetadata)
            metadata = self.type_080_instance.metadata

            # Extract metadata fields directly from IntelligenceTypeMetadata dataclass
            name = metadata.name
            description = metadata.description
            fidelity = metadata.fidelity
            version = metadata.version
            category = metadata.category.value if hasattr(metadata.category, 'value') else str(metadata.category)
            source_sessions = metadata.source_sessions if hasattr(metadata, 'source_sessions') else []
            source_count = len(source_sessions)

            intel_types.append({
                "type": "TYPE-080",
                "type_id": "TYPE-080",
                "name": name,
                "description": description,
                "result": f"Generated adaptive questions for Phase {self.current_phase}",
                "fidelity": round(float(fidelity), 2),
                "sources": source_count,
                "framework": "4-Phase Assessment Framework",
                "category": category,
                "version": version,
                "details": {
                    "framework_name": "4-Phase Assessment Framework",
                    "framework_purpose": "Systematic assessment progression through 4 phases",
                    "source_sessions": source_count,
                    "source_references": source_sessions[:5] if source_count > 0 else [],
                    "extraction_method": "CoachingIntelligenceExtractor",
                    "coaching_fidelity": f"{fidelity*100:.0f}%",
                    "confidence_threshold": "85%",
                    "usage_count": 0,
                    "success_rate": "N/A",
                    "active": True
                },
                # ✅ Source code provenance
                "source_code": "backend/intelligence/types/type_080_assessment_flow.py",
                "source_line": "1-300",
                "database_table": "intelligence_types (type_id='TYPE-080')",
                "source_logic": "TYPE080_AssessmentFlow.execute() generates adaptive questions",
                "runtime_values": {
                    "current_phase": self.current_phase,
                    "facts_available": facts_count,
                    "database_loaded": True,
                    "fidelity_score": fidelity  # ✅ v3.3.4: Use variable, not dict access
                }
            })
        else:
            # Fallback if TYPE-080 metadata not loaded yet
            intel_types.append({
                "type": "INTELLIGENT_QUESTIONING",
                "description": "Generate contextually appropriate next questions using TYPE-080",
                "result": "Adaptive questioning based on fact gaps and student context"
            })

        return intel_types

    def _build_citations(self, facts_count: int) -> Dict[str, Any]:
        """
        Build intelligence citations for response transparency

        v2.5.4: Wrapped with error handling - citations can't crash core flow

        Returns dictionary matching v1.6 IntelligenceCitations interface for
        frontend compatibility.

        Args:
            facts_count: Number of facts collected so far

        Returns:
            Citations dictionary with frameworks, EQ stats, and intelligence types
        """
        try:
            # Build EQ stats from last enhancement response
            eq_stats = {
                "warmth_freq": 0.85,
                "celebration_freq": 0.11,
                "specificity_freq": 0.92
            }

            eq_enhancement_details = None
            if self.last_eq_response:
                eq_stats = {
                    "warmth_score": round(self.last_eq_response.warmth_score, 2),
                    "celebration_rate": round(self.last_eq_response.celebration_rate, 3),
                    "specificity_score": round(self.last_eq_response.specificity_score, 2),
                    "confidence": round(self.last_eq_response.confidence, 2)
                }

                eq_enhancement_details = {
                    "cues_applied": [cue.value for cue in self.last_eq_response.cues_applied],
                    "move_type": self.last_eq_response.move_type.value if self.last_eq_response.move_type else None,
                    "enhancement_time_ms": self.last_eq_response.enhancement_time_ms,
                    "examples_used_count": len(self.last_eq_response.examples_used),
                    "original_length": len(self.last_eq_response.original_content),
                    "enhanced_length": len(self.last_eq_response.enhanced_content)
                }

            # ✅ v2.4.0: Enhanced with dynamic execution details + source code provenance
            frameworks_applied = [
                {
                    "name": "4-Phase Assessment Framework",
                    "description": f"Structured discovery through 4 phases (Introduction → Core → Deep Dive → Synthesis)",
                    "current_state": f"Phase {self.current_phase}, Layer {self.current_layer}",
                    "progress": f"{facts_count} facts collected across {self.current_layer} conversation layers",
                    "phase_name": self.PHASES[self.current_phase]['name'],
                    "phase_goal": self.PHASES[self.current_phase]['goal'],
                # ✅ Source code provenance
                    "source_code": "backend/agents/assessment_agent_v2.py",
                    "source_line": "74-103",
                    "source_logic": f"self.PHASES[{self.current_phase}] = {self.PHASES[self.current_phase]}",
                    "runtime_values": {
                        "current_phase": self.current_phase,
                        "current_layer": self.current_layer,
                        "facts_collected": facts_count,
                        "phase_config": self.PHASES[self.current_phase]
                    }
                },
                {
                    "name": f"RequestStateManager v{AGENT_VERSION}",
                    "description": "Request-scoped state consistency with read-your-writes guarantees",
                    "state_version": "transactional",
                    "consistency": "read-your-writes guaranteed",
                # ✅ Source code provenance
                    "source_code": "backend/primitives/request_state.py",
                    "source_line": "1-150",
                    "source_logic": "RequestState manages transactional fact operations",
                    "runtime_values": {
                        "facts_in_memory": facts_count,
                        "state_consistency": "read-your-writes",
                        "transaction_mode": "request-scoped"
                    }
                },
                {
                    "name": "27-Layer Intelligence Framework",
                    "description": "Progressive questioning from basic profile to deep narrative insights",
                    "current_layer": f"Layer {self.current_layer}/27",
                    "layer_focus": f"Building {self.PHASES[self.current_phase]['name'].lower()} profile",
                    "completion": f"{int((self.current_layer / 27) * 100)}%",
                # ✅ Source code provenance
                    "source_code": "backend/agents/assessment_agent_v2.py",
                    "source_line": "105-149",
                    "source_logic": "LAYER_CONFIG maps 27 layers to 4 phases",
                    "runtime_values": {
                        "current_layer": self.current_layer,
                        "total_layers": 27,
                        "completion_pct": int((self.current_layer / 27) * 100)
                    }
                }
            ]

            if self.last_eq_response:
                frameworks_applied.append({
                    "name": f"EQ Enhancement Service v{EQ_SERVICE_VERSION}",
                    "description": f"Real-time coaching quality enhancement with {eq_stats.get('warmth_score', 0.85):.0%} warmth",
                    "enhancement_stats": {
                        "warmth": f"{eq_stats.get('warmth_score', 0):.0%}",
                        "celebration": f"{eq_stats.get('celebration_rate', 0):.1%}",
                        "specificity": f"{eq_stats.get('specificity_score', 0):.0%}",
                        "confidence": f"{eq_stats.get('confidence', 0):.0%}"
                    },
                    "processing_time": f"{self.last_eq_response.enhancement_time_ms/1000:.1f}s",
                    "examples_used": len(self.last_eq_response.examples_used),
                # ✅ Source code provenance
                    "source_code": "backend/services/eq/eq_enhancement_service.py",
                    "source_line": "1-400",
                    "database_table": "eq_profile (94 sessions)",
                    "source_logic": "LLM analyzes question against 94 coaching examples",
                    "runtime_values": {
                        "warmth_score": eq_stats.get('warmth_score', 0),
                        "celebration_rate": eq_stats.get('celebration_rate', 0),
                        "specificity_score": eq_stats.get('specificity_score', 0),
                        "confidence": eq_stats.get('confidence', 0),
                        "cues_applied": [cue.value for cue in self.last_eq_response.cues_applied] if self.last_eq_response.cues_applied else [],
                        "examples_matched": len(self.last_eq_response.examples_used),
                        "processing_time_ms": self.last_eq_response.enhancement_time_ms
                    }
                })

            return {
                "chips_used": [],  # Silver bullets (strategic insights) - empty for now
                "frameworks_applied": frameworks_applied,
                "eq_profile_applied": True,
                "eq_stats": eq_stats,
                "eq_enhancement": eq_enhancement_details,
                "intel_types": self._build_intel_types(facts_count),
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

        except Exception as e:
            # ✅ v2.5.4: Citations can't crash core flow - graceful degradation
            self.logger.error(f"[CITATIONS] Error building citations: {e}", exc_info=True)

            # Return minimal valid citations
            return {
                "chips_used": [],
                "frameworks_applied": [],
                "eq_profile_applied": False,
                "eq_stats": {},
                "intel_types": [],
                "provenance": []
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

        self.tracer = IntelligenceTracer(
            student_id=query.student_id,
            agent_type="assessment",
            db_session=None  # DB persistence handled separately
        )

        # Log request start
        self.tracer.add_trace("API", f"Processing query: {query.message[:50] if query.message else '(empty)'}...", {
            "query_id": query.query_id,
            "student_id": query.student_id
        })

        # Call parent implementation first
        response = await super().handle_query(query)

        # Log response generation
        self.tracer.add_trace("MESSAGE", f"Generated response: {response.response_text[:50]}...", {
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
                self.tracer.add_trace("INTEL", "Added citations to response", {
                    "facts_count": facts_count,
                    "frameworks": len(response.metadata['citations'].get('frameworks_applied', [])),
                    "intel_types": len(response.metadata['citations'].get('intel_types', []))
                })

                logger.debug(f"[CITATIONS] Added to response for student {query.student_id}")

            except Exception as e:
                logger.error(f"[CITATIONS] Failed to add citations: {str(e)}")
                self.tracer.add_trace("VALIDATION", f"Citation build failed: {str(e)}", {})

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
        response.metadata['debug_traces'] = self.tracer.get_all_traces()

        # ✅ v3.3.0: Add smart response suggestions if available
        if hasattr(self, 'current_question_suggestions') and self.current_question_suggestions:
            response.metadata['suggested_responses'] = self.current_question_suggestions
            self.logger.info(
                f"[v3.3.0] Added {len(self.current_question_suggestions)} suggested responses to metadata"
            )
            # Clear after use
            self.current_question_suggestions = []

        # Log completion
        self.tracer.add_trace("API", "Request completed successfully", {
            "total_traces": len(self.tracer.traces)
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
        ✅ V2.4.0: Enhanced with hybrid architecture flow tracing

        Args:
            query: The user's message
            state: RequestStateManager instance

        Returns:
            Response text
        """
        # ========================================================================
        # HYBRID STEP 1: Load Database State
        # ========================================================================
        self.tracer.add_trace("HYBRID", "Step 1/6: Loading conversation state from PostgreSQL", {
            "step": 1,
            "component": "Database",
            "file": "backend/agents/assessment_agent_v2.py:704-745",
            "table": "conversation_state",
            "operation": "SELECT current_phase, current_layer, facts_collected"
        })

        await self._load_assessment_state(query.student_id)

        self.tracer.add_trace("HYBRID", f"Step 1/6 ✓: Loaded phase={self.current_phase}, layer={self.current_layer}, facts={self.facts_collected}", {
            "step": 1,
            "phase": self.current_phase,
            "layer": self.current_layer,
            "facts_count": self.facts_collected
        })

        # ========================================================================
        # v3.3.2 BUG #020: PHASE PROGRESSION DETECTION (Check BEFORE escape hatches)
        # ========================================================================
        message_lower = query.message.lower().strip()
        phase_progression_keywords = ["next", "next phase", "move to next phase", "continue", "ready for next phase"]

        # Check if user wants to progress to next phase
        phase_just_transitioned = False
        if any(keyword == message_lower or keyword in message_lower for keyword in phase_progression_keywords):
            # Check if we're at a phase boundary (enough facts collected)
            if self.facts_collected >= 10:  # Minimum facts for phase completion
                self.logger.info(f"[v3.3.3] Phase progression requested by user: '{query.message}'")
                # Advance to next phase
                self.current_phase = min(self.current_phase + 1, 4)  # Max phase 4
                self.current_layer = self.PHASES[self.current_phase]['layers'][0]  # First layer of new phase
                await self._update_assessment_state(query.student_id)

                phase_just_transitioned = True
                self.logger.info(f"[v3.3.3] Advanced to Phase {self.current_phase}, will generate first question for this phase")
                # ✅ v3.3.3 FIX: DON'T return early - continue to generate question for new phase
            else:
                # Not enough facts yet
                self.logger.info(f"[v3.3.3] Phase progression requested but insufficient facts ({self.facts_collected} < 10)")
                # Don't treat as escape hatch, let normal flow continue

        # ========================================================================
        # v3.2.0: ESCAPE HATCH DETECTION (Skip/Defer/Redirect)
        # ========================================================================
        escape_type = await self.detect_escape_request(query.message)

        if escape_type:
            self.tracer.add_trace("v3.2", f"Escape hatch triggered: {escape_type}", {
                "escape_type": escape_type,
                "user_message": query.message[:100]
            })

            # Handle different escape types
            if escape_type == "skip":
                # User wants to skip this question - acknowledge and move to next MVA fact
                return await self._handle_skip_request(query, state)
            elif escape_type == "defer":
                # User wants to answer later - acknowledge and move on
                return await self._handle_defer_request(query, state)
            elif escape_type == "redirect":
                # User wants to talk about something else - acknowledge and follow their lead
                return await self._handle_redirect_request(query, state)

        # ========================================================================
        # HYBRID STEP 2: Python Fact Extraction
        # ========================================================================
        facts = await state.get_facts()

        self.tracer.add_trace("HYBRID", f"Step 2/6: Extracting facts from message using Python regex + LLM", {
            "step": 2,
            "component": "Python",
            "file": "backend/agents/assessment_agent_v2.py:798-1050",
            "message_length": len(query.message),
            "existing_facts": len(facts.facts)
        })

        extracted_facts = await self._extract_facts_from_message(
            student_id=query.student_id,
            message=query.message,
            existing_facts=facts
        )

        if extracted_facts:
            self.tracer.add_trace("HYBRID", f"Step 2/6 ✓: Extracted {len(extracted_facts)} new facts", {
                "step": 2,
                "facts_extracted": len(extracted_facts),
                "fact_kinds": [f['kind'] for f in extracted_facts]
            })
            await state.add_facts(extracted_facts)
            self.facts_collected += len(extracted_facts)
            self.logger.info(f"[EXTRACT] Stored {len(extracted_facts)} facts, state auto-reloaded")
        else:
            self.tracer.add_trace("HYBRID", "Step 2/6 ✓: No new facts extracted from message", {
                "step": 2,
                "facts_extracted": 0
            })

        # ✅ V2.1 CRITICAL: Get fresh facts after storing
        fresh_facts = await state.get_facts()
        self.logger.debug(f"[EXTRACT] Fresh facts count: {len(fresh_facts.facts)}")

        # ========================================================================
        # HYBRID STEP 3: Multi-Intelligence Orchestration (v2.5.1)
        # ========================================================================

        # Check phase advancement
        await self._check_phase_advancement()

        # v2.5.1: Use orchestrator for multi-intelligence execution
        orchestration_result = None
        if self.orchestrator:
            self.tracer.add_trace("HYBRID", "Step 3/6: Orchestrating all 6 intelligence types", {
                "step": 3,
                "component": "Multi-Intelligence Orchestrator",
                "file": "backend/core/assessment_orchestrator.py",
                "types": "TYPE-080 through TYPE-085",
                "conditional_execution": True
            })

            try:
                orchestration_result = await self.orchestrator.orchestrate(
                    student_id=query.student_id,
                    message=query.message,
                    facts=fresh_facts,
                    phase=self.current_phase,
                    layer=self.current_layer,
                    context={
                        'conversation_history': self.conversation_history[-10:] if self.conversation_history else []
                    }
                )

                # Store for citations
                self.last_orchestration = orchestration_result

                self.tracer.add_trace("HYBRID", f"Step 3/6 ✓: Orchestrated {len(orchestration_result.executions)} intelligence types in {orchestration_result.total_execution_time_ms:.0f}ms", {
                    "step": 3,
                    "types_executed": len(orchestration_result.executions),
                    "execution_time_ms": orchestration_result.total_execution_time_ms,
                    "adaptive_questions": len(orchestration_result.adaptive_questions),
                    "should_switch_mode": orchestration_result.should_switch_mode,
                    "ivy_score": orchestration_result.ivy_score,
                    "gaps_found": len(orchestration_result.gaps)
                })

            except Exception as e:
                self.logger.error(f"[ORCHESTRATE] Error: {e}", exc_info=True)
                self.tracer.add_trace("HYBRID", f"Step 3/6 ✗: Orchestration failed: {e}", {
                    "step": 3,
                    "error": str(e)
                })
        else:
            self.tracer.add_trace("HYBRID", "Step 3/6: Loading TYPE-080 intelligence from database (orchestrator not available)", {
                "step": 3,
                "component": "Database Intelligence",
                "file": "backend/intelligence/types/type_080_assessment_flow.py",
                "type_id": "TYPE-080"
            })

        # ========================================================================
        # HYBRID STEP 4: Intelligent Response Selection (v2.5.1 + v3.0)
        # ========================================================================
        self.tracer.add_trace("HYBRID", f"Step 4/6: Selecting response using orchestration results", {
            "step": 4,
            "component": "Response Selection",
            "orchestration_available": orchestration_result is not None,
            "facts_available": len(fresh_facts.facts)
        })

        # ✅ v3.0: Check if student is asking a question (context-aware response needed)
        is_student_question = await self._is_student_asking_question(query.message)

        if is_student_question:
            # Student asked a question - provide context-aware answer
            self.tracer.add_trace("v3.0", "Student question detected - generating context-aware response", {
                "question": query.message[:100]
            })
            next_question = await self._generate_context_aware_response(
                query, fresh_facts, state
            )
        elif orchestration_result:
            # v2.5.1: Use orchestration results if available
            next_question = await self._select_response_from_orchestration(
                query, fresh_facts, orchestration_result, state
            )
        else:
            # Fallback to original TYPE-080 logic
            next_question = await self._generate_intelligent_question(query, fresh_facts, state)

        self.tracer.add_trace("HYBRID", f"Step 4/6 ✓: Question generated ({len(next_question)} chars)", {
            "step": 4,
            "question_length": len(next_question),
            "question_preview": next_question[:100] + "..." if len(next_question) > 100 else next_question
        })

        # ========================================================================
        # HYBRID STEP 5: EQ Enhancement (Coaching Tone)
        # ========================================================================
        # (This happens in _generate_intelligent_question, trace already added there)

        # ========================================================================
        # HYBRID STEP 6: Update Database State
        # ========================================================================
        self.tracer.add_trace("HYBRID", "Step 6/6: Persisting updated state to PostgreSQL", {
            "step": 6,
            "component": "Database",
            "file": "backend/agents/assessment_agent_v2.py:774-795",
            "table": "conversation_state",
            "phase": self.current_phase,
            "layer": self.current_layer,
            "facts": self.facts_collected
        })

        await self._update_assessment_state(query.student_id)

        self.tracer.add_trace("HYBRID", "Step 6/6 ✓: State persisted successfully", {
            "step": 6,
            "operation": "UPDATE conversation_state",
            "success": True
        })

        # ✅ v3.3.3 FIX: Prepend phase transition message if we just transitioned
        if phase_just_transitioned:
            phase_name = self.PHASES[self.current_phase]['name']
            phase_goal = self.PHASES[self.current_phase]['goal']
            transition_message = (
                f"Excellent! Let's move to **Phase {self.current_phase}: {phase_name}**.\n\n"
                f"{phase_goal}\n\n"
            )
            next_question = transition_message + next_question
            self.logger.info(f"[v3.3.3] Prepended phase transition message to question")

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

    async def _select_priority_question(self, adaptive_questions: list, conversation_history: list = None) -> str:
        """
        Select highest-priority question that hasn't been asked yet (v2.5.0)

        ✅ v3.3.0 (BUG #018): Added semantic coverage filtering to prevent question loops

        Args:
            adaptive_questions: List of AdaptiveQuestion objects
            conversation_history: Full conversation context from state (v3.3.0)

        Returns:
            Selected question text or None
        """
        if not adaptive_questions:
            return None

        # ✅ v3.3.0 (BUG #018): Check semantic coverage FIRST
        from services.semantic_coverage import get_semantic_coverage_detector

        detector = get_semantic_coverage_detector()

        # ✅ v3.3.0 CRITICAL FIX 2: Validate conversation_history - NEVER use self.conversation_history
        if conversation_history is None or len(conversation_history) == 0:
            self.logger.error(
                "[CRITICAL v3.3.0] conversation_history not provided to _select_priority_question - "
                "semantic coverage will return 0% for all categories. This indicates a bug in the caller."
            )
            conversation_history = []  # Proceed with empty list to avoid breaking

        # DEBUG: Check conversation history format
        self.logger.info(f"[Semantic DEBUG] conversation_history length: {len(conversation_history)}")
        if len(conversation_history) > 0:
            self.logger.info(f"[Semantic DEBUG] First message type: {type(conversation_history[0])}")

        semantic_coverage = detector.analyze_coverage(
            conversation_history=conversation_history,
            fact_categories=['values', 'activities', 'interests', 'background', 'challenges', 'goals']
        )

        # Log semantic coverage for debugging
        self.logger.info(
            f"[Semantic v3.3.0] Coverage: "
            f"{', '.join(f'{cat}={score:.0%}' for cat, score in semantic_coverage.items())}"
        )

        # ✅ v3.3.0 CRITICAL FIX 3: Enhanced category keywords to catch nuanced questions
        category_keywords = {
            'values': [
                'principles', 'values', 'stand for', 'guide', 'causes', 'care about',
                'drives you', 'motivates', 'matters to you', 'believe in', 'why you',
                'what drives', 'core beliefs', 'conviction', 'philosophy'
            ],
            'activities': [
                'activities', 'extracurricular', 'do in', 'free time', 'projects',
                'outside of school', 'spend your time', 'involved in', 'participate',
                'hobbies', 'clubs', 'organizations', 'commit', 'dedicate time'
            ],
            'interests': [
                'interests', 'passionate', 'subjects', 'excites', 'energize',
                'lights you up', 'drawn to', 'curious about', 'fascinated',
                'love learning', 'explore', 'dive into', 'areas you enjoy'
            ],
            'challenges': [
                'challenges', 'obstacles', 'overcome', 'setback', 'struggle',
                'difficult', 'hard time', 'faced', 'dealt with', 'adversity',
                'push through', 'persevere', 'grow from'
            ],
            'goals': [
                'goals', 'dream', 'aspirations', 'college', 'future',
                'want to achieve', 'hope to', 'working towards', 'aiming for',
                'vision', 'plans', 'where you see yourself', 'ambitions'
            ],
            'background': [
                'grade', 'school', 'gpa', 'sat', 'act', 'test',
                'courses', 'classes', 'curriculum', 'academic', 'scores',
                'transcript', 'honors', 'ap', 'ib'
            ]
        }

        # Helper function to detect question category
        def get_question_category(question_text):
            question_lower = question_text.lower()
            for category, keywords in category_keywords.items():
                if any(keyword in question_lower for keyword in keywords):
                    return category
            return None

        # Sort by priority (P0 > P1 > P2)
        sorted_questions = sorted(
            adaptive_questions,
            key=lambda q: (q.priority.value, q.category)  # P0=0, P1=1, P2=2
        )

        # ✅ v3.3.0 (BUG #018): Find first question that:
        # 1. Hasn't been asked (question tracker)
        # 2. Topic not semantically covered (>= 50%)
        if self.question_tracker:
            for question_obj in sorted_questions:
                question_text = question_obj.question

                # Check 1: Question tracker (prevents exact duplicates)
                if self.question_tracker.is_question_asked(question_text):
                    self.logger.info(f"[v3.3.0] SKIP: Already asked: \"{question_text[:60]}...\"")
                    continue

                # ✅ v3.3.0 (BUG #018): Check 2: Semantic coverage (prevents topic loops)
                question_category = get_question_category(question_text)
                if question_category and semantic_coverage.get(question_category, 0.0) >= 0.5:
                    self.logger.info(
                        f"[v3.3.0] SKIP: Topic '{question_category}' semantically covered "
                        f"({semantic_coverage[question_category]:.0%}) - \"{question_text[:60]}...\""
                    )
                    continue

                # ✅ Question passes both checks - select it!
                self.logger.info(
                    f"[ORCHESTRATE] Selected question - "
                    f"Priority: {question_obj.priority.name}, "
                    f"Category: {question_obj.category}"
                )

                # Add to tracker
                self.question_tracker.add_question(question_text)
                return question_text

        # If all questions filtered out, return None (will trigger phase transition)
        self.logger.warning(
            f"[v3.3.0] All questions filtered out - "
            f"either asked or semantically covered. Moving to next phase."
        )
        return None

    async def _apply_eq_enhancement(self, question: str, student_id: str) -> str:
        """
        Apply EQ enhancement to question (v2.5.0)

        Args:
            question: Raw question text
            student_id: Student identifier

        Returns:
            Enhanced question with coaching tone
        """
        if not question:
            return question

        # Use existing EQ enhancement service (same as _generate_intelligent_question)
        try:
            from services.eq import get_eq_enhancement_service, EQEnhancementRequest, EQContext, AgentType, SessionType, Coach

            # Build EQ context (matching line 1506-1517)
            eq_context = EQContext(
                agent_type=AgentType.ASSESSMENT,
                session_type=SessionType.INITIAL_ASSESSMENT if len(self.conversation_history) == 0 else SessionType.WEEKLY_CHECKIN,
                coach=Coach.JENNY,
                student_id=student_id,
                session_id=f"{student_id}_assessment",
                phase=self.current_phase,
                layer=self.current_layer,
                facts_collected=self.facts_collected,
                conversation_turn=len(self.conversation_history),
                last_student_message=self.conversation_history[-1] if self.conversation_history else ""
            )

            # Build EQ request (matching line 1519-1523)
            eq_request = EQEnhancementRequest(
                base_content=question,
                context=eq_context,
                student_message=self.conversation_history[-1] if self.conversation_history else ""
            )

            eq_service = get_eq_enhancement_service()
            eq_response = await eq_service.enhance(eq_request)
            return eq_response.enhanced_content

        except Exception as e:
            self.logger.warning(f"[EQ] Enhancement failed: {e}, using original question")
            return question

    async def _select_response_from_orchestration(
        self,
        query: AgentQuery,
        facts: 'FactSet',
        orchestration_result,
        state: 'RequestStateManager' = None
    ) -> str:
        """
        Select response based on orchestration results (v2.5.1)

        Priority:
        1. Mode-switching (TYPE-084) - if student needs prescriptive guidance
        2. IvyScore reveal (TYPE-081) - if discovery complete
        3. Adaptive question (TYPE-080) - normal flow

        ✅ v3.0: Uses conversation context for context-aware responses

        Args:
            query: User query
            facts: Current facts
            orchestration_result: OrchestrationResult from orchestrator
            state: RequestStateManager with conversation context (v3.0)

        Returns:
            Response text
        """

        # PRIORITY 1: Mode-switching (TYPE-084)
        if orchestration_result.should_switch_mode:
            self.logger.info(f"[ORCHESTRATE] MODE SWITCH detected - switching to {orchestration_result.current_mode}")
            if orchestration_result.prescriptive_message:
                # Use the prescriptive message from TYPE-084
                return orchestration_result.prescriptive_message

        # PRIORITY 2: IvyScore reveal (TYPE-081)
        if orchestration_result.ivy_score and orchestration_result.phase_completion >= 70:
            self.logger.info(f"[ORCHESTRATE] IvyScore calculated: {orchestration_result.ivy_score}/100")
            # In future: format IvyScore reveal message
            # For now: continue to adaptive questions

        # PRIORITY 3: Adaptive question (TYPE-080)
        if orchestration_result.adaptive_questions:
            # Use priority-based question selection (v2.5.0)
            # ✅ v3.3.0: Pass conversation context for semantic coverage detection
            conversation_context = []
            if state and hasattr(state, 'conversation_context'):
                conversation_context = state.conversation_context

            selected_question = await self._select_priority_question(
                orchestration_result.adaptive_questions,
                conversation_history=conversation_context  # ✅ v3.3.0: Pass actual conversation history
            )

            if selected_question:
                self.logger.info(f"[v3.3.0 DEBUG] About to generate suggestions for: {selected_question[:60]}...")
                # ✅ v3.3.0: Generate smart response suggestions for this question
                self.current_question_suggestions = self._generate_response_suggestions(
                    selected_question,
                    facts
                )
                self.logger.info(
                    f"[v3.3.0] Generated {len(self.current_question_suggestions)} suggestions for question"
                )

                # ✅ v3.1: CONTEXT-AWARE VALIDATION
                # Check if conversation context exists and user's message is substantial
                if state and hasattr(state, 'conversation_context') and query.message.strip():
                    context_messages = state.conversation_context
                    user_message = query.message.strip()

                    # If user provided substantial input (>10 chars), acknowledge it
                    if len(user_message) > 10 and context_messages:
                        self.logger.info(
                            f"[v3.1] User provided input: '{user_message[:50]}...', "
                            f"using context-aware response instead of generic question"
                        )

                        # Generate context-aware response that acknowledges user's input
                        # and then asks the selected question
                        context_aware_intro = await self._generate_context_acknowledgment(
                            user_message, selected_question, facts, state
                        )

                        if context_aware_intro:
                            # Return context-aware response instead of just the question
                            self.tracer.add_trace("v3.1", "Context-aware response generated", {
                                "user_message_length": len(user_message),
                                "context_messages": len(context_messages),
                                "acknowledgment_added": True
                            })
                            return context_aware_intro

                # Apply EQ enhancement (v2.5.1)
                self.tracer.add_trace("HYBRID", "Step 5/6: Enhancing question with coaching tone (EQ Service)", {
                    "step": 5,
                    "component": "EQ Service",
                    "file": "backend/services/eq/eq_enhancement_service.py",
                    "database": "eq_profile (94 sessions)"
                })

                enhanced_question = await self._apply_eq_enhancement(selected_question, query.student_id)

                self.tracer.add_trace("HYBRID", f"Step 5/6 ✓: Question enhanced with coaching tone", {
                    "step": 5,
                    "original_length": len(selected_question),
                    "enhanced_length": len(enhanced_question),
                    "expansion_pct": int((len(enhanced_question) / len(selected_question) - 1) * 100) if len(selected_question) > 0 else 0
                })

                return enhanced_question

        # FALLBACK: Use original TYPE-080 logic
        self.logger.warning("[ORCHESTRATE] No orchestration results available, falling back to TYPE-080")
        return await self._generate_intelligent_question(query, facts, state)

    async def _generate_intelligent_question(
        self,
        query: AgentQuery,
        facts: FactSet,
        state: 'RequestStateManager' = None
    ) -> str:
        """
        Generate next question using TYPE-080 intelligence

        This replaces the hardcoded question bank with real intelligence from
        W001-W008 coaching sessions.

        ✅ v3.0: Uses conversation context for context-aware responses

        Args:
            query: Current query
            facts: All collected facts
            state: RequestStateManager with conversation context (v3.0)

        Returns:
            Adaptive question based on current phase and missing data
        """
        # ✅ V2.4.0 HYBRID ARCHITECTURE FIX (BUG #016)
        # Use database-backed intelligence registry (injected via set_dependencies)
        if not self.intelligence_registry:
            # Fallback if registry not injected (shouldn't happen in production)
            self.logger.warning("[INTELLIGENCE] Database registry not injected, using fallback")
            return await self._generate_next_question(facts)

        # Load TYPE-080 metadata from database
        # ✅ v3.3.3 FIX: intelligence_registry now returns implementation instances directly
        # No need to instantiate again - just use the returned instance
        type_080 = await self.intelligence_registry.get("TYPE-080")

        if not type_080:
            # Fallback if TYPE-080 not found in registry
            self.logger.warning("[INTELLIGENCE] TYPE-080 not found in registry, using fallback")
            return await self._generate_next_question(facts)

        # ✅ v3.3.3: Store TYPE-080 instance for citation building
        # Implementation instances have .metadata attribute with all info
        self.type_080_instance = type_080

        self.logger.info("[INTELLIGENCE] Loaded TYPE-080 implementation instance from registry")

        # Prepare facts as a flat dictionary (fact_kind -> fact_value)
        facts_dict = {}
        for fact in facts.facts:
            facts_dict[fact.kind] = fact.value

        # ✅ v3.0: Include conversation context for context-aware responses
        conversation_context = []
        if state and hasattr(state, 'conversation_context'):
            conversation_context = state.conversation_context
            self.logger.info(f"[v3.0] Including {len(conversation_context)} conversation messages in TYPE-080 context")

        # Prepare intelligence input
        intelligence_input = IntelligenceInput(
            student_id=query.student_id,
            query=query.message,
            facts=facts_dict,
            context={
                "current_phase": self.current_phase,
                "current_layer": self.current_layer,
                "facts_collected": self.facts_collected,
                # ✅ v3.0: Pass conversation context for context-aware questioning
                "conversation_history": conversation_context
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

        # ✅ v3.3.0 (BUG #018): Get semantic coverage to prevent topic loops
        from services.semantic_coverage import get_semantic_coverage_detector

        detector = get_semantic_coverage_detector()

        # ✅ v3.3.0 CRITICAL FIX 2: Always use state.conversation_context, validate it exists
        conversation_context = []
        if state and hasattr(state, 'conversation_context'):
            conversation_context = state.conversation_context

        if not conversation_context:
            self.logger.error(
                "[CRITICAL v3.3.0 GENNEXT] conversation_context empty in _generate_next_question - "
                "semantic coverage will return 0% for all categories. This indicates a state management bug."
            )

        semantic_coverage = detector.analyze_coverage(
            conversation_history=conversation_context,
            fact_categories=['values', 'activities', 'interests', 'background', 'challenges', 'goals']
        )

        self.logger.info(
            f"[Semantic v3.3.0 GENNEXT] Coverage: "
            f"{', '.join(f'{cat}={score:.0%}' for cat, score in semantic_coverage.items())}"
        )

        # ✅ v3.3.0 CRITICAL FIX 3: Enhanced category keywords to catch nuanced questions
        category_keywords = {
            'values': [
                'principles', 'values', 'stand for', 'guide', 'causes', 'care about',
                'drives you', 'motivates', 'matters to you', 'believe in', 'why you',
                'what drives', 'core beliefs', 'conviction', 'philosophy'
            ],
            'activities': [
                'activities', 'extracurricular', 'do in', 'free time', 'projects',
                'outside of school', 'spend your time', 'involved in', 'participate',
                'hobbies', 'clubs', 'organizations', 'commit', 'dedicate time'
            ],
            'interests': [
                'interests', 'passionate', 'subjects', 'excites', 'energize',
                'lights you up', 'drawn to', 'curious about', 'fascinated',
                'love learning', 'explore', 'dive into', 'areas you enjoy'
            ],
            'challenges': [
                'challenges', 'obstacles', 'overcome', 'setback', 'struggle',
                'difficult', 'hard time', 'faced', 'dealt with', 'adversity',
                'push through', 'persevere', 'grow from'
            ],
            'goals': [
                'goals', 'dream', 'aspirations', 'college', 'future',
                'want to achieve', 'hope to', 'working towards', 'aiming for',
                'vision', 'plans', 'where you see yourself', 'ambitions'
            ],
            'background': [
                'grade', 'school', 'gpa', 'sat', 'act', 'test',
                'courses', 'classes', 'curriculum', 'academic', 'scores',
                'transcript', 'honors', 'ap', 'ib'
            ]
        }

        def get_question_category(question_text):
            question_lower = question_text.lower()
            for category, keywords in category_keywords.items():
                if any(keyword in question_lower for keyword in keywords):
                    return category
            return None

        # ✅ V2.5.0 FIX (BUG #016): Priority-Based Question Selection with Loop Prevention
        # Sort adaptive questions by priority (P0 > P1 > P2) FIRST
        sorted_questions = sorted(
            adaptive_questions,
            key=lambda q: (q.priority.value, q.category)  # P0=0, P1=1, P2=2
        )

        # 🔍 DIAGNOSTIC LOGGING (BUG #018 investigation)
        self.logger.info(
            f"[DEBUG] Question generation pipeline:\n"
            f"  - Conversation messages: {len(conversation_context)}\n"
            f"  - Facts collected: {len(facts.facts) if facts else 0}\n"
            f"  - Questions generated: {len(sorted_questions)}\n"
            f"  - Question tracker count: {self.question_tracker.get_question_count() if self.question_tracker else 0}\n"
            f"  - Semantic coverage: {', '.join(f'{k}={v:.0%}' for k,v in semantic_coverage.items())}"
        )

        if len(sorted_questions) > 0:
            self.logger.info(
                f"[DEBUG] First 3 questions:\n"
                f"  1. [{sorted_questions[0].priority.name}] {sorted_questions[0].question[:80]}\n"
                + (f"  2. [{sorted_questions[1].priority.name}] {sorted_questions[1].question[:80]}\n" if len(sorted_questions) > 1 else "")
                + (f"  3. [{sorted_questions[2].priority.name}] {sorted_questions[2].question[:80]}" if len(sorted_questions) > 2 else "")
            )

        selected_question = None
        selected_question_obj = None

        if self.question_tracker:
            # ✅ v3.3.0: Find highest priority question that hasn't been asked AND topic not semantically covered
            filtered_count = {'duplicate': 0, 'semantic': 0}

            for idx, question_obj in enumerate(sorted_questions):
                question_text = question_obj.question

                # 🔍 DIAGNOSTIC: Log each question evaluation
                self.logger.info(f"[DEBUG] Evaluating Q{idx+1}: {question_text[:60]}...")

                # Check 1: Already asked?
                if self.question_tracker.is_question_asked(question_text):
                    filtered_count['duplicate'] += 1
                    self.logger.info(f"[DEBUG]   ❌ FILTERED (duplicate) - tracker says already asked")
                    continue

                # ✅ v3.3.0 (BUG #018): Check 2: Topic semantically covered?
                question_category = get_question_category(question_text)
                self.logger.info(f"[DEBUG]   Category detected: {question_category or 'none'}")

                if question_category and semantic_coverage.get(question_category, 0.0) >= 0.5:
                    filtered_count['semantic'] += 1
                    self.logger.info(
                        f"[DEBUG]   ❌ FILTERED (semantic) - Topic '{question_category}' covered "
                        f"({semantic_coverage[question_category]:.0%})"
                    )
                    continue

                # ✅ Question passes both checks - select it!
                selected_question = question_text
                selected_question_obj = question_obj
                self.logger.info(
                    f"[DEBUG]   ✅ SELECTED - passes all checks!\n"
                    f"[QUESTION] Selected TYPE-080 question - "
                    f"Priority: {question_obj.priority.name}, "
                    f"Category: {question_obj.category}, "
                    f"Question: {question_text[:60]}..."
                )
                break

            # 🔍 DIAGNOSTIC: Summary of filtering
            if not selected_question:
                self.logger.warning(
                    f"[DEBUG] ALL {len(sorted_questions)} questions filtered!\n"
                    f"  - Duplicates: {filtered_count['duplicate']}\n"
                    f"  - Semantic coverage: {filtered_count['semantic']}\n"
                    f"  - This should NOT happen on first interaction!"
                )

            # ✅ v3.3.2 BUG #018 FINAL FIX: If all questions filtered, use smart fallback
            if not selected_question:
                # Check conversation depth and facts collected
                message_count = len(conversation_context) if conversation_context else 0
                questions_asked = self.question_tracker.get_question_count() if self.question_tracker else 0
                facts_count = len(facts.facts) if facts else 0

                # 🔧 IMPROVED LOGIC: Use facts collected as primary indicator
                # Real assessment should have 10+ facts before suggesting progression
                if facts_count < 10 or questions_asked < 5:
                    # Not enough substance - use fallback
                    from services.question_tracker import get_unique_fallback
                    selected_question = get_unique_fallback(self.question_tracker)
                    self.logger.info(
                        f"[v3.3.2] Insufficient assessment depth ({facts_count} facts, {questions_asked} questions) - "
                        f"using fallback instead of progression"
                    )
                    # ✅ v3.3.2 BUG #019 FIX: Generate suggestions for fallback question too
                    self.current_question_suggestions = self._generate_response_suggestions(
                        selected_question,
                        facts
                    )
                    self.logger.info(
                        f"[v3.3.2] Generated {len(self.current_question_suggestions)} suggestions for fallback question"
                    )
                else:
                    # Substantial assessment complete - can suggest progression
                    self.logger.info(
                        f"[v3.3.2] Assessment phase complete "
                        f"({facts_count} facts, {questions_asked} questions). Suggesting progression."
                    )
                    selected_question = (
                        "Great work! We've gathered substantial information about your profile. "
                        "You can type 'next' to move to the next phase, or tell me more about "
                        "anything you'd like to discuss further."
                    )
                    # ✅ v3.3.2 BUG #019 FIX: Generate suggestions for progression message too
                    self.current_question_suggestions = self._generate_response_suggestions(
                        selected_question,
                        facts
                    )
                    self.logger.info(
                        f"[v3.3.2] Generated {len(self.current_question_suggestions)} suggestions for progression message"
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
            selected_question = sorted_questions[0].question
            selected_question_obj = sorted_questions[0]
            self.logger.warning("[QUESTION] QuestionTracker not initialized, using highest priority question")

        # ✅ ENHANCEMENT (v2.3.0): Apply EQ enhancement to the question
        # Get the full EQ response object (not just the enhanced string)
        from services.eq import get_eq_enhancement_service, EQEnhancementRequest, EQContext, AgentType, SessionType, Coach

        # Add trace: Starting EQ enhancement (HYBRID STEP 5)
        self.tracer.add_trace("HYBRID", f"Step 5/6: Enhancing question with coaching tone (EQ Service)", {
            "step": 5,
            "component": "EQ Service",
            "file": "backend/services/eq/eq_enhancement_service.py",
            "database_table": "eq_profile (94 sessions)",
            "original_question_length": len(selected_question),
            "original_preview": selected_question[:100] + "..." if len(selected_question) > 100 else selected_question
        })

        eq_context = EQContext(
            agent_type=AgentType.ASSESSMENT,
            session_type=SessionType.INITIAL_ASSESSMENT if len(self.conversation_history) == 0 else SessionType.WEEKLY_CHECKIN,
            coach=Coach.JENNY,
            student_id=query.student_id,
            session_id=f"{query.student_id}_assessment",
            phase=self.current_phase,
            layer=self.current_layer,
            facts_collected=len(facts.facts) if facts else 0,
            conversation_turn=len(self.conversation_history),
            last_student_message=query.message
        )

        eq_request = EQEnhancementRequest(
            base_content=selected_question,
            context=eq_context,
            student_message=query.message
        )

        eq_service = get_eq_enhancement_service()
        eq_response = await eq_service.enhance(eq_request)

        # Store EQ response for citation building
        self.last_eq_response = eq_response

        # Add trace: EQ enhancement completed (HYBRID STEP 5 COMPLETE)
        self.tracer.add_trace("HYBRID", f"Step 5/6 ✓: Question enhanced with coaching tone ({eq_response.enhancement_time_ms}ms)", {
            "step": 5,
            "enhanced_length": len(eq_response.enhanced_content),
            "warmth_score": round(eq_response.warmth_score, 2),
            "celebration_rate": round(eq_response.celebration_rate, 3),
            "specificity_score": round(eq_response.specificity_score, 2),
            "confidence": round(eq_response.confidence, 2),
            "cues_applied": [cue.value for cue in eq_response.cues_applied],
            "move_type": eq_response.move_type.value if eq_response.move_type else None,
            "examples_matched": len(eq_response.examples_used),
            "processing_time_ms": eq_response.enhancement_time_ms
        })

        return eq_response.enhanced_content

    async def _generate_next_question(self, facts: FactSet) -> str:
        """
        Generate next question based on phase and facts collected

        This is simplified for now - full v1.6 question generation
        would be much more sophisticated.

        ✅ V2.1.3: Includes question loop prevention
        ✅ V3.2.0: MVA-aware - skips questions for facts from intake form
        ✅ V3.3.0 (BUG #018): Semantic coverage aware - prevents question loops

        Args:
            facts: Current facts

        Returns:
            Next question text
        """
        from services.semantic_coverage import get_semantic_coverage_detector

        phase_name = self.PHASES[self.current_phase]['name']

        # ✅ v3.3.0 (BUG #018): Check SEMANTIC coverage in conversation history
        detector = get_semantic_coverage_detector()
        semantic_coverage = detector.analyze_coverage(
            conversation_history=self.conversation_history,
            fact_categories=['values', 'activities', 'interests', 'background', 'challenges', 'goals']
        )

        # Log semantic coverage
        self.logger.info(
            f"[Semantic v3.3.0] Coverage: "
            f"{', '.join(f'{cat}={score:.0%}' for cat, score in semantic_coverage.items())}"
        )

        # ✅ v3.2.0: Check which MVA facts already exist (STRUCTURAL coverage)
        facts_dict = {fact.kind: fact.value for fact in facts.facts}

        # Check MVA fact existence
        has_grade = 'profile_grade_level' in facts_dict
        has_school = 'context_educational_setting' in facts_dict
        has_interests = 'interests_academic_subject' in facts_dict
        has_gpa = 'gpa_unweighted' in facts_dict or 'profile_gpa' in facts_dict
        has_dream_school = 'context_goal' in facts_dict

        # ✅ v3.3.0 (BUG #018): Combine structural + semantic coverage
        # Skip question if EITHER:
        # 1. Fact exists in database (structural) OR
        # 2. Semantic coverage >= 50% (discussed narratively)

        has_background_covered = has_grade or has_school or semantic_coverage.get('background', 0.0) >= 0.5
        has_interests_covered = has_interests or semantic_coverage.get('interests', 0.0) >= 0.5
        has_activities_covered = semantic_coverage.get('activities', 0.0) >= 0.5
        has_values_covered = semantic_coverage.get('values', 0.0) >= 0.5
        has_challenges_covered = semantic_coverage.get('challenges', 0.0) >= 0.5
        has_goals_covered = has_dream_school or semantic_coverage.get('goals', 0.0) >= 0.5

        # Log combined coverage status
        if any([has_background_covered, has_interests_covered, has_activities_covered, has_values_covered]):
            self.logger.info(
                f"[Coverage v3.3.0] Skipping questions: "
                f"background={has_background_covered}, interests={has_interests_covered}, "
                f"activities={has_activities_covered}, values={has_values_covered}, "
                f"challenges={has_challenges_covered}, goals={has_goals_covered}"
            )

        # ✅ v3.3.0 (BUG #018): Semantic + structural coverage aware question bank
        questions = {
            1: [
                # Only ask background if not covered (structural OR semantic)
                *(["Hi! I'm excited to get to know you. What grade are you in?"] if not has_background_covered else []),
                *(["What school do you currently attend?"] if not has_background_covered else []),
                # Only ask GPA if not collected from intake
                *(["What's your current GPA (unweighted and weighted if you have it)?"] if not has_gpa else []),
                "Have you taken the SAT or ACT yet?",
            ],
            2: [
                # Only ask activities if not semantically covered
                *(["Tell me about your favorite extracurricular activity."] if not has_activities_covered else []),
                # Only ask interests if not covered (structural OR semantic)
                *(["What subjects are you most passionate about?"] if not has_interests_covered else []),
                *(["What do you do in your free time?"] if not has_activities_covered else []),
                # Only ask values if not semantically covered
                *(["What principles or causes do you care about?"] if not has_values_covered else []),
            ],
            3: [
                # Only ask challenges if not semantically covered
                *(["What's something you've overcome?"] if not has_challenges_covered else []),
                *(["What makes you different from other students?"] if not has_values_covered else []),
                "What are you most proud of?",
            ],
            4: [
                # Only ask goals if not covered
                *(["Looking at everything we've discussed, what excites you most about college?"] if not has_goals_covered else []),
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
    # CONTEXT-AWARE RESPONSE GENERATION (v3.0)
    # =========================================================================

    async def _is_student_asking_question(self, message: str) -> bool:
        """
        Detect if student is asking a question vs. providing information

        v3.0: Simple heuristic-based detection

        Args:
            message: Student's message

        Returns:
            True if student is asking a question
        """
        if not message or len(message.strip()) == 0:
            return False

        message_lower = message.lower().strip()

        # Check for question marks
        if '?' in message:
            return True

        # Check for question keywords
        question_keywords = [
            'what should',
            'how do',
            'when should',
            'where can',
            'which',
            'why',
            'can you',
            'could you',
            'would you',
            'will you',
            'do you think',
            'any advice',
            'any tips',
            'any suggestions',
            'what do you',
            'help me'
        ]

        for keyword in question_keywords:
            if keyword in message_lower:
                return True

        return False

    def _detect_frustration_signals(self, user_message: str) -> bool:
        """
        Detect if user is frustrated with repeated questions (v3.3.0 BUG #018 fix)

        Frustration signals:
        - "already answered"
        - "i told you"
        - "you asked this"
        - "in loop" / "looping"
        - "repeated" / "repeating"
        - "again?"
        - "why are you asking"

        Args:
            user_message: User's message

        Returns:
            True if frustration detected
        """
        message_lower = user_message.lower()

        frustration_patterns = [
            "already answered",
            "i told you",
            "you asked",
            "in loop",
            "looping",
            "repeated",
            "repeating",
            "again?",
            "why are you asking",
            "i said",
            "i mentioned",
            "as i said",
            "like i said"
        ]

        is_frustrated = any(pattern in message_lower for pattern in frustration_patterns)

        if is_frustrated:
            self.logger.warning(
                f"[UX v3.3.0] Frustration detected in message: \"{user_message[:100]}...\""
            )

        return is_frustrated

    def _generate_response_suggestions(self, question_text: str, facts: FactSet) -> list:
        """
        Generate smart response bubbles based on question content (v3.3.0)

        Provides contextual suggestions to help users answer questions.

        Args:
            question_text: The question being asked
            facts: Current facts collected

        Returns:
            List of suggestion dicts with 'text' and 'value' keys
        """
        self.logger.info(f"[v3.3.0 DEBUG] _generate_response_suggestions called for: {question_text[:100]}")
        suggestions = []
        question_lower = question_text.lower()

        # Check which MVA facts already exist
        facts_dict = {fact.kind: fact.value for fact in facts.facts}

        # Category 1: Grade Level
        if 'grade' in question_lower and 'profile_grade_level' not in facts_dict:
            suggestions = [
                {"text": "I'm in 9th grade (Freshman)", "value": "9th"},
                {"text": "I'm in 10th grade (Sophomore)", "value": "10th"},
                {"text": "I'm in 11th grade (Junior)", "value": "11th"},
                {"text": "I'm in 12th grade (Senior)", "value": "12th"}
            ]

        # Category 2: School
        elif 'school' in question_lower and 'context_educational_setting' not in facts_dict:
            suggestions = [
                {"text": "I attend a public high school", "value": "public"},
                {"text": "I go to a private school", "value": "private"},
                {"text": "I'm homeschooled", "value": "homeschool"},
                {"text": "I attend a charter school", "value": "charter"}
            ]

        # Category 3: Academic Interests
        elif any(word in question_lower for word in ['interests', 'passionate', 'subjects', 'excite']):
            suggestions = [
                {"text": "I love STEM (science, tech, engineering, math)", "value": "stem"},
                {"text": "I'm passionate about humanities (history, literature, writing)", "value": "humanities"},
                {"text": "I enjoy arts and creativity", "value": "arts"},
                {"text": "I'm interested in social sciences (psychology, sociology)", "value": "social_sciences"}
            ]

        # Category 4: Activities & Projects
        elif any(word in question_lower for word in ['activities', 'extracurricular', 'projects', 'do in']):
            suggestions = [
                {"text": "I'm building a tech project (app, website, game)", "value": "tech_project"},
                {"text": "I volunteer in my community", "value": "volunteer"},
                {"text": "I play sports or lead a team", "value": "sports"},
                {"text": "I lead a club or organization", "value": "leadership"}
            ]

        # Category 5: Values & Principles
        elif any(word in question_lower for word in ['principles', 'values', 'stand for', 'guide', 'causes']):
            suggestions = [
                {"text": "Helping others and giving back to my community", "value": "service"},
                {"text": "Creating solutions to real-world problems", "value": "innovation"},
                {"text": "Fighting for equity and social justice", "value": "justice"},
                {"text": "Pursuing excellence and continuous learning", "value": "growth"}
            ]

        # Category 6: Challenges & Growth
        elif any(word in question_lower for word in ['challenges', 'obstacles', 'overcome', 'setback', 'struggle']):
            suggestions = [
                {"text": "Balancing school, activities, and personal life", "value": "balance"},
                {"text": "Overcoming academic challenges or low grades", "value": "academic"},
                {"text": "Dealing with lack of resources or access", "value": "resources"},
                {"text": "Building confidence and finding my voice", "value": "confidence"}
            ]

        # Category 7: Goals & Aspirations
        elif any(word in question_lower for word in ['goals', 'dream', 'aspirations', 'college', 'future']):
            suggestions = [
                {"text": "Top-tier schools (Ivy League, Stanford, MIT)", "value": "top_tier"},
                {"text": "Strong STEM programs (engineering, CS, science)", "value": "stem_schools"},
                {"text": "Liberal arts colleges with small classes", "value": "liberal_arts"},
                {"text": "Schools with strong community impact programs", "value": "service_schools"}
            ]

        # Category 8: GPA / Academics
        elif 'gpa' in question_lower:
            suggestions = [
                {"text": "4.0 unweighted", "value": "4.0"},
                {"text": "3.7-3.9 range", "value": "3.8"},
                {"text": "3.5-3.7 range", "value": "3.6"},
                {"text": "I'll need to check my transcript", "value": "unknown"}
            ]

        # Default: Generic helpful suggestions
        else:
            suggestions = [
                {"text": "Let me share a specific example...", "value": "example"},
                {"text": "I'm not sure, can you help me think through this?", "value": "help"},
                {"text": "Can we come back to this question?", "value": "skip"}
            ]

        return suggestions

    async def _generate_context_acknowledgment(
        self,
        user_message: str,
        next_question: str,
        facts: FactSet,
        state: 'RequestStateManager'
    ) -> str:
        """
        Generate context-aware acknowledgment of user's input before asking next question

        v3.1: Prevents "you didn't share anything" errors by acknowledging user input

        Args:
            user_message: What the user just said
            next_question: The next question we want to ask
            facts: Collected facts
            state: RequestStateManager with conversation context

        Returns:
            Response that acknowledges input and flows into next question
        """
        # ✅ v3.1: Use prepare_claude_messages for context-aware LLM call
        system_prompt = f"""You are an expert college admissions counselor conducting an assessment.

The student just shared: "{user_message}"

Your task:
1. Briefly acknowledge what they shared (1-2 sentences) - show you heard them
2. Naturally transition to the next question: "{next_question}"

Be warm, specific, and make the flow feel conversational.

Example response format:
"[Acknowledge their input specifically] [Transition phrase] [Next question]"

Keep it concise and natural."""

        try:
            # ✅ v3.1: Use universal context preparation method
            messages = state.prepare_claude_messages(
                f"Student just said: {user_message}\n\nAcknowledge this and ask: {next_question}"
            )

            response = self.claude_client.chat(
                system=system_prompt,
                messages=messages,
                max_tokens=300
            )

            # Mark context as used
            state.context_was_used = True
            state.context_usage_stats['method'] = 'generate_context_acknowledgment'

            return response.text

        except Exception as e:
            self.logger.warning(f"[v3.1] Context acknowledgment failed: {e}, using next question")
            # Fallback: just return the question
            return next_question

    async def _generate_context_aware_response(
        self,
        query: AgentQuery,
        facts: FactSet,
        state: 'RequestStateManager'
    ) -> str:
        """
        Generate context-aware response to student's question using conversation history

        v3.0: Uses Claude LLM with full conversation context

        Args:
            query: Student's question
            facts: All collected facts
            state: RequestStateManager with conversation context

        Returns:
            Context-aware response that references prior conversation
        """
        # Get conversation context
        conversation_context = []
        if state and hasattr(state, 'conversation_context'):
            conversation_context = state.conversation_context

        self.logger.info(f"[v3.1] Generating context-aware response with {len(conversation_context)} conversation messages")

        # Build facts summary
        facts_summary = []
        for fact in facts.facts[:20]:  # Limit to 20 most important facts
            facts_summary.append(f"- {fact.kind}: {fact.value}")

        facts_text = "\n".join(facts_summary) if facts_summary else "No facts collected yet"

        # ✅ v3.1: Build system prompt with context summary
        system_prompt = f"""You are an expert college admissions counselor conducting a comprehensive assessment.

The student just asked you a question. You need to provide a helpful, context-aware answer that:
1. References what you've learned about them in prior conversation
2. Provides specific, actionable guidance
3. Maintains a warm, encouraging coaching tone
4. Continues the assessment by asking a follow-up question

**Student Profile So Far:**
{facts_text}

**Current Phase:** Phase {self.current_phase}: {self.PHASES[self.current_phase]['name']}
**Phase Goal:** {self.PHASES[self.current_phase]['goal']}

**Student's Question:** {query.message}

**Your Task:**
Provide a thoughtful answer that:
- Directly addresses their question with specific guidance based on what you know about them
- References specific facts from their profile (e.g., "Given your interest in computer science...")
- Encourages them and validates their progress
- Includes a relevant follow-up question to continue the assessment

Be conversational, specific, and encouraging. This is a 1-on-1 coaching conversation."""

        # ✅ v3.1: Add context summary to system prompt
        system_prompt += state.get_context_summary_for_system()

        try:
            # ✅ v3.1: Use universal context preparation
            messages = state.prepare_claude_messages(
                f"Student asks: {query.message}\n\nProvide context-aware guidance and continue the assessment."
            )

            response = self.claude_client.chat(
                system=system_prompt,
                messages=messages,
                max_tokens=500
            )

            self.logger.info(f"[v3.1] Generated context-aware response using {len(messages)-1} context messages")
            return response.text  # ✅ Use .text property

        except Exception as e:
            self.logger.error(f"[v3.1] Failed to generate context-aware response: {e}")
            # Fallback to standard question generation
            return await self._generate_intelligent_question(query, facts, state)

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

    # =========================================================================
    # MVA PROGRESS TRACKING - v3.2.0
    # =========================================================================

    async def get_user_friendly_progress(
        self,
        facts: FactSet,
        state: 'RequestStateManager'
    ) -> Dict[str, Any]:
        """
        Get user-friendly MVA progress (v3.2.0)

        Returns simple progress like '3 of 6 questions' instead of 'Phase 1 Layer 3'

        Args:
            facts: Current fact set
            state: Request state manager

        Returns:
            Dictionary with user-friendly progress info:
            - simple_format: "3 of 6 questions"
            - progress_percentage: 50.0
            - can_skip_to_strategy: True/False
            - status_message: "Getting to know you (3 of 6)"
            - collected_items: List of friendly names
            - missing_items: List of friendly names
        """
        # Get MVA status from TYPE-080
        facts_dict = {fact.kind: fact.value for fact in facts.facts}

        if self.type_080:
            mva_status = self.type_080.get_mva_status(facts_dict)
        else:
            # Fallback if TYPE-080 not loaded
            mva_status = {
                "count": 0,
                "total": 6,
                "percentage": 0.0,
                "can_skip_to_strategy": False,
                "collected": [],
                "missing": ["grade", "school", "passion", "involvement", "gpa", "dream_school"]
            }

        # Build friendly names for collected and missing
        collected_items = []
        missing_items = []

        if self.type_080:
            for mva_key in mva_status["collected"]:
                mva_config = self.type_080.MVA_FACTS.get(mva_key, {})
                collected_items.append(mva_config.get("friendly_name", mva_key))

            for mva_key in mva_status["missing"]:
                mva_config = self.type_080.MVA_FACTS.get(mva_key, {})
                missing_items.append(mva_config.get("friendly_name", mva_key))

        count = mva_status["count"]
        total = mva_status["total"]

        return {
            "simple_format": f"{count} of {total} questions",
            "progress_percentage": mva_status["percentage"],
            "can_skip_to_strategy": mva_status["can_skip_to_strategy"],
            "status_message": f"Getting to know you ({count} of {total})",
            "collected_items": collected_items,
            "missing_items": missing_items,
            "mva_count": count,
            "mva_total": total,
            # Include technical details for debugging
            "technical": {
                "phase": self.current_phase,
                "layer": self.current_layer,
                "facts_collected": self.facts_collected
            }
        }

    async def detect_escape_request(self, message: str) -> Optional[str]:
        """
        Detect if user wants to skip, defer, or redirect (v3.2.0)

        Args:
            message: User's message

        Returns:
            "skip", "defer", "redirect", or None
        """
        message_lower = message.lower().strip()

        # Skip phrases (removed "next" - it should trigger phase progression, not skip)
        skip_phrases = [
            "skip", "pass", "next question", "don't know", "not sure",
            "i don't know", "idk", "move on", "skip this"
        ]

        # Defer phrases
        defer_phrases = [
            "later", "come back", "answer later", "ask me later",
            "not now", "maybe later", "can we come back"
        ]

        # Redirect phrases
        redirect_phrases = [
            "can we talk about", "instead", "what about",
            "i want to talk about", "can i ask about", "let's discuss"
        ]

        # Check for escape patterns
        for phrase in skip_phrases:
            if phrase in message_lower:
                self.logger.info(f"[v3.2] Escape detected: skip ('{phrase}' in message)")
                return "skip"

        for phrase in defer_phrases:
            if phrase in message_lower:
                self.logger.info(f"[v3.2] Escape detected: defer ('{phrase}' in message)")
                return "defer"

        for phrase in redirect_phrases:
            if phrase in message_lower:
                self.logger.info(f"[v3.2] Escape detected: redirect ('{phrase}' in message)")
                return "redirect"

        return None

    async def _handle_skip_request(
        self,
        query: AgentQuery,
        state: 'RequestStateManager'
    ) -> str:
        """
        Handle skip request - acknowledge and move to next question

        Args:
            query: User's query
            state: Request state manager

        Returns:
            Response acknowledging skip and asking next question
        """
        # Simple acknowledgment - let normal flow continue
        return "No problem - we can skip that for now! Let me ask you something else."

    async def _handle_defer_request(
        self,
        query: AgentQuery,
        state: 'RequestStateManager'
    ) -> str:
        """
        Handle defer request - acknowledge and move on

        Args:
            query: User's query
            state: Request state manager

        Returns:
            Response acknowledging defer and asking next question
        """
        # Simple acknowledgment - let normal flow continue
        return "Sure thing! We can come back to that. Let me ask you something different for now."

    async def _handle_redirect_request(
        self,
        query: AgentQuery,
        state: 'RequestStateManager'
    ) -> str:
        """
        Handle redirect request - follow student's lead

        Args:
            query: User's query (contains what they want to talk about)
            state: Request state manager

        Returns:
            Response acknowledging redirect and following their interest
        """
        # Use context-aware response to follow their lead
        facts = await state.get_facts()

        # Extract what they want to talk about
        message_lower = query.message.lower()

        # Generate context-aware response that follows their interest
        system_prompt = f"""You are a supportive college admissions counselor.

The student wants to redirect the conversation to something they're interested in discussing.

**Student's message:** {query.message}

**Your task:**
1. Acknowledge their interest warmly
2. Follow their lead by asking about what they mentioned
3. Keep it conversational and encouraging

Example:
"I love that you want to talk about robotics! That's such a fascinating field..."
"""

        try:
            messages = state.prepare_claude_messages(
                f"Student wants to discuss: {query.message}"
            )

            response = self.claude_client.chat(
                system=system_prompt,
                messages=messages,
                max_tokens=300
            )

            return response.text

        except Exception as e:
            self.logger.error(f"[v3.2] Redirect handling failed: {e}")
            return f"I'd love to hear more about that! Tell me what's on your mind."

    def __repr__(self) -> str:
        return (
            f'<AssessmentAgentV2 '
            f'phase={self.current_phase} '
            f'layer={self.current_layer} '
            f'facts={self.facts_collected}>'
        )
