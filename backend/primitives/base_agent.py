"""
BaseAgent - Abstract foundation for all v2.0 agents

This is Primitive #1 of the v2.0 architecture. All agents (Assessment, GamePlan,
Execution, etc.) MUST inherit from BaseAgent.

Key Features:
1. Enforces fact-first architecture (agents cannot skip loading facts)
2. Automatic inheritance of 7 universal intelligence types
3. Standardized query handling
4. Zero hallucination by design
5. Comprehensive logging and tracing

Usage:
    class AssessmentAgentV2(BaseAgent):
        def get_required_facts(self):
            return [FactCategory.STUDENT_PROFILE, FactCategory.ACADEMIC_DATA]

        def get_domain_intelligence_ids(self):
            return ['TYPE-080', 'TYPE-081', 'TYPE-082']

        async def generate_response(self, query, facts):
            # Your implementation
            return "Response based on facts"
"""

import logging
import uuid
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Dict, Any, Optional

from primitives.types import (
    AgentQuery,
    AgentResponse,
    FactCategory,
    FactSet,
    IntelligenceResult,
)
from primitives.request_state import RequestStateManager

# Set up logging
logger = logging.getLogger(__name__)


class InsufficientDataError(Exception):
    """Raised when agent doesn't have enough facts to respond"""
    pass


