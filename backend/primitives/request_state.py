"""
RequestStateManager - Universal State Management for v2.0 Agents

FOUNDATIONAL SOLUTION: Eliminates all state consistency bugs.

This module provides request-scoped state management with read-your-writes
consistency guarantees for the v2.0 Hybrid Intelligence Architecture.

Root Problem Solved:
    V1.6 worked because it had single-transaction read-your-writes consistency.
    V2.0 broke because it had multi-snapshot async inconsistency.
    V2.1 restores consistency via RequestStateManager.

Key Features:
    1. Read-your-writes guarantee (after storing facts, reads see those facts)
    2. Single snapshot per request (no stale data)
    3. Auto-reload after mutations (cache management)
    4. Request-scoped lifecycle (not shared across requests)

Usage:
    # Create state manager (once per request)
    state = RequestStateManager(
        student_id='student-123',
        fact_store=fact_store
    )

    # Get current facts
    facts = await state.get_facts()

    # Store new facts (auto-reloads)
    await state.add_facts([new_fact_dict])

    # Get fresh facts (includes just-stored)
    fresh_facts = await state.get_facts()

Author: IvyLevel Architecture Team
Date: 2025-11-15
Version: 2.1.0
"""

import logging
from typing import Optional, List, Dict, Any
from datetime import datetime
from dataclasses import dataclass

from primitives.types import Fact, FactSet, FactCategory
from primitives.fact_store import FactStore
from primitives.database import execute_one, execute_update

logger = logging.getLogger(__name__)


@dataclass
class StateSnapshot:
    """
    Immutable snapshot of request state

    Contains all state needed for a single request:
    - Facts collected for student
    - Conversation metadata
    - Snapshot timestamp
    """
    student_id: str
    facts: FactSet
    conversation_state: Dict[str, Any]
    snapshot_at: datetime

    def get_fact_count(self) -> int:
        """Get total fact count"""
        return len(self.facts.facts)

    def has_fact_kind(self, kind: str) -> bool:
        """Check if fact kind exists"""
        return any(f.kind == kind for f in self.facts.facts)


