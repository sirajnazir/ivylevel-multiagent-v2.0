"""
Universal Conversation Memory System v3.0

Provides conversation persistence, context management, and episodic memory
for all IvyLevel agents.

Version: 3.0.0
Created: 2025-11-17
Backward Compatible: YES - Optional enhancement layer over v2.6.0
"""

import logging
import json
import hashlib
from typing import List, Dict, Optional, Any, Tuple
from datetime import datetime
from dataclasses import dataclass, asdict
from uuid import UUID, uuid4

from primitives.database import execute_query, execute_one, execute_update

logger = logging.getLogger(__name__)

# Version tracking
MEMORY_VERSION = "3.0.0"


@dataclass
class Message:
    """Single message in conversation"""
    role: str  # user, assistant, system
    content: str
    metadata: Dict[str, Any] = None
    timestamp: datetime = None
    message_id: str = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
        if self.timestamp is None:
            self.timestamp = datetime.now()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for LLM context"""
        return {
            "role": self.role,
            "content": self.content
        }

    def to_full_dict(self) -> Dict[str, Any]:
        """Convert to full dictionary with metadata"""
        return {
            **self.to_dict(),
            "message_id": self.message_id,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "metadata": self.metadata
        }


@dataclass
class ConversationSession:
    """Conversation session metadata"""
    conversation_id: str
    student_id: str
    agent_type: str
    status: str = 'active'
    phase: int = 1
    layer: int = 1
    started_at: datetime = None
    last_message_at: datetime = None
    total_tokens: int = 0

    def __post_init__(self):
        if self.started_at is None:
            self.started_at = datetime.now()


class ConversationMemory:
    """
    Universal conversation memory manager

    Handles:
    1. Session memory (current conversation)
    2. Episodic memory (past conversations)
    3. Question tracking and deduplication
    4. Context window management

    Backward Compatible: YES
    - Can be used alongside v2.6.0 conversation_state
    - All methods are optional (no breaking changes)
    - Graceful fallback if tables don't exist
    """

    def __init__(self, student_id: str, agent_type: str):
        self.student_id = student_id
        self.agent_type = agent_type
        self.conversation_id = None
        self.session = None
        self.messages: List[Message] = []
        self.question_tracker = QuestionMemory(student_id)
        self.initialized = False

        logger.info(f"[MEMORY v{MEMORY_VERSION}] Initializing for student={student_id}, agent={agent_type}")

    async def initialize(self):
        """
        Initialize memory system (load or create session)

        This is async and separate from __init__ to support async operations
        """
        try:
            # Check for active session
            await self._load_or_create_session()

            # Load conversation history
            if self.conversation_id:
                await self._load_conversation_history()

            # Load question history
            await self.question_tracker.initialize()

            self.initialized = True
            logger.info(f"[MEMORY] Initialized session {self.conversation_id} with {len(self.messages)} messages")

        except Exception as e:
            logger.error(f"[MEMORY] Initialization failed: {e}", exc_info=True)
            # Graceful fallback - continue without memory
            self.initialized = False

    async def _load_or_create_session(self):
        """Load active session or create new one"""
        try:
            # Check for active session
            query = """
                SELECT conversation_id, phase, layer, started_at, total_tokens_used
                FROM conversation_sessions
                WHERE student_id = $1 AND agent_type = $2 AND status = 'active'
                ORDER BY started_at DESC
                LIMIT 1
            """

            session_data = await execute_one(query, self.student_id, self.agent_type)

            if session_data:
                # Resume existing session
                self.conversation_id = str(session_data['conversation_id'])
                self.session = ConversationSession(
                    conversation_id=self.conversation_id,
                    student_id=self.student_id,
                    agent_type=self.agent_type,
                    phase=session_data['phase'],
                    layer=session_data['layer'],
                    started_at=session_data['started_at'],
                    total_tokens=session_data['total_tokens_used']
                )
                logger.info(f"[MEMORY] Resumed session {self.conversation_id}")
            else:
                # Create new session
                await self._create_new_session()

        except Exception as e:
            logger.error(f"[MEMORY] Failed to load/create session: {e}")
            # Graceful fallback
            self.conversation_id = str(uuid4())
            self.session = ConversationSession(
                conversation_id=self.conversation_id,
                student_id=self.student_id,
                agent_type=self.agent_type
            )

    async def _create_new_session(self):
        """Create new conversation session"""
        try:
            query = """
                INSERT INTO conversation_sessions (student_id, agent_type, status, phase, layer)
                VALUES ($1, $2, 'active', 1, 1)
                RETURNING conversation_id
            """

            result = await execute_one(query, self.student_id, self.agent_type)
            self.conversation_id = str(result['conversation_id'])
            self.session = ConversationSession(
                conversation_id=self.conversation_id,
                student_id=self.student_id,
                agent_type=self.agent_type
            )
            logger.info(f"[MEMORY] Created new session: {self.conversation_id}")

        except Exception as e:
            logger.error(f"[MEMORY] Failed to create session: {e}")
            raise

    async def _load_conversation_history(self):
        """Load existing messages from database"""
        try:
            query = """
                SELECT
                    message_id, role, content, created_at,
                    phase, layer, facts_extracted, intelligence_used
                FROM conversation_history
                WHERE conversation_id = $1
                ORDER BY message_index ASC
            """

            rows = await execute_query(query, self.conversation_id)

            for row in rows:
                message = Message(
                    role=row['role'],
                    content=row['content'],
                    timestamp=row['created_at'],
                    message_id=str(row['message_id']),
                    metadata={
                        'phase': row['phase'],
                        'layer': row['layer'],
                        'facts_extracted': row['facts_extracted'],
                        'intelligence_used': row['intelligence_used'] or []
                    }
                )
                self.messages.append(message)

            logger.info(f"[MEMORY] Loaded {len(self.messages)} messages from history")

        except Exception as e:
            logger.error(f"[MEMORY] Failed to load history: {e}")
            # Graceful fallback - start with empty history
            self.messages = []

    async def add_message(
        self,
        role: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Message:
        """
        Add message to conversation history

        Args:
            role: 'user' or 'assistant'
            content: Message content
            metadata: Optional metadata (facts_extracted, intelligence_used, etc.)

        Returns:
            Message object
        """
        if not self.initialized:
            logger.warning("[MEMORY] Not initialized, skipping add_message")
            return None

        message = Message(
            role=role,
            content=content,
            metadata=metadata or {},
            timestamp=datetime.now()
        )

        # Add to memory
        self.messages.append(message)

        # Persist to database
        try:
            await self._persist_message(message)
            logger.info(f"[MEMORY] Added {role} message (length={len(content)} chars)")
        except Exception as e:
            logger.error(f"[MEMORY] Failed to persist message: {e}")
            # Continue - message is in memory even if persistence failed

        # Track if it's a question
        if role == 'assistant' and '?' in content:
            try:
                await self.question_tracker.track_question(
                    conversation_id=self.conversation_id,
                    question=content,
                    metadata=metadata or {}
                )
            except Exception as e:
                logger.error(f"[MEMORY] Failed to track question: {e}")

        return message

    async def _persist_message(self, message: Message):
        """Persist message to database"""
        try:
            query = """
                INSERT INTO conversation_history (
                    conversation_id, student_id, role, content,
                    message_index, agent_type, phase, layer,
                    facts_extracted, intelligence_used
                ) VALUES (
                    $1, $2, $3, $4, $5, $6, $7, $8, $9, $10
                )
                RETURNING message_id
            """

            result = await execute_one(
                query,
                self.conversation_id,
                self.student_id,
                message.role,
                message.content,
                len(self.messages) - 1,  # message_index
                self.agent_type,
                message.metadata.get('phase', 1),
                message.metadata.get('layer', 1),
                message.metadata.get('facts_extracted', 0),
                json.dumps(message.metadata.get('intelligence_used', []))
            )

            message.message_id = str(result['message_id'])

            # Update session timestamp
            await execute_update(
                "UPDATE conversation_sessions SET last_message_at = NOW() WHERE conversation_id = $1",
                self.conversation_id
            )

        except Exception as e:
            logger.error(f"[MEMORY] Failed to persist message: {e}")
            raise

    def get_conversation_context(
        self,
        max_messages: int = 20,
        include_system: bool = False
    ) -> List[Dict[str, str]]:
        """
        Get conversation context for LLM

        Args:
            max_messages: Maximum messages to include (sliding window)
            include_system: Include system messages

        Returns:
            List of message dicts for LLM context [{role, content}, ...]
        """
        if not self.initialized or not self.messages:
            return []

        context = []

        # Get recent messages (sliding window)
        start_idx = max(0, len(self.messages) - max_messages)

        for msg in self.messages[start_idx:]:
            if msg.role == 'system' and not include_system:
                continue

            context.append(msg.to_dict())

        logger.debug(f"[MEMORY] Generated context with {len(context)} messages")
        return context

    def get_full_history(self) -> List[Dict[str, Any]]:
        """Get complete message history with metadata"""
        return [msg.to_full_dict() for msg in self.messages]

    async def get_episodic_context(self, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Get summaries from previous conversations (episodic memory)

        Args:
            limit: Number of previous sessions to retrieve

        Returns:
            List of session summaries
        """
        if not self.initialized:
            return []

        try:
            query = """
                SELECT
                    conversation_id,
                    session_summary,
                    key_outcomes,
                    phase,
                    layer,
                    started_at,
                    completed_at
                FROM conversation_sessions
                WHERE student_id = $1
                    AND agent_type = $2
                    AND status = 'completed'
                    AND session_summary IS NOT NULL
                ORDER BY completed_at DESC
                LIMIT $3
            """

            sessions = await execute_query(
                query,
                self.student_id,
                self.agent_type,
                limit
            )

            return [dict(s) for s in sessions]

        except Exception as e:
            logger.error(f"[MEMORY] Failed to get episodic context: {e}")
            return []

    async def complete_session(self, summary: Optional[str] = None):
        """
        Mark session as completed

        Args:
            summary: Optional session summary
        """
        if not self.initialized:
            return

        try:
            query = """
                UPDATE conversation_sessions
                SET status = 'completed',
                    completed_at = NOW(),
                    session_summary = $2
                WHERE conversation_id = $1
            """

            await execute_update(query, self.conversation_id, summary)
            logger.info(f"[MEMORY] Completed session {self.conversation_id}")

        except Exception as e:
            logger.error(f"[MEMORY] Failed to complete session: {e}")

    def get_stats(self) -> Dict[str, Any]:
        """Get conversation statistics"""
        user_messages = sum(1 for m in self.messages if m.role == 'user')
        assistant_messages = sum(1 for m in self.messages if m.role == 'assistant')
        total_facts = sum(m.metadata.get('facts_extracted', 0) for m in self.messages)

        return {
            "conversation_id": self.conversation_id,
            "total_messages": len(self.messages),
            "user_messages": user_messages,
            "assistant_messages": assistant_messages,
            "total_facts_extracted": total_facts,
            "started_at": self.session.started_at.isoformat() if self.session else None,
            "last_message_at": self.messages[-1].timestamp.isoformat() if self.messages else None
        }