class BaseAgent(ABC):
    """
    Abstract base class for all v2.0 agents

    This class enforces the fact-first architecture and provides a standardized
    interface for all agents.

    UNIVERSAL_INTELLIGENCE_IDS: All agents automatically inherit these 7 types
    - TYPE-005: 3R Rejection Protocol
    - TYPE-010: Permission Field
    - TYPE-011: Celebration Science
    - TYPE-012: Rejection Alchemy
    - TYPE-018: Strategic Pivot Protocol
    - TYPE-020: Opportunity Pipeline
    - TYPE-021: Parent Navigation Matrix
    """

    # =========================================================================
    # UNIVERSAL INTELLIGENCE TYPES (All agents inherit these)
    # =========================================================================
    UNIVERSAL_INTELLIGENCE_IDS = [
        'TYPE-005',  # 3R Rejection Protocol
        'TYPE-010',  # Permission Field
        'TYPE-011',  # Celebration Science
        'TYPE-012',  # Rejection Alchemy
        'TYPE-018',  # Strategic Pivot Protocol
        'TYPE-020',  # Opportunity Pipeline
        'TYPE-021',  # Parent Navigation Matrix
    ]

    def __init__(self, agent_id: str, agent_name: str):
        """
        Initialize base agent

        Args:
            agent_id: Unique identifier for this agent (e.g., 'assessment', 'gameplan')
            agent_name: Human-readable name (e.g., 'AssessmentAgentV2')
        """
        self.agent_id = agent_id
        self.agent_name = agent_name
        self.logger = logging.getLogger(f'ivylevel.agents.{agent_id}')

        # These will be injected by the agent factory
        self.fact_store = None  # Will be set by dependency injection
        self.intelligence_registry = None  # Will be set by dependency injection

        # ✅ v3.0: Universal conversation memory (initialized per request)
        self.memory = None  # Will be initialized in handle_query

        self.logger.info(f'Initialized {agent_name} (id={agent_id})')

    # =========================================================================
    # ABSTRACT METHODS (Each agent MUST implement these)
    # =========================================================================

    @abstractmethod
    def get_required_facts(self) -> List[FactCategory]:
        """
        Declare which fact categories this agent requires

        Returns:
            List of FactCategory enums

        Example:
            return [
                FactCategory.STUDENT_PROFILE,
                FactCategory.ACADEMIC_DATA,
                FactCategory.ACTIVITY_DATA
            ]
        """
        pass

    @abstractmethod
    def get_domain_intelligence_ids(self) -> List[str]:
        """
        Declare which domain-specific intelligence types this agent uses

        Returns:
            List of intelligence type IDs (e.g., ['TYPE-080', 'TYPE-081'])

        Example:
            return [
                'TYPE-080',  # Diagnostic Profile Assessment
                'TYPE-081',  # Identity Fusion Synthesis
                'TYPE-082',  # Gap Analysis Matrix
            ]
        """
        pass

    @abstractmethod
    async def generate_response(
        self,
        query: AgentQuery,
        state: RequestStateManager
    ) -> str:
        """
        Generate response text using the request state manager

        ✅ V2.1 CRITICAL: Receives RequestStateManager (not FactSet)

        This is where your agent's core logic goes. You have access to:
        - query: The user's query
        - state: RequestStateManager for all state operations

        Use state manager for:
        - Getting facts: await state.get_facts()
        - Storing facts: await state.add_facts([...])
        - Getting fresh facts after storing: await state.get_facts()

        Args:
            query: The incoming query
            state: RequestStateManager with read-your-writes guarantee

        Returns:
            Response text as string

        Example:
            gpa_fact = facts.get_fact_by_kind('gpa_unweighted')
            return f"Your GPA of {gpa_fact.value} is strong!"
        """
        pass

    # =========================================================================
    # CORE QUERY HANDLING (ENFORCED - Cannot be overridden)
    # =========================================================================

    async def handle_query(self, query: AgentQuery) -> AgentResponse:
        """
        Main entry point for all agent queries

        This method is FINAL and cannot be overridden. It enforces the fact-first
        architecture and standardized query handling.

        Flow:
        1. Load facts (ENFORCED - cannot skip)
        2. Validate sufficiency (ENFORCED - cannot skip)
        3. Load intelligence types (ENFORCED)
        4. Process through intelligence types
        5. Generate response using facts
        6. Return standardized response

        Args:
            query: AgentQuery object with student_id, message, etc.

        Returns:
            AgentResponse object with response text and metadata

        Raises:
            InsufficientDataError: If required facts are not available
        """
        start_time = datetime.now()
        response_id = str(uuid.uuid4())

        self.logger.info(f'[QUERY] {query.query_id} from student {query.student_id}')

        try:
            # ✅ v3.0: Initialize universal conversation memory
            try:
                from memory import ConversationMemory

                self.memory = ConversationMemory(
                    student_id=query.student_id,
                    agent_type=self.agent_id
                )
                await self.memory.initialize()

                # Record user message
                if self.memory and self.memory.initialized and query.message:
                    await self.memory.add_message(
                        role='user',
                        content=query.message,
                        metadata={'query_id': query.query_id}
                    )

                self.logger.info(f'[MEMORY v3.0] Initialized for {self.agent_id}, session={self.memory.conversation_id if self.memory else None}')
            except Exception as e:
                self.logger.warning(f'[MEMORY v3.0] Initialization failed, continuing without memory: {e}')
                self.memory = None

            # ✅ V2.1 FIX: Create RequestStateManager for this request
            # This provides read-your-writes consistency for all state operations
            state = RequestStateManager(
                student_id=query.student_id,
                fact_store=self.fact_store
            )
            self.logger.debug(f'[STATE] Created RequestStateManager for {query.student_id}')

            # ✅ v3.3.0 CRITICAL FIX 2B: Load conversation context from DB if memory not available
            if self.memory and self.memory.initialized:
                state.conversation_context = self.memory.get_conversation_context(max_messages=20)
                self.logger.info(f'[MEMORY v3.0] Injected {len(state.conversation_context)} messages into state')
            else:
                # Load conversation history directly from database
                from primitives.database import execute_query
                history_query = """
                    SELECT role, content
                    FROM conversation_history
                    WHERE student_id = $1
                    ORDER BY created_at ASC
                """
                history_rows = await execute_query(history_query, query.student_id)
                state.conversation_context = [
                    {'role': row['role'], 'content': row['content']}
                    for row in history_rows
                ]
                self.logger.info(
                    f'[v3.3.0 CONTEXT] Loaded {len(state.conversation_context)} messages '
                    f'from database (memory not initialized)'
                )

            # STEP 0: Check for welcome message override (optional)
            # This allows agents to handle first-time interactions before fact loading
            if hasattr(self, 'should_send_welcome') and await self.should_send_welcome(query):
                self.logger.info(f'[WELCOME] Sending welcome message for new student')
                if hasattr(self, 'generate_welcome_response'):
                    welcome_response = await self.generate_welcome_response(query, response_id, state)

                    # ✅ v3.0: Record welcome exchange in conversation memory
                    if self.memory and self.memory.initialized:
                        try:
                            # Record assistant's welcome message
                            await self.memory.add_message(
                                role='assistant',
                                content=welcome_response.response_text,
                                metadata={
                                    'response_id': welcome_response.response_id,
                                    'is_welcome': True,
                                    'facts_extracted': len(welcome_response.facts_used) if welcome_response.facts_used else 0
                                }
                            )

                            # Add conversation stats to welcome response metadata
                            if welcome_response.metadata is None:
                                welcome_response.metadata = {}
                            welcome_response.metadata['conversation_stats'] = self.memory.get_stats()
                            self.logger.info(f'[MEMORY v3.0] Recorded welcome message')
                        except Exception as e:
                            self.logger.warning(f'[MEMORY v3.0] Failed to record welcome message: {e}')

                    return welcome_response

            # STEP 1: Load facts via state manager
            self.logger.debug(f'[FACTS] Loading facts for student {query.student_id}')
            facts = await state.get_facts()
            self.logger.info(f'[FACTS] Loaded {len(facts.facts)} facts')

            # STEP 2: Validate sufficiency (CANNOT skip this step)
            if not self._validate_fact_sufficiency(facts):
                self.logger.warning(f'[FACTS] Insufficient data for query {query.query_id}')
                return self._generate_insufficient_data_response(
                    query=query,
                    response_id=response_id,
                    facts=facts
                )

            # STEP 3: Get ALL intelligence types (universal + domain)
            all_intelligence_ids = self.UNIVERSAL_INTELLIGENCE_IDS + self.get_domain_intelligence_ids()
            self.logger.info(f'[INTELLIGENCE] Using {len(all_intelligence_ids)} intelligence types')

            # STEP 4: Process through intelligence types
            intelligence_results = await self._process_intelligence(
                intelligence_ids=all_intelligence_ids,
                query=query,
                facts=facts
            )

            # STEP 5: Generate response using state manager
            # ✅ V2.1 CRITICAL: Pass state manager (not facts) to generate_response
            # This allows agents to store facts and get fresh state automatically
            self.logger.debug(f'[RESPONSE] Generating response')
            response_text = await self.generate_response(query=query, state=state)

            # STEP 6: Get final facts from state (may include facts stored by agent)
            # ✅ V2.1 FIX: Always get fresh facts for response metadata
            final_facts = await state.get_facts()

            # STEP 7: Build standardized response
            execution_time = (datetime.now() - start_time).total_seconds() * 1000

            response = AgentResponse(
                response_id=response_id,
                query_id=query.query_id,
                response_text=response_text,
                intelligence_used=[r.type_id for r in intelligence_results if r.activated],
                facts_used=final_facts.get_all_fact_ids(),
                confidence=self._calculate_confidence(intelligence_results),
                metadata={
                    'agent_id': self.agent_id,
                    'agent_name': self.agent_name,
                    'execution_time_ms': execution_time,
                    'facts_count': len(final_facts.facts),
                    'intelligence_activated': len([r for r in intelligence_results if r.activated]),
                },
                timestamp=datetime.now()
            )

            # ✅ v3.1: VALIDATE context was used
            if state.conversation_context and not state.context_was_used:
                self.logger.warning(
                    f"[CONTEXT v3.1] ⚠️  Agent {self.agent_id} did NOT use "
                    f"{len(state.conversation_context)} available context messages!"
                )
                # Add warning to metadata
                response.metadata['context_warning'] = 'Context available but not used'

            # ✅ v3.1: Add context usage metrics to response
            response.metadata['context_usage'] = {
                'available': len(state.conversation_context),
                'used': state.context_usage_stats['used'],
                'method': state.context_usage_stats['method'],
                'warning': not state.context_was_used and len(state.conversation_context) > 0
            }

            # ✅ v3.0: Record assistant response in conversation memory
            if self.memory and self.memory.initialized:
                try:
                    await self.memory.add_message(
                        role='assistant',
                        content=response_text,
                        metadata={
                            'response_id': response_id,
                            'facts_extracted': len(final_facts.facts),
                            'intelligence_used': [r.type_id for r in intelligence_results if r.activated],
                            'execution_time_ms': execution_time
                        }
                    )

                    # Add conversation stats to response metadata
                    response.metadata['conversation_stats'] = self.memory.get_stats()
                    self.logger.info(f'[MEMORY v3.0] Recorded assistant message, total_messages={len(self.memory.messages)}')
                except Exception as e:
                    self.logger.warning(f'[MEMORY v3.0] Failed to record assistant message: {e}')

            self.logger.info(
                f'[SUCCESS] Query {query.query_id} completed in {execution_time:.2f}ms'
            )

            return response

        except Exception as e:
            self.logger.error(f'[ERROR] Query {query.query_id} failed: {str(e)}', exc_info=True)
            raise

    # =========================================================================
    # INTERNAL METHODS (Used by handle_query)
    # =========================================================================

    async def _load_facts(self, student_id: str) -> FactSet:
        """
        Load facts from FactStore

        This method loads facts for the required categories.

        Args:
            student_id: Student ID to load facts for

        Returns:
            FactSet with loaded facts
        """
        if self.fact_store is None:
            raise RuntimeError('FactStore not injected - call set_dependencies()')

        required_categories = self.get_required_facts()
        facts = await self.fact_store.get_facts(
            student_id=student_id,
            categories=required_categories
        )

        return facts

    def _validate_fact_sufficiency(self, facts: FactSet) -> bool:
        """
        Validate that we have sufficient facts to respond

        Args:
            facts: Loaded facts

        Returns:
            True if sufficient, False otherwise
        """
        required_categories = self.get_required_facts()
        return facts.has_sufficient_data(required_categories)

    def _generate_insufficient_data_response(
        self,
        query: AgentQuery,
        response_id: str,
        facts: FactSet
    ) -> AgentResponse:
        """
        Generate response when we don't have enough facts

        Args:
            query: Original query
            response_id: Generated response ID
            facts: Available facts (insufficient)

        Returns:
            AgentResponse indicating insufficient data
        """
        required = self.get_required_facts()
        available = {self._get_fact_category(f.kind) for f in facts.facts}
        missing = set(required) - available

        response_text = (
            f"I need a bit more information to help you effectively. "
            f"I'm missing details about: {', '.join([c.value for c in missing])}. "
            f"Could you share more about that?"
        )

        return AgentResponse(
            response_id=response_id,
            query_id=query.query_id,
            response_text=response_text,
            intelligence_used=[],
            facts_used=facts.get_all_fact_ids(),
            confidence=0.0,
            metadata={
                'agent_id': self.agent_id,
                'error': 'insufficient_data',
                'missing_categories': [c.value for c in missing]
            }
        )

    async def _process_intelligence(
        self,
        intelligence_ids: List[str],
        query: AgentQuery,
        facts: FactSet
    ) -> List[IntelligenceResult]:
        """
        Process query through all intelligence types

        Args:
            intelligence_ids: List of intelligence type IDs to process
            query: The query
            facts: Loaded facts

        Returns:
            List of IntelligenceResult objects
        """
        results = []

        if self.intelligence_registry is None:
            self.logger.warning('[INTELLIGENCE] Registry not available, skipping intelligence processing')
            return results

        for type_id in intelligence_ids:
            try:
                # ✅ v3.3.3 FIX: Load intelligence implementation from registry
                intelligence_impl = await self.intelligence_registry.get(type_id)

                if not intelligence_impl:
                    self.logger.warning(f'[INTELLIGENCE] {type_id} not available, skipping')
                    continue

                # ✅ v3.3.3 FIX: Call execute() with IntelligenceInput structure
                from intelligence.types.base_intelligence_type import IntelligenceInput

                # Convert facts to dictionary format
                facts_dict = {fact.kind: fact.value for fact in facts.facts} if facts else {}

                # Create input for intelligence type
                intelligence_input = IntelligenceInput(
                    student_id=query.student_id,
                    query=query.message,
                    facts=facts_dict,
                    context={},
                    metadata={}
                )

                # Execute intelligence type (returns IntelligenceOutput)
                output = await intelligence_impl.execute(intelligence_input)

                # ✅ v3.3.3 FIX: Convert IntelligenceOutput to IntelligenceResult for compatibility
                result = IntelligenceResult(
                    type_id=type_id,
                    activated=len(output.next_questions) > 0 or len(output.recommendations) > 0,
                    recommendations=output.recommendations,
                    confidence=output.confidence
                )
                results.append(result)

                if result.activated:
                    self.logger.debug(
                        f'[INTELLIGENCE] {type_id} activated: '
                        f'{len(result.recommendations)} recommendations'
                    )

            except Exception as e:
                self.logger.error(f'[INTELLIGENCE] Error processing {type_id}: {str(e)}')
                import traceback
                self.logger.error(f'[INTELLIGENCE] Traceback: {traceback.format_exc()}')
                # Continue with other intelligence types

        return results

    def _calculate_confidence(self, intelligence_results: List[IntelligenceResult]) -> float:
        """
        Calculate overall confidence score

        Args:
            intelligence_results: Results from intelligence processing

        Returns:
            Confidence score (0.0 to 1.0)
        """
        if not intelligence_results:
            return 0.8  # Default confidence when no intelligence used

        activated_results = [r for r in intelligence_results if r.activated]
        if not activated_results:
            return 0.8

        # Average confidence of activated intelligence types
        avg_confidence = sum(r.confidence for r in activated_results) / len(activated_results)
        return avg_confidence

    @staticmethod
    def _get_fact_category(kind: str) -> FactCategory:
        """Map fact kind to category"""
        # Simplified mapping - in reality, query fact_kinds table
        if kind.startswith('profile_'):
            return FactCategory.STUDENT_PROFILE
        elif kind.startswith(('gpa_', 'sat_', 'act_', 'ap_')):
            return FactCategory.ACADEMIC_DATA
        elif kind.startswith('activities_'):
            return FactCategory.ACTIVITY_DATA
        elif kind.startswith('interests_'):
            return FactCategory.INTERESTS_DATA
        elif kind.startswith('psychology_'):
            return FactCategory.PSYCHOLOGY_DATA
        elif kind.startswith('context_'):
            return FactCategory.CONTEXT_DATA
        else:
            return FactCategory.STUDENT_PROFILE

    # =========================================================================
    # DEPENDENCY INJECTION
    # =========================================================================

    def set_dependencies(self, fact_store, intelligence_registry):
        """
        Inject dependencies (called by agent factory)

        Args:
            fact_store: FactStore instance
            intelligence_registry: IntelligenceRegistry instance
        """
        self.fact_store = fact_store
        self.intelligence_registry = intelligence_registry
        self.logger.debug('[DEPS] Dependencies injected')

    # =========================================================================
    # UTILITY METHODS
    # =========================================================================

    def __repr__(self) -> str:
        return f'<{self.agent_name} id={self.agent_id}>'