class RequestStateManager:
    """
    Request-scoped state manager with read-your-writes consistency

    CRITICAL: This class is the ONLY way to manage state in v2.0 agents.

    Guarantees:
        1. Read-your-writes: After storing facts, get_facts() sees them
        2. Single snapshot: All operations within request see consistent state
        3. Auto-reload: After mutations, cache automatically refreshes
        4. Request-scoped: State never shared across requests

    Lifecycle:
        1. Create manager at start of request
        2. Use get_facts() for reads
        3. Use add_facts() for writes
        4. Manager auto-reloads after writes
        5. Manager destroyed at end of request

    Example:
        state = RequestStateManager(student_id, fact_store)

        # Load initial facts
        facts = await state.get_facts()

        # Extract and store new facts
        new_facts = extract_facts(message)
        await state.add_facts(new_facts)

        # Get fresh facts (includes just-stored)
        fresh_facts = await state.get_facts()  # ✅ Sees new facts!

        # Execute intelligence with fresh facts
        result = await intelligence.execute(fresh_facts)
    """

    def __init__(
        self,
        student_id: str,
        fact_store: FactStore
    ):
        """
        Initialize request state manager

        Args:
            student_id: Student ID for this request
            fact_store: FactStore instance (shared singleton)

        Note:
            Manager is request-scoped. Create ONE per request.
            Do NOT cache managers across requests.
        """
        self.student_id = student_id
        self.fact_store = fact_store

        # State cache (request-scoped)
        self._snapshot: Optional[StateSnapshot] = None
        self._dirty = False  # Marks when reload needed

        # ✅ v3.0: Universal conversation context (injected by BaseAgent)
        self.conversation_context: List[Dict[str, str]] = []

        # ✅ v3.1: Track context usage
        self.context_was_used = False
        self.context_usage_stats = {
            'available': 0,
            'used': 0,
            'method': None
        }

        # Metadata
        self._created_at = datetime.now()

        logger.debug(
            f'[STATE_MGR] Created for student {student_id}'
        )

    # =========================================================================
    # PUBLIC API - State Access
    # =========================================================================

    async def get_facts(
        self,
        reload: bool = False,
        categories: Optional[List[FactCategory]] = None
    ) -> FactSet:
        """
        Get facts for this request

        Guarantees:
            - First call: Loads from database
            - Subsequent calls: Returns cached snapshot
            - After add_facts(): Automatically reloads
            - With reload=True: Forces fresh load

        Args:
            reload: Force reload from database (default: False)
            categories: Optional filter by categories

        Returns:
            FactSet with current facts

        Example:
            # First call - loads from DB
            facts1 = await state.get_facts()

            # Second call - uses cache
            facts2 = await state.get_facts()

            # After storing facts
            await state.add_facts([...])

            # Next call - auto-reloads
            facts3 = await state.get_facts()  # Fresh data!
        """
        if self._snapshot is None or reload or self._dirty:
            logger.debug(
                f'[STATE_MGR] Loading facts for {self.student_id} '
                f'(reload={reload}, dirty={self._dirty})'
            )

            # Load from database
            facts = await self.fact_store.get_facts(
                student_id=self.student_id,
                categories=categories,
                use_cache=False  # Always fresh from DB
            )

            # Load conversation state
            conversation_state = await self._load_conversation_state()

            # Create snapshot
            self._snapshot = StateSnapshot(
                student_id=self.student_id,
                facts=facts,
                conversation_state=conversation_state,
                snapshot_at=datetime.now()
            )

            # Clear dirty flag
            self._dirty = False

            logger.info(
                f'[STATE_MGR] Loaded {len(facts.facts)} facts for {self.student_id}'
            )

        return self._snapshot.facts

    async def add_facts(
        self,
        new_facts: List[Dict[str, Any]]
    ):
        """
        Add facts to current state

        Guarantees:
            1. Facts stored to database
            2. Cache marked dirty (will reload on next get)
            3. Next get_facts() sees new facts

        Args:
            new_facts: List of fact dicts to store

        Example:
            # Extract facts
            new_facts = [
                {'kind': 'profile_grade_level', 'value': '10', 'confidence': 0.9},
                {'kind': 'gpa_unweighted', 'value': '3.8', 'confidence': 0.95}
            ]

            # Store facts
            await state.add_facts(new_facts)

            # Get fresh facts
            fresh = await state.get_facts()  # ✅ Sees grade and GPA!
        """
        if not new_facts:
            return

        logger.debug(
            f'[STATE_MGR] Storing {len(new_facts)} facts for {self.student_id}'
        )

        # Store each fact (v3.3.3: invalid fact kinds are skipped gracefully)
        for fact_data in new_facts:
            await self.fact_store.store_fact(
                student_id=self.student_id,
                kind=fact_data['kind'],
                value=fact_data['value'],
                confidence=fact_data.get('confidence', 0.8),
                extraction_source=fact_data.get('extraction_source', 'agent')
            )
            # Note: store_fact returns None for invalid kinds (v3.3.3), which is fine

        # ✅ CRITICAL: Mark cache as dirty
        # Next get_facts() will reload from DB
        self._dirty = True

        logger.info(
            f'[STATE_MGR] Stored {len(new_facts)} facts, cache marked dirty'
        )

    async def get_snapshot(self) -> StateSnapshot:
        """
        Get complete state snapshot

        Returns snapshot with facts + conversation state.

        Returns:
            StateSnapshot with all current state
        """
        # Ensure snapshot is loaded
        await self.get_facts()

        return self._snapshot

    # =========================================================================
    # CONVERSATION STATE MANAGEMENT
    # =========================================================================

    async def get_conversation_state(self) -> Dict[str, Any]:
        """
        Get conversation state

        Returns:
            Dict with welcome_sent, phase, etc.
        """
        snapshot = await self.get_snapshot()
        return snapshot.conversation_state

    async def update_conversation_state(
        self,
        updates: Dict[str, Any]
    ):
        """
        Update conversation state

        Args:
            updates: Dict of fields to update
        """
        logger.debug(
            f'[STATE_MGR] Updating conversation state for {self.student_id}: {updates.keys()}'
        )

        # Update database
        await self._save_conversation_state(updates)

        # Mark dirty to reload on next access
        self._dirty = True

    async def _load_conversation_state(self) -> Dict[str, Any]:
        """
        Load conversation state from database

        Returns:
            Dict with conversation state fields
        """
        query = """
            SELECT
                welcome_sent,
                current_phase,
                current_layer,
                facts_collected,
                message_count
            FROM conversation_state
            WHERE student_id = $1
        """

        row = await execute_one(query, self.student_id)

        if not row:
            # Return defaults for new student
            return {
                'welcome_sent': False,
                'current_phase': 1,
                'current_layer': 1,
                'facts_collected': 0,
                'message_count': 0
            }

        return {
            'welcome_sent': row.get('welcome_sent', False),
            'current_phase': row.get('current_phase', 1),
            'current_layer': row.get('current_layer', 1),
            'facts_collected': row.get('facts_collected', 0),
            'message_count': row.get('message_count', 0)
        }

    async def _save_conversation_state(
        self,
        updates: Dict[str, Any]
    ):
        """
        Save conversation state to database

        Args:
            updates: Fields to update
        """
        # Build update query dynamically
        set_clauses = []
        params = [self.student_id]
        param_idx = 2

        for key, value in updates.items():
            set_clauses.append(f"{key} = ${param_idx}")
            params.append(value)
            param_idx += 1

        if not set_clauses:
            return

        query = f"""
            UPDATE conversation_state
            SET {', '.join(set_clauses)}, updated_at = NOW()
            WHERE student_id = $1
        """

        await execute_update(query, *params)

    # =========================================================================
    # UNIVERSAL CONTEXT METHODS (v3.1)
    # =========================================================================

    def prepare_claude_messages(
        self,
        user_message: str,
        include_context: bool = True
    ) -> List[Dict[str, str]]:
        """
        v3.1: UNIVERSAL method to prepare messages for ClaudeClient

        This is THE method all agents should use for LLM calls.
        Automatically includes conversation context.

        Args:
            user_message: Current user message
            include_context: Whether to include conversation history (default: True)

        Returns:
            Messages ready for ClaudeClient (NO system message)

        Example:
            # In agent's generate_response():
            messages = state.prepare_claude_messages(query.message)
            response = claude_client.chat(system=system_prompt, messages=messages)
        """
        messages = []

        # Add conversation context if available
        if include_context and self.conversation_context:
            messages.extend(self.conversation_context)
            self.context_was_used = True
            self.context_usage_stats['available'] = len(self.conversation_context)
            self.context_usage_stats['used'] = len(self.conversation_context)
            self.context_usage_stats['method'] = 'prepare_claude_messages'

            logger.info(
                f"[CONTEXT v3.1] Prepared {len(self.conversation_context)} "
                f"context messages for Claude (student: {self.student_id})"
            )
        else:
            logger.debug(
                f"[CONTEXT v3.1] No context available or include_context=False "
                f"(available: {len(self.conversation_context)})"
            )

        # Add current user message
        messages.append({"role": "user", "content": user_message})

        return messages

    def get_context_summary_for_system(self) -> str:
        """
        v3.1: Generate context summary for system prompt

        Returns formatted summary of recent conversation to add to system prompt.

        Returns:
            String to append to system prompt with conversation context

        Example:
            system_prompt = "You are an assessment agent..."
            system_prompt += state.get_context_summary_for_system()
        """
        if not self.conversation_context:
            return ""

        user_msgs = [m for m in self.conversation_context if m['role'] == 'user']

        summary = f"\n\n[CONVERSATION CONTEXT - {len(self.conversation_context)} messages]\n"
        summary += "Recent student messages:\n"

        # Include last 3 user messages
        for msg in user_msgs[-3:]:
            content = msg['content'][:100]
            if len(msg['content']) > 100:
                content += "..."
            summary += f"- Student: {content}\n"

        summary += "\nIMPORTANT: Reference these prior messages in your response.\n"

        return summary

    # =========================================================================
    # UTILITIES
    # =========================================================================

    def clear_cache(self):
        """
        Clear cached state (for testing)

        Note: Should NOT be used in production code.
        Only for test cleanup.
        """
        self._snapshot = None
        self._dirty = False
        logger.debug(f'[STATE_MGR] Cache cleared for {self.student_id}')

    def is_dirty(self) -> bool:
        """Check if cache is dirty (will reload on next access)"""
        return self._dirty

    def get_age_ms(self) -> float:
        """Get age of state manager in milliseconds"""
        return (datetime.now() - self._created_at).total_seconds() * 1000

    def __repr__(self) -> str:
        """String representation for debugging"""
        snapshot_age = (
            (datetime.now() - self._snapshot.snapshot_at).total_seconds()
            if self._snapshot else 0
        )

        return (
            f"RequestStateManager("
            f"student={self.student_id}, "
            f"facts={self._snapshot.get_fact_count() if self._snapshot else 0}, "
            f"dirty={self._dirty}, "
            f"age={self.get_age_ms():.0f}ms, "
            f"snapshot_age={snapshot_age:.1f}s"
            f")"
        )
