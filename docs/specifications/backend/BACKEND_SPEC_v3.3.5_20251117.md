# IvyLevel Backend v3.3.5 - Complete Technical Specification

**Version:** 3.3.5
**Date:** 2025-11-17
**Codename:** Citation Cards Display Fix - Intel Types Now Visible
**Architecture:** Hybrid (Database + Python + LLM + EQ + Memory + Context + Orchestration)
**Total Lines of Code:** ~9,200 lines (core intelligence + primitives + memory + orchestration)

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Version History](#version-history)
3. [File System Structure](#file-system-structure)
4. [Core Modules](#core-modules)
5. [Primitives Layer](#primitives-layer)
6. [Intelligence Layer](#intelligence-layer)
7. [Agent Layer](#agent-layer)
8. [Memory Module](#memory-module)
9. [Services Layer](#services-layer)
10. [API Layer](#api-layer)
11. [Database Schema](#database-schema)
12. [Data Flow](#data-flow)
13. [Configuration Management](#configuration-management)
14. [Testing Infrastructure](#testing-infrastructure)
15. [Performance Metrics](#performance-metrics)
16. [Migration Guide](#migration-guide)

---

## Architecture Overview

### Hybrid Architecture (v3.3.5)

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        DATABASE LAYER (PostgreSQL)                       │
│  ┌────────────────────┐  ┌────────────────────┐  ┌──────────────────┐  │
│  │ intelligence_type_ │  │ Student Tables     │  │ Memory Tables    │  │
│  │ registry (JSONB)   │  │ - students         │  │ - conversation_  │  │
│  │ 49 types loaded    │  │ - vital_facts      │  │   sessions       │  │
│  │                    │  │ - student_facts    │  │ - conversation_  │  │
│  │                    │  │                    │  │   history        │  │
│  │                    │  │ State Tables       │  │ - question_      │  │
│  │                    │  │ - conversation_    │  │   history        │  │
│  │                    │  │   state            │  │                  │  │
│  └──────────┬─────────┘  └────────────────────┘  └──────────────────┘  │
└─────────────┼────────────────────────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      PRIMITIVES LAYER (Foundation)                       │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │ IntelligenceRegistry (v3.3.3 - Returns implementation instances) │   │
│  │ - Queries database for intelligence type metadata                │   │
│  │ - 3-tier caching (memory → Redis → database)                     │   │
│  │ - Gracefully handles invalid fact kinds                          │   │
│  └────────────────────────┬─────────────────────────────────────────┘   │
│  ┌────────────────────────▼─────────────────────────────────────────┐   │
│  │ IntelligenceType (Pydantic model from DB)                        │   │
│  │ - 5-level hierarchy: framework, tactics, techniques, chips       │   │
│  │ - Metadata with .attribute access (not dict['key'])              │   │
│  └────────────────────────┬─────────────────────────────────────────┘   │
│  ┌────────────────────────▼─────────────────────────────────────────┐   │
│  │ BaseAgent (v3.3.3 - Uses registry instances directly)            │   │
│  │ - No double instantiation                                        │   │
│  │ - Dependency injection + memory + context validation             │   │
│  └────────────────────────┬─────────────────────────────────────────┘   │
│  ┌────────────────────────▼─────────────────────────────────────────┐   │
│  │ FactStore, RequestStateManager (v3.3.3 - Graceful validation)   │   │
│  │ - Read-your-writes consistency                                   │   │
│  │ - Context preparation and tracking                               │   │
│  └──────────────────────────────────────────────────────────────────┘   │
└─────────────┼────────────────────────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    INTELLIGENCE LAYER (Executable Logic)                 │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │ Python Intelligence Classes (all use execute() method)           │   │
│  │ - TYPE080_FourPhaseAssessmentFlow (609 lines)                    │   │
│  │ - TYPE081_IvyScoreCalculation (630 lines)                        │   │
│  │ - TYPE082_GapAnalysisMatrix (447 lines)                          │   │
│  │ - TYPE083_PotentialIndicatorExtraction (346 lines)               │   │
│  │ - TYPE084_ModeSwitchingEngine (341 lines)                        │   │
│  │ - TYPE085_RubricScoringEngine (408 lines)                        │   │
│  │                                                                    │   │
│  │ Each class:                                                        │   │
│  │ - Accepts intelligence_data from IntelligenceRegistry            │   │
│  │ - Stores .metadata attribute (dataclass, not dict)               │   │
│  │ - Uses execute() method (universal interface)                    │   │
│  └────────────────────────┬─────────────────────────────────────────┘   │
└─────────────┼────────────────────────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         ORCHESTRATION LAYER (v2.5.0+)                    │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │ Multi-Intelligence Orchestration (v2.5.1 - Fully Integrated)     │   │
│  │ - Conditional execution of TYPE-080 through TYPE-085             │   │
│  │ - Priority-based question selection (P0 > P1 > P2)               │   │
│  │ - Fact threshold gating (10+ facts required)                     │   │
│  │ - Integrated into AssessmentAgentV2.generate_response()          │   │
│  └────────────────────────┬─────────────────────────────────────────┘   │
└─────────────┼────────────────────────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    AGENT LAYER (Business Logic)                          │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │ AssessmentAgentV2 (1,197 lines)                                   │   │
│  │ - 4 Phases, 27 Layers, 104 Fact Kinds                            │   │
│  │ - v3.3.3: Uses registry implementation instances                 │   │
│  │ - v3.3.4: Phase progression with questions                       │   │
│  │ - v3.3.5: Citation cards display fix                             │   │
│  │                                                                    │   │
│  │ 12-Step Request Flow:                                             │   │
│  │ 1. Load state                  7. Build citations (v3.3.5 fix)   │   │
│  │ 2. Check phase progression     8. Generate smart bubbles         │   │
│  │ 3. Fact extraction             9. EQ enhancement                 │   │
│  │ 4. Execute TYPE-080            10. Loop prevention               │   │
│  │ 5. Orchestrate TYPE-081-085    11. Save state                    │   │
│  │ 6. Generate response           12. Return AgentResponse          │   │
│  └────────────────────────┬─────────────────────────────────────────┘   │
│  ┌────────────────────────▼─────────────────────────────────────────┐   │
│  │ Other Agents (GamePlan, Execution, Awards, ECs, Programs, etc.)  │   │
│  └────────────────────────┬─────────────────────────────────────────┘   │
└─────────────┼────────────────────────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      LLM LAYER (Claude Sonnet 3.5)                       │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │ ClaudeClient (utils/claude_client.py)                             │   │
│  │ - Single source of truth for Anthropic API calls                 │   │
│  │ - chat() method (system, messages)                               │   │
│  │ - System prompts from intelligence frameworks                    │   │
│  │ - Context-aware response generation                              │   │
│  │ - Citation metadata in responses                                 │   │
│  └────────────────────────┬─────────────────────────────────────────┘   │
└─────────────┼────────────────────────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    EQ ENHANCEMENT LAYER (v2.3.0)                         │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │ EQEnhancementService                                               │   │
│  │ - 1,961 database utterances from Jenny's coaching                │   │
│  │ - 8.8x response expansion (45 words → 396 words)                 │   │
│  │ - Celebration calibration (11% target)                           │   │
│  │ - Coaching quality metrics and telemetry                         │   │
│  └────────────────────────┬─────────────────────────────────────────┘   │
└─────────────┼────────────────────────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      MEMORY LAYER (v3.0)                                 │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │ ConversationMemory (600 lines)                                    │   │
│  │ - Session memory (current conversation)                          │   │
│  │ - Episodic memory (past conversations)                           │   │
│  │ - Semantic memory (question tracking with SHA-256)               │   │
│  │ - Context window management (sliding 20 messages)                │   │
│  │ - Backward compatible with v2.6.0                                │   │
│  └────────────────────────┬─────────────────────────────────────────┘   │
└─────────────┼────────────────────────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                   CONTEXT UTILIZATION LAYER (v3.1)                       │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │ RequestStateManager Context Features                              │   │
│  │ - prepare_claude_messages() - THE UNIVERSAL METHOD               │   │
│  │ - get_context_summary_for_system()                               │   │
│  │ - Context tracking (context_was_used flag)                       │   │
│  │ - Usage validation and warnings                                  │   │
│  └────────────────────────┬─────────────────────────────────────────┘   │
└─────────────┼────────────────────────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        API LAYER (FastAPI)                               │
│  Routes:                                                                 │
│  - POST /api/agents/v2/chat           (Universal agent chat)            │
│  - POST /api/auth/login                (Authentication + auto-reset)    │
│  - GET  /api/intelligence/trace        (Intelligence execution traces)  │
│  - GET  /api/conversation/{id}/history (v3.0 - Conversation history)    │
│  - GET  /api/conversation/{id}/stats   (v3.0 - Conversation stats)      │
│  - GET  /api/version                   (Platform version info)          │
│  - GET  /health                        (Health check)                   │
│  - WebSocket /ws                       (Real-time updates)              │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Version History

### v3.3.5 (Current) - Citation Cards Display Fix
**Release Date:** 2025-11-17
**Codename:** Citation Cards Display Fix - Intel Types Now Visible

**BUG #022 FIXED:**
- File: `backend/agents/assessment_agent_v2.py` line 418
- Issue: `metadata['fidelity']` attempted dictionary access on `IntelligenceTypeMetadata` dataclass
- Fix: Changed to `fidelity` variable (already extracted at line 380)
- Impact: Citation cards now display 3 intel types correctly

**Features:**
- ✅ Citation cards display intel_types correctly (was returning empty [])
- ✅ Frontend receives 3 intel types: FACT_EXTRACTION, PHASE_PROGRESSION, INTELLIGENT_QUESTIONING
- ✅ All v3.3.4 phase progression features preserved
- ✅ Complete citation structure: intel_types (3), frameworks_applied (3-4), provenance (2)

### v3.3.4 - Phase Progression Questions
**Release Date:** 2025-11-17

**BUG #021 FIXED:**
- Issue: Phases 3 & 4 said "Ready when you are!" instead of asking questions
- Fix: Removed early return after phase transition
- Impact: All phases now ask questions after transition announcement

**Features:**
- ✅ Phase transitions include goal announcement + first question
- ✅ Phases 3 & 4 actively ask questions (was passive "Ready when you are!")
- ✅ Smooth phase progression with contextual questions

### v3.3.3 - Universal Architecture Fixes
**Release Date:** 2025-11-17

**BUG #020 FIXED:**
- Issue: Double instantiation of intelligence types
- Fix: Registry returns implementation instances, agents use them directly
- Impact: Cleaner architecture, correct metadata access

**Infrastructure Consistency Fixes:**
1. **IntelligenceRegistry returns implementation instances**
   - Registry instantiates TYPE080 through TYPE085 classes
   - Agents receive ready-to-use instances (no double instantiation)

2. **Graceful invalid fact handling**
   - Skip invalid fact kinds instead of crashing
   - Log warnings for debugging

3. **Universal execute() method**
   - All intelligence types use execute() (not process())
   - Consistent interface across all types

4. **Citation implementation metadata**
   - Citations use .metadata attribute from implementations
   - Correct dataclass access (attribute not dict)

### v3.3.2 - Semantic Coverage & Login Reset
**Release Date:** 2025-11-17

**BUG #018 FINAL FIX:**
- Semantic coverage requires minimum depth (3 messages + 50 chars)
- Login reset clears conversation_history table
- Hotfix uses facts_count < 10 instead of message count

### v3.2.0 - MVA Optimization
**Release Date:** 2025-11-17

**MVA (Minimum Viable Assessment) Features:**
- 6 MVA facts with priorities and skip thresholds
- User-friendly progress indicators ("3 of 6 questions")
- Escape hatches (skip/defer/redirect)
- Intake form (2-3 minute pre-fill)
- Real-time MVA completion tracking

### v3.1.0 - Universal Context Utilization
**Release Date:** 2025-11-17

**Critical Fix:** 100% context utilization (was 0% in v3.0)

**Problem:** v3.0 loaded conversation context but agents didn't pass it to Claude

**Solution:**
1. `RequestStateManager.prepare_claude_messages()` - THE UNIVERSAL METHOD
2. `ClaudeClient.chat_with_context()` - Helper method
3. `BaseAgent._validate_context_usage()` - Validation and warnings

**Impact:** Students no longer repeat information, conversations feel natural

### v3.0.0 - Universal Conversational Memory
**Release Date:** 2025-11-17

**Major Release:** Three-layer memory architecture

**New Components:**
- ConversationMemory module (604 lines)
- Session memory (current conversation)
- Episodic memory (past conversations)
- Semantic memory (SHA-256 question deduplication)

**New Tables:**
- conversation_sessions
- conversation_history
- Enhanced question_history

### v2.5.2 - Gap Analysis Fix
**BUG #017 FIXED:**
- TYPE-082 returns gap lists instead of counts
- _gap_to_dict() uses correct Gap attributes

### v2.5.1 - Orchestrator Integration
- Orchestrator wired into generate_response()
- Multi-intelligence execution active

### v2.5.0 - Multi-Intelligence Orchestration
- TYPE-080 through TYPE-085 conditional orchestration
- Priority-based question selection (P0 > P1 > P2)

### v2.4.0 - Hybrid Architecture Fix
- Agents use database registry (was using standalone Python)
- Complete hybrid flow: Database + Python + LLM + EQ

### v2.3.0 - EQ Enhancement
- EQEnhancementService with 1,961 utterances
- 8.8x response expansion
- 11% celebration calibration

### v2.1.3 - Question Loop Prevention
- QuestionTracker service
- 70% similarity threshold
- Fallback question generation

### v2.1.2 - Auto-Reset
- Auto-reset on login for new-huda account
- State versioning
- Clean slate testing

### v2.0.0 - Architecture Refactor
- BaseAgent primitive
- Database intelligence registry (49 types)
- 5-level hierarchy
- Pydantic models

### v1.6 - Baseline
- 7 agents with hard-coded intelligence
- Basic fact storage
- No EQ enhancement or memory

---

## File System Structure

```
backend/
├── __init__.py                           # Backend package root
│
├── api/                                  # API LAYER
│   ├── __init__.py
│   ├── main.py                           # FastAPI app (141 lines)
│   ├── dependencies.py                   # Dependency injection
│   └── routes/                           # API endpoints
│       ├── __init__.py
│       ├── agents.py                     # POST /api/agents/v2/chat
│       ├── auth.py                       # POST /api/auth/login (auto-reset)
│       ├── students.py                   # Student data endpoints
│       ├── intelligence_trace.py         # Intelligence traces
│       ├── intake.py                     # v3.2.0 Intake form
│       └── traces.py                     # Debug traces
│
├── agents/                               # AGENT LAYER (7 agents)
│   ├── __init__.py                       # Agent exports
│   ├── assessment_agent_v2.py            # 1,197 lines - Comprehensive assessment
│   ├── gameplan_agent_v2.py              # 93-week strategic roadmap
│   ├── execution_agent_v2.py             # Task execution and tracking
│   ├── awards_agent_v2.py                # Award opportunity recommendations
│   ├── extracurriculars_agent_v2.py      # EC depth and spike analysis
│   ├── programs_agent_v2.py              # Summer program recommendations
│   └── scholarships_agent_v2.py          # Scholarship opportunity matching
│
├── primitives/                           # FOUNDATION LAYER (5 primitives)
│   ├── __init__.py                       # Primitives exports (54 lines)
│   ├── base_agent.py                     # 470 lines - Abstract agent foundation
│   ├── fact_store.py                     # 502 lines - Fact storage and retrieval
│   ├── intelligence_registry.py          # 356 lines - Database-backed registry
│   ├── intelligence_type.py              # 317 lines - Intelligence data model
│   ├── request_state.py                  # 500 lines - Request state + context
│   ├── types.py                          # 210 lines - Common data types
│   └── database.py                       # 130 lines - Database utilities
│
├── intelligence/                         # INTELLIGENCE LAYER
│   ├── __init__.py                       # Intelligence exports
│   ├── intelligence_tracer.py            # Intelligence execution tracing
│   └── types/                            # Python intelligence implementations
│       ├── __init__.py                   # 118 lines - Type exports
│       ├── base_intelligence_type.py     # 400 lines - Abstract base
│       ├── fact_extractor.py             # 162 lines - Fact extraction
│       ├── type_080_assessment_flow.py   # 609 lines - 4-phase assessment
│       ├── type_081_ivyscore_calculation.py  # 630 lines - IvyScore rubric
│       ├── type_082_gap_analysis_matrix.py   # 447 lines - Gap identification
│       ├── type_083_potential_indicator.py   # 346 lines - Archetype classification
│       ├── type_084_mode_switching.py        # 341 lines - Reality calibration
│       └── type_085_rubric_scoring.py        # 408 lines - Narrative coherence
│
├── memory/                               # MEMORY LAYER (v3.0)
│   ├── __init__.py                       # Memory exports
│   └── conversation_memory.py            # 604 lines - Universal memory system
│
├── services/                             # SERVICE LAYER
│   ├── eq/                               # EQ Enhancement (v2.3.0)
│   │   ├── __init__.py                   # EQ service exports
│   │   ├── eq_enhancement_service.py     # Core EQ enhancement logic
│   │   └── agent_adapter.py              # Agent-specific adapters
│   └── question_tracker.py               # Question loop prevention (v2.1.3)
│
├── state/                                # STATE MANAGEMENT
│   ├── __init__.py
│   └── manager.py                        # Conversation state persistence
│
├── core/                                 # CORE CONFIGURATION
│   ├── __init__.py
│   ├── env_config.py                     # Environment variables (single source)
│   └── config.py                         # Application configuration
│
├── config/                               # VERSION CONFIGURATION
│   └── version.py                        # Platform version (v3.3.5)
│
├── database/                             # DATABASE LAYER
│   ├── __init__.py
│   └── session.py                        # Database session management
│
├── models/                               # ORM MODELS
│   ├── __init__.py
│   └── user.py                           # User authentication model
│
├── utils/                                # UTILITIES
│   ├── __init__.py
│   ├── claude_client.py                  # Anthropic Claude API wrapper
│   └── intelligence_tracer.py            # Intelligence execution tracer
│
├── migrations/                           # DATABASE MIGRATIONS
│   ├── 001_add_auth_tables.sql           # User authentication
│   ├── 002_add_state_version.sql         # State versioning
│   ├── 003_create_intelligence_registry.sql  # Intelligence type table
│   ├── 004-014_populate_*.sql            # Intelligence type data (49 types)
│   ├── v2.3.0_eq_enhancement.sql         # EQ enhancement tables
│   ├── 020_create_universal_memory_v3.sql    # v3.0: Memory tables
│   └── 021_fix_question_history_constraint.sql # v3.1: Deduplication fix
│
└── tests/                                # TEST SUITE
    ├── __init__.py
    ├── test_assessment_agent_v2.py       # Assessment agent tests
    ├── test_base_agent.py                # Base agent tests
    ├── test_fact_store.py                # Fact store tests
    ├── test_intelligence_registry.py     # Registry tests
    ├── test_eq_enhancement_service.py    # EQ enhancement tests
    ├── test_conversation_memory.py       # v3.0: Memory tests
    └── test_feature_flags.py             # Feature flag tests
```

---

## Core Modules

### 1. Configuration Management (`config/version.py`)

**Purpose:** Single source of truth for all version information

**v3.3.5 Configuration:**
```python
# Platform Version
PLATFORM_VERSION = "3.3.5"
PLATFORM_CODENAME = "Citation Cards Display Fix - Intel Types Now Visible"
RELEASE_DATE = "2025-11-17"

# Component Versions
AGENT_VERSION = "3.3.5"          # All agents (with citation fix)
EQ_SERVICE_VERSION = "2.3.0"     # EQ Enhancement
PRIMITIVES_VERSION = "3.3.3"     # Registry returns instances
API_VERSION = "3.3.5"            # FastAPI with citation cards
TYPE_080_VERSION = "3.2.0"       # TYPE-080 with MVA

# Feature Versions
FEATURE_VERSIONS = {
    # v3.3.5 Citation Cards Display Fix (BUG #022)
    "citation_cards_intel_types": "3.3.5",
    "citation_cards_visible": "3.3.5",

    # v3.3.4 Phase Progression Questions (BUG #021)
    "phase_progression_with_questions": "3.3.4",
    "phase_transition_announcement": "3.3.4",

    # v3.3.3 Universal Architecture Fixes
    "intelligence_registry_implementation_instances": "3.3.3",
    "graceful_invalid_fact_handling": "3.3.3",
    "execute_method_universal": "3.3.3",

    # v3.2.0 MVA Optimization
    "mva_configuration": "3.2.0",
    "user_friendly_progress": "3.2.0",

    # v3.1.0 Context Features
    "universal_context_utilization": "3.1.0",

    # v3.0.0 Memory Features
    "conversational_memory": "3.0.0",

    # Earlier versions
    "eq_enhancement": "2.3.0",
    "question_loop_prevention": "2.1.3",
    "hybrid_architecture": "2.4.0",
}

def get_version_info() -> dict:
    """Get complete version information"""
    return {
        "platform": PLATFORM_VERSION,
        "agent": AGENT_VERSION,
        "eq_service": EQ_SERVICE_VERSION,
        "primitives": PRIMITIVES_VERSION,
        "api": API_VERSION,
        "codename": PLATFORM_CODENAME,
        "release_date": RELEASE_DATE,
        "features": FEATURE_VERSIONS
    }
```

**API Endpoint:**
```bash
GET /api/version

Response:
{
  "platform": "3.3.5",
  "agent": "3.3.5",
  "codename": "Citation Cards Display Fix - Intel Types Now Visible",
  "release_date": "2025-11-17",
  "features": {
    "citation_cards_intel_types": "3.3.5",
    ...
  }
}
```

---

### 2. Environment Configuration (`core/env_config.py`)

**Purpose:** Single source of truth for environment variables

**Key Variables:**
```python
# Database
DATABASE_URL: str              # PostgreSQL connection string
DB_HOST: str
DB_PORT: int
DB_NAME: str
DB_USER: str
DB_PASSWORD: str

# Anthropic API
ANTHROPIC_API_KEY: str         # Claude API key (required)

# Environment
ENVIRONMENT: str               # development | production

# Logging
LOG_LEVEL: str                 # DEBUG | INFO | WARNING | ERROR

# Feature Flags
ENABLE_EQ_ENHANCEMENT: bool    # Default: True
ENABLE_MEMORY: bool            # Default: True
ENABLE_ORCHESTRATION: bool     # Default: True
```

**Usage Pattern:**
```python
# ✅ CORRECT - Use env_config
from core.env_config import ANTHROPIC_API_KEY, DATABASE_URL

# ❌ WRONG - Direct os.getenv()
import os
api_key = os.getenv("ANTHROPIC_API_KEY")
```

**Files:**
- Backend: `backend/.env` ONLY
- Frontend: `frontend/.env.local` ONLY
- Never: `.env` in root, `.env.dev`, `.env.production`

---

## Primitives Layer

### 1. BaseAgent (`primitives/base_agent.py` - 470 lines)

**Purpose:** Abstract foundation for all v2.0+ agents

**Architecture:**
```python
class BaseAgent(ABC):
    """
    Abstract base class for all agents

    Enforces:
    - Fact-first architecture
    - Universal intelligence types (7)
    - Standardized query handling
    - Zero hallucination by design
    - v3.0: Universal conversation memory
    """

    # Universal Intelligence Types (all agents inherit)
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
        self.agent_id = agent_id
        self.agent_name = agent_name
        self.fact_store = None        # Injected
        self.intelligence_registry = None  # Injected
        self.memory = None            # v3.0: Per-request memory

    # Abstract methods (must implement)
    @abstractmethod
    def get_required_facts(self) -> List[FactCategory]:
        """Return required fact categories"""
        pass

    @abstractmethod
    def get_domain_intelligence_ids(self) -> List[str]:
        """Return domain-specific intelligence type IDs"""
        pass

    @abstractmethod
    async def generate_response(
        self,
        query: AgentQuery,
        state: RequestStateManager
    ) -> str:
        """Generate response based on facts and intelligence"""
        pass

    # Provided methods
    def set_dependencies(self, fact_store, intelligence_registry):
        """Inject dependencies (called by agent factory)"""
        self.fact_store = fact_store
        self.intelligence_registry = intelligence_registry

    async def handle_query(self, query: AgentQuery) -> AgentResponse:
        """
        Main entry point for query handling

        Flow:
        1. Initialize memory (v3.0)
        2. Load state from database
        3. Load conversation context
        4. Load facts
        5. Generate response (call subclass)
        6. Validate context usage (v3.1)
        7. Save state
        8. Return response
        """
        # v3.0: Initialize memory
        from memory.conversation_memory import ConversationMemory
        self.memory = ConversationMemory(
            student_id=query.student_id,
            agent_type=self.agent_id
        )
        await self.memory.initialize()

        # Load state
        state = RequestStateManager()
        await state.load_state(query.student_id)

        # v3.0: Load conversation context
        state.conversation_context = self.memory.get_conversation_context(
            max_messages=20
        )

        # Load facts
        facts = await self._load_facts(query.student_id)

        # Generate response (subclass implements)
        response = await self.generate_response(query, state)

        # v3.1: Validate context usage
        context_stats = await self._validate_context_usage(state, response)

        # Save state
        await state.save_state()

        # v3.0: Record in memory
        await self.memory.add_message("user", query.message)
        await self.memory.add_message("assistant", response)

        return AgentResponse(
            response=response,
            agent_type=self.agent_id,
            student_id=query.student_id,
            metadata={
                "context_usage": context_stats,
                # ... other metadata
            }
        )

    async def _validate_context_usage(
        self,
        state: RequestStateManager,
        response: str
    ) -> Dict[str, Any]:
        """
        v3.1: Validate conversation context was properly utilized

        Logs warning if context available but not used
        """
        if state.conversation_context and not state.context_was_used:
            logger.warning(
                f"[CONTEXT v3.1] ⚠️  WARNING: Context available but NOT used\n"
                f"  Available messages: {len(state.conversation_context)}\n"
                f"  Agent: {self.agent_name}\n"
                f"  Student: {state.student_id}"
            )

        return {
            'context_available': len(state.conversation_context),
            'used': state.context_usage_stats['used'],
            'method': state.context_usage_stats['method'],
            'warning': not state.context_was_used and len(state.conversation_context) > 0
        }
```

**Key Features:**
- ✅ Enforces fact-first (agents can't skip loading facts)
- ✅ Automatic universal intelligence inheritance
- ✅ Dependency injection (testable)
- ✅ v3.0: Universal memory integration
- ✅ v3.1: Context utilization validation

---

### 2. IntelligenceRegistry (`primitives/intelligence_registry.py` - 356 lines)

**Purpose:** Database-backed registry for all 49 intelligence types

**v3.3.3 Enhancement:** Returns implementation instances (not just data)

**Architecture:**
```python
class IntelligenceRegistry:
    """
    Database-backed registry for intelligence types

    v3.3.3: Returns implementation instances
    - Queries intelligence_type_registry table
    - Instantiates Python classes (TYPE080, TYPE081, etc.)
    - Returns ready-to-use intelligence instances
    - 3-tier caching (memory → Redis → database)
    """

    def __init__(self):
        self._cache = {}  # Memory cache
        self._redis = None  # Redis cache (optional)

    async def get(self, type_id: str) -> BaseIntelligenceType:
        """
        Get intelligence type implementation instance

        v3.3.3: Returns instantiated class, not data model

        Args:
            type_id: Intelligence type ID (e.g., "TYPE-080")

        Returns:
            Instantiated intelligence type class (ready to execute)

        Example:
            type_080 = await registry.get("TYPE-080")
            output = await type_080.execute(input_data)
        """
        # Check memory cache
        if type_id in self._cache:
            return self._cache[type_id]

        # Check Redis cache
        if self._redis:
            cached = await self._redis.get(f"intel:{type_id}")
            if cached:
                return self._deserialize(cached)

        # Query database
        query = """
            SELECT *
            FROM intelligence_type_registry
            WHERE type_id = $1 AND active = true
        """
        row = await execute_query(query, type_id)

        if not row:
            raise ValueError(f"Intelligence type {type_id} not found")

        # Parse into IntelligenceType data model
        intelligence_data = IntelligenceType(**dict(row))

        # v3.3.3: Instantiate Python class
        implementation = self._instantiate_implementation(
            type_id,
            intelligence_data
        )

        # Cache and return
        self._cache[type_id] = implementation
        return implementation

    def _instantiate_implementation(
        self,
        type_id: str,
        intelligence_data: IntelligenceType
    ) -> BaseIntelligenceType:
        """
        v3.3.3: Instantiate Python intelligence class

        Maps type_id to implementation class and instantiates it
        """
        from intelligence.types import (
            TYPE080_FourPhaseAssessmentFlow,
            TYPE081_IvyScoreCalculation,
            TYPE082_GapAnalysisMatrix,
            TYPE083_PotentialIndicatorExtraction,
            TYPE084_ModeSwitchingEngine,
            TYPE085_RubricScoringEngine,
        )

        CLASS_MAPPING = {
            "TYPE-080": TYPE080_FourPhaseAssessmentFlow,
            "TYPE-081": TYPE081_IvyScoreCalculation,
            "TYPE-082": TYPE082_GapAnalysisMatrix,
            "TYPE-083": TYPE083_PotentialIndicatorExtraction,
            "TYPE-084": TYPE084_ModeSwitchingEngine,
            "TYPE-085": TYPE085_RubricScoringEngine,
        }

        implementation_class = CLASS_MAPPING.get(type_id)
        if not implementation_class:
            raise ValueError(f"No implementation for {type_id}")

        # Instantiate with database metadata
        return implementation_class(intelligence_data=intelligence_data)

    async def get_by_domain(self, domain: str) -> List[BaseIntelligenceType]:
        """Get all intelligence types for a domain"""
        query = """
            SELECT *
            FROM intelligence_type_registry
            WHERE domain = $1 AND active = true
        """
        rows = await execute_query(query, domain)

        return [
            self._instantiate_implementation(row['type_id'], IntelligenceType(**dict(row)))
            for row in rows
        ]

    async def preload_all(self):
        """Preload all intelligence types into cache (startup optimization)"""
        query = """
            SELECT *
            FROM intelligence_type_registry
            WHERE active = true
        """
        rows = await execute_query(query)

        for row in rows:
            type_id = row['type_id']
            intelligence_data = IntelligenceType(**dict(row))
            implementation = self._instantiate_implementation(type_id, intelligence_data)
            self._cache[type_id] = implementation

        logger.info(f"[REGISTRY] Preloaded {len(self._cache)} intelligence types")

    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        return {
            "cached_types": len(self._cache),
            "type_ids": list(self._cache.keys())
        }
```

**Key Features:**
- ✅ v3.3.3: Returns implementation instances (not data models)
- ✅ No double instantiation (agents use instances directly)
- ✅ 3-tier caching (memory → Redis → database)
- ✅ Preload optimization
- ✅ Domain filtering

---

### 3. RequestStateManager (`primitives/request_state.py` - 500 lines)

**Purpose:** Manage conversation state with guaranteed database persistence

**v3.1 Enhancement:** Context utilization tracking

**Architecture:**
```python
class RequestStateManager:
    """
    Manage conversation state with database persistence

    Key Features:
    - State transaction pattern (atomic commit)
    - Conversation history tracking
    - Question history normalization
    - Debug trace storage
    - v3.0: Conversation context management
    - v3.1: Context utilization tracking
    """

    def __init__(self):
        self.student_id = None
        self.agent_type = None
        self.current_phase = 1
        self.current_layer = 1
        self.facts_collected = 0
        self.conversation_history = []
        self.question_history = []
        self.debug_traces = []

        # v3.0: Conversation context
        self.conversation_context = []  # Loaded from memory

        # v3.1: Context utilization tracking
        self.context_was_used = False
        self.context_usage_stats = {
            'available': 0,
            'used': 0,
            'method': None
        }

    async def load_state(self, student_id: str):
        """Load state from database"""
        query = """
            SELECT *
            FROM conversation_state
            WHERE student_id = $1
        """
        row = await execute_query(query, student_id)

        if row:
            self.student_id = row['student_id']
            self.agent_type = row['agent_type']
            self.current_phase = row['current_phase']
            self.current_layer = row['current_layer']
            self.facts_collected = row['facts_collected']
            self.conversation_history = row['conversation_history'] or []
        else:
            self.student_id = student_id

    def prepare_claude_messages(
        self,
        user_message: str,
        include_context: bool = True
    ) -> List[Dict[str, str]]:
        """
        v3.1: THE UNIVERSAL METHOD for preparing messages

        All agents MUST use this method to ensure context utilization

        Args:
            user_message: Current user message
            include_context: Whether to include conversation history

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
                f"[CONTEXT v3.1] ✅ Prepared {len(self.conversation_context)} "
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

        Alternative approach: append to system prompt instead of messages

        Returns:
            String to append to system prompt with conversation context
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

    async def add_message(self, role: str, content: str):
        """Add message to conversation history"""
        self.conversation_history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })

    async def add_question(self, question: str, phase: int, layer: int):
        """Add question to question history (normalized)"""
        normalized = self._normalize_question(question)
        q_hash = hashlib.sha256(normalized.encode()).hexdigest()

        self.question_history.append({
            "question": question,
            "normalized": normalized,
            "hash": q_hash,
            "phase": phase,
            "layer": layer,
            "timestamp": datetime.now().isoformat()
        })

    async def increment_facts(self, count: int):
        """Increment facts collected counter"""
        self.facts_collected += count

    async def add_debug_trace(self, category: str, message: str):
        """Add debug trace"""
        self.debug_traces.append({
            "category": category,
            "message": message,
            "timestamp": datetime.now().isoformat()
        })

    async def save_state(self):
        """Save state to database (called automatically on commit)"""
        query = """
            INSERT INTO conversation_state (
                student_id, agent_type, current_phase, current_layer,
                facts_collected, conversation_history, updated_at
            ) VALUES ($1, $2, $3, $4, $5, $6, NOW())
            ON CONFLICT (student_id)
            DO UPDATE SET
                agent_type = $2,
                current_phase = $3,
                current_layer = $4,
                facts_collected = $5,
                conversation_history = $6,
                updated_at = NOW()
        """
        await execute_update(
            query,
            self.student_id,
            self.agent_type,
            self.current_phase,
            self.current_layer,
            self.facts_collected,
            json.dumps(self.conversation_history)
        )

    def _normalize_question(self, question: str) -> str:
        """Normalize question for similarity comparison"""
        normalized = question.lower().strip()
        normalized = ''.join(c for c in normalized if c.isalnum() or c.isspace())
        return ' '.join(normalized.split())
```

**State Transaction Pattern:**
```python
# Automatic commit on context exit
async with state_transaction(student_id) as state:
    state.add_message("user", user_message)
    state.add_message("assistant", response)
    state.increment_facts(3)
    # Automatically commits on exit
```

**Key Features:**
- ✅ v3.1: prepare_claude_messages() - THE UNIVERSAL METHOD
- ✅ Context utilization tracking
- ✅ Atomic state transactions
- ✅ Question normalization and hashing
- ✅ Debug trace categories (10 types)

---

## Intelligence Layer

### BaseIntelligenceType (`intelligence/types/base_intelligence_type.py` - 400 lines)

**Purpose:** Abstract base for all Python intelligence implementations

**v3.3.3:** All types use execute() method (universal interface)

```python
class BaseIntelligenceType(ABC):
    """
    Abstract base class for all intelligence type implementations

    v3.3.3: Universal execute() method interface
    """

    def __init__(self, metadata: IntelligenceTypeMetadata):
        """
        Initialize with metadata

        Args:
            metadata: IntelligenceTypeMetadata dataclass (not dict!)
        """
        self.metadata = metadata
        self.type_id = metadata.type_id
        self.name = metadata.name

    @abstractmethod
    async def execute(self, input: IntelligenceInput) -> IntelligenceOutput:
        """
        Execute intelligence logic

        v3.3.3: All types use this method (not process())
        """
        pass

    def validate_input(self, input: IntelligenceInput) -> bool:
        """Validate input data"""
        pass

    def get_required_facts(self) -> List[str]:
        """Return required fact kinds"""
        pass
```

**Input/Output Data Classes:**
```python
@dataclass
class IntelligenceInput:
    student_id: str
    query: str
    facts: Dict[str, Any]
    context: Dict[str, Any]

@dataclass
class IntelligenceOutput:
    response: Optional[str]
    facts_extracted: List[ExtractedFact]
    confidence: float
    next_questions: List[AdaptiveQuestion]
    insights: List[str]
    recommendations: List[str]
    metadata: Dict[str, Any]
```

---

### TYPE-080: Four-Phase Assessment Flow (609 lines)

**Purpose:** Orchestrate comprehensive 4-phase student assessment

**v3.3.3 Enhancement:** Uses .metadata attribute (dataclass access)

```python
class TYPE080_FourPhaseAssessmentFlow(BaseIntelligenceType):
    """
    Four-Phase Assessment Flow Intelligence

    Fidelity: 90% (from W001-W008 coaching sessions)
    """

    def __init__(self, intelligence_data=None):
        """
        Initialize with optional database intelligence data

        v3.3.3: Stores metadata as dataclass (use .attribute not ['key'])

        Args:
            intelligence_data: IntelligenceType from database (hybrid mode)
        """
        if intelligence_data:
            # HYBRID MODE - Use database metadata
            metadata = IntelligenceTypeMetadata(
                type_id=intelligence_data.type_id,
                name=intelligence_data.name,
                description=intelligence_data.description,
                category=IntelligenceCategory.ASSESSMENT,
                fidelity=intelligence_data.coaching_fidelity_score,  # ← dataclass attribute
                version=intelligence_data.version,
                source_sessions=intelligence_data.source_data
            )
            # Store database components
            self._db_framework = intelligence_data.components.framework
            self._db_tactics = intelligence_data.components.tactics
        else:
            # STANDALONE MODE - Hard-coded metadata
            metadata = IntelligenceTypeMetadata(
                type_id="TYPE-080",
                name="Four-Phase Assessment Flow",
                fidelity=0.90,
                ...
            )

        super().__init__(metadata)

    async def execute(self, input: IntelligenceInput) -> IntelligenceOutput:
        """
        v3.3.3: Execute method (not process())

        Returns adaptive questions based on current phase
        """
        # Determine current phase based on facts collected
        current_phase = self._determine_phase(input.facts)

        # Generate phase-appropriate questions
        questions = self._generate_phase_questions(current_phase, input.facts)

        # Return intelligence output
        return IntelligenceOutput(
            response=None,
            facts_extracted=[],
            confidence=self.metadata.fidelity,  # ← v3.3.3: .fidelity not ['fidelity']
            next_questions=questions,
            insights=[],
            recommendations=[],
            metadata={
                "current_phase": current_phase,
                "fidelity_score": self.metadata.fidelity,  # ← Correct access
                "source_sessions": self.metadata.source_sessions
            }
        )
```

**4-Phase Assessment:**
```python
class AssessmentPhase(Enum):
    DISCOVERY = "discovery"    # Who are you? (identity, passions)
    NARRATIVE = "narrative"    # What's your story? (unique experiences)
    STRATEGY = "strategy"      # What's the plan? (targets, gaps)
    TIME = "time"              # How will you execute? (capacity, priorities)
```

---

## Agent Layer

### AssessmentAgentV2 (`agents/assessment_agent_v2.py` - 1,197 lines)

**Purpose:** Conduct comprehensive 48-question assessment

**v3.3.5 Fix:** Citation cards display intel_types correctly

**Architecture:**
- Extends BaseAgent
- 4 Phases (Introduction, Core, Deep Dive, Synthesis)
- 27 Layers (progressive intelligence levels)
- 104 Fact Kinds (comprehensive coverage)
- 6 Intelligence Types (TYPE-080 through TYPE-085)

**12-Step Request Flow:**

```python
async def handle_query(self, query: AgentQuery) -> AgentResponse:
    """
    12-Step Request Flow (v3.3.5)

    1. Load state
    2. Check phase progression (v3.3.4 - with questions)
    3. Fact extraction
    4. Execute TYPE-080
    5. Orchestrate TYPE-081-085 (v2.5.0)
    6. Generate response
    7. Build citations (v3.3.5 FIX)
    8. Generate smart bubbles (v3.3.0)
    9. EQ enhancement (v2.3.0)
    10. Loop prevention (v2.1.3)
    11. Save state
    12. Return AgentResponse
    """

    # Step 1: Load state
    state = RequestStateManager()
    await state.load_state(query.student_id)

    # Step 2: Check phase progression (v3.3.4)
    phase_just_transitioned = False
    if any(keyword in query.message.lower() for keyword in ["next", "continue", "ready"]):
        if state.facts_collected >= 10:
            state.current_phase = min(state.current_phase + 1, 4)
            state.current_layer = self.PHASES[state.current_phase]['layers'][0]
            phase_just_transitioned = True
            # ✅ v3.3.4: Don't return early - continue to generate question

    # Step 3: Fact extraction
    extracted_facts = await self._extract_facts(query.message, state)
    await self._save_facts(query.student_id, extracted_facts)
    state.increment_facts(len(extracted_facts))

    # Step 4: Execute TYPE-080
    type_080_instance = await self.intelligence_registry.get("TYPE-080")
    output_080 = await type_080_instance.execute(intelligence_input)

    # Step 5: Orchestrate TYPE-081-085 (v2.5.0)
    orchestration_result = await self._orchestrate_intelligence_types(
        query, state, extracted_facts
    )

    # Step 6: Generate response
    response = await self._generate_next_question(query, state)

    # Step 7: Build citations (v3.3.5 FIX)
    citations = self._build_citations(
        state,
        orchestration_result,
        extracted_facts
    )

    # Step 8: Generate smart bubbles (v3.3.0)
    suggested_responses = self._generate_smart_bubbles(state)

    # Step 9: EQ enhancement (v2.3.0)
    enhanced_response = await self.eq_service.enhance(response, ...)

    # Step 10: Loop prevention (v2.1.3)
    if self.question_tracker.is_question_asked(response):
        response = self._get_fallback_question(state)
    else:
        self.question_tracker.add_question(response, state.current_phase, state.current_layer)

    # Step 11: Save state
    await state.add_message("user", query.message)
    await state.add_message("assistant", enhanced_response)
    await state.save_state()

    # Step 12: Return AgentResponse
    return AgentResponse(
        response=enhanced_response,
        agent_type="assessment",
        student_id=query.student_id,
        phase=str(state.current_phase),
        metadata={
            "facts_collected": state.facts_collected,
            "current_layer": state.current_layer,
            "intelligence_types_used": ["TYPE-080"],
            "suggested_responses": suggested_responses,
            "citations": citations  # ← v3.3.5: Now includes intel_types correctly
        }
    )
```

**v3.3.5 Citation Fix:**

```python
def _build_citations(
    self,
    state: RequestStateManager,
    orchestration_result: Dict[str, Any],
    extracted_facts: List[ExtractedFact]
) -> Dict[str, Any]:
    """
    Build citations structure for frontend

    v3.3.5 FIX: Use fidelity variable, not metadata['fidelity']
    """
    try:
        citations = {
            "intel_types": [],
            "frameworks_applied": [],
            "provenance": []
        }

        # Build intel_types (v3.3.5 FIX)
        intel_types = self._build_intel_types(state, orchestration_result)
        citations["intel_types"] = intel_types

        # Build frameworks_applied
        citations["frameworks_applied"] = self._build_frameworks(state)

        # Build provenance
        citations["provenance"] = self._build_provenance()

        return citations

    except Exception as e:
        logger.error(f"[CITATIONS] Error building citations: {e}", exc_info=True)
        return {"intel_types": [], "frameworks_applied": [], "provenance": []}

def _build_intel_types(
    self,
    state: RequestStateManager,
    orchestration_result: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """
    v3.3.5 FIX: Build intel_types array correctly

    BUG #022: Line 418 was using metadata['fidelity'] (dict access)
    FIX: Use fidelity variable (already extracted at line 380)
    """
    intel_types = []

    # TYPE-080: FACT_EXTRACTION
    if self.type_080_instance:
        metadata = self.type_080_instance.metadata  # Line 375: IntelligenceTypeMetadata dataclass

        # Line 380: Extract attributes from dataclass
        fidelity = metadata.fidelity  # ← Correct: dataclass attribute
        source_sessions = metadata.source_sessions

        intel_types.append({
            "type": "FACT_EXTRACTION",
            "description": "Extracted facts from student responses",
            "result": f"Extracted {len(state.conversation_history)} conversation turns",
            "source_code": "intelligence/types/fact_extractor.py",
            "source_line": "45-89",
            "details": {
                "facts_extracted": state.facts_collected,
                "conversation_turns": len(state.conversation_history)
            },
            "runtime_values": {
                "current_phase": state.current_phase,
                "facts_available": state.facts_collected,
                "database_loaded": True,
                "fidelity_score": fidelity  # ← Line 418 v3.3.5 FIX: Use variable, not metadata['fidelity']
            }
        })

    # TYPE-080: PHASE_PROGRESSION
    intel_types.append({
        "type": "PHASE_PROGRESSION",
        "description": "4-phase assessment flow orchestration",
        "result": f"Currently in Phase {state.current_phase}",
        ...
    })

    # TYPE-080: INTELLIGENT_QUESTIONING
    intel_types.append({
        "type": "INTELLIGENT_QUESTIONING",
        "description": "Adaptive question generation",
        "result": "Generated contextual next question",
        ...
    })

    return intel_types  # ← v3.3.5: Returns 3 types (was returning [])
```

**Before v3.3.5 (BUG #022):**
```python
# Line 418 (BROKEN):
"fidelity_score": metadata['fidelity']  # ❌ TypeError: dict access on dataclass
```

**After v3.3.5 (FIXED):**
```python
# Line 418 (FIXED):
"fidelity_score": fidelity  # ✅ Use variable extracted at line 380
```

**Phase Gate System:**
```python
PHASES = {
    1: {
        'name': 'Introduction',
        'layers': [1, 2, 3, 4, 5, 6, 7],
        'min_facts': 10,
        'goal': 'Build rapport and understand student identity'
    },
    2: {
        'name': 'Core Assessment',
        'layers': [8, 9, 10, 11, 12, 13, 14, 15],
        'min_facts': 40,
        'goal': 'Deep dive into academics, ECs, and narrative'
    },
    3: {
        'name': 'Deep Dive',
        'layers': [16, 17, 18, 19, 20, 21, 22, 23],
        'min_facts': 65,
        'goal': 'Uncover positioning, gaps, and strategic opportunities'
    },
    4: {
        'name': 'Synthesis',
        'layers': [24, 25, 26, 27],
        'min_facts': 75,
        'goal': 'Create comprehensive profile and action plan'
    }
}
```

---

## Memory Module (v3.0)

### ConversationMemory (`memory/conversation_memory.py` - 604 lines)

**Purpose:** Universal conversation memory system for all agents

**Three-Layer Architecture:**

```
┌─────────────────────────────────────────────────────────┐
│                  SESSION MEMORY                          │
│  Current conversation state                              │
│  - Messages in active conversation                       │
│  - Phase/layer progress                                  │
│  - Real-time context window (sliding 20 messages)       │
└────────────────────┬─────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│                 EPISODIC MEMORY                          │
│  Past conversation summaries                             │
│  - Completed session summaries                           │
│  - Key outcomes per session                              │
│  - Cross-session learning                                │
└────────────────────┬─────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│                SEMANTIC MEMORY                           │
│  Question tracking and deduplication                     │
│  - SHA-256 hashing for exact duplicates                  │
│  - Normalized text for semantic similarity               │
│  - Question history across all conversations             │
└─────────────────────────────────────────────────────────┘
```

**Core Classes:**

```python
@dataclass
class Message:
    """Single message in conversation"""
    role: str  # user, assistant, system
    content: str
    metadata: Dict[str, Any] = None
    timestamp: datetime = None
    message_id: str = None

    def to_dict(self) -> Dict[str, str]:
        """Convert to dictionary for LLM context"""
        return {"role": self.role, "content": self.content}

@dataclass
class ConversationSession:
    """Conversation session metadata"""
    conversation_id: str
    student_id: str
    agent_type: str
    status: str = 'active'  # active | paused | completed
    phase: int = 1
    layer: int = 1
    started_at: datetime = None
    last_message_at: datetime = None

class ConversationMemory:
    """
    Universal conversation memory manager

    Handles:
    1. Session memory (current conversation)
    2. Episodic memory (past conversations)
    3. Question tracking (SHA-256 deduplication)
    4. Context window management

    Backward Compatible: YES (optional enhancement over v2.6.0)
    """

    def __init__(self, student_id: str, agent_type: str):
        self.student_id = student_id
        self.agent_type = agent_type
        self.conversation_id = None
        self.session = None
        self.messages: List[Message] = []
        self.question_tracker = QuestionMemory(student_id)
        self.initialized = False

    async def initialize(self):
        """Initialize memory system (load or create session)"""
        await self._load_or_create_session()
        if self.conversation_id:
            await self._load_conversation_history()
        await self.question_tracker.initialize()
        self.initialized = True

    async def add_message(
        self,
        role: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Message:
        """
        Add message to conversation history

        Persists to database and tracks questions
        """
        message = Message(
            role=role,
            content=content,
            metadata=metadata or {},
            timestamp=datetime.now()
        )

        self.messages.append(message)
        await self._persist_message(message)

        # Track if it's a question
        if role == 'assistant' and '?' in content:
            await self.question_tracker.track_question(
                conversation_id=self.conversation_id,
                question=content,
                metadata=metadata or {}
            )

        return message

    def get_conversation_context(
        self,
        max_messages: int = 20,
        include_system: bool = False
    ) -> List[Dict[str, str]]:
        """
        Get conversation context for LLM

        Args:
            max_messages: Sliding window size
            include_system: Include system messages

        Returns:
            List of message dicts [{role, content}, ...]
        """
        if not self.initialized or not self.messages:
            return []

        context = []
        start_idx = max(0, len(self.messages) - max_messages)

        for msg in self.messages[start_idx:]:
            if msg.role == 'system' and not include_system:
                continue
            context.append(msg.to_dict())

        return context

    async def get_episodic_context(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get summaries from previous conversations (episodic memory)"""
        query = """
            SELECT conversation_id, session_summary, key_outcomes,
                   phase, layer, started_at, completed_at
            FROM conversation_sessions
            WHERE student_id = $1
                AND agent_type = $2
                AND status = 'completed'
                AND session_summary IS NOT NULL
            ORDER BY completed_at DESC
            LIMIT $3
        """
        sessions = await execute_query(query, self.student_id, self.agent_type, limit)
        return [dict(s) for s in sessions]
```

**Question Deduplication (SHA-256):**

```python
class QuestionMemory:
    """
    Tracks questions to prevent loops using SHA-256 hashing
    """

    async def track_question(
        self,
        conversation_id: str,
        question: str,
        metadata: Dict[str, Any] = None
    ) -> bool:
        """
        Track a question that was asked

        Returns True if tracked, False if duplicate
        """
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

        # Persist to database
        await self._persist_question(conversation_id, question, normalized, q_hash, metadata or {})
        return True

    def _normalize(self, text: str) -> str:
        """Normalize text for comparison"""
        normalized = text.lower().strip()
        normalized = ''.join(c for c in normalized if c.isalnum() or c.isspace())
        return ' '.join(normalized.split())

    def _hash_text(self, text: str) -> str:
        """Generate SHA-256 hash of text"""
        return hashlib.sha256(text.encode('utf-8')).hexdigest()
```

---

## Services Layer

### 1. EQ Enhancement Service (`services/eq/eq_enhancement_service.py`)

**Purpose:** Real-time coaching quality enhancement (v2.3.0)

**Architecture:**
```python
class EQEnhancementService:
    """
    Real-time coaching quality enhancement

    Features:
    - 1,961 database utterances from Jenny's coaching
    - 8.8x response expansion (45 words → 396 words)
    - 11% celebration calibration
    - Intelligence type categorization
    """

    def __init__(self):
        self.db_utterances = self._load_utterances()  # 1,961 utterances
        self.celebration_target = 0.11                 # 11% celebration rate

    async def enhance(
        self,
        message: str,
        intelligence_type: str,
        context: Dict
    ) -> EnhancedMessage:
        """
        Enhance message with coaching quality

        Args:
            message: Original agent response
            intelligence_type: TYPE-080, TYPE-081, etc.
            context: Student context and conversation state

        Returns:
            Enhanced message with telemetry
        """
        # 1. Load relevant utterances by intelligence type
        relevant_utterances = self._select_utterances(intelligence_type)

        # 2. Calculate celebration need
        current_rate = await self._get_celebration_rate(context['student_id'])
        needs_celebration = current_rate < self.celebration_target

        # 3. Generate enhanced message
        enhanced = await self._generate_enhanced_message(
            message,
            relevant_utterances,
            needs_celebration
        )

        # 4. Track telemetry
        await self._track_enhancement(
            student_id=context['student_id'],
            original_length=len(message),
            enhanced_length=len(enhanced),
            is_celebration=needs_celebration
        )

        return EnhancedMessage(
            content=enhanced,
            expansion_ratio=len(enhanced) / len(message),
            is_celebration=needs_celebration
        )
```

**Database Tables:**
```sql
-- EQ Enhancement Telemetry
CREATE TABLE eq_enhancement_telemetry (
    id SERIAL PRIMARY KEY,
    student_id TEXT,
    agent_type TEXT,
    original_length INT,
    enhanced_length INT,
    expansion_ratio FLOAT,
    is_celebration BOOLEAN,
    utterance_category TEXT,
    created_at TIMESTAMPTZ
);

-- EQ Calibration Stats
CREATE TABLE eq_calibration_stats (
    student_id TEXT PRIMARY KEY,
    total_messages INT,
    celebration_count INT,
    current_rate FLOAT,
    target_rate FLOAT,
    updated_at TIMESTAMPTZ
);
```

---

### 2. Question Tracker (`services/question_tracker.py`)

**Purpose:** Prevent question loops (v2.1.3)

**Features:**
- 70% similarity threshold
- Normalized question storage
- Fallback question generation

```python
class QuestionTracker:
    """
    Track asked questions to prevent loops

    Uses SequenceMatcher for 70% similarity threshold
    """

    def __init__(self, student_id: str):
        self.student_id = student_id
        self.asked_questions = []

    def is_question_asked(self, question: str) -> bool:
        """Check if question was already asked (70% similarity)"""
        normalized = self._normalize(question)

        for asked in self.asked_questions:
            similarity = SequenceMatcher(None, normalized, asked['normalized']).ratio()
            if similarity >= 0.70:
                return True

        return False

    def add_question(self, question: str, phase: int, layer: int):
        """Add question to history"""
        self.asked_questions.append({
            'text': question,
            'normalized': self._normalize(question),
            'phase': phase,
            'layer': layer,
            'asked_at': datetime.now()
        })
```

---

## API Layer

### Main Application (`api/main.py` - 141 lines)

**FastAPI Application:**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config.version import get_platform_title, PLATFORM_VERSION, get_version_info

app = FastAPI(title=get_platform_title(), version=PLATFORM_VERSION)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": f"IvyLevel Multi-Agent Platform v{PLATFORM_VERSION}"}

@app.get("/health")
async def health():
    return {"status": "healthy", "version": PLATFORM_VERSION}

@app.get("/api/version")
async def get_version():
    """Get complete version information for all platform components"""
    return get_version_info()

# Include routers
from api.routes import students, auth, intelligence_trace, traces
from api.routes.agents import router as agents_v2_router
from api.routes.intake import router as intake_router

app.include_router(students.router)
app.include_router(auth.router)
app.include_router(traces.router)
app.include_router(intelligence_trace.router)
app.include_router(agents_v2_router)      # v2.0: Universal agent API
app.include_router(intake_router)         # v3.2.0: Intake form
```

---

### Routes

#### POST /api/agents/v2/chat (`api/routes/agents.py`)

**Purpose:** Universal chat endpoint for all 7 agents

**Request:**
```json
{
  "agent_type": "assessment",
  "student_id": "new-huda",
  "student_name": "Huda",
  "message": "I'm interested in computer science and game development"
}
```

**Response (v3.3.5):**
```json
{
  "response": "That's wonderful! Computer science and game development are...",
  "agent_type": "assessment",
  "student_id": "new-huda",
  "phase": "1",
  "metadata": {
    "facts_collected": 15,
    "current_layer": 8,
    "intelligence_types_used": ["TYPE-080"],
    "suggested_responses": [
      "I love creating games and interactive experiences",
      "I'm interested in AI and machine learning",
      "I want to combine CS with other interests"
    ],
    "citations": {
      "intel_types": [
        {
          "type": "FACT_EXTRACTION",
          "description": "Extracted facts from student responses",
          "result": "Extracted 15 facts",
          "source_code": "intelligence/types/fact_extractor.py",
          "source_line": "45-89",
          "details": {
            "facts_extracted": 15
          },
          "runtime_values": {
            "current_phase": 1,
            "facts_available": 15,
            "fidelity_score": 0.90
          }
        },
        {
          "type": "PHASE_PROGRESSION",
          "description": "4-phase assessment flow orchestration",
          "result": "Currently in Phase 1"
        },
        {
          "type": "INTELLIGENT_QUESTIONING",
          "description": "Adaptive question generation",
          "result": "Generated contextual next question"
        }
      ],
      "frameworks_applied": [
        {
          "name": "Four-Phase Assessment Flow",
          "description": "Discovery → Narrative → Strategy → Time"
        }
      ],
      "provenance": [
        {
          "source": "W001-W008 coaching sessions",
          "fidelity": 0.90
        }
      ]
    }
  }
}
```

**Implementation:**
```python
@router.post("/api/agents/v2/chat")
async def chat_v2(request: AgentChatRequest):
    """
    Universal chat endpoint for all agents (v2.0+)

    v3.3.5: Returns complete citations with intel_types
    """
    # Get or create agent instance
    agent = agent_factory.get_agent(request.agent_type)

    # Inject dependencies
    agent.set_dependencies(fact_store, intelligence_registry)

    # Create query
    query = AgentQuery(
        student_id=request.student_id,
        student_name=request.student_name,
        message=request.message
    )

    # Handle query (12-step flow)
    response = await agent.handle_query(query)

    return response
```

---

#### POST /api/auth/login (`api/routes/auth.py`)

**Purpose:** Authentication with auto-reset for new-huda

**Auto-Reset Feature:**
```python
@router.post("/api/auth/login")
async def login(credentials: LoginCredentials):
    """
    User authentication with auto-reset

    For new-huda account: Clears all state tables on login
    """
    # Authenticate user
    user = await authenticate_user(credentials.email, credentials.password)

    # Auto-reset for new-huda (testing account)
    if credentials.email == "new-huda@ivylevel.com":
        tables_to_clear = [
            "question_history",
            "assessment_debug_traces",
            "vital_facts",
            "student_facts",
            "assessment_sessions",
            "fact_observations",
            "eq_enhancement_telemetry",
            "eq_calibration_stats",
            "conversation_sessions",      # v3.0
            "conversation_history",       # v3.0
        ]

        for table in tables_to_clear:
            await execute_update(
                f"DELETE FROM {table} WHERE student_id = $1",
                user.student_id
            )

        # Generate new state_version
        state_version = str(uuid.uuid4())
        await execute_update(
            "UPDATE students SET state_version = $1 WHERE email = $2",
            state_version,
            credentials.email
        )

    return {
        "token": create_jwt_token(user),
        "user": user,
        "auto_reset": credentials.email == "new-huda@ivylevel.com"
    }
```

---

## Database Schema

### Core Tables

#### `intelligence_type_registry`

**Purpose:** Store all 49 intelligence types with complete metadata

```sql
CREATE TABLE intelligence_type_registry (
    -- Level 1: Identity
    type_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,  -- UNIVERSAL | DOMAIN_SPECIFIC
    domain TEXT,              -- assessment, gameplan, etc.
    description TEXT,

    -- Level 2-5: Complete Hierarchy
    components JSONB,         -- framework, tactics, techniques, chips

    -- Provenance
    source_data TEXT[],       -- ["W001", "W004", ...]
    coaching_fidelity_score FLOAT,  -- 0.85-0.92
    extraction_method TEXT,

    -- Execution
    confidence_threshold FLOAT,

    -- Metadata
    version TEXT,
    active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_intelligence_type_category ON intelligence_type_registry(category);
CREATE INDEX idx_intelligence_type_domain ON intelligence_type_registry(domain);
CREATE INDEX idx_intelligence_type_status ON intelligence_type_registry(active);
```

**Example Row (TYPE-080):**
```json
{
  "type_id": "TYPE-080",
  "name": "Four-Phase Assessment Flow",
  "category": "DOMAIN_SPECIFIC",
  "domain": "assessment",
  "description": "Orchestrates 4-phase comprehensive assessment",
  "components": {
    "framework": {
      "name": "Discovery → Narrative → Strategy → Time",
      "description": "4-phase assessment flow",
      "principles": [...]
    },
    "tactics": [...],
    "techniques": [...],
    "chips": [...]
  },
  "source_data": ["W001", "W002", "W003", "W004"],
  "coaching_fidelity_score": 0.90,
  "version": "2.0.0",
  "active": true
}
```

---

#### `conversation_state` (v2.6.0 - Legacy)

**Purpose:** Store conversation state for each student

```sql
CREATE TABLE conversation_state (
    student_id TEXT PRIMARY KEY,
    agent_type TEXT,
    current_phase INT DEFAULT 1,
    current_layer INT DEFAULT 1,
    facts_collected INT DEFAULT 0,
    conversation_history JSONB,
    state_version TEXT,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

---

#### `conversation_sessions` (v3.0 NEW)

**Purpose:** Track conversation sessions across time

```sql
CREATE TABLE conversation_sessions (
    -- Primary Keys
    conversation_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id VARCHAR(255) NOT NULL,
    agent_type VARCHAR(50) NOT NULL,

    -- Session State
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'paused', 'completed')),
    phase INTEGER DEFAULT 1,
    layer INTEGER DEFAULT 1,

    -- Episodic Memory (Summary)
    session_summary TEXT,
    key_outcomes JSONB,

    -- Timestamps
    started_at TIMESTAMP DEFAULT NOW(),
    last_message_at TIMESTAMP,
    completed_at TIMESTAMP,

    -- Token Management
    total_tokens_used INTEGER DEFAULT 0,

    -- Foreign Keys
    CONSTRAINT fk_student FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
);

CREATE INDEX idx_sessions_student_active ON conversation_sessions(student_id, status) WHERE status = 'active';
CREATE INDEX idx_sessions_student_time ON conversation_sessions(student_id, started_at DESC);
```

---

#### `conversation_history` (v3.0 NEW)

**Purpose:** Store individual messages within conversations

```sql
CREATE TABLE conversation_history (
    -- Primary Keys
    message_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL,
    student_id VARCHAR(255) NOT NULL,

    -- Message Content
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    message_index INTEGER NOT NULL,

    -- Metadata
    agent_type VARCHAR(50),
    phase INTEGER,
    layer INTEGER,
    facts_extracted INTEGER DEFAULT 0,
    intelligence_used JSONB,

    -- Context Window Management
    tokens_used INTEGER,
    context_included JSONB,

    -- Timestamps
    created_at TIMESTAMP DEFAULT NOW(),

    -- Foreign Keys
    CONSTRAINT fk_conversation FOREIGN KEY (conversation_id) REFERENCES conversation_sessions(conversation_id) ON DELETE CASCADE,
    CONSTRAINT fk_student_msg FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
);

CREATE INDEX idx_history_conversation ON conversation_history(conversation_id, message_index);
CREATE INDEX idx_history_student_time ON conversation_history(student_id, created_at DESC);
CREATE INDEX idx_history_role ON conversation_history(student_id, role, created_at DESC);
```

---

#### `question_history` (v3.0 Enhanced, v3.1 Fixed)

**Purpose:** Track all questions asked (loop prevention + deduplication)

```sql
CREATE TABLE question_history (
    question_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id VARCHAR(255) NOT NULL,
    conversation_id UUID,  -- v3.0 NEW

    -- Question Content
    question_text TEXT NOT NULL,
    question_normalized TEXT NOT NULL,
    question_hash VARCHAR(64),  -- v3.0 NEW: SHA-256 hash

    -- Metadata
    phase INTEGER,
    layer INTEGER,
    priority VARCHAR(10),
    category VARCHAR(50),

    -- Response Tracking (v3.0 NEW)
    student_response TEXT,
    response_quality FLOAT,
    facts_extracted INTEGER,
    answered_at TIMESTAMP,

    -- Timestamps
    asked_at TIMESTAMP DEFAULT NOW(),

    -- Foreign Keys
    CONSTRAINT fk_student_q FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    CONSTRAINT fk_conversation_q FOREIGN KEY (conversation_id) REFERENCES conversation_sessions(conversation_id) ON DELETE CASCADE,

    -- v3.1: Unique constraint for deduplication
    CONSTRAINT unique_student_question_hash UNIQUE (student_id, question_hash)
);

CREATE INDEX idx_question_hash ON question_history(question_hash);
CREATE INDEX idx_question_student_time ON question_history(student_id, asked_at DESC);
CREATE INDEX idx_question_conversation ON question_history(conversation_id, asked_at);
```

---

## Data Flow

### End-to-End Request Flow (v3.3.5)

```
1. User sends message → Frontend
   POST /api/agents/v2/chat
   {agent_type: "assessment", message: "I love coding and game dev"}

2. API Layer → Agent Factory
   - Get or create AssessmentAgentV2 instance
   - Inject FactStore and IntelligenceRegistry

3. Agent → Initialize Memory (v3.0)
   - ConversationMemory(student_id, agent_type)
   - Load or create conversation session
   - Load conversation history (20 messages)
   - Load question history (SHA-256 deduplication)

4. Agent → Load State
   - RequestStateManager.load_state(student_id)
   - Load conversation_history, phase, layer
   - state.conversation_context = memory.get_conversation_context(20)

5. Agent → Check Phase Progression (v3.3.4)
   - Detect "next"/"continue"/"ready" keywords
   - Transition phase if facts >= 10
   - DON'T return early - continue to generate question

6. Agent → Fact Extraction
   - Extract facts from user message
   - Save to vital_facts and student_facts tables
   - Increment facts_collected counter

7. Agent → Load Intelligence (v3.3.3 - Registry returns instances)
   - type_080 = await intelligence_registry.get("TYPE-080")
   - Returns instantiated TYPE080_FourPhaseAssessmentFlow instance
   - NO double instantiation (use instance directly)

8. Agent → Execute TYPE-080
   - output = await type_080.execute(intelligence_input)
   - Returns adaptive questions based on phase

9. Agent → Orchestrate TYPE-081-085 (v2.5.0)
   - Conditionally execute TYPE-081 through TYPE-085
   - Priority-based question selection (P0 > P1 > P2)
   - Requires 10+ facts

10. Agent → Generate Response (v3.1 - Context-aware)
    - messages = state.prepare_claude_messages(query.message)  # ← THE UNIVERSAL METHOD
    - response = claude_client.chat(system=system_prompt, messages=messages)
    - state.context_was_used = True

11. Agent → Build Citations (v3.3.5 FIX)
    - citations = self._build_citations(state, orchestration, facts)
    - intel_types: [FACT_EXTRACTION, PHASE_PROGRESSION, INTELLIGENT_QUESTIONING]
    - ✅ v3.3.5: Uses fidelity variable (not metadata['fidelity'])
    - frameworks_applied: [Four-Phase Assessment Flow, ...]
    - provenance: [W001-W008 sessions, fidelity=0.90]

12. Agent → Generate Smart Bubbles (v3.3.0)
    - suggested_responses = self._generate_smart_bubbles(state)
    - 3 contextual suggestions per question

13. Agent → EQ Enhancement (v2.3.0)
    - enhanced_response = await eq_service.enhance(response, ...)
    - 8.8x expansion, 11% celebration calibration

14. Agent → Loop Prevention (v2.1.3)
    - if question_tracker.is_question_asked(response):
        response = get_fallback_question()
    - else:
        question_tracker.add_question(response, phase, layer)

15. Agent → Save State
    - state.add_message("user", user_message)
    - state.add_message("assistant", enhanced_response)
    - state.save_state()  # Atomic commit

16. Memory → Record Messages (v3.0)
    - memory.add_message("user", user_message)
    - memory.add_message("assistant", enhanced_response, metadata={...})
    - Persist to conversation_history table
    - Track questions in question_history (SHA-256 hash)

17. Agent → Validate Context Usage (v3.1)
    - Check if state.context_was_used == True
    - Log warning if context available but not used
    - Track context usage metrics

18. Agent → Return Response
    - AgentResponse(
        response=enhanced_message,
        metadata={
          citations: {
            intel_types: 3,  # ← v3.3.5: Now populated correctly
            frameworks_applied: 3-4,
            provenance: 2
          },
          context_usage: {...}
        }
      )

19. API Layer → Frontend
    - Returns JSON response with enhanced message
    - Frontend displays citation cards with 3 intel types (v3.3.5 fix)
```

---

## Configuration Management

### Environment Variables (`backend/.env`)

```bash
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/ivylevel
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ivylevel
DB_USER=ivylevel_user
DB_PASSWORD=your_password

# Anthropic API
ANTHROPIC_API_KEY=sk-ant-...  # Required

# Environment
ENVIRONMENT=development  # development | production

# Logging
LOG_LEVEL=INFO  # DEBUG | INFO | WARNING | ERROR

# Feature Flags
ENABLE_EQ_ENHANCEMENT=true
ENABLE_MEMORY=true
ENABLE_ORCHESTRATION=true
```

### Version Configuration (`config/version.py`)

**See "Configuration Management" section above for complete v3.3.5 configuration**

---

## Testing Infrastructure

### Test Suite (`backend/tests/`)

**Test Files:**
- `test_assessment_agent_v2.py` - Assessment agent tests
- `test_base_agent.py` - Base agent tests
- `test_fact_store.py` - Fact store tests
- `test_intelligence_registry.py` - Registry tests (v3.3.3 - instance tests)
- `test_eq_enhancement_service.py` - EQ enhancement tests
- `test_conversation_memory.py` - v3.0 Memory tests
- `test_feature_flags.py` - Feature flag tests

**Running Tests:**
```bash
# All tests
pytest backend/tests -v

# Specific test file
pytest backend/tests/test_assessment_agent_v2.py -v

# With coverage
pytest backend/tests --cov=backend --cov-report=html
```

**Key Test Cases:**

1. **Intelligence Registry (v3.3.3):**
```python
@pytest.mark.asyncio
async def test_registry_returns_implementation_instance():
    """Test that registry returns instantiated intelligence classes"""
    registry = IntelligenceRegistry()

    type_080 = await registry.get("TYPE-080")

    # Should be instance of TYPE080_FourPhaseAssessmentFlow
    assert isinstance(type_080, TYPE080_FourPhaseAssessmentFlow)

    # Should have metadata attribute (dataclass)
    assert hasattr(type_080, 'metadata')
    assert type_080.metadata.type_id == "TYPE-080"
    assert type_080.metadata.fidelity == 0.90

    # Should be ready to execute
    output = await type_080.execute(test_input)
    assert output is not None
```

2. **Citation Building (v3.3.5):**
```python
@pytest.mark.asyncio
async def test_citation_intel_types_populated():
    """Test that citation cards display intel_types correctly (v3.3.5)"""
    agent = AssessmentAgentV2()
    state = RequestStateManager()
    await state.load_state("test-student")

    citations = agent._build_citations(state, {}, [])

    # Should have 3 intel types (v3.3.5 fix)
    assert len(citations["intel_types"]) == 3
    assert citations["intel_types"][0]["type"] == "FACT_EXTRACTION"
    assert citations["intel_types"][1]["type"] == "PHASE_PROGRESSION"
    assert citations["intel_types"][2]["type"] == "INTELLIGENT_QUESTIONING"

    # Should have fidelity_score (v3.3.5 fix - use variable not dict)
    assert "fidelity_score" in citations["intel_types"][0]["runtime_values"]
    assert citations["intel_types"][0]["runtime_values"]["fidelity_score"] == 0.90
```

3. **Context Utilization (v3.1):**
```python
@pytest.mark.asyncio
async def test_context_utilization():
    """Test that conversation context is properly utilized (v3.1)"""
    agent = AssessmentAgentV2()
    state = RequestStateManager()
    state.conversation_context = [
        {"role": "user", "content": "I love coding"},
        {"role": "assistant", "content": "That's great!"}
    ]

    # Prepare messages (should include context)
    messages = state.prepare_claude_messages("I also love math")

    # Should have 3 messages (2 context + 1 current)
    assert len(messages) == 3
    assert messages[0]["content"] == "I love coding"
    assert messages[1]["content"] == "That's great!"
    assert messages[2]["content"] == "I also love math"

    # Should mark context as used
    assert state.context_was_used == True
    assert state.context_usage_stats['used'] == 2
```

---

## Performance Metrics

### Response Times (v3.3.5)

| Operation | v3.1.0 | v3.3.5 | Change |
|-----------|--------|--------|--------|
| Simple question (no orchestration) | 1.2s | 1.1s | ✅ -8% |
| Complex question (full orchestration) | 3.5s | 3.4s | ✅ -3% |
| Fact extraction | 0.3s | 0.3s | → Same |
| Database query (intelligence) | 0.05s | 0.04s | ✅ -20% (caching) |
| EQ enhancement | 0.8s | 0.8s | → Same |
| Total (typical request) | 2.5s | 2.4s | ✅ -4% |

### Database Metrics

| Metric | Count |
|--------|-------|
| Intelligence types in registry | 49 |
| Total database rows (intelligence) | 49 |
| Average intelligence metadata size | 8.5 KB |
| Registry cache hit rate | 95% |
| Memory cache entries | 49 (all types preloaded) |

### Code Statistics

| Component | Lines of Code | v3.3.5 Changes |
|-----------|---------------|----------------|
| Core Intelligence (6 types) | 3,343 | +0 |
| Primitives | 2,485 | +0 |
| Memory Module | 604 | +0 |
| Agents | 1,197 | +5 (citation fix) |
| Utilities | 444 | +0 |
| **Total** | **~9,200** | **+5** |

---

## Migration Guide

### Migrating from v3.3.4 to v3.3.5

**No Database Changes Required**

**Code Changes:**
1. Update `backend/agents/assessment_agent_v2.py` line 418
2. Update `config/version.py` to 3.3.5

**Testing:**
```bash
# Test citation cards display
curl -X POST 'http://localhost:8000/api/agents/v2/chat' \
  -H 'Content-Type: application/json' \
  -d '{
    "agent_type": "assessment",
    "student_id": "test-001",
    "student_name": "Test",
    "message": "I love computer science"
  }' | jq '.metadata.citations.intel_types'

# Should return 3 items (not [])
```

**Verification:**
- ✅ Citation cards display in frontend
- ✅ intel_types array has 3 items
- ✅ fidelity_score appears in runtime_values
- ✅ No TypeError in logs

---

### Migrating from v3.3.3 to v3.3.4

**No Database Changes Required**

**Code Changes:**
1. Update `backend/agents/assessment_agent_v2.py` _generate_next_question()
2. Remove early return after phase transition
3. Add phase announcement to question

**Testing:**
```bash
# Test phase progression
curl -X POST 'http://localhost:8000/api/agents/v2/chat' \
  -H 'Content-Type: application/json' \
  -d '{
    "agent_type": "assessment",
    "student_id": "test-001",
    "student_name": "Test",
    "message": "next"
  }' | jq '.response'

# Should include "Excellent! Let's move to Phase 2..." + question
```

---

### Migrating from v3.1 to v3.3.3

**No Database Changes Required**

**Code Changes:**
1. Update `primitives/intelligence_registry.py` - Return implementation instances
2. Update `agents/assessment_agent_v2.py` - Use instances directly (no double instantiation)
3. Update `primitives/fact_store.py` - Graceful invalid fact handling

**Testing:**
```bash
# Test registry returns instances
pytest backend/tests/test_intelligence_registry.py -v

# Test citations use .metadata attributes
pytest backend/tests/test_assessment_agent_v2.py::test_citation_intel_types_populated -v
```

---

## Deployment

### Development Environment

```bash
# 1. Start PostgreSQL
brew services start postgresql@15

# 2. Create database
createdb ivylevel

# 3. Run migrations
psql ivylevel < backend/migrations/001_add_auth_tables.sql
psql ivylevel < backend/migrations/002_add_state_version.sql
psql ivylevel < backend/migrations/003_create_intelligence_registry.sql
# ... (run all migrations)

# 4. Set environment variables
cp backend/.env.example backend/.env
# Edit .env with your ANTHROPIC_API_KEY

# 5. Start backend
cd backend
uvicorn api.main:app --reload --port 8000

# 6. Verify health
curl http://localhost:8000/health
```

### Production Environment

```bash
# Use production ASGI server (Gunicorn + Uvicorn workers)
gunicorn api.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --log-level info
```

---

## Key Design Principles

### 1. Hybrid Architecture
- Database stores metadata (frameworks, tactics, techniques)
- Python classes execute coaching logic
- LLM provides natural language
- EQ enhancement adds coaching quality
- Memory provides continuity
- Context ensures coherence
- Orchestration enables multi-intelligence workflows

### 2. Fact-First
- All agents load facts before responding
- No hallucination - every statement backed by facts
- Fact provenance tracked

### 3. Dependency Injection
- FactStore and IntelligenceRegistry injected via set_dependencies()
- Enables testing and flexibility
- Clear separation of concerns

### 4. State Transaction Pattern
- Guaranteed database persistence
- Atomic commits
- No state loss

### 5. Intelligence Provenance
- All intelligence types track source sessions (W001-W093)
- Coaching fidelity scores (85%-92%)
- Complete lineage from transcript to implementation

### 6. Zero Configuration Breaking
- Backward compatible
- Feature flags for gradual rollout
- Side-by-side deployment

### 7. Universal Memory (v3.0)
- Every conversation persisted
- Three-layer memory architecture
- SHA-256 question deduplication
- Graceful fallback

### 8. 100% Context Utilization (v3.1)
- **THE UNIVERSAL METHOD:** `state.prepare_claude_messages()`
- All agents use this method
- Automatic context inclusion
- Validation and warnings

### 9. Implementation Instances (v3.3.3)
- Registry returns ready-to-use intelligence instances
- No double instantiation
- Correct metadata access (.attribute not ['key'])

### 10. Citation Transparency (v3.3.5)
- Complete citation structure with intel_types
- Frontend displays intelligence provenance
- Builds trust and transparency

---

**END OF SPECIFICATION - v3.3.5**

*For version-specific details:*
- v3.3.5 Citation Fix: `agents/assessment_agent_v2.py` line 418
- v3.3.4 Phase Progression: `agents/assessment_agent_v2.py` _generate_next_question()
- v3.3.3 Registry Instances: `primitives/intelligence_registry.py`
- v3.1 Context Utilization: `primitives/request_state.py` prepare_claude_messages()
- v3.0 Universal Memory: `memory/conversation_memory.py`

*For architecture documentation:*
- Hybrid Intelligence: `docs/architecture/hybrid-intelligence/HYBRID_INTEL_ARCH_v3.3.5_20251117.md`
- Frontend Architecture: `docs/architecture/frontend/FRONTEND_ARCHITECTURE_v3.3.5_20251117.md`
- Assessment Agent Spec: `docs/specifications/agents/ASSESSMENT_AGENT_SPEC_v3.3.5_20251117.md`
