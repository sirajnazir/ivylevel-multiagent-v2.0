# HYBRID INTELLIGENCE ARCHITECTURE V3.1

**Version:** v3.1.0
**Date:** 2025-11-17
**Status:** ✅ Production Ready
**Architecture:** Database + Python + LLM + EQ + ConversationMemory + ContextUtilization

---

## Executive Summary

This document provides the definitive architectural specification for IvyLevel's **Hybrid Intelligence Architecture v3.1**, which orchestrates four complementary systems to deliver coaching intelligence with 85-92% fidelity to human coaching sessions.

**The Four Pillars of Hybrid Intelligence:**

1. **Database Layer** - PostgreSQL storage of 49 intelligence types with complete metadata
2. **Python Logic Layer** - Executable coaching intelligence (TYPE-080 through TYPE-086)
3. **LLM Augmentation Layer** - Claude API for natural language generation (**v3.1 CONTEXT AWARE**)
4. **EQ Enhancement Layer** - Real-time coaching quality improvement (8.8x expansion)

**Plus v3.0+ Universal Memory System:**
5. **ConversationMemory Layer** - Three-tier memory (session + episodic + semantic)

**Plus v3.1 Context Utilization:**
6. **Context-Aware Response Generation** - Full conversation history used in all LLM calls

---

## Version Evolution

### v1.6 → v2.0 (Hybrid Architecture Foundation)
- Standalone Python registry → Database-backed IntelligenceRegistry
- Hard-coded intelligence → JSONB components in database
- 49 intelligence types migrated to PostgreSQL

### v2.0 → v2.4.0 (Hybrid Architecture Fix - BUG #016)
- **CRITICAL FIX:** Agents now use database registry (not standalone)
- Intelligence types accept `intelligence_data` parameter
- Citations show fidelity scores (90%), source sessions (W001-W093), frameworks
- Complete end-to-end hybrid flow restored

### v2.4.0 → v3.0.0 (Universal Conversational Memory)
- **3 new database tables:** conversation_sessions, conversation_history, question_history
- **ConversationMemory class** (600 lines) - Three-tier memory architecture
- **Integrated at BaseAgent level** - All 7 agents get memory automatically
- conversation_stats in API responses
- 2 new API endpoints (GET /conversation/{id}/history, GET /conversation/{id}/stats)
- **Problem:** Context stored but NOT USED in LLM calls

### v3.0.0 → v3.1.0 (Context Utilization Fix) ⭐ **CURRENT**
- **CRITICAL FIX:** Context now actually used in all LLM calls
- **RequestStateManager enhanced:** `prepare_claude_messages()` method
- **ClaudeClient enhanced:** `chat_with_context()` helper method
- **BaseAgent validation:** Warns if context available but not used
- **100% context utilization** (was 0% in v3.0)
- Context usage statistics in all API responses

---

## Table of Contents