class QuestionMemory:
    """
    Tracks questions to prevent loops

    Uses SHA-256 hashing for exact duplicate detection
    and normalized text for semantic similarity
    """

    def __init__(self, student_id: str):
        self.student_id = student_id
        self.asked_questions: Dict[str, Dict[str, Any]] = {}  # hash -> question data
        self.initialized = False

        logger.info(f"[QUESTION_MEMORY] Initializing for student={student_id}")

    async def initialize(self):
        """Load question history from database"""
        try:
            await self._load_history()
            self.initialized = True
            logger.info(f"[QUESTION_MEMORY] Loaded {len(self.asked_questions)} questions")
        except Exception as e:
            logger.error(f"[QUESTION_MEMORY] Failed to load history: {e}")
            self.initialized = False

    async def _load_history(self):
        """Load question history from DB"""
        try:
            query = """
                SELECT question_hash, question_text, question_normalized, asked_at
                FROM question_history
                WHERE student_id = $1
                ORDER BY asked_at DESC
            """

            rows = await execute_query(query, self.student_id)

            for row in rows:
                if row['question_hash']:
                    self.asked_questions[row['question_hash']] = {
                        'text': row['question_text'],
                        'normalized': row['question_normalized'],
                        'asked_at': row['asked_at']
                    }

        except Exception as e:
            logger.error(f"[QUESTION_MEMORY] Failed to load history: {e}")
            # Graceful fallback
            self.asked_questions = {}

    async def track_question(
        self,
        conversation_id: str,
        question: str,
        metadata: Dict[str, Any] = None
    ) -> bool:
        """
        Track a question that was asked

        Args:
            conversation_id: Current conversation
            question: Question text
            metadata: Optional metadata (phase, layer, priority, etc.)

        Returns:
            True if tracked successfully, False if duplicate
        """
        if not self.initialized:
            logger.warning("[QUESTION_MEMORY] Not initialized, skipping track_question")
            return False

        # Normalize and hash
        normalized = self._normalize(question)
        q_hash = self._hash_text(normalized)

        # Check for duplicate
        if q_hash in self.asked_questions:
            logger.warning(f"[QUESTION_MEMORY] Duplicate detected: {question[:50]}...")
            return False

        # Store in memory
        self.asked_questions[q_hash] = {
            'text': question,
            'normalized': normalized,
            'asked_at': datetime.now()
        }

        # Store in database
        try:
            await self._persist_question(conversation_id, question, normalized, q_hash, metadata or {})
            logger.info(f"[QUESTION_MEMORY] Tracked question (hash={q_hash[:8]}...)")
            return True
        except Exception as e:
            logger.error(f"[QUESTION_MEMORY] Failed to persist question: {e}")
            return False

    async def _persist_question(
        self,
        conversation_id: str,
        question: str,
        normalized: str,
        q_hash: str,
        metadata: Dict[str, Any]
    ):
        """Persist question to database"""
        try:
            query = """
                INSERT INTO question_history (
                    conversation_id, student_id, question_text,
                    question_normalized, question_hash, phase, layer,
                    priority, category, asked_at
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, NOW())
                ON CONFLICT (student_id, question_hash) DO NOTHING
            """

            await execute_update(
                query,
                conversation_id,
                self.student_id,
                question,
                normalized,
                q_hash,
                metadata.get('phase', 1),
                metadata.get('layer', 1),
                metadata.get('priority', 'P1'),
                metadata.get('category', 'general')
            )

        except Exception as e:
            logger.error(f"[QUESTION_MEMORY] Failed to persist: {e}")
            raise

    def is_duplicate(self, question: str) -> bool:
        """Check if question was already asked"""
        if not self.initialized:
            return False

        normalized = self._normalize(question)
        q_hash = self._hash_text(normalized)

        return q_hash in self.asked_questions

    def _normalize(self, text: str) -> str:
        """Normalize text for comparison"""
        # Remove punctuation, lowercase, normalize whitespace
        normalized = text.lower().strip()
        normalized = ''.join(c for c in normalized if c.isalnum() or c.isspace())
        return ' '.join(normalized.split())

    def _hash_text(self, text: str) -> str:
        """Generate SHA-256 hash of text"""
        return hashlib.sha256(text.encode('utf-8')).hexdigest()

    def get_stats(self) -> Dict[str, Any]:
        """Get question tracking statistics"""
        return {
            "total_questions_asked": len(self.asked_questions),
            "student_id": self.student_id,
            "initialized": self.initialized
        }
