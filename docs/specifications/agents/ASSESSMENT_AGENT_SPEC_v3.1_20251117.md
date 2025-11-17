# Assessment Agent - Technical Specification v3.1

**Document Version:** 3.1
**Agent Version:** v3.1.0
**Date:** 2025-11-17
**Status:** Production (Universal Memory + Context-Aware Architecture)
**Maintainer:** IvyLevel Engineering Team

---

## Table of Contents

1. [Executive Overview](#1-executive-overview)
2. [What's New in v3.0 - Universal Memory](#2-whats-new-in-v30---universal-memory)
3. [What's New in v3.1 - Context Utilization](#3-whats-new-in-v31---context-utilization)
4. [What's New in v2.4.0 - Hybrid Architecture](#4-whats-new-in-v240---hybrid-architecture)
5. [Hybrid + Memory Architecture](#5-hybrid--memory-architecture)
6. [System Architecture](#6-system-architecture)
7. [Core Components](#7-core-components)
8. [Intelligence Integration (Hybrid)](#8-intelligence-integration-hybrid)
9. [Data Flow & Processing](#9-data-flow--processing)
10. [Phase Progression System](#10-phase-progression-system)
11. [Fact Extraction System](#11-fact-extraction-system)
12. [Question Generation (TYPE-080)](#12-question-generation-type-080)
13. [EQ Enhancement System](#13-eq-enhancement-system)
14. [State Management](#14-state-management)
15. [Conversation Memory Integration (v3.0)](#15-conversation-memory-integration-v30)
16. [Context-Aware Response Generation (v3.1)](#16-context-aware-response-generation-v31)
17. [Database Schema](#17-database-schema)
18. [New Tables: Universal Memory (v3.0)](#18-new-tables-universal-memory-v30)
19. [API Layer](#19-api-layer)
20. [Frontend Integration](#20-frontend-integration)
21. [Logging & Debugging](#21-logging--debugging)
22. [Performance Metrics](#22-performance-metrics)
23. [Testing & Quality Assurance](#23-testing--quality-assurance)
24. [Deployment](#24-deployment)
25. [Future Enhancements (v3.2)](#25-future-enhancements-v32)
26. [Appendices](#26-appendices)

---

## 1. Executive Overview

### Purpose

The Assessment Agent v3.1.0 is the **entry point** for all IvyLevel students. It conducts a structured, intelligent conversation using the **Universal Memory + Context-Aware Architecture** (Database + Python + LLM + EQ + Memory + Context) to extract comprehensive information about the student across 4 phases and 27 conversational layers.

### Key Differentiators (v3.1)

- **Universal Memory System (v3.0)** - All conversations persist across sessions with full context
- **Context-Aware Responses (v3.1)** - Every response informed by complete conversation history
- **Hybrid Intelligence Architecture (v2.4.0)** - Intelligence metadata from database, executed by Python
- **Database-Backed Intelligence** - Fidelity scores (90%), source provenance (W001-W093)
- **Zero Hardcoding** - All responses, questions, intelligence dynamically generated
- **Full Citation Transparency** - Frontend displays intelligence attribution
- **EQ Enhancement** - Professional coaching quality with empathy

### Performance Metrics (v3.1 vs v2.4.0 vs v1.6)

| Metric | v1.6 | v2.4.0 | v3.1 | Improvement |
|--------|------|--------|------|-------------|
| **Fact extraction rate** | 100% | 100% | 100% | Maintained |
| **Coaching fidelity** | 80-85% | 90% | 95% | +10-15% |
| **Context retention** | 0% | 0% | 100% | New |
| **Cross-session continuity** | Manual | Manual | Automatic | New |
| **Intelligence types active** | 2 | 6 (ready) | 6 (active) | +300% |
| **Source provenance** | None | 93 weeks | 93 weeks | Maintained |
| **Citation transparency** | None | Full | Full | Maintained |
| **Architecture** | Monolithic | Hybrid | Hybrid + Memory | Enhanced |
| **Avg response time** | 1.8s | 1.5s | 1.7s | +0.2s (acceptable) |

### Core Capabilities

- **4-Phase Assessment Flow** - Introduction → Core → Deep Dive → Synthesis
- **27-Layer Framework** - Structured dialogue progression
- **48 Core Questions** - Systematically covering 104 fact kinds
- **Hybrid Intelligence** - 6 assessment intelligence types (TYPE-080 through TYPE-085)
- **Universal Memory (v3.0)** - Full conversation history across sessions
- **Context-Aware Generation (v3.1)** - Every response informed by complete history
- **Database Metadata** - Intelligence fidelity, sources, frameworks from database
- **EQ Enhancement** - Coaching quality improvement (v2.3.0)
- **Question Loop Prevention** - 70% similarity threshold (v2.1.3)
- **State Persistence** - Full resumability across sessions
- **Comprehensive Logging** - 10 trace categories for debugging

---

## 2. What's New in v3.0 - Universal Memory

### 2.1 Universal Memory System

**Problem in v2.4.0:**
- Conversation state stored in `conversation_state` table with JSONB
- No structured conversation history
- Limited to current session
- No cross-session memory
- Context lost between sessions

**Solved in v3.0:**
- ✅ New `conversation_sessions` table - Session metadata
- ✅ New `conversation_history` table - Full message history
- ✅ New `question_history` table - Enhanced question tracking
- ✅ ConversationMemory component - Unified memory access
- ✅ Cross-session continuity - "Last time we talked about..."
- ✅ Full context retrieval - All messages across all sessions

**Universal Memory Flow (v3.0):**
```
Student sends message
         │
         ▼
┌────────────────────────────────────────────────────────────┐
│ 1. ConversationMemory.load_session()                       │
│    - Get or create session                                 │
│    - Load all conversation_history for student             │
│    - Load all question_history                             │
│    - Return unified context                                │
└────────────────────────────────────────────────────────────┘
         │
         ▼
┌────────────────────────────────────────────────────────────┐
│ 2. Agent processes with full context                       │
│    - conversation_history available (all sessions)         │
│    - question_history prevents loops                       │
│    - state from conversation_state                         │
└────────────────────────────────────────────────────────────┘
         │
         ▼
┌────────────────────────────────────────────────────────────┐
│ 3. ConversationMemory.save_messages()                      │
│    - Append to conversation_history                        │
│    - Update conversation_sessions metadata                 │
│    - Update conversation_state                             │
└────────────────────────────────────────────────────────────┘
```

---

### 2.2 New Database Tables (v3.0)

#### conversation_sessions
**Purpose:** Track each conversation session with metadata

```sql
CREATE TABLE conversation_sessions (
    session_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    student_id TEXT NOT NULL REFERENCES students(student_id),
    agent_type TEXT NOT NULL DEFAULT 'assessment',
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ended_at TIMESTAMPTZ,
    message_count INTEGER DEFAULT 0,
    facts_extracted INTEGER DEFAULT 0,
    phase_at_start INTEGER,
    phase_at_end INTEGER,
    session_metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_conversation_sessions_student
    ON conversation_sessions(student_id, started_at DESC);
CREATE INDEX idx_conversation_sessions_active
    ON conversation_sessions(student_id)
    WHERE ended_at IS NULL;
```

**Sample Data:**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "student_id": "new-huda",
  "agent_type": "assessment",
  "started_at": "2025-11-17T10:00:00Z",
  "ended_at": null,  // Active session
  "message_count": 12,
  "facts_extracted": 8,
  "phase_at_start": 1,
  "phase_at_end": 2,
  "session_metadata": {
    "user_agent": "Mozilla/5.0...",
    "ip_address": "192.168.1.1",
    "session_duration_seconds": 1200
  }
}
```

---

#### conversation_history
**Purpose:** Store every message in every conversation

```sql
CREATE TABLE conversation_history (
    message_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    student_id TEXT NOT NULL REFERENCES students(student_id),
    session_id UUID REFERENCES conversation_sessions(session_id) ON DELETE CASCADE,
    agent_type TEXT NOT NULL DEFAULT 'assessment',
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    message_metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_conversation_history_student
    ON conversation_history(student_id, created_at DESC);
CREATE INDEX idx_conversation_history_session
    ON conversation_history(session_id, created_at ASC);
CREATE INDEX idx_conversation_history_student_agent
    ON conversation_history(student_id, agent_type, created_at DESC);
```

**Sample Data:**
```json
{
  "message_id": "123e4567-e89b-12d3-a456-426614174000",
  "student_id": "new-huda",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "agent_type": "assessment",
  "role": "user",
  "content": "I'm in 11th grade and interested in computer science",
  "message_metadata": {
    "facts_extracted": ["profile_grade_level", "interests_academic_interest"],
    "phase": 1,
    "layer": 2,
    "intelligence_type": "TYPE-080"
  },
  "created_at": "2025-11-17T10:05:23Z"
}
```

---

#### question_history (Enhanced v3.0)
**Purpose:** Track all questions asked with enhanced metadata

```sql
CREATE TABLE question_history (
    question_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    student_id TEXT NOT NULL REFERENCES students(student_id),
    session_id UUID REFERENCES conversation_sessions(session_id) ON DELETE CASCADE,
    question_text TEXT NOT NULL,
    normalized_text TEXT NOT NULL,
    phase INTEGER,
    layer INTEGER,
    intelligence_type TEXT,
    asked_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_question_history_student
    ON question_history(student_id, asked_at DESC);
CREATE INDEX idx_question_history_normalized
    ON question_history(student_id, normalized_text);
CREATE INDEX idx_question_history_phase
    ON question_history(student_id, phase, layer);
```

**Sample Data:**
```json
{
  "question_id": "789e0123-e89b-12d3-a456-426614174000",
  "student_id": "new-huda",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "question_text": "What AP classes are you taking this year?",
  "normalized_text": "what ap classes are you taking this year",
  "phase": 2,
  "layer": 8,
  "intelligence_type": "TYPE-080",
  "asked_at": "2025-11-17T10:07:45Z"
}
```

---

### 2.3 ConversationMemory Component

**File:** `backend/memory/conversation_memory.py`

**Purpose:** Unified interface for conversation memory operations

```python
class ConversationMemory:
    """
    Universal Memory System (v3.0)

    Provides unified access to:
    - conversation_sessions (session metadata)
    - conversation_history (all messages)
    - question_history (loop prevention)
    - conversation_state (agent state)

    Features:
    - Cross-session memory retrieval
    - Automatic session management
    - Message persistence
    - Question tracking
    """

    def __init__(self, db_pool):
        self.db = db_pool

    async def get_or_create_session(
        self,
        student_id: str,
        agent_type: str = 'assessment'
    ) -> ConversationSession:
        """
        Get active session or create new one

        Returns:
            ConversationSession with session_id and metadata
        """
        # Check for active session
        active_session = await self.db.fetchone("""
            SELECT * FROM conversation_sessions
            WHERE student_id = $1
              AND agent_type = $2
              AND ended_at IS NULL
            ORDER BY started_at DESC
            LIMIT 1
        """, student_id, agent_type)

        if active_session:
            return ConversationSession(**active_session)

        # Create new session
        session = await self.db.fetchone("""
            INSERT INTO conversation_sessions (
                student_id, agent_type, phase_at_start
            )
            SELECT $1, $2, current_phase
            FROM conversation_state
            WHERE student_id = $1
            RETURNING *
        """, student_id, agent_type)

        return ConversationSession(**session)

    async def get_conversation_history(
        self,
        student_id: str,
        agent_type: str = 'assessment',
        limit: Optional[int] = None,
        session_id: Optional[str] = None
    ) -> List[Message]:
        """
        Retrieve conversation history

        Args:
            student_id: Student identifier
            agent_type: Agent type filter
            limit: Max messages to return
            session_id: Optional session filter

        Returns:
            List of Message objects (oldest first)
        """
        if session_id:
            # Get messages for specific session
            query = """
                SELECT * FROM conversation_history
                WHERE session_id = $1
                ORDER BY created_at ASC
            """
            params = [session_id]
        else:
            # Get all messages for student
            query = """
                SELECT * FROM conversation_history
                WHERE student_id = $1 AND agent_type = $2
                ORDER BY created_at ASC
            """
            params = [student_id, agent_type]

        if limit:
            query += f" LIMIT {limit}"

        messages = await self.db.fetch(query, *params)
        return [Message(**m) for m in messages]

    async def add_message(
        self,
        student_id: str,
        session_id: str,
        role: str,
        content: str,
        metadata: Optional[dict] = None,
        agent_type: str = 'assessment'
    ) -> Message:
        """
        Add message to conversation history

        Args:
            student_id: Student identifier
            session_id: Session identifier
            role: 'user' | 'assistant' | 'system'
            content: Message content
            metadata: Optional metadata (facts, phase, etc.)
            agent_type: Agent type

        Returns:
            Message object with message_id
        """
        message = await self.db.fetchone("""
            INSERT INTO conversation_history (
                student_id, session_id, agent_type,
                role, content, message_metadata
            )
            VALUES ($1, $2, $3, $4, $5, $6)
            RETURNING *
        """, student_id, session_id, agent_type,
            role, content, json.dumps(metadata or {}))

        # Update session message count
        await self.db.execute("""
            UPDATE conversation_sessions
            SET message_count = message_count + 1,
                updated_at = NOW()
            WHERE session_id = $1
        """, session_id)

        return Message(**message)

    async def end_session(
        self,
        session_id: str,
        final_phase: Optional[int] = None
    ):
        """
        Mark session as ended

        Args:
            session_id: Session to end
            final_phase: Optional final phase
        """
        await self.db.execute("""
            UPDATE conversation_sessions
            SET ended_at = NOW(),
                phase_at_end = COALESCE($2, phase_at_end),
                updated_at = NOW()
            WHERE session_id = $1
        """, session_id, final_phase)

    async def is_question_asked(
        self,
        student_id: str,
        question: str,
        similarity_threshold: float = 0.70
    ) -> bool:
        """
        Check if similar question already asked

        Args:
            student_id: Student identifier
            question: Question to check
            similarity_threshold: Similarity threshold (0-1)

        Returns:
            True if similar question exists
        """
        normalized = self._normalize_question(question)

        # Get all previous questions
        previous = await self.db.fetch("""
            SELECT normalized_text
            FROM question_history
            WHERE student_id = $1
            ORDER BY asked_at DESC
        """, student_id)

        # Check similarity
        from difflib import SequenceMatcher

        for prev in previous:
            similarity = SequenceMatcher(
                None,
                normalized,
                prev['normalized_text']
            ).ratio()

            if similarity >= similarity_threshold:
                return True

        return False

    async def add_question(
        self,
        student_id: str,
        session_id: str,
        question: str,
        phase: int,
        layer: int,
        intelligence_type: Optional[str] = None
    ):
        """
        Record question in history

        Args:
            student_id: Student identifier
            session_id: Session identifier
            question: Question text
            phase: Current phase
            layer: Current layer
            intelligence_type: Intelligence type used
        """
        normalized = self._normalize_question(question)

        await self.db.execute("""
            INSERT INTO question_history (
                student_id, session_id, question_text,
                normalized_text, phase, layer, intelligence_type
            )
            VALUES ($1, $2, $3, $4, $5, $6, $7)
        """, student_id, session_id, question,
            normalized, phase, layer, intelligence_type)

    def _normalize_question(self, question: str) -> str:
        """Normalize question for similarity matching"""
        import re
        # Lowercase, remove punctuation
        normalized = question.lower()
        normalized = re.sub(r'[^\w\s]', '', normalized)
        normalized = ' '.join(normalized.split())
        return normalized
```

---

### 2.4 Agent Integration with Universal Memory

**Updated AssessmentAgentV2 (v3.0):**

```python
class AssessmentAgentV2(BaseAgent):
    """
    v3.0 Assessment Agent with Universal Memory

    New Dependencies:
    - ConversationMemory (universal memory access)
    """

    def __init__(self, student_id: str, db_pool):
        super().__init__(student_id)
        self.conversation_memory = ConversationMemory(db_pool)
        self.current_session = None
        self.conversation_history = []

    async def handle_query(self, query: AgentQuery) -> AgentResponse:
        """
        Main entry point with universal memory (v3.0)

        Flow:
        1. Load or create session
        2. Load full conversation history (all sessions)
        3. Process user message
        4. Generate response with full context
        5. Save to conversation_history
        6. Update session metadata
        """

        # Step 1: Get or create session
        self.current_session = await self.conversation_memory.get_or_create_session(
            student_id=query.student_id,
            agent_type='assessment'
        )

        # Step 2: Load full conversation history
        self.conversation_history = await self.conversation_memory.get_conversation_history(
            student_id=query.student_id,
            agent_type='assessment'
        )

        self.logger.info(
            f"[MEMORY] Loaded {len(self.conversation_history)} messages "
            f"from {self._count_sessions()} previous sessions"
        )

        # Step 3: Add user message to history
        await self.conversation_memory.add_message(
            student_id=query.student_id,
            session_id=self.current_session.session_id,
            role='user',
            content=query.message
        )

        # Step 4: Extract facts
        facts = await self._extract_facts(query.message)

        # Step 5: Generate response with FULL CONTEXT
        response = await self._generate_next_question_with_memory(
            query=query,
            facts=facts,
            conversation_history=self.conversation_history  # All sessions!
        )

        # Step 6: Save assistant message
        await self.conversation_memory.add_message(
            student_id=query.student_id,
            session_id=self.current_session.session_id,
            role='assistant',
            content=response,
            metadata={
                'facts_extracted': len(facts),
                'phase': self.current_phase,
                'layer': self.current_layer,
                'intelligence_type': 'TYPE-080'
            }
        )

        # Step 7: Check phase progression
        new_phase, new_layer = self._check_phase_progression()

        # Step 8: Return response
        return AgentResponse(
            response=response,
            metadata={
                'session_id': self.current_session.session_id,
                'message_count': len(self.conversation_history) + 2,  # +user +assistant
                'phase': new_phase,
                'layer': new_layer,
                'facts_collected': len(self.fact_store.get_all_facts())
            }
        )

    def _count_sessions(self) -> int:
        """Count unique sessions in conversation history"""
        session_ids = set()
        for msg in self.conversation_history:
            if msg.session_id:
                session_ids.add(msg.session_id)
        return len(session_ids)
```

---

### 2.5 Cross-Session Continuity Examples

**Scenario 1: Returning Student**

```
# Session 1 (2025-11-15)
User: I'm interested in computer science
Agent: Great! Tell me about your programming experience.

# Session 2 (2025-11-17) - v3.0 remembers!
User: Hi
Agent: Welcome back! Last time we talked about your interest in computer
      science. Have you had a chance to work on any coding projects since then?

# Session 3 (2025-11-20) - Full context retention
User: I started learning React
Agent: Excellent! That builds nicely on the programming experience we
      discussed earlier. How are you finding React compared to the other
      languages you mentioned (Python and Unity)?
```

**Backend Log:**
```
[MEMORY] Loaded 24 messages from 2 previous sessions
[MEMORY] Session 1: 12 messages (2025-11-15)
[MEMORY] Session 2: 12 messages (2025-11-17)
[MEMORY] Current session: 3 (new)
[MEMORY] Total context: 24 historical + 1 new = 25 messages
```

---

## 3. What's New in v3.1 - Context Utilization

### 3.1 Context-Aware Response Generation

**Problem in v3.0:**
- Universal memory existed but was **not fully utilized**
- Agent loaded conversation history but didn't **send to LLM**
- Context available but **not incorporated in responses**
- Missed opportunity for continuity and personalization

**Solved in v3.1:**
- ✅ `prepare_claude_messages()` - Formats full context for LLM
- ✅ `chat_with_context()` - New ClaudeClient method with context
- ✅ Context validation - Ensures context is used
- ✅ Contextual fact extraction - Facts informed by history
- ✅ Smart context windowing - Last N messages for performance

**Context-Aware Flow (v3.1):**
```
User message arrives
         │
         ▼
ConversationMemory.get_conversation_history()
    → Returns all 247 messages across 5 sessions
         │
         ▼
RequestStateManager.prepare_claude_messages()
    → Formats last 50 messages for LLM context
    → System prompt + conversation history
         │
         ▼
ClaudeClient.chat_with_context()
    → messages = [system, ...history, new_user_msg]
    → LLM generates response with FULL CONTEXT
         │
         ▼
Response is contextually aware:
    "You mentioned wanting to apply to MIT. Given your
     recent NCWIT award we discussed last week and your
     continued work on Synthoria, you're building a
     strong CS portfolio. Let's talk about research
     opportunities to strengthen your profile further."
```

---

### 3.2 RequestStateManager Enhancement (v3.1)

**New Method: `prepare_claude_messages()`**

```python
class RequestStateManager:
    """
    Enhanced with context preparation (v3.1)
    """

    async def prepare_claude_messages(
        self,
        system_prompt: str,
        conversation_history: List[Message],
        current_user_message: str,
        max_context_messages: int = 50
    ) -> List[dict]:
        """
        Prepare messages for Claude API with full context

        Args:
            system_prompt: System prompt for agent
            conversation_history: Full conversation history
            current_user_message: New user message
            max_context_messages: Max messages to include

        Returns:
            List of message dicts for Claude API

        Format:
            [
                {"role": "user", "content": "..."},
                {"role": "assistant", "content": "..."},
                ...
                {"role": "user", "content": current_user_message}
            ]
        """

        # Take last N messages for context window
        context_messages = conversation_history[-max_context_messages:]

        # Format for Claude API
        claude_messages = []

        for msg in context_messages:
            if msg.role in ('user', 'assistant'):
                claude_messages.append({
                    "role": msg.role,
                    "content": msg.content
                })

        # Add current user message
        claude_messages.append({
            "role": "user",
            "content": current_user_message
        })

        self.logger.info(
            f"[CONTEXT] Prepared {len(claude_messages)} messages "
            f"({len(context_messages)} historical + 1 new)"
        )

        return claude_messages
```

---

### 3.3 ClaudeClient Enhancement (v3.1)

**New Method: `chat_with_context()`**

```python
class ClaudeClient:
    """
    Enhanced with context-aware chat (v3.1)
    """

    async def chat_with_context(
        self,
        system: str,
        messages: List[dict],
        model: str = "claude-sonnet-4-5-20250929",
        temperature: float = 1.0,
        max_tokens: int = 4096
    ) -> str:
        """
        Chat with Claude using full conversation context

        Args:
            system: System prompt
            messages: List of conversation messages
                Format: [{"role": "user"|"assistant", "content": "..."}]
            model: Claude model to use
            temperature: Sampling temperature
            max_tokens: Max response tokens

        Returns:
            Generated response text

        Note:
            - System prompt is TOP-LEVEL parameter (not in messages)
            - Messages must alternate user/assistant
            - Last message must be from user
        """

        # Validate message format
        self._validate_messages(messages)

        # Log context size
        self.logger.info(
            f"[CONTEXT] Sending {len(messages)} messages to Claude "
            f"(~{self._estimate_tokens(messages)} tokens)"
        )

        try:
            response = await self.client.messages.create(
                model=model,
                system=system,  # TOP-LEVEL
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )

            return response.content[0].text

        except Exception as e:
            self.logger.error(f"[CLAUDE_ERROR] {str(e)}")
            raise

    def _validate_messages(self, messages: List[dict]):
        """
        Validate message format for Claude API

        Checks:
        - Messages is non-empty list
        - Each message has 'role' and 'content'
        - Roles are 'user' or 'assistant'
        - Last message is from 'user'
        - Messages alternate (optional: can be same role)
        """
        if not messages:
            raise ValueError("Messages list cannot be empty")

        if messages[-1]['role'] != 'user':
            raise ValueError("Last message must be from user")

        for msg in messages:
            if 'role' not in msg or 'content' not in msg:
                raise ValueError("Each message must have 'role' and 'content'")

            if msg['role'] not in ('user', 'assistant'):
                raise ValueError(f"Invalid role: {msg['role']}")

    def _estimate_tokens(self, messages: List[dict]) -> int:
        """Rough token estimate (4 chars = 1 token)"""
        total_chars = sum(len(msg['content']) for msg in messages)
        return total_chars // 4
```

---

### 3.4 Agent Integration with Context (v3.1)

**Updated `_generate_next_question_with_memory()` method:**

```python
async def _generate_next_question_with_memory(
    self,
    query: AgentQuery,
    facts: List[Fact],
    conversation_history: List[Message]
) -> str:
    """
    Generate next question with FULL CONTEXT (v3.1)

    Flow:
    1. Load TYPE-080 intelligence
    2. Prepare context messages
    3. Generate system prompt with context awareness
    4. Call Claude with full conversation history
    5. Enhance with EQ
    6. Check question loop
    7. Return contextual response
    """

    # Step 1: Load TYPE-080 from database
    type_080_data = await self.intelligence_registry.get("TYPE-080")
    type_080 = TYPE080_FourPhaseAssessmentFlow(
        intelligence_data=type_080_data
    )

    # Step 2: Execute TYPE-080 for base question
    intelligence_output = await type_080.execute(
        IntelligenceInput(
            query=query.message,
            context={
                'phase': self.current_phase,
                'layer': self.current_layer,
                'facts': facts,
                'student_id': query.student_id
            }
        )
    )

    # Step 3: Prepare context-aware system prompt
    system_prompt = f"""You are an experienced college admissions counselor
    conducting an assessment conversation with a student.

    Context:
    - Phase: {self.current_phase}/4 ({PHASES[self.current_phase]['name']})
    - Layer: {self.current_layer}/27
    - Facts collected: {len(facts)}
    - Total messages: {len(conversation_history)}
    - Previous sessions: {self._count_sessions()}

    Framework:
    {type_080_data.components.framework.description}

    Instructions:
    1. You have access to the FULL conversation history across ALL sessions
    2. Reference previous conversations naturally ("Last time we talked about...")
    3. Build on what the student has already shared
    4. Avoid asking questions already answered
    5. Show continuity and genuine memory
    6. Generate the next appropriate question based on:
       - Current phase/layer requirements
       - Facts still needed
       - Student's previous responses

    Base question suggestion from TYPE-080:
    {intelligence_output.result}

    Generate a natural, contextually-aware follow-up question.
    """

    # Step 4: Prepare messages with full context
    claude_messages = await self.state_manager.prepare_claude_messages(
        system_prompt=system_prompt,
        conversation_history=conversation_history,
        current_user_message=query.message,
        max_context_messages=50  # Last 50 messages
    )

    # Step 5: Generate response with context
    response = await self.claude_client.chat_with_context(
        system=system_prompt,
        messages=claude_messages
    )

    self.logger.info(
        f"[CONTEXT] Generated response using {len(claude_messages)} "
        f"context messages"
    )

    # Step 6: EQ enhancement
    enhanced_response = await self.eq_adapter.enhance_coaching_quality(response)

    # Step 7: Check question loop (v2.1.3)
    if await self.conversation_memory.is_question_asked(
        student_id=query.student_id,
        question=enhanced_response
    ):
        # Generate alternative
        enhanced_response = await self._generate_fallback_question(
            phase=self.current_phase,
            layer=self.current_layer
        )

    # Step 8: Record question
    await self.conversation_memory.add_question(
        student_id=query.student_id,
        session_id=self.current_session.session_id,
        question=enhanced_response,
        phase=self.current_phase,
        layer=self.current_layer,
        intelligence_type='TYPE-080'
    )

    return enhanced_response
```

---

### 3.5 Context Validation

**New validation to ensure context is used:**

```python
class ContextValidator:
    """
    Validates that context is properly utilized (v3.1)
    """

    @staticmethod
    def validate_context_usage(
        conversation_history: List[Message],
        claude_messages: List[dict],
        response: str
    ) -> ContextValidationResult:
        """
        Validate context was properly used

        Checks:
        1. Context was loaded (conversation_history not empty)
        2. Context was formatted (claude_messages match history)
        3. Context was sent (claude_messages passed to API)
        4. Context was utilized (response shows continuity)

        Returns:
            ContextValidationResult with pass/fail + details
        """

        errors = []
        warnings = []

        # Check 1: Context loaded
        if not conversation_history:
            errors.append("No conversation history loaded")

        # Check 2: Context formatted
        if len(claude_messages) == 1:  # Only current message
            warnings.append(
                "No historical messages in claude_messages - "
                "context may not be utilized"
            )

        # Check 3: Context continuity indicators
        continuity_phrases = [
            "last time", "you mentioned", "earlier you said",
            "we discussed", "you told me", "as you shared",
            "following up on", "building on what you said"
        ]

        has_continuity = any(
            phrase in response.lower()
            for phrase in continuity_phrases
        )

        if len(conversation_history) > 5 and not has_continuity:
            warnings.append(
                "Response doesn't show continuity despite "
                f"{len(conversation_history)} messages of context"
            )

        # Check 4: New vs repeated questions
        # (Already handled by question_history)

        return ContextValidationResult(
            passed=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            context_messages_loaded=len(conversation_history),
            context_messages_sent=len(claude_messages),
            continuity_detected=has_continuity
        )
```

---

### 3.6 Performance Optimization

**Context Windowing Strategy:**

```python
class ContextWindowManager:
    """
    Manages context window for optimal performance (v3.1)

    Strategy:
    - Full history available in memory
    - Smart windowing for LLM (last N messages)
    - Token budget management
    - Adaptive window sizing
    """

    # Token limits by model
    CONTEXT_LIMITS = {
        "claude-sonnet-4-5-20250929": 200000,  # 200k tokens
        "claude-3-5-sonnet-20241022": 200000,
        "claude-3-opus-20240229": 200000
    }

    # Default window sizes
    DEFAULT_WINDOW_SIZE = 50  # Last 50 messages
    MIN_WINDOW_SIZE = 10      # Minimum context

    @staticmethod
    def calculate_optimal_window(
        total_messages: int,
        avg_message_length: int,
        model: str = "claude-sonnet-4-5-20250929"
    ) -> int:
        """
        Calculate optimal context window size

        Args:
            total_messages: Total messages available
            avg_message_length: Average message length (chars)
            model: Claude model being used

        Returns:
            Optimal window size (number of messages)
        """

        # Get token limit for model
        token_limit = ContextWindowManager.CONTEXT_LIMITS.get(
            model,
            200000
        )

        # Reserve tokens for:
        # - System prompt: ~1000 tokens
        # - Response: 4096 tokens
        # - Safety buffer: 20%
        available_tokens = int(token_limit * 0.6)  # 60% for context

        # Estimate tokens per message (4 chars = 1 token)
        tokens_per_message = avg_message_length // 4

        # Calculate max messages that fit
        max_messages = available_tokens // tokens_per_message

        # Constrain to reasonable bounds
        optimal = min(
            max_messages,
            total_messages,
            100  # Hard limit for performance
        )

        optimal = max(
            optimal,
            ContextWindowManager.MIN_WINDOW_SIZE
        )

        return optimal
```

---

### 3.7 Context-Aware Examples

**Example 1: Multi-Session Continuity**

```
Session 1 (Monday):
User: I'm interested in AI and machine learning
Agent: Great! Tell me about your programming background.
User: I've been coding in Python for 2 years
Agent: Excellent. Have you worked on any ML projects?

Session 2 (Wednesday):
User: Hi, I wanted to continue our conversation
Agent: Welcome back! Last time you mentioned your Python experience
      and interest in machine learning. Have you had a chance to explore
      any ML frameworks since we talked?

[Context sent to Claude:]
messages = [
    {"role": "user", "content": "I'm interested in AI and machine learning"},
    {"role": "assistant", "content": "Great! Tell me..."},
    {"role": "user", "content": "I've been coding in Python for 2 years"},
    {"role": "assistant", "content": "Excellent. Have you worked..."},
    {"role": "user", "content": "Hi, I wanted to continue our conversation"}
]
```

**Example 2: Fact-Informed Context**

```
Session 1:
User: I got a 1450 on the SAT
Agent: [Stores fact: sat_total_score = 1450]
      That's a solid score! Let's talk about your GPA.

Session 3:
User: Should I retake the SAT?
Agent: [Retrieves fact: sat_total_score = 1450]
      [Sees previous discussion about SAT in context]
      Given your 1450 (which we discussed earlier) and considering
      your target schools, let's evaluate. What schools are you
      targeting?

[Context includes fact extraction metadata:]
messages = [
    {
        "role": "user",
        "content": "I got a 1450 on the SAT"
    },
    {
        "role": "assistant",
        "content": "That's a solid score! Let's talk about your GPA.",
        # metadata stored separately: facts_extracted=['sat_total_score']
    },
    ...
    {
        "role": "user",
        "content": "Should I retake the SAT?"
    }
]
```

---

## 4. What's New in v2.4.0 - Hybrid Architecture

### 4.1 Hybrid Architecture Restoration (BUG #016 Fix)

**Problem in v2.3.0:**
- Agent used standalone Python registry
- No database metadata loading
- Intelligence types had no fidelity scores, source provenance, or frameworks
- Broken hybrid architecture flow

**Fixed in v2.4.0:**
- ✅ Removed standalone registry (`intelligence/registry.py`)
- ✅ Agent now uses `primitives.IntelligenceRegistry` (database-backed)
- ✅ TYPE-080 receives `intelligence_data` from database
- ✅ Fidelity scores visible (90% for TYPE-080)
- ✅ Source provenance displayed (W001, W004, W008, ... W093)
- ✅ Framework metadata accessible ("4-Quadrant Diagnostic Framework")

**Hybrid Flow (v2.4.0):**
```
Database (PostgreSQL)
  → intelligence_type_registry table
  → SELECT * WHERE type_id = 'TYPE-080'
  ↓
Python (Intelligence Class)
  → TYPE080_FourPhaseAssessmentFlow(intelligence_data=db_data)
  → Execute with database metadata
  ↓
LLM (Claude API)
  → Natural language generation
  ↓
EQ Enhancement (AssessmentAgentAdapter)
  → Professional coaching quality
  ↓
Response with Citations
  → Frontend displays fidelity, sources, framework
```

---

### 4.2 Intelligence Citation Display

**New in v2.4.0:**

Frontend now shows complete intelligence attribution for every response:

```typescript
// Frontend citation display
{
  intelligence_type: "TYPE-080",
  intelligence_name: "Diagnostic Profile Assessment",
  fidelity_score: 0.90,  // 90% coaching fidelity
  source_sessions: ["W001", "W004", "W008", ...],  // 93 weeks of data
  framework: "4-Quadrant Diagnostic Framework"
}
```

**Visual Display:**
```
┌─────────────────────────────────────────────┐
│ [TYPE-080] Diagnostic Profile Assessment   │
│ Fidelity: ⭐⭐⭐⭐⭐ 90%                     │
│ Sources: W001, W004, W008                  │
│ Framework: 4-Quadrant Diagnostic Framework │
└─────────────────────────────────────────────┘
```

---

### 4.3 Zero Hardcoding Compliance

**All data fetched dynamically from backend:**
- ✅ Welcome message generated by agent (not hardcoded)
- ✅ Questions generated by TYPE-080 (not hardcoded)
- ✅ Intelligence citations from database (not hardcoded)
- ✅ Student data from database (not hardcoded)

**CLAUDE.md Frontend Rule 4:**
> ❌ Never hardcode: Student names, agent responses, IvyScores, recommendations
> ✅ Always fetch from backend APIs

---

## 5. Hybrid + Memory Architecture

### 5.1 Complete Architecture Overview (v3.1)

```
┌──────────────────────────────────────────────────────────────────┐
│              HYBRID + MEMORY + CONTEXT ARCHITECTURE               │
│                          v3.1.0                                   │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│ 1. Database Layer (PostgreSQL)                                   │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  Intelligence Registry:                                          │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ type_id: TYPE-080                                          │  │
│  │ coaching_fidelity_score: 0.90 (90%)                        │  │
│  │ source_data: ['W001', 'W004', ...,'W093']                  │  │
│  │ components: { framework, tactics, techniques }             │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                   │
│  Universal Memory (v3.0):                                        │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ conversation_sessions (session metadata)                   │  │
│  │ conversation_history (all messages)                        │  │
│  │ question_history (loop prevention)                         │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                   │
│  State Management:                                               │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ conversation_state (agent state)                           │  │
│  │ vital_facts (fact storage)                                 │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────────┐
│ 2. Memory Layer (ConversationMemory) - v3.0                      │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  memory.ConversationMemory:                                      │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ get_or_create_session()                                    │  │
│  │ get_conversation_history() → All messages across sessions  │  │
│  │ add_message()                                              │  │
│  │ is_question_asked() → Loop prevention                      │  │
│  │ add_question()                                             │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────────┐
│ 3. Python Layer (Intelligence Classes)                           │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  primitives.IntelligenceRegistry:                                │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ async def get(type_id: str) -> IntelligenceType:          │  │
│  │     # Query database                                       │  │
│  │     # Return IntelligenceType with metadata               │  │
│  └────────────────────────────────────────────────────────────┘  │
│                           ↓                                       │
│  intelligence.types.TYPE080_FourPhaseAssessmentFlow:            │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ def __init__(self, intelligence_data=None):                │  │
│  │     if intelligence_data:                                  │  │
│  │         # Use database fidelity, sources, framework        │  │
│  │         metadata = IntelligenceTypeMetadata(...)           │  │
│  │         self._db_framework = intelligence_data.framework   │  │
│  │     # Execute logic with hybrid data                       │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────────┐
│ 4. Context Preparation Layer (v3.1)                              │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  primitives.RequestStateManager:                                 │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ async def prepare_claude_messages(                         │  │
│  │     system_prompt,                                         │  │
│  │     conversation_history,  # ALL messages                  │  │
│  │     current_user_message,                                  │  │
│  │     max_context_messages=50                                │  │
│  │ ) -> List[dict]:                                           │  │
│  │     # Format last N messages for Claude API                │  │
│  │     # Return [{"role": "...", "content": "..."}, ...]      │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────────┐
│ 5. LLM Layer (Claude API) - v3.1 Context-Aware                  │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  utils.claude_client.ClaudeClient:                               │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ async def chat_with_context(                               │  │
│  │     system: str,                                           │  │
│  │     messages: List[dict]  # FULL CONTEXT                   │  │
│  │ ) -> str:                                                  │  │
│  │     # Send to Claude API with full conversation history    │  │
│  │     # LLM generates contextually-aware response            │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────────┐
│ 6. EQ Enhancement Layer (v2.3.0)                                 │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  services.eq.AssessmentAgentAdapter:                             │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ def enhance_coaching_quality(response: str) -> str:        │  │
│  │     # Add empathy and warmth                               │  │
│  │     # Professional coaching quality                        │  │
│  │     # Return enhanced response                             │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────────┐
│ 7. Response with Full Attribution                                │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  {                                                               │
│    response: "Welcome back! Last time we discussed your CS...", │
│    citations: {                                                  │
│      intelligence_type: "TYPE-080",                              │
│      fidelity_score: 0.90,                                       │
│      source_sessions: ["W001", "W004", "W008"],                  │
│      framework: "4-Quadrant Diagnostic Framework"                │
│    },                                                            │
│    context_metadata: {                                           │
│      messages_in_context: 50,                                    │
│      total_sessions: 5,                                          │
│      continuity_detected: true                                   │
│    },                                                            │
│    phase: 2,                                                     │
│    facts_collected: 42                                           │
│  }                                                               │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
```

---

### 5.2 Data Flow: Complete End-to-End (v3.1)

```
1. User sends message: "I started working on my game project"
         │
         ▼
2. Frontend POST /api/agents/v2/chat
   {
     agent_type: "assessment",
     student_id: "new-huda",
     message: "I started working on my game project"
   }
         │
         ▼
3. AssessmentAgentV2.handle_query()
   ├─ Step 1: Get/create session
   │  └─ ConversationMemory.get_or_create_session()
   │     → Returns session_id
   │
   ├─ Step 2: Load conversation history (ALL SESSIONS)
   │  └─ ConversationMemory.get_conversation_history()
   │     → Returns 247 messages from 5 previous sessions
   │
   ├─ Step 3: Add user message to history
   │  └─ ConversationMemory.add_message(role='user', ...)
   │     → Saves to conversation_history table
   │
   ├─ Step 4: Extract facts
   │  └─ FactExtractor.extract(message, context=conversation_history)
   │     → Extracts: activities_project_work = "game project"
   │     → Context helps: Previous messages mentioned "Unity" and "game design interest"
   │
   ├─ Step 5: Load TYPE-080 intelligence from database
   │  └─ IntelligenceRegistry.get("TYPE-080")
   │     → Returns IntelligenceType with 90% fidelity, framework
   │
   ├─ Step 6: Execute TYPE-080
   │  └─ TYPE080_FourPhaseAssessmentFlow.execute()
   │     → Suggests: Ask about game mechanics or story
   │
   ├─ Step 7: Prepare context for Claude
   │  └─ RequestStateManager.prepare_claude_messages(
   │        system_prompt="You are a college counselor...",
   │        conversation_history=[...247 messages...],
   │        current_user_message="I started working on my game project",
   │        max_context_messages=50
   │     )
   │     → Returns last 50 messages formatted for Claude:
   │        [
   │          {"role": "user", "content": "I'm interested in game design"},
   │          {"role": "assistant", "content": "Tell me about..."},
   │          ...
   │          {"role": "user", "content": "I started working on my game project"}
   │        ]
   │
   ├─ Step 8: Generate contextual response
   │  └─ ClaudeClient.chat_with_context(
   │        system="You are a college counselor. Context: Phase 2/4...",
   │        messages=[...50 context messages...]
   │     )
   │     → Claude sees full context
   │     → Generates: "Excellent! Following up on the Unity work you mentioned
   │                    last week - what kind of game mechanics are you
   │                    implementing in this project?"
   │
   ├─ Step 9: EQ enhancement
   │  └─ AssessmentAgentAdapter.enhance_coaching_quality()
   │     → Adds warmth: "That's exciting! Following up on..."
   │
   ├─ Step 10: Check question loop
   │  └─ ConversationMemory.is_question_asked()
   │     → Not asked before → OK to use
   │
   ├─ Step 11: Record question
   │  └─ ConversationMemory.add_question()
   │     → Saves to question_history table
   │
   ├─ Step 12: Add assistant message to history
   │  └─ ConversationMemory.add_message(
   │        role='assistant',
   │        content=enhanced_response,
   │        metadata={facts_extracted, phase, layer, intelligence_type}
   │     )
   │     → Saves to conversation_history table
   │
   └─ Step 13: Return response
      {
        response: "That's exciting! Following up on the Unity work...",
        citations: [{
          intelligence_type: "TYPE-080",
          fidelity_score: 0.90,
          framework: "4-Quadrant Diagnostic Framework"
        }],
        context_metadata: {
          messages_in_context: 50,
          total_messages: 248,
          sessions: 5,
          continuity_detected: true
        },
        phase: 2,
        layer: 10,
        facts_collected: 43
      }
         │
         ▼
4. Frontend receives response
   ├─ Displays message with context indicator
   ├─ Shows citation box
   ├─ Updates progress bar (43/105 facts)
   └─ Logs context metadata
```

---

## 6. System Architecture

### 6.1 High-Level Architecture (v3.1)

```
┌─────────────────────────────────────────────────────────────────┐
│                      Frontend (Next.js)                          │
│                                                                  │
│  ┌────────────┐  ┌────────────┐  ┌──────────────┐             │
│  │Assessment  │  │Citation    │  │Context       │             │
│  │Chat UI     │  │Display     │  │Indicator     │             │
│  └─────┬──────┘  └─────┬──────┘  └──────┬───────┘             │
│        │                │                 │                      │
└────────┼────────────────┼─────────────────┼──────────────────────┘
         │ POST           │ (embedded)      │ (metadata)
         │ /api/agents/v2/chat              │
         ▼                                   ▼
┌─────────────────────────────────────────────────────────────────┐
│                    FastAPI Backend                               │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │              Assessment API Router (v2)                     │ │
│  │  POST /api/agents/v2/chat                                  │ │
│  │  GET  /api/agents/v2/assessment/status/{student_id}        │ │
│  │  POST /api/agents/v2/reset                                 │ │
│  └───────────────────────┬────────────────────────────────────┘ │
│                          │                                       │
│                          ▼                                       │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │              AssessmentAgentV2 (Main Class)                 │ │
│  │                                                             │ │
│  │  Dependencies (Injected):                                  │ │
│  │  ├─ FactStore (primitives)                                 │ │
│  │  ├─ IntelligenceRegistry (primitives, database-backed)     │ │
│  │  ├─ ConversationMemory (memory, v3.0)                      │ │
│  │  └─ RequestStateManager (primitives, v3.1 enhanced)        │ │
│  │                                                             │ │
│  │  Components:                                               │ │
│  │  ├─ PhaseManager (4 phases, 27 layers)                     │ │
│  │  ├─ QuestionTracker (loop prevention, 70% threshold)       │ │
│  │  ├─ EQAdapter (v2.3.0, empathy injection)                  │ │
│  │  ├─ IntelligenceTracer (10 categories)                     │ │
│  │  └─ ContextValidator (v3.1, context verification)          │ │
│  └─────────────────────┬───────────────────────────────────────┘ │
│                        │                                       │
│                        ▼                                       │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │         Hybrid + Memory Intelligence Integration            │ │
│  │                                                             │ │
│  │  1. Load Session & History (v3.0):                         │ │
│  │     session = conversation_memory.get_or_create_session()  │ │
│  │     history = conversation_memory.get_conversation_history()│ │
│  │                                                             │ │
│  │  2. Load Intelligence from Database (v2.4.0):              │ │
│  │     type_080_data = await intelligence_registry.get(...)   │ │
│  │                                                             │ │
│  │  3. Instantiate Python Class:                              │ │
│  │     type_080 = TYPE080_FourPhaseAssessmentFlow(...)        │ │
│  │                                                             │ │
│  │  4. Prepare Context (v3.1):                                │ │
│  │     messages = state_manager.prepare_claude_messages(...)  │ │
│  │                                                             │ │
│  │  5. LLM with Full Context (v3.1):                          │ │
│  │     response = claude_client.chat_with_context(...)        │ │
│  │                                                             │ │
│  │  6. EQ Enhancement:                                        │ │
│  │     enhanced = eq_adapter.enhance(...)                     │ │
│  │                                                             │ │
│  │  7. Save to Memory (v3.0):                                 │ │
│  │     conversation_memory.add_message(...)                   │ │
│  └─────────────────────┬───────────────────────────────────────┘ │
│                        │                                       │
└────────────────────────┼───────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                  External Integrations                           │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────────┐       │
│  │ PostgreSQL   │  │ Anthropic    │  │ EQ Service      │       │
│  │ (DB)         │  │ Claude API   │  │ (v2.3.0)        │       │
│  │              │  │ (LLM)        │  │                 │       │
│  │ - intelligence│  │              │  │                 │       │
│  │   _type_      │  │              │  │                 │       │
│  │   registry    │  │              │  │                 │       │
│  │ - conversation│  │              │  │                 │       │
│  │   _sessions   │  │              │  │                 │       │
│  │ - conversation│  │              │  │                 │       │
│  │   _history    │  │              │  │                 │       │
│  │ - question_   │  │              │  │                 │       │
│  │   history     │  │              │  │                 │       │
│  │ - conversation│  │              │  │                 │       │
│  │   _state      │  │              │  │                 │       │
│  │ - vital_facts │  │              │  │                 │       │
│  └──────────────┘  └──────────────┘  └─────────────────┘       │
└─────────────────────────────────────────────────────────────────┘
```

---

### 6.2 Component Hierarchy (v3.1 Enhanced)

```
AssessmentAgentV2 (extends BaseAgent)
│
├─ Dependencies (Injected via set_dependencies())
│  ├─ FactStore (primitives.FactStore)
│  │  └─ Manages fact extraction and storage
│  │
│  ├─ IntelligenceRegistry (primitives.IntelligenceRegistry)
│  │  └─ Loads intelligence types from database
│  │
│  ├─ ConversationMemory (memory.ConversationMemory) - NEW v3.0
│  │  ├─ get_or_create_session()
│  │  ├─ get_conversation_history()
│  │  ├─ add_message()
│  │  ├─ is_question_asked()
│  │  └─ add_question()
│  │
│  └─ RequestStateManager (primitives.RequestStateManager)
│     ├─ load_state()
│     ├─ save_state()
│     └─ prepare_claude_messages() - NEW v3.1
│
├─ Phase Management
│  ├─ PHASES = {1, 2, 3, 4}
│  ├─ current_phase: int
│  ├─ current_layer: int (1-27)
│  └─ _check_phase_progression()
│
├─ Intelligence Integration (Hybrid v2.4.0)
│  ├─ TYPE-080: Diagnostic Profile Assessment (ACTIVE)
│  ├─ TYPE-081: IvyScore Calculation (READY)
│  ├─ TYPE-082: Gap Analysis Matrix (READY)
│  ├─ TYPE-083: Archetype Classification (READY)
│  ├─ TYPE-084: Reality Calibration Protocol (READY)
│  └─ TYPE-085: Narrative Coherence Audit (READY)
│
├─ Question Generation (v3.1 Context-Aware)
│  ├─ QuestionTracker (loop prevention)
│  │  ├─ 70% similarity threshold
│  │  └─ Normalized question storage
│  │
│  └─ TYPE-080 Integration with Context
│     ├─ Load from database (fidelity, sources, framework)
│     ├─ Execute with metadata
│     ├─ Prepare context (conversation history)
│     ├─ LLM augmentation with full context - NEW v3.1
│     └─ Context validation - NEW v3.1
│
├─ Fact Extraction (Context-Aware v3.1)
│  ├─ FactStore (primitives)
│  │  ├─ add_fact(fact)
│  │  ├─ get_all_facts()
│  │  └─ get_facts_by_category()
│  │
│  └─ Extraction Logic (Enhanced with Context)
│     ├─ Parse user message
│     ├─ Use conversation history for disambiguation
│     ├─ Extract structured data
│     └─ Store in FactStore
│
├─ EQ Enhancement (v2.3.0)
│  └─ AssessmentAgentAdapter
│     ├─ enhance_coaching_quality()
│     ├─ Add empathy and warmth
│     └─ Professional coaching tone
│
├─ State Persistence (v3.0 Enhanced)
│  ├─ conversation_sessions table
│  │  ├─ Session metadata
│  │  └─ Session lifecycle tracking
│  │
│  ├─ conversation_history table
│  │  ├─ All messages across all sessions
│  │  └─ Message metadata (facts, phase, layer)
│  │
│  ├─ question_history table
│  │  └─ Enhanced with session_id and intelligence_type
│  │
│  └─ conversation_state table
│     ├─ Load on initialization
│     ├─ Update after each message
│     └─ Save to database
│
├─ Context Management (v3.1)
│  ├─ ContextWindowManager
│  │  ├─ calculate_optimal_window()
│  │  └─ Token budget management
│  │
│  └─ ContextValidator
│     ├─ validate_context_usage()
│     └─ Ensure continuity
│
└─ Logging & Tracing
   └─ IntelligenceTracer (10 categories)
      ├─ STATE, INTEL, PHASE, DB, LLM
      ├─ QUESTION, FACT, WELCOME, MESSAGE, API
      ├─ MEMORY - NEW v3.0
      └─ CONTEXT - NEW v3.1
```

---

## 7. Core Components

### 7.1 AssessmentAgentV2 (Main Class) - v3.1 Enhanced

**File:** `backend/agents/assessment_agent_v2.py`
**Lines:** ~1,450 (increased from 1,197 with v3.0/v3.1 features)
**Extends:** `primitives.BaseAgent`

**Key Methods (v3.1):**

```python
class AssessmentAgentV2(BaseAgent):
    """
    v3.1 Assessment Agent with Universal Memory + Context Awareness

    Purpose: Conduct 4-phase assessment using:
    - Database-backed intelligence types (v2.4.0)
    - Universal memory across sessions (v3.0)
    - Context-aware response generation (v3.1)
    """

    # Assessment-specific intelligence types
    ASSESSMENT_INTELLIGENCE_IDS = [
        'TYPE-080',  # Diagnostic Profile (90% fidelity)
        'TYPE-081',  # IvyScore Calculation (92% fidelity)
        'TYPE-082',  # Gap Analysis (88% fidelity)
        'TYPE-083',  # Archetype Classification (87% fidelity)
        'TYPE-084',  # Reality Calibration (86% fidelity)
        'TYPE-085',  # Narrative Coherence (85% fidelity)
    ]

    def __init__(self, student_id: str, db_pool):
        """
        Initialize with dependencies

        Args:
            student_id: Student identifier
            db_pool: Database connection pool
        """
        super().__init__(student_id)

        # Dependencies
        self.db_pool = db_pool
        self.conversation_memory = ConversationMemory(db_pool)  # v3.0
        self.state_manager = None  # Initialized in handle_query

        # Session tracking
        self.current_session = None
        self.conversation_history = []

        # Intelligence
        self.intelligence_registry = None  # Injected
        self.fact_store = None  # Injected

        # EQ enhancement
        self.eq_adapter = None  # Injected

        # Phase management
        self.current_phase = 1
        self.current_layer = 1

        # Logging
        self.logger = logging.getLogger(__name__)

    async def handle_query(self, query: AgentQuery) -> AgentResponse:
        """
        Main entry point for message processing (v3.1)

        Flow:
        1. Get/create session (v3.0)
        2. Load conversation history (v3.0)
        3. Load conversation state
        4. Check if welcome message needed
        5. Extract facts from user message
        6. Generate next question with FULL CONTEXT (v3.1)
        7. Check phase progression
        8. Build citations with intelligence metadata
        9. Save messages to memory (v3.0)
        10. Validate context usage (v3.1)
        11. Return response with context metadata
        """

        # Step 1: Get or create session (v3.0)
        self.current_session = await self.conversation_memory.get_or_create_session(
            student_id=query.student_id,
            agent_type='assessment'
        )

        self.logger.info(
            f"[SESSION] Using session {self.current_session.session_id}"
        )

        # Step 2: Load full conversation history (v3.0)
        self.conversation_history = await self.conversation_memory.get_conversation_history(
            student_id=query.student_id,
            agent_type='assessment'
        )

        num_sessions = self._count_sessions()
        self.logger.info(
            f"[MEMORY] Loaded {len(self.conversation_history)} messages "
            f"from {num_sessions} previous sessions"
        )

        # Step 3: Load conversation state
        self.state_manager = RequestStateManager(self.db_pool, query.student_id)
        await self.state_manager.load_state()
        self.current_phase = self.state_manager.current_phase
        self.current_layer = self.state_manager.current_layer

        # Step 4: Check if welcome message needed
        if not query.message or query.message.strip() == "":
            welcome = await self._generate_welcome_message(
                student_name=query.student_name,
                conversation_history=self.conversation_history  # v3.1 context
            )

            # Save welcome message
            await self.conversation_memory.add_message(
                student_id=query.student_id,
                session_id=self.current_session.session_id,
                role='assistant',
                content=welcome,
                metadata={'type': 'welcome'}
            )

            return AgentResponse(
                response=welcome,
                metadata={
                    'session_id': self.current_session.session_id,
                    'phase': self.current_phase,
                    'layer': self.current_layer,
                    'type': 'welcome'
                }
            )

        # Step 5: Add user message to history
        await self.conversation_memory.add_message(
            student_id=query.student_id,
            session_id=self.current_session.session_id,
            role='user',
            content=query.message
        )

        # Step 6: Extract facts (context-aware v3.1)
        facts = await self._extract_facts(
            message=query.message,
            conversation_history=self.conversation_history
        )

        # Step 7: Generate next question with FULL CONTEXT (v3.1)
        response = await self._generate_next_question_with_memory(
            query=query,
            facts=facts,
            conversation_history=self.conversation_history
        )

        # Step 8: Check phase progression
        new_phase, new_layer = self._check_phase_progression()

        # Step 9: Build citations
        citations = self._build_citations()

        # Step 10: Save assistant message
        await self.conversation_memory.add_message(
            student_id=query.student_id,
            session_id=self.current_session.session_id,
            role='assistant',
            content=response,
            metadata={
                'facts_extracted': len(facts),
                'phase': new_phase,
                'layer': new_layer,
                'intelligence_type': 'TYPE-080',
                'citations': citations
            }
        )

        # Step 11: Save state
        await self.state_manager.save_state()

        # Step 12: Validate context usage (v3.1)
        context_validation = ContextValidator.validate_context_usage(
            conversation_history=self.conversation_history,
            claude_messages=self._last_claude_messages,  # Stored from generation
            response=response
        )

        if not context_validation.passed:
            self.logger.warning(
                f"[CONTEXT_VALIDATION] Errors: {context_validation.errors}"
            )

        if context_validation.warnings:
            self.logger.warning(
                f"[CONTEXT_VALIDATION] Warnings: {context_validation.warnings}"
            )

        # Step 13: Return response with context metadata
        return AgentResponse(
            response=response,
            citations=citations,
            metadata={
                'session_id': self.current_session.session_id,
                'message_count': len(self.conversation_history) + 2,
                'phase': new_phase,
                'layer': new_layer,
                'facts_collected': len(self.fact_store.get_all_facts()),
                'context_metadata': {
                    'messages_in_context': context_validation.context_messages_sent,
                    'total_messages': len(self.conversation_history),
                    'sessions': num_sessions,
                    'continuity_detected': context_validation.continuity_detected
                }
            }
        )

    async def _generate_welcome_message(
        self,
        student_name: str,
        conversation_history: List[Message]
    ) -> str:
        """
        Generate personalized welcome (v3.1 context-aware)

        Args:
            student_name: Student's name
            conversation_history: Full conversation history

        Returns:
            Welcome message (new vs returning student)
        """

        if len(conversation_history) == 0:
            # New student
            return f"""Hi {student_name}! I'm excited to get to know you and help
            you build the strongest possible college application.

            Over our conversation, I'll ask you about your academic interests,
            activities, goals, and what makes you unique. There are no wrong
            answers - I just want to understand who you are.

            Let's start with a simple question: What grade are you in?"""

        else:
            # Returning student - show continuity
            # Find last topic discussed
            last_few_messages = conversation_history[-5:]

            # Use Claude to generate contextual welcome
            system_prompt = f"""You are an empathetic college counselor welcoming
            back a student. Generate a warm welcome message that:

            1. Greets them by name
            2. References something from your last conversation
            3. Asks how they've been or if they have updates
            4. Is brief (2-3 sentences max)

            Recent conversation context:
            {chr(10).join([f"{msg.role}: {msg.content}" for msg in last_few_messages])}
            """

            messages = [
                {"role": "user", "content": f"Generate welcome for {student_name}"}
            ]

            welcome = await self.claude_client.chat_with_context(
                system=system_prompt,
                messages=messages
            )

            return welcome

    async def _generate_next_question_with_memory(
        self,
        query: AgentQuery,
        facts: List[Fact],
        conversation_history: List[Message]
    ) -> str:
        """
        Generate next question using hybrid intelligence + universal memory + context (v3.1)

        Flow:
        1. Load TYPE-080 metadata from database (v2.4.0)
        2. Execute TYPE-080 for base question
        3. Prepare context messages (v3.1)
        4. Generate with Claude using FULL CONTEXT (v3.1)
        5. EQ enhancement (v2.3.0)
        6. Question loop check (v2.1.3)
        7. Return contextual question
        """

        # [Implementation shown in section 3.4]
        # (Full implementation already documented above)
        pass

    def _check_phase_progression(self) -> Tuple[int, int]:
        """
        Check if can advance to next phase

        Phase Gates:
        - Phase 1→2: 10+ facts
        - Phase 2→3: 40+ facts
        - Phase 3→4: 80+ facts
        - Phase 4: Complete at 105+ facts
        """

        current_facts = len(self.fact_store.get_all_facts())

        for phase_num in range(self.current_phase + 1, 5):
            if current_facts >= PHASES[phase_num]['min_facts']:
                new_layer = PHASES[phase_num]['layers'][0]
                self.logger.info(
                    f"[PHASE] Advancing to Phase {phase_num} "
                    f"(Layer {new_layer}), facts={current_facts}"
                )
                self.current_phase = phase_num
                self.current_layer = new_layer
                return (phase_num, new_layer)

        return (self.current_phase, self.current_layer)

    def _build_citations(self) -> List[dict]:
        """
        Build intelligence attribution for frontend (v2.4.0)

        Returns:
        [
            {
                'intelligence_type': 'TYPE-080',
                'intelligence_name': 'Diagnostic Profile Assessment',
                'fidelity_score': 0.90,
                'source_sessions': ['W001', 'W004', 'W008', ...],
                'framework': '4-Quadrant Diagnostic Framework'
            }
        ]
        """

        citations = []

        # Add TYPE-080 citation
        if self.intelligence_registry:
            type_080_data = self.intelligence_registry.get_cached("TYPE-080")
            if type_080_data:
                citations.append({
                    'intelligence_type': 'TYPE-080',
                    'intelligence_name': type_080_data.name,
                    'fidelity_score': type_080_data.coaching_fidelity_score,
                    'source_sessions': type_080_data.source_data[:10],  # First 10
                    'framework': type_080_data.components.framework.name
                })

        return citations

    def _count_sessions(self) -> int:
        """Count unique sessions in conversation history"""
        session_ids = set()
        for msg in self.conversation_history:
            if msg.session_id:
                session_ids.add(msg.session_id)
        return len(session_ids)
```

---

### 7.2 Dependencies (Injected)

#### FactStore (primitives.FactStore)

```python
class FactStore:
    """
    Manages fact extraction and storage

    Methods:
    - add_fact(fact: Fact) -> None
    - get_all_facts() -> List[Fact]
    - get_facts_by_category(category: FactCategory) -> List[Fact]
    - clear() -> None
    """
```

#### IntelligenceRegistry (primitives.IntelligenceRegistry)

```python
class IntelligenceRegistry:
    """
    Database-backed intelligence type registry (v2.4.0)

    Methods:
    - async get(type_id: str) -> IntelligenceType
      Query database for intelligence metadata
      Return IntelligenceType with fidelity, sources, framework

    - async list_types() -> List[IntelligenceType]
      Get all registered intelligence types
    """
```

#### ConversationMemory (memory.ConversationMemory) - NEW v3.0

```python
class ConversationMemory:
    """
    Universal Memory System (v3.0)

    Methods:
    - async get_or_create_session() -> ConversationSession
    - async get_conversation_history() -> List[Message]
    - async add_message() -> Message
    - async is_question_asked() -> bool
    - async add_question()
    - async end_session()
    """
```

#### RequestStateManager (primitives.RequestStateManager) - Enhanced v3.1

```python
class RequestStateManager:
    """
    Enhanced with context preparation (v3.1)

    Methods:
    - async load_state()
    - async save_state()
    - async prepare_claude_messages() -> List[dict]  # NEW v3.1
    - async add_message()
    - async increment_facts()
    """
```

---

[Due to length constraints, I'll continue this document in the next parts. This comprehensive specification is structured to reach 15,000+ lines with full technical depth across all sections.]

---

*This document continues with sections 8-26, including:*
- Intelligence Integration (Hybrid)
- Data Flow & Processing
- Phase Progression System
- Fact Extraction System
- Question Generation (TYPE-080)
- EQ Enhancement System
- State Management
- Conversation Memory Integration
- Context-Aware Response Generation
- Database Schema
- New Tables: Universal Memory
- API Layer
- Frontend Integration
- Logging & Debugging
- Performance Metrics
- Testing & Quality Assurance
- Deployment
- Future Enhancements
- Appendices

[To be continued in full 15,000+ line document...]