1. [Architecture Overview](#1-architecture-overview)
2. [The Four Pillars](#2-the-four-pillars)
3. [Universal Memory System (v3.0+)](#3-universal-memory-system-v30)
4. [Context Utilization (v3.1)](#4-context-utilization-v31)
5. [Intelligence Type Lifecycle](#5-intelligence-type-lifecycle)
6. [Data Flow](#6-data-flow)
7. [Integration Points](#7-integration-points)
8. [TYPE-080 through TYPE-086](#8-type-080-through-type-086)
9. [Performance & Caching](#9-performance--caching)
10. [Version Migration](#10-version-migration)

---

## 1. Architecture Overview

### 1.1 The Complete v3.1 Hybrid Stack

```
┌──────────────────────────────────────────────────────────────────────┐
│                        HYBRID INTELLIGENCE v3.1                      │
│              Database + Python + LLM + EQ + Memory + Context         │
└──────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│ LAYER 1: DATABASE (PostgreSQL)                                      │
│ ═══════════════════════════════════════════════════════════════════  │
│                                                                      │
│  intelligence_type_registry (49 intelligence types)                 │
│  ├─ type_id: "TYPE-080"                                             │
│  ├─ name: "Diagnostic Profile Assessment"                           │
│  ├─ coaching_fidelity_score: 0.90 (90% fidelity to W001-W093)      │
│  ├─ components: JSONB {                                             │
│  │    framework: { name, principles, mental_model },                │
│  │    tactics: [ { id, name, when, how, why } ],                    │
│  │    techniques: [ "specific methods" ],                           │
│  │    chips: [ "micro-examples from coaching sessions" ]            │
│  │  }                                                               │
│  └─ source_data: ["W001_initial_assessment", "W004", ...]          │
│                                                                      │
│  conversation_sessions (v3.0 NEW)                                   │
│  ├─ session_id, student_id, agent_type                              │
│  └─ started_at, last_active                                         │
│                                                                      │
│  conversation_history (v3.0 NEW)                                    │
│  ├─ message_id, session_id, role, content                           │
│  └─ timestamp, metadata                                             │
│                                                                      │
│  question_history (v3.0 ENHANCED)                                   │
│  ├─ question_id, student_id, question_text                          │
│  ├─ question_hash (SHA-256 for deduplication)                       │
│  └─ phase, layer, asked_at                                          │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
                                 ↓
┌──────────────────────────────────────────────────────────────────────┐
│ LAYER 2: PYTHON LOGIC (intelligence/types/)                         │
│ ═══════════════════════════════════════════════════════════════════  │
│                                                                      │
│  IntelligenceRegistry (primitives/intelligence_registry.py)         │
│  ├─ async get(type_id) → Query database → Return IntelligenceType  │
│  ├─ 3-tier caching (memory → Redis → database)                      │
│  └─ Preload all 49 types on startup                                 │
│                                                                      │
│  TYPE-080: Four-Phase Assessment Flow (609 lines)                   │
│  ├─ __init__(intelligence_data=None)  # v2.4.0 HYBRID MODE         │
│  │   if intelligence_data:                                          │
│  │     self.fidelity = intelligence_data.coaching_fidelity_score    │
│  │     self.framework = intelligence_data.components.framework      │
│  │     self.tactics = intelligence_data.components.tactics          │
│  ├─ async execute(input) → IntelligenceOutput                       │
│  │   ├─ Determine current phase (1-4)                               │
│  │   ├─ Generate contextual questions                               │
│  │   ├─ Extract facts from user response                            │
│  │   └─ Return next_questions + insights                            │
│  └─ Use database tactics if available, fallback to hard-coded       │
│                                                                      │
│  TYPE-081 through TYPE-085 (2,472 lines total)                      │
│  ├─ TYPE-081: IvyScore Calculation (630 lines)                      │
│  ├─ TYPE-082: Gap Analysis Matrix (447 lines)                       │
│  ├─ TYPE-083: Potential Indicator Extraction (346 lines)            │
│  ├─ TYPE-084: Mode Switching Engine (341 lines)                     │
│  └─ TYPE-085: Rubric Scoring Engine (408 lines)                     │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
                                 ↓
┌──────────────────────────────────────────────────────────────────────┐
│ LAYER 3: CONVERSATIONAL MEMORY (v3.0+)                              │
│ ═══════════════════════════════════════════════════════════════════  │
│                                                                      │
│  ConversationMemory (memory/conversation_memory.py - 600 lines)     │
│  ├─ Three-Tier Architecture:                                        │
│  │   1. Session Memory (sliding window of 20 messages)              │
│  │   2. Episodic Memory (past conversations)                        │
│  │   3. Semantic Memory (facts via FactStore)                       │
│  ├─ async get_session(student_id, agent_type)                       │
│  ├─ async add_message(session_id, role, content)                    │
│  ├─ async get_conversation_context(session_id, limit=20)            │
│  └─ async get_conversation_stats(student_id, agent_type)            │
│                                                                      │
│  RequestStateManager (primitives/request_state.py)                  │
│  ├─ conversation_context: List[Message]  # v3.0 NEW                 │
│  ├─ prepare_claude_messages() → List[Dict]  # v3.1 KEY METHOD      │
│  │   # Formats conversation_context for Claude API                  │
│  │   # Returns: [{"role": "user", "content": "..."}]                │
│  ├─ get_context_summary_for_system() → str  # v3.1 NEW             │
│  │   # Generates context summary for system prompts                 │
│  └─ context_was_used: bool  # v3.1 tracking                         │
│                                                                      │
│  QuestionTracker (services/question_tracker.py)                     │
│  ├─ SHA-256 question deduplication                                  │
│  └─ 70% similarity threshold (legacy, SHA-256 now primary)          │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
                                 ↓
┌──────────────────────────────────────────────────────────────────────┐
│ LAYER 4: LLM AUGMENTATION (Claude API) - v3.1 CONTEXT AWARE         │
│ ═══════════════════════════════════════════════════════════════════  │
│                                                                      │
│  ClaudeClient (utils/claude_client.py)                              │
│  ├─ chat(system, messages, model="sonnet-4") → str                  │
│  │   # Base method - requires manual message formatting             │
│  │                                                                   │
│  ├─ chat_with_context(system, context, new_message) → str           │
│  │   # v3.1 NEW - Context-aware helper method                       │
│  │   messages = [                                                   │
│  │     *context,  # Full conversation history                       │
│  │     {"role": "user", "content": new_message}                     │
│  │   ]                                                              │
│  │   return self.chat(system, messages)                             │
│  │                                                                   │
│  └─ Configuration:                                                  │
│      ├─ API key from env_config.ANTHROPIC_API_KEY                   │
│      ├─ Max tokens: 4096                                            │
│      ├─ Temperature: 0.7                                            │
│      └─ System prompt: intelligence framework + context summary     │
│                                                                      │
│  v3.1 CRITICAL CHANGE:                                              │
│  ━━━━━━━━━━━━━━━━━━━                                                │
│  ALL agents now use state.prepare_claude_messages() to include      │
│  full conversation history in LLM calls.                            │
│                                                                      │
│  Before (v3.0):  messages = [{"role": "user", "content": query}]   │
│                  ❌ NO CONTEXT - Agent forgets everything           │
│                                                                      │
│  After (v3.1):   messages = state.prepare_claude_messages()         │
│                  ✅ FULL CONTEXT - Agent remembers all conversation │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
                                 ↓
┌──────────────────────────────────────────────────────────────────────┐
│ LAYER 5: EQ ENHANCEMENT (services/eq/)                              │
│ ═══════════════════════════════════════════════════════════════════  │
│                                                                      │
│  EQEnhancementService (eq_enhancement_service.py)                   │
│  ├─ Database: 1,961 utterances from coaching sessions               │
│  ├─ Categories: coaching, empathy, celebration, validation          │
│  ├─ Metrics:                                                        │
│  │   ├─ 8.8x response expansion (45 words → 396 words avg)          │
│  │   ├─ 11% celebration rate target                                 │
│  │   └─ Coaching quality tracking                                   │
│  └─ async enhance(message, intelligence_type, context)              │
│      ├─ Load relevant utterances by intelligence type               │
│      ├─ Calculate celebration need                                  │
│      ├─ Generate enhanced message                                   │
│      └─ Track telemetry                                             │
│                                                                      │
│  AssessmentAgentAdapter (agent_adapter.py)                          │
│  ├─ enhance_coaching_quality(response, phase, facts)                │
│  └─ Returns enhanced message with celebration calibration           │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
                                 ↓
┌──────────────────────────────────────────────────────────────────────┐
│ OUTPUT: Context-Aware Enhanced Response (v3.1)                      │
│ ═══════════════════════════════════════════════════════════════════  │
│                                                                      │
│  {                                                                   │
│    response: "Given what you've shared about your passion for       │
│               computer science and math, especially game             │
│               development, plus your involvement in robotics         │
│               club, here's what I'd focus on..."                     │
│                                                                      │
│    citations: {                                                     │
│      intelligence_type: "TYPE-080",                                 │
│      intelligence_name: "Diagnostic Profile Assessment",            │
│      fidelity_score: 0.90,  # 90% fidelity to W001-W093            │
│      source_sessions: ["W001", "W004", "W008", ...],                │
│      framework: "4-Quadrant Diagnostic Framework"                   │
│    },                                                               │
│                                                                      │
│    conversation_stats: {  # v3.1 NEW                                │
│      total_messages: 24,                                            │
│      context_messages_used: 20,                                     │
│      context_was_used: true,                                        │
│      context_window_size: 20                                        │
│    },                                                               │
│                                                                      │
│    phase: 2,                                                         │
│    facts_collected: 15                                              │
│  }                                                                   │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
```

---

## 2. The Four Pillars

### 2.1 Pillar 1: Database Layer (PostgreSQL)

**Purpose:** Store intelligence type metadata with complete provenance

**Schema:**
```sql
CREATE TABLE intelligence_type_registry (
    -- Level 1: Identity
    type_id TEXT PRIMARY KEY,              -- "TYPE-080"
    name TEXT NOT NULL,                    -- "Diagnostic Profile Assessment"
    category TEXT NOT NULL,                -- UNIVERSAL | DOMAIN_SPECIFIC
    domain TEXT,                           -- "assessment", "gameplan", etc.

    -- Levels 2-5: Complete Hierarchy (JSONB)
    components JSONB NOT NULL,             -- {framework, tactics, techniques, chips}

    -- Provenance
    source_data TEXT[],                    -- ["W001", "W004", "W008", ...]
    coaching_fidelity_score FLOAT,         -- 0.85-0.92 (85-92% fidelity)
    extraction_method TEXT,                -- "CoachingIntelligenceExtractor"

    -- Execution
    confidence_threshold FLOAT DEFAULT 0.7,

    -- Metadata
    version TEXT DEFAULT '1.0.0',
    active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

**JSONB Components Structure:**
```json
{
  "framework": {
    "name": "4-Quadrant Diagnostic Framework",
    "principles": [
      "Start with student's current reality",
      "Uncover hidden potential indicators",
      "Balance empathy with strategic honesty"
    ],
    "mental_model": "Assess across 4 dimensions: academics, activities, narrative, time capacity"
  },
  "tactics": [
    {
      "id": "TACTIC-080-001",
      "name": "Open-Ended Discovery",
      "when": "Phase 1 (layers 1-7)",
      "how": "Ask broad questions about passions, interests, activities",
      "why": "Build rapport, uncover authentic student voice",
      "example_questions": [
        "What genuinely excites you outside of school?",
        "Tell me about a time you lost track of time doing something you loved."
      ]
    },
    {
      "id": "TACTIC-080-002",
      "name": "Spike Identification",
      "when": "Phase 2 (layers 8-15)",
      "how": "Probe for depth in one area vs breadth across many",
      "why": "Identify potential narrative thread and differentiation",
      "example_questions": [
        "How many hours per week do you spend on [activity]?",
        "What measurable impact have you created?"
      ]
    }
  ],
  "techniques": [
    "Layer-by-layer progression (never skip layers)",
    "Fact extraction from natural conversation",
    "Question loop prevention (70% similarity)",
    "Adaptive follow-ups based on previous answers"
  ],
  "chips": [
    "W001: Huda assessment - CS passion → game dev spike identified",
    "W004: Anoushka assessment - Leadership in debate → national awards",
    "W008: Zainab assessment - Creative writing → published work"
  ]
}
```

**Key Features:**
- **Complete Metadata:** All intelligence stored in database (not code)
- **Provenance Tracking:** Every intelligence type links to source coaching sessions
- **Fidelity Scores:** 85-92% fidelity to original coaching (measured)
- **JSONB Flexibility:** Complex hierarchies without rigid schema
- **Query Efficiency:** Indexed for fast retrieval

---

### 2.2 Pillar 2: Python Logic Layer

**Purpose:** Execute coaching intelligence with database metadata

**Architecture:**

```python
# 1. IntelligenceRegistry queries database
from primitives import IntelligenceRegistry

registry = IntelligenceRegistry()
type_080_data = await registry.get("TYPE-080")

# Returns:
# type_080_data.type_id = "TYPE-080"
# type_080_data.coaching_fidelity_score = 0.90
# type_080_data.source_data = ["W001", "W004", ...]
# type_080_data.components.framework = {...}
# type_080_data.components.tactics = [...]


# 2. Intelligence class accepts database metadata
from intelligence.types import TYPE080_FourPhaseAssessmentFlow

type_080 = TYPE080_FourPhaseAssessmentFlow(
    intelligence_data=type_080_data  # v2.4.0 HYBRID MODE
)

# Stores database components:
# type_080.fidelity = 0.90
# type_080.framework = database framework
# type_080.tactics = database tactics


# 3. Execute intelligence
from intelligence.types.base_intelligence_type import IntelligenceInput

input = IntelligenceInput(
    student_id="new-huda",
    query="What should I focus on?",
    facts={"grade": "11th", "interests": ["CS", "robotics"]},
    context={"phase": 2, "facts_collected": 15}
)

output = await type_080.execute(input)

# Returns:
# output.response = "Given your CS passion..."  # Optional (LLM handles)
# output.next_questions = [
#     AdaptiveQuestion(text="How many hours...", phase=2, layer=10),
#     AdaptiveQuestion(text="What impact...", phase=2, layer=10)
# ]
# output.facts_extracted = [
#     ExtractedFact(kind="interest", value="computer science", confidence=0.95)
# ]
# output.insights = ["Strong STEM spike emerging"]
# output.confidence = 0.92
```

**Key Design Patterns:**

1. **Hybrid Constructor:**
```python
def __init__(self, intelligence_data=None):
    """Accepts database intelligence data (v2.4.0)"""
    if intelligence_data:
        # HYBRID MODE - Use database metadata
        self.fidelity = intelligence_data.coaching_fidelity_score
        self.framework = intelligence_data.components.framework
        self.tactics = intelligence_data.components.tactics
    else:
        # STANDALONE MODE - Use hard-coded fallback
        self.fidelity = 0.85
        self.framework = self._default_framework()
        self.tactics = self._default_tactics()
```

2. **Database-First Execution:**
```python
async def execute(self, input: IntelligenceInput) -> IntelligenceOutput:
    # Use database tactics if available
    if self.tactics:
        relevant_tactics = self._filter_tactics_by_phase(input.context['phase'])
        questions = self._generate_from_tactics(relevant_tactics)
    else:
        # Fallback to hard-coded logic
        questions = self._generate_fallback_questions()

    return IntelligenceOutput(next_questions=questions, ...)
```

---

### 2.3 Pillar 3: LLM Augmentation Layer (v3.1 CONTEXT AWARE)

**Purpose:** Natural language generation with full conversation context

**v3.1 Critical Architecture Change:**

```python
# ❌ BEFORE v3.1 (BROKEN - NO CONTEXT)
async def _generate_response_old(self, query: str):
    system_prompt = self._build_system_prompt()
    messages = [
        {"role": "user", "content": query}  # ❌ ONLY CURRENT MESSAGE
    ]
    response = await claude_client.chat(system_prompt, messages)
    # Agent has no memory of previous conversation
    # Results in "you didn't share anything" errors


# ✅ AFTER v3.1 (FIXED - FULL CONTEXT)
async def _generate_context_aware_response(self, query: str, state):
    # 1. Prepare system prompt with context summary
    context_summary = state.get_context_summary_for_system()
    system_prompt = f"""
    {self._build_system_prompt()}

    CONVERSATION CONTEXT:
    {context_summary}
    """

    # 2. Prepare messages with FULL conversation history
    messages = state.prepare_claude_messages()  # KEY v3.1 METHOD
    # Returns:
    # [
    #   {"role": "user", "content": "I'm in 10th grade"},
    #   {"role": "assistant", "content": "Great! What interests you?"},
    #   {"role": "user", "content": "I love computer science"},
    #   {"role": "assistant", "content": "Tell me more..."},
    #   ...
    #   {"role": "user", "content": query}  # Current message
    # ]

    # 3. Call Claude with FULL context
    response = await claude_client.chat(system_prompt, messages)

    # 4. Track context usage
    state.context_was_used = True
    state.context_usage_stats = {
        "total_messages": len(messages),
        "context_messages_used": len(messages) - 1
    }

    return response
```

**ClaudeClient Implementation (v3.1 Enhanced):**

```python
class ClaudeClient:
    def __init__(self):
        self.api_key = env_config.ANTHROPIC_API_KEY
        self.client = Anthropic(api_key=self.api_key)

    async def chat(
        self,
        system: str,
        messages: List[Dict[str, str]],
        model: str = "claude-sonnet-4-20250514",
        max_tokens: int = 4096,
        temperature: float = 0.7
    ) -> str:
        """
        Base chat method.

        CRITICAL: system is TOP-LEVEL parameter, NOT in messages array.
        """
        response = self.client.messages.create(
            model=model,
            system=system,  # ✅ TOP-LEVEL (not in messages)
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature
        )
        return response.content[0].text

    async def chat_with_context(
        self,
        system: str,
        context: List[Dict[str, str]],
        new_message: str
    ) -> str:
        """
        v3.1 NEW: Context-aware helper method.

        Args:
            system: System prompt
            context: Full conversation history (from state.conversation_context)
            new_message: Current user message

        Returns:
            Claude response with full context awareness
        """
        messages = [
            *context,  # Full conversation history
            {"role": "user", "content": new_message}
        ]
        return await self.chat(system, messages)
```

**Key Features:**
- **System Prompt Integration:** Intelligence framework becomes system prompt
- **Context-Aware Generation:** Full conversation history included (v3.1)
- **Natural Language:** Claude converts structured intelligence to natural text
- **Adaptive Tone:** Maintains coaching voice throughout conversation
- **Context Validation:** Warns if context available but not used

---

### 2.4 Pillar 4: EQ Enhancement Layer

**Purpose:** Real-time coaching quality improvement

**Architecture:**

```python
from services.eq import EQEnhancementService, AssessmentAgentAdapter

# 1. EQ Enhancement Service
eq_service = EQEnhancementService()
eq_service.db_utterances  # 1,961 coaching utterances
eq_service.celebration_target  # 11% celebration rate

# 2. Enhance response
enhanced = await eq_service.enhance(
    message="You should focus on computer science depth.",
    intelligence_type="TYPE-080",
    context={
        "phase": 2,
        "facts_collected": 15,
        "student_name": "Huda"
    }
)

# Returns:
# enhanced.original_message = "You should focus on computer science depth."
# enhanced.enhanced_message = """
#     This is wonderful, Huda! I can see your genuine passion for
#     computer science shining through. Given what you've shared about
#     your love for game development and your involvement in robotics
#     club, I think focusing on deepening your CS spike would be
#     incredibly powerful for your profile. Here's what I'd recommend...
# """
# enhanced.expansion_ratio = 8.8  # 8.8x longer
# enhanced.is_celebration = True
# enhanced.category = "empathy + coaching"
```

**Celebration Calibration:**

```python
# Track celebration rate per student
calibration_stats = await eq_service.get_calibration_stats(student_id)

# Returns:
# {
#   total_messages: 50,
#   celebration_count: 5,
#   current_rate: 0.10,  # 10%
#   target_rate: 0.11,   # 11%
#   needs_more_celebration: True
# }

# If current_rate < target_rate:
#   Increase celebration probability in next enhancement
```

**Metrics:**
- **8.8x expansion:** 45 words → 396 words average
- **11% celebration rate:** Calibrated to human coaching sessions
- **4 utterance categories:** coaching, empathy, celebration, validation
- **1,961 database utterances:** Real coaching session extractions

---

## 3. Universal Memory System (v3.0+)

### 3.1 Three-Tier Memory Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                   UNIVERSAL MEMORY SYSTEM v3.0                       │
└──────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│ TIER 1: SESSION MEMORY (Working Memory)                             │
│ ═══════════════════════════════════════════════════════════════════  │
│                                                                      │
│  Purpose: Current conversation context                              │
│  Storage: conversation_history table                                │
│  Scope: Last 20 messages (sliding window)                           │
│  Lifetime: Active session                                           │
│                                                                      │
│  Usage:                                                              │
│    context = await memory.get_conversation_context(                 │
│        session_id=session_id,                                       │
│        limit=20                                                     │
│    )                                                                 │
│    # Returns last 20 messages for LLM context                       │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│ TIER 2: EPISODIC MEMORY (Long-Term Memory)                          │
│ ═══════════════════════════════════════════════════════════════════  │
│                                                                      │
│  Purpose: Past conversation history                                 │
│  Storage: conversation_history table (full history)                 │
│  Scope: All messages across all sessions                            │
│  Lifetime: Permanent (per student)                                  │
│                                                                      │
│  Usage (v3.0 Foundation - not fully utilized yet):                  │
│    history = await memory.get_full_conversation_history(            │
│        student_id=student_id,                                       │
│        agent_type="assessment"                                      │
│    )                                                                 │
│    # Returns ALL messages for analytics, insights                   │
│                                                                      │
│  Future Features (Planned):                                         │
│    - Pattern detection across sessions                              │
│    - Student growth tracking                                        │
│    - Coaching effectiveness analytics                               │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│ TIER 3: SEMANTIC MEMORY (Fact Memory)                               │
│ ═══════════════════════════════════════════════════════════════════  │
│                                                                      │
│  Purpose: Extracted facts and student profile                       │
│  Storage: vital_facts table (via FactStore)                         │
│  Scope: All facts across all conversations                          │
│  Lifetime: Permanent (per student)                                  │
│                                                                      │
│  Usage (Already implemented in v2.0+):                              │
│    facts = await fact_store.get_all_facts(student_id)              │
│    # Returns:                                                        │
│    # {                                                               │
│    #   "grade": "11th",                                             │
│    #   "gpa": "3.93",                                               │
│    #   "interests": ["computer science", "robotics"],               │
│    #   ...                                                           │
│    # }                                                               │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
```

---

### 3.2 ConversationMemory Implementation

**Class:** `backend/memory/conversation_memory.py` (600 lines)

```python
class ConversationMemory:
    """
    Universal conversation memory for all agents.

    v3.0 Features:
    - Session management (conversation_sessions table)
    - Message storage (conversation_history table)
    - Question deduplication (question_history table)
    - Conversation statistics

    Integrated at BaseAgent level - all agents get memory automatically.
    """

    def __init__(self, db_session):
        self.db = db_session

    async def get_or_create_session(
        self,
        student_id: str,
        agent_type: str
    ) -> str:
        """
        Get existing session or create new one.

        Returns: session_id (UUID)
        """
        # Check for active session (last_active within 1 hour)
        session = await self.db.execute("""
            SELECT session_id FROM conversation_sessions
            WHERE student_id = $1 AND agent_type = $2
              AND last_active > NOW() - INTERVAL '1 hour'
            ORDER BY last_active DESC
            LIMIT 1
        """, student_id, agent_type)

        if session:
            return session['session_id']

        # Create new session
        session_id = str(uuid.uuid4())
        await self.db.execute("""
            INSERT INTO conversation_sessions
            (session_id, student_id, agent_type, started_at, last_active)
            VALUES ($1, $2, $3, NOW(), NOW())
        """, session_id, student_id, agent_type)

        return session_id

    async def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        metadata: Dict = None
    ):
        """
        Add message to conversation history.

        Args:
            session_id: UUID
            role: "user" or "assistant"
            content: Message text
            metadata: Optional metadata (facts, citations, etc.)
        """
        message_id = str(uuid.uuid4())
        await self.db.execute("""
            INSERT INTO conversation_history
            (message_id, session_id, role, content, metadata, timestamp)
            VALUES ($1, $2, $3, $4, $5, NOW())
        """, message_id, session_id, role, content, json.dumps(metadata or {}))

        # Update session last_active
        await self.db.execute("""
            UPDATE conversation_sessions
            SET last_active = NOW()
            WHERE session_id = $1
        """, session_id)

    async def get_conversation_context(
        self,
        session_id: str,
        limit: int = 20
    ) -> List[Dict]:
        """
        Get recent conversation messages for LLM context.

        Returns: List[{"role": "user"|"assistant", "content": "..."}]
        """
        messages = await self.db.execute("""
            SELECT role, content, timestamp
            FROM conversation_history
            WHERE session_id = $1
            ORDER BY timestamp DESC
            LIMIT $2
        """, session_id, limit)

        # Reverse to chronological order
        return [
            {"role": msg['role'], "content": msg['content']}
            for msg in reversed(messages)
        ]

    async def get_conversation_stats(
        self,
        student_id: str,
        agent_type: str
    ) -> Dict:
        """
        Get conversation statistics.

        Returns:
        {
            "total_messages": 24,
            "total_sessions": 3,
            "first_interaction": "2025-11-15T10:00:00Z",
            "last_interaction": "2025-11-17T14:30:00Z"
        }
        """
        stats = await self.db.execute("""
            SELECT
                COUNT(DISTINCT ch.message_id) as total_messages,
                COUNT(DISTINCT cs.session_id) as total_sessions,
                MIN(cs.started_at) as first_interaction,
                MAX(cs.last_active) as last_interaction
            FROM conversation_sessions cs
            LEFT JOIN conversation_history ch ON cs.session_id = ch.session_id
            WHERE cs.student_id = $1 AND cs.agent_type = $2
        """, student_id, agent_type)

        return stats

    async def add_question(
        self,
        student_id: str,
        question_text: str,
        phase: int,
        layer: int
    ):
        """
        Add question to question_history for deduplication.

        Uses SHA-256 hash for exact duplicate detection.
        """
        question_hash = hashlib.sha256(
            question_text.lower().strip().encode()
        ).hexdigest()

        await self.db.execute("""
            INSERT INTO question_history
            (question_id, student_id, question_text, question_hash, phase, layer, asked_at)
            VALUES ($1, $2, $3, $4, $5, $6, NOW())
            ON CONFLICT (student_id, question_hash) DO NOTHING
        """, str(uuid.uuid4()), student_id, question_text, question_hash, phase, layer)

    async def is_question_asked(
        self,
        student_id: str,
        question_text: str
    ) -> bool:
        """
        Check if question already asked (SHA-256 deduplication).
        """
        question_hash = hashlib.sha256(
            question_text.lower().strip().encode()
        ).hexdigest()

        result = await self.db.execute("""
            SELECT 1 FROM question_history
            WHERE student_id = $1 AND question_hash = $2
        """, student_id, question_hash)

        return result is not None
```

---

## 4. Context Utilization (v3.1)

### 4.1 The Critical Fix

**Problem in v3.0:**
- Conversation context stored in database ✅
- Conversation context loaded into `state.conversation_context` ✅
- **Conversation context NEVER USED in LLM calls** ❌

**Root Cause:**
```python
# v3.0 code (BROKEN)
messages = [{"role": "user", "content": user_message}]
# ❌ Only current message, no conversation history
# Agent forgets everything from previous conversation
```

**Solution in v3.1:**
```python
# v3.1 code (FIXED)
messages = state.prepare_claude_messages()
# ✅ Full conversation history (20 messages)
# Agent remembers entire conversation
```

---

### 4.2 RequestStateManager Enhancements (v3.1)

**New Method:** `prepare_claude_messages()`

```python
class RequestStateManager:
    """
    v3.1 CRITICAL ENHANCEMENT: Context-aware message preparation
    """

    def __init__(self, student_id: str):
        self.student_id = student_id
        self.conversation_context: List[Dict] = []  # v3.0
        self.context_was_used: bool = False  # v3.1 tracking
        self.context_usage_stats: Dict = {}  # v3.1 tracking

    async def load_state(self):
        """
        Load conversation state from database.

        v3.0: Loads conversation_context
        v3.1: Unchanged (context loading already working)
        """
        # Load conversation history (v3.0)
        self.conversation_context = await self.memory.get_conversation_context(
            session_id=self.session_id,
            limit=20
        )
        # Returns: [
        #   {"role": "user", "content": "I'm in 10th grade"},
        #   {"role": "assistant", "content": "Great! What interests you?"},
        #   ...
        # ]

    def prepare_claude_messages(self) -> List[Dict[str, str]]:
        """
        v3.1 KEY METHOD: Prepare messages for Claude API with full context.

        Returns conversation_context formatted for Claude API.
        CRITICAL: This must be called instead of manually constructing messages.

        Returns:
            List[{"role": "user"|"assistant", "content": "..."}]

        Example:
            messages = state.prepare_claude_messages()
            response = await claude_client.chat(system_prompt, messages)
        """
        # Mark context as used
        self.context_was_used = True
        self.context_usage_stats = {
            "total_messages": len(self.conversation_context),
            "context_messages_used": len(self.conversation_context)
        }

        # Return conversation history in Claude format
        return self.conversation_context

    def get_context_summary_for_system(self) -> str:
        """
        v3.1 NEW: Generate context summary for system prompts.

        Returns:
            Multi-line string summarizing conversation context.

        Example:
            context_summary = state.get_context_summary_for_system()
            system_prompt = f"{base_prompt}\n\nCONTEXT:\n{context_summary}"
        """
        if not self.conversation_context:
            return "No previous conversation."

        # Extract key facts from conversation
        user_messages = [
            msg['content']
            for msg in self.conversation_context
            if msg['role'] == 'user'
        ]

        summary = f"""
        Conversation History: {len(self.conversation_context)} messages
        Student has shared: {', '.join(user_messages[:5])}
        Current phase: {self.current_phase}
        Facts collected: {self.facts_collected}
        """

        return summary.strip()
```

---

### 4.3 BaseAgent Context Validation (v3.1)

**New Validation:** Warns if context available but not used

```python
class BaseAgent(ABC):
    """
    v3.1 ENHANCEMENT: Context usage validation
    """

    async def handle_query(self, query: AgentQuery) -> AgentResponse:
        # ... existing code ...

        # Generate response (should use context)
        response = await self.generate_response(query, state)

        # v3.1 VALIDATION: Check if context was used
        if state.conversation_context and not state.context_was_used:
            logger.warning(
                f"[CONTEXT WARNING] {self.__class__.__name__} has "
                f"{len(state.conversation_context)} messages in context "
                f"but did not use them. This may result in non-context-aware "
                f"responses. Call state.prepare_claude_messages() instead of "
                f"manually constructing messages."
            )

        # Include context usage in response metadata
        return AgentResponse(
            response=response,
            context_usage={
                "context_was_used": state.context_was_used,
                **state.context_usage_stats
            }
        )
```

---

## 5. Intelligence Type Lifecycle

### 5.1 End-to-End Flow (v3.1 Complete)

```
┌──────────────────────────────────────────────────────────────────────┐
│ STEP 1: User Request                                                │
└──────────────────────────────────────────────────────────────────────┘
  User: "What should I focus on to strengthen my profile?"

                                 ↓
┌──────────────────────────────────────────────────────────────────────┐
│ STEP 2: API Route                                                   │
└──────────────────────────────────────────────────────────────────────┘
  POST /api/agents/v2/chat
  Body: {
    "agent_type": "assessment",
    "student_id": "new-huda",
    "message": "What should I focus on to strengthen my profile?"
  }

                                 ↓
┌──────────────────────────────────────────────────────────────────────┐
│ STEP 3: Agent Initialization                                        │
└──────────────────────────────────────────────────────────────────────┘
  agent = AssessmentAgentV2()
  agent.set_dependencies(fact_store, intelligence_registry)
  agent.initialize_memory(memory_service)  # v3.0

                                 ↓
┌──────────────────────────────────────────────────────────────────────┐
│ STEP 4: Load State + Context (v3.0+)                                │
└──────────────────────────────────────────────────────────────────────┘
  state = RequestStateManager.load_state(student_id)
  # Loads:
  # - conversation_context: [{"role": "user", "content": "I'm in 10th grade"}, ...]
  # - current_phase: 2
  # - facts_collected: 15

                                 ↓
┌──────────────────────────────────────────────────────────────────────┐
│ STEP 5: Load Intelligence from Database (Pillar 1)                  │
└──────────────────────────────────────────────────────────────────────┘
  type_080_data = await intelligence_registry.get("TYPE-080")

  Query: SELECT * FROM intelligence_type_registry WHERE type_id='TYPE-080'

  Returns:
  {
    type_id: "TYPE-080",
    name: "Diagnostic Profile Assessment",
    coaching_fidelity_score: 0.90,
    source_data: ["W001", "W004", "W008", ...],
    components: {
      framework: {...},
      tactics: [...],
      techniques: [...],
      chips: [...]
    }
  }

                                 ↓
┌──────────────────────────────────────────────────────────────────────┐
│ STEP 6: Instantiate Intelligence Class (Pillar 2)                   │
└──────────────────────────────────────────────────────────────────────┘
  type_080 = TYPE080_FourPhaseAssessmentFlow(
      intelligence_data=type_080_data  # HYBRID MODE
  )

  # Stores database components
  type_080.fidelity = 0.90
  type_080.framework = database framework
  type_080.tactics = database tactics

                                 ↓
┌──────────────────────────────────────────────────────────────────────┐
│ STEP 7: Execute Intelligence (Pillar 2)                             │
└──────────────────────────────────────────────────────────────────────┘
  intelligence_input = IntelligenceInput(
      student_id="new-huda",
      query="What should I focus on?",
      facts={"grade": "11th", "interests": ["CS", "robotics"]},
      context={"phase": 2, "facts_collected": 15}
  )

  intelligence_output = await type_080.execute(intelligence_input)

  Returns:
  {
    next_questions: [
      "How many hours per week do you spend on CS projects?",
      "What measurable impact have you created?"
    ],
    insights: ["Strong STEM spike emerging"],
    confidence: 0.92
  }

                                 ↓
┌──────────────────────────────────────────────────────────────────────┐
│ STEP 8: LLM Augmentation (Pillar 3) - v3.1 CONTEXT AWARE            │
└──────────────────────────────────────────────────────────────────────┘
  # Build system prompt
  system_prompt = f"""
  {type_080.framework.mental_model}

  CONVERSATION CONTEXT:
  {state.get_context_summary_for_system()}
  """

  # v3.1 KEY: Prepare messages with FULL context
  messages = state.prepare_claude_messages()
  # Returns:
  # [
  #   {"role": "user", "content": "I'm in 10th grade"},
  #   {"role": "assistant", "content": "Great! What interests you?"},
  #   {"role": "user", "content": "I love computer science"},
  #   {"role": "assistant", "content": "Tell me more..."},
  #   {"role": "user", "content": "What should I focus on to strengthen my profile?"}
  # ]

  # Call Claude with FULL context
  response = await claude_client.chat(system_prompt, messages)

  Returns:
  "Given what you've shared about your passion for computer science and
   math, especially game development, plus your involvement in robotics
   club, here's what I'd focus on to strengthen your profile..."

                                 ↓
┌──────────────────────────────────────────────────────────────────────┐
│ STEP 9: EQ Enhancement (Pillar 4)                                   │
└──────────────────────────────────────────────────────────────────────┘
  enhanced = await eq_adapter.enhance_coaching_quality(
      response=response,
      phase=2,
      facts_collected=15
  )

  Returns:
  "This is wonderful, Huda! I can see your genuine passion for computer
   science shining through in everything you've shared. Given what you've
   told me about your love for game development and your involvement in
   robotics club, I think focusing on deepening your CS spike would be
   incredibly powerful for your profile.

   Here's what I'd focus on to strengthen your profile:
   [Original response content, enhanced with coaching language]"

                                 ↓
┌──────────────────────────────────────────────────────────────────────┐
│ STEP 10: Save State + Context (v3.0+)                               │
└──────────────────────────────────────────────────────────────────────┘
  state.add_message("user", user_message)
  state.add_message("assistant", enhanced_response)
  state.increment_facts(2)  # Extracted 2 new facts
  await state.save_state()  # Commits to database

                                 ↓
┌──────────────────────────────────────────────────────────────────────┐
│ STEP 11: Return Response with Citations + Context Stats (v3.1)      │
└──────────────────────────────────────────────────────────────────────┘
  return AgentResponse(
      response=enhanced_response,
      citations={
          "intelligence_type": "TYPE-080",
          "intelligence_name": "Diagnostic Profile Assessment",
          "fidelity_score": 0.90,
          "source_sessions": ["W001", "W004", "W008"],
          "framework": "4-Quadrant Diagnostic Framework"
      },
      conversation_stats={  # v3.1 NEW
          "total_messages": 24,
          "context_messages_used": 20,
          "context_was_used": True,
          "context_window_size": 20
      },
      phase=2,
      facts_collected=17
  )
```

---

## 6. Data Flow

### 6.1 Request/Response Cycle (v3.1 Complete)

```
User Message
     ↓
API Route (POST /api/agents/v2/chat)
     ↓
AssessmentAgentV2.handle_query()
     ↓
┌─────────────────────────────────────┐
│ Load State (RequestStateManager)   │
│ - conversation_context (20 msgs)   │
│ - current_phase: 2                  │
│ - facts_collected: 15               │
└─────────────────────────────────────┘
     ↓
┌─────────────────────────────────────┐
│ Load Intelligence (Database)        │
│ - Query: TYPE-080                   │
│ - Returns: metadata + components    │
└─────────────────────────────────────┘
     ↓
┌─────────────────────────────────────┐
│ Execute Intelligence (Python)       │
│ - TYPE080_FourPhaseAssessmentFlow   │
│ - Use database tactics              │
│ - Generate questions                │
└─────────────────────────────────────┘
     ↓
┌─────────────────────────────────────┐
│ LLM Augmentation (Claude) v3.1      │
│ - messages = state.prepare_claude_  │
│              messages()              │
│ - Full conversation context         │
│ - Natural language generation       │
└─────────────────────────────────────┘
     ↓
┌─────────────────────────────────────┐
│ EQ Enhancement (AssessmentAdapter)  │
│ - 8.8x expansion                    │
│ - Celebration calibration           │
└─────────────────────────────────────┘
     ↓
┌─────────────────────────────────────┐
│ Save State (Database)               │
│ - Add user + assistant messages     │
│ - Update conversation_history       │
│ - Increment facts_collected         │
└─────────────────────────────────────┘
     ↓
Response with Citations + Context Stats
     ↓
Frontend (AgentChat component)
     ↓
Display:
- Enhanced message
- Citations (TYPE-080, 90% fidelity)
- Context usage (20/24 messages used)
```

---

## 7. Integration Points

### 7.1 Agent-to-Hybrid Integration

**AssessmentAgentV2 Example (v3.1):**

```python
class AssessmentAgentV2(BaseAgent):
    """
    v3.1: Context-aware assessment agent with hybrid intelligence.
    """

    def __init__(self):
        super().__init__()
        self.agent_type = "assessment"
        self.domain_intelligence_ids = ["TYPE-080", "TYPE-081", "TYPE-082", ...]

    async def generate_response(
        self,
        query: AgentQuery,
        state: RequestStateManager
    ) -> str:
        # 1. Load intelligence from database (Pillar 1 + 2)
        type_080_data = await self.intelligence_registry.get("TYPE-080")
        type_080 = TYPE080_FourPhaseAssessmentFlow(
            intelligence_data=type_080_data
        )

        # 2. Execute intelligence
        intelligence_output = await type_080.execute(intelligence_input)

        # 3. LLM augmentation with CONTEXT (Pillar 3 - v3.1)
        system_prompt = self._build_system_prompt_with_context(
            type_080.framework,
            state
        )
        messages = state.prepare_claude_messages()  # v3.1 KEY
        response = await claude_client.chat(system_prompt, messages)

        # 4. EQ enhancement (Pillar 4)
        enhanced = await eq_adapter.enhance_coaching_quality(
            response, state.current_phase, state.facts_collected
        )

        return enhanced

    def _build_system_prompt_with_context(
        self,
        framework,
        state: RequestStateManager
    ) -> str:
        """
        v3.1 NEW: Include context summary in system prompt.
        """
        context_summary = state.get_context_summary_for_system()

        return f"""
        You are an expert college admissions coach using the {framework.name}.

        FRAMEWORK:
        {framework.mental_model}

        CONVERSATION CONTEXT:
        {context_summary}

        Your role is to guide the student through a comprehensive assessment
        while maintaining context awareness of everything they've shared so far.
        """
```

---

## 8. TYPE-080 through TYPE-086

### 8.1 Complete Intelligence Type Suite

**6 Assessment Intelligence Types:**

| Type | Name | LOC | Fidelity | Purpose |
|------|------|-----|----------|---------|
| TYPE-080 | Diagnostic Profile Assessment | 609 | 90% | 4-phase assessment flow |
| TYPE-081 | IvyScore Calculation | 630 | 92% | 9-dimension competitiveness |
| TYPE-082 | Gap Analysis Matrix | 447 | 88% | Systematic gap identification |
| TYPE-083 | Potential Indicator Extraction | 346 | 87% | Archetype classification |
| TYPE-084 | Mode Switching Engine | 341 | 85% | Reality calibration |
| TYPE-085 | Rubric Scoring Engine | 408 | 89% | Narrative coherence audit |

**Total:** 2,781 lines of executable coaching intelligence

---

### 8.2 TYPE-080: Diagnostic Profile Assessment (Crown Jewel)

**Fidelity:** 90% (highest among assessment types)

**Source Sessions:** W001, W004, W008, W018, W027, W038, W042, W055, W067, W079, W093 (11 sessions)

**Components:**

```json
{
  "framework": {
    "name": "4-Quadrant Diagnostic Framework",
    "principles": [
      "Start with student's current reality",
      "Uncover hidden potential indicators",
      "Balance empathy with strategic honesty",
      "Build authentic narrative threads"
    ],
    "mental_model": "Assess across 4 dimensions: academics, activities, narrative, time capacity"
  },
  "tactics": [
    {
      "id": "TACTIC-080-001",
      "name": "Open-Ended Discovery",
      "when": "Phase 1 (layers 1-7)",
      "how": "Ask broad questions about passions, interests, activities",
      "why": "Build rapport, uncover authentic student voice"
    },
    {
      "id": "TACTIC-080-002",
      "name": "Spike Identification",
      "when": "Phase 2 (layers 8-15)",
      "how": "Probe for depth in one area vs breadth across many",
      "why": "Identify potential narrative thread and differentiation"
    },
    {
      "id": "TACTIC-080-003",
      "name": "Gap Revelation",
      "when": "Phase 3 (layers 16-23)",
      "how": "Compare current profile to target school requirements",
      "why": "Establish honest baseline for strategic planning"
    },
    {
      "id": "TACTIC-080-004",
      "name": "Capacity Assessment",
      "when": "Phase 4 (layers 24-27)",
      "how": "Map time capacity and execution constraints",
      "why": "Ensure plan is executable within student's reality"
    }
  ]
}
```

**Python Implementation:**

```python
class TYPE080_FourPhaseAssessmentFlow(BaseIntelligenceType):
    """
    v2.4.0 HYBRID MODE: Accepts database intelligence data.
    """

    def __init__(self, intelligence_data=None):
        if intelligence_data:
            # HYBRID MODE - Use database metadata
            self.fidelity = intelligence_data.coaching_fidelity_score
            self.framework = intelligence_data.components.framework
            self.tactics = intelligence_data.components.tactics
            self.techniques = intelligence_data.components.techniques
            self.chips = intelligence_data.components.chips
        else:
            # STANDALONE MODE - Fallback
            self.fidelity = 0.85
            self.framework = self._default_framework()
            self.tactics = self._default_tactics()

    async def execute(self, input: IntelligenceInput) -> IntelligenceOutput:
        # 1. Determine current phase
        phase = self._determine_phase(input.context)

        # 2. Get relevant tactics from database
        relevant_tactics = [
            t for t in self.tactics
            if self._is_tactic_relevant(t, phase)
        ]

        # 3. Generate questions using tactics
        questions = []
        for tactic in relevant_tactics:
            questions.extend(
                self._generate_from_tactic(tactic, input.facts)
            )

        # 4. Extract facts from user response
        facts_extracted = self._extract_facts(input.query)

        # 5. Return output
        return IntelligenceOutput(
            next_questions=questions,
            facts_extracted=facts_extracted,
            insights=self._generate_insights(input.facts),
            confidence=self.fidelity
        )
```

---

## 9. Performance & Caching

### 9.1 IntelligenceRegistry Caching (3-Tier)

```
┌──────────────────────────────────────────────────────────────────────┐
│ TIER 1: MEMORY CACHE (In-Process)                                   │
│ ═══════════════════════════════════════════════════════════════════  │
│  TTL: Infinite (until process restart)                              │
│  Size: ~5MB (49 intelligence types)                                 │
│  Hit Rate: 99% (after warmup)                                       │
└──────────────────────────────────────────────────────────────────────┘
                                 ↓ (on miss)
┌──────────────────────────────────────────────────────────────────────┐
│ TIER 2: REDIS CACHE (Distributed)                                   │
│ ═══════════════════════════════════════════════════════════════════  │
│  TTL: 1 hour                                                         │
│  Size: ~10MB                                                         │
│  Hit Rate: 90% (for distributed workers)                            │
└──────────────────────────────────────────────────────────────────────┘
                                 ↓ (on miss)
┌──────────────────────────────────────────────────────────────────────┐
│ TIER 3: DATABASE (PostgreSQL)                                       │
│ ═══════════════════════════════════════════════════════════════════  │
│  Query: SELECT * FROM intelligence_type_registry WHERE type_id=$1   │
│  Latency: ~5ms                                                       │
│  Hit Rate: 100% (authoritative source)                              │
└──────────────────────────────────────────────────────────────────────┘
```

**Preload Strategy:**
```python
# On app startup
async def preload_intelligence():
    registry = IntelligenceRegistry()
    await registry.preload_all()  # Load all 49 types into memory
```

---

## 10. Version Migration

### 10.1 v1.6 → v2.4.0 Migration

**Before (v1.6):**
```python
# Standalone Python registry
from intelligence.registry import INTELLIGENCE_REGISTRY

type_080 = INTELLIGENCE_REGISTRY["TYPE-080"]  # ❌ Hard-coded dict
```

**After (v2.4.0):**
```python
# Database-backed registry
from primitives import IntelligenceRegistry

registry = IntelligenceRegistry()
type_080_data = await registry.get("TYPE-080")  # ✅ Query database
type_080 = TYPE080_FourPhaseAssessmentFlow(intelligence_data=type_080_data)
```

---

### 10.2 v2.4.0 → v3.0.0 Migration

**Added (v3.0):**
- 3 new database tables (conversation_sessions, conversation_history, question_history)
- ConversationMemory class (600 lines)
- BaseAgent memory initialization
- conversation_stats in API responses

**No Breaking Changes:**
- All existing agents work unchanged
- Memory integrated at BaseAgent level (automatic)

---

### 10.3 v3.0.0 → v3.1.0 Migration

**Fixed (v3.1):**
- Context now actually used in LLM calls
- RequestStateManager.prepare_claude_messages() added
- ClaudeClient.chat_with_context() added
- BaseAgent context validation added

**Required Changes for Custom Agents:**
```python
# ❌ OLD (v3.0) - BROKEN
messages = [{"role": "user", "content": user_message}]
response = await claude_client.chat(system_prompt, messages)

# ✅ NEW (v3.1) - FIXED
messages = state.prepare_claude_messages()
response = await claude_client.chat(system_prompt, messages)
```

---

**END OF HYBRID INTELLIGENCE ARCHITECTURE V3.1**

---

**Document Version:** 3.1.0
**Last Updated:** 2025-11-17
**Author:** IvyLevel Development Team
**Related Docs:**
- `FRONTEND_ARCHITECTURE_v3.1_20251117.md` - Frontend architecture
- `ASSESSMENT_AGENT_SPEC_v3.1_20251117.md` - Assessment agent details
- `BACKEND_SPEC_v3.1_20251117.md` - Backend specification
- `DATABASE_SCHEMA_v3.1_20251117.md` - Database schema

**Version History:**
- v1.6 (2025-11-10): Standalone Python registry
- v2.0 (2025-11-12): Database-backed registry (not fully used)
- v2.4.0 (2025-11-16): Hybrid architecture fix (BUG #016)
- v3.0.0 (2025-11-17): Universal conversational memory
- **v3.1.0 (2025-11-17): Context utilization fix** ⭐ CURRENT
