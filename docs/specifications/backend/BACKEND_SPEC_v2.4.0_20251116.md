# IvyLevel Backend v2.4.0 - Complete Technical Specification

**Version:** 2.4.0
**Date:** 2025-11-15
**Architecture:** Hybrid (Database + Python + LLM + EQ Enhancement)
**Total Lines of Code:** ~7,754 lines (core intelligence + primitives)

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [File System Structure](#file-system-structure)
3. [Core Modules](#core-modules)
4. [Primitives (Foundation Layer)](#primitives-foundation-layer)
5. [Intelligence Layer](#intelligence-layer)
6. [Agent Layer](#agent-layer)
7. [API Layer](#api-layer)
8. [Services](#services)
9. [Database Schema](#database-schema)
10. [Data Flow](#data-flow)
11. [Version History](#version-history)

---

## Architecture Overview

### Hybrid Architecture (v2.4.0)

```
┌─────────────────────────────────────────────────────────────┐
│                     DATABASE LAYER                           │
│  ┌──────────────────┐  ┌──────────────────┐                │
│  │ intelligence_    │  │ Student Tables   │                │
│  │ type_registry    │  │ (49 types)       │                │
│  │ (JSONB)          │  │                  │                │
│  └────────┬─────────┘  └──────────────────┘                │
└───────────┼──────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────┐
│                   PRIMITIVES LAYER                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ IntelligenceRegistry (queries DB, 3-tier caching)    │   │
│  └──────────────────┬───────────────────────────────────┘   │
│  ┌──────────────────▼───────────────────────────────────┐   │
│  │ IntelligenceType (Pydantic model from DB)            │   │
│  └──────────────────┬───────────────────────────────────┘   │
│  ┌──────────────────▼───────────────────────────────────┐   │
│  │ BaseAgent (dependency injection)                      │   │
│  └──────────────────┬───────────────────────────────────┘   │
│  ┌──────────────────▼───────────────────────────────────┐   │
│  │ FactStore, RequestStateManager                        │   │
│  └──────────────────────────────────────────────────────┘   │
└───────────┼──────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────┐
│                 INTELLIGENCE LAYER                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Python Intelligence Classes (executable logic)        │   │
│  │ - TYPE080_FourPhaseAssessmentFlow (609 lines)        │   │
│  │ - TYPE081_IvyScoreCalculation (630 lines)            │   │
│  │ - TYPE082_GapAnalysisMatrix (447 lines)              │   │
│  │ - TYPE083_PotentialIndicatorExtraction (346 lines)   │   │
│  │ - TYPE084_ModeSwitchingEngine (341 lines)            │   │
│  │ - TYPE085_RubricScoringEngine (408 lines)            │   │
│  │                                                        │   │
│  │ Each class:                                            │   │
│  │ - Accepts intelligence_data from database             │   │
│  │ - Stores framework, tactics, techniques               │   │
│  │ - Executes coaching logic                             │   │
│  └──────────────────┬───────────────────────────────────┘   │
└───────────┼──────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────┐
│                     AGENT LAYER                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ AssessmentAgentV2 (1,197 lines)                       │   │
│  │ - Loads TYPE-080 from database                        │   │
│  │ - Uses hybrid intelligence                            │   │
│  │ - 4-phase assessment flow                             │   │
│  │ - 27-layer fact collection                            │   │
│  └──────────────────┬───────────────────────────────────┘   │
│  ┌──────────────────▼───────────────────────────────────┐   │
│  │ GamePlan, Execution, Awards, ECs, Programs, Scholarships│
│  └──────────────────┬───────────────────────────────────┘   │
└───────────┼──────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────┐
│                    LLM LAYER (Claude)                        │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ ClaudeClient (utils/claude_client.py)                 │   │
│  │ - System prompts from intelligence frameworks         │   │
│  │ - Natural language generation                         │   │
│  │ - Context-aware responses                             │   │
│  └──────────────────┬───────────────────────────────────┘   │
└───────────┼──────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────┐
│              EQ ENHANCEMENT LAYER (v2.3.0)                   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ EQEnhancementService                                   │   │
│  │ - 1,961 database utterances                           │   │
│  │ - 8.8x response expansion                             │   │
│  │ - Celebration calibration (11% target)                │   │
│  │ - Coaching quality metrics                            │   │
│  └──────────────────┬───────────────────────────────────┘   │
└───────────┼──────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────┐
│                      API LAYER                               │
│  FastAPI Routes (api/routes/)                               │
│  - /api/agents/v2/chat                                      │
│  - /api/auth/login                                          │
│  - /api/intelligence/trace                                  │
└─────────────────────────────────────────────────────────────┘
```

---

## File System Structure

```
backend/
├── __init__.py                           # Backend package root
├── main.py                               # FastAPI application entry point (legacy)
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
│   ├── request_state.py                  # 422 lines - Request state management
│   ├── types.py                          # 210 lines - Common data types
│   └── database.py                       # 130 lines - Database utilities
│
├── intelligence/                         # INTELLIGENCE LAYER
│   ├── __init__.py                       # Intelligence exports
│   ├── intelligence_tracer.py            # Intelligence execution tracing
│   └── types/                            # Python intelligence implementations
│       ├── __init__.py                   # 118 lines
│       ├── base_intelligence_type.py     # 400 lines - Abstract base
│       ├── fact_extractor.py             # 162 lines - Fact extraction
│       ├── type_080_assessment_flow.py   # 609 lines - 4-phase assessment
│       ├── type_081_ivyscore_calculation.py  # 630 lines - IvyScore rubric
│       ├── type_082_gap_analysis_matrix.py   # 447 lines - Gap identification
│       ├── type_083_potential_indicator.py   # 346 lines - Archetype classification
│       ├── type_084_mode_switching.py        # 341 lines - Reality calibration
│       └── type_085_rubric_scoring.py        # 408 lines - Narrative coherence
│
├── services/                             # SERVICE LAYER
│   ├── eq/                               # EQ Enhancement (v2.3.0)
│   │   ├── __init__.py                   # EQ service exports
│   │   ├── eq_enhancement_service.py     # Core EQ enhancement logic
│   │   └── agent_adapter.py              # Agent-specific adapters
│   ├── question_tracker.py               # Question loop prevention (v2.1.3)
│   └── (legacy services archived)
│
├── state/                                # STATE MANAGEMENT
│   ├── __init__.py
│   └── manager.py                        # Conversation state persistence
│
├── api/                                  # API LAYER
│   ├── __init__.py
│   ├── main.py                           # FastAPI app initialization
│   ├── dependencies.py                   # Dependency injection
│   └── routes/                           # API endpoints
│       ├── __init__.py
│       ├── agents.py                     # Agent chat endpoints
│       ├── auth.py                       # Authentication (with auto-reset)
│       ├── students.py                   # Student data endpoints
│       ├── intelligence_trace.py         # Intelligence execution traces
│       └── traces.py                     # Debug trace endpoints
│
├── core/                                 # CORE CONFIGURATION
│   ├── __init__.py
│   ├── config.py                         # Application configuration
│   └── env_config.py                     # Environment variables (single source)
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
│   └── v2.3.0_eq_enhancement.sql         # EQ enhancement tables
│
└── tests/                                # TEST SUITE
    ├── __init__.py
    ├── test_assessment_agent_v2.py       # Assessment agent tests
    ├── test_base_agent.py                # Base agent tests
    ├── test_fact_store.py                # Fact store tests
    ├── test_intelligence_registry.py     # Registry tests
    ├── test_eq_enhancement_service.py    # EQ enhancement tests
    └── test_feature_flags.py             # Feature flag tests
```

---

## Core Modules

### 1. Primitives Layer (Foundation)

The primitives layer provides the foundational abstractions that all other layers build upon.

#### BaseAgent (`primitives/base_agent.py` - 470 lines)

**Purpose:** Abstract foundation for all v2.0 agents

**Key Features:**
- Enforces fact-first architecture
- Automatic inheritance of 7 universal intelligence types
- Dependency injection for FactStore and IntelligenceRegistry
- Standardized query handling
- Zero hallucination by design

**Core Methods:**
```python
class BaseAgent(ABC):
    # Abstract methods (must implement)
    def get_required_facts() -> List[FactCategory]
    def get_domain_intelligence_ids() -> List[str]
    async def generate_response(query, state) -> str

    # Provided methods
    async def handle_query(query: AgentQuery) -> AgentResponse
    def set_dependencies(fact_store, intelligence_registry)
    async def _load_facts(student_id) -> FactSet
    async def _process_intelligence(query, facts) -> List[IntelligenceResult]
```

**Universal Intelligence Types:**
- TYPE-005: 3R Rejection Protocol
- TYPE-010: Permission Field
- TYPE-011: Celebration Science
- TYPE-012: Rejection Alchemy
- TYPE-018: Strategic Pivot Protocol
- TYPE-020: Opportunity Pipeline
- TYPE-021: Parent Navigation Matrix

---

#### IntelligenceRegistry (`primitives/intelligence_registry.py` - 356 lines)

**Purpose:** Database-backed registry for all intelligence types

**Key Features:**
- Queries `intelligence_type_registry` table
- 3-tier caching (memory → Redis → database)
- Preload functionality for startup optimization
- Domain and category filtering

**Core Methods:**
```python
class IntelligenceRegistry:
    async def get(type_id: str) -> IntelligenceType
    async def get_by_domain(domain: str) -> List[IntelligenceType]
    async def get_by_category(category: str) -> List[IntelligenceType]
    async def get_all() -> List[IntelligenceType]
    async def preload_all()
    def get_cache_stats() -> Dict
```

**Database Query Example:**
```python
# Load TYPE-080 from database
type_080_data = await registry.get("TYPE-080")

# Returns IntelligenceType with:
type_080_data.type_id                    # "TYPE-080"
type_080_data.name                       # "Diagnostic Profile Assessment"
type_080_data.coaching_fidelity_score    # 0.90
type_080_data.source_data                # ["W001", "W004", "W018"]
type_080_data.components.framework       # Framework object
type_080_data.components.tactics         # List[Tactic]
type_080_data.components.techniques      # List[str]
```

---

#### IntelligenceType (`primitives/intelligence_type.py` - 317 lines)

**Purpose:** Pydantic model representing intelligence type from database

**5-Level Hierarchy:**
```python
class IntelligenceType(BaseModel):
    # Level 1: Identity
    type_id: str                          # "TYPE-080"
    name: str                             # "Diagnostic Profile Assessment"
    category: IntelligenceCategory        # UNIVERSAL | DOMAIN_SPECIFIC
    domain: Optional[str]                 # "assessment"

    # Levels 2-5: Complete Hierarchy
    components: IntelligenceComponents    # Framework, tactics, techniques, chips

    # Provenance
    source_data: List[str]                # ["W001_initial_assessment", ...]
    coaching_fidelity_score: float        # 0.85-0.92
    extraction_method: str                # "CoachingIntelligenceExtractor"

    # Execution
    confidence_threshold: float           # 0.7

    # Metadata
    version: str                          # "1.0.0"
    active: bool                          # True
```

**IntelligenceComponents:**
```python
class IntelligenceComponents(BaseModel):
    framework: Framework                  # Level 2: Mental model
    tactics: List[Tactic]                # Level 3: Approaches
    techniques: List[str]                # Level 4: Specific methods
    chips: List[str]                     # Level 5: Micro-examples
    metrics: SuccessMetrics              # Success validation
    triggers: Triggers                   # Activation conditions
```

---

#### FactStore (`primitives/fact_store.py` - 502 lines)

**Purpose:** In-memory storage for student facts with database persistence

**Key Features:**
- Stores facts by student_id and category
- Tracks fact provenance (source, extraction method)
- Supports batch operations
- Database synchronization

**Core Methods:**
```python
class FactStore:
    async def add_fact(student_id, fact: Fact)
    async def get_facts(student_id, category: FactCategory) -> List[Fact]
    async def get_all_facts(student_id) -> FactSet
    async def has_fact(student_id, kind: str) -> bool
    async def count_facts(student_id) -> int
    async def sync_to_database(student_id)
```

**Fact Categories:**
- STUDENT_PROFILE (name, grade, school)
- ACADEMIC_DATA (GPA, test scores, course rigor)
- ACTIVITY_DATA (ECs, leadership, awards)
- GOAL_DATA (target colleges, intended major)
- CONSTRAINT_DATA (time, resources, priorities)
- OPPORTUNITY_DATA (programs, scholarships)

---

#### RequestStateManager (`primitives/request_state.py` - 422 lines)

**Purpose:** Manage conversation state with guaranteed database persistence

**Key Features:**
- State transaction pattern (atomic commit)
- Conversation history tracking
- Question history normalization
- Debug trace storage
- State versioning

**Core Methods:**
```python
class RequestStateManager:
    async def load_state(student_id: str)
    async def add_message(role: str, content: str)
    async def add_question(question: str, phase: int, layer: int)
    async def increment_facts(count: int)
    async def add_debug_trace(category: str, message: str)
    async def save_state()  # Called automatically on commit
```

**State Transaction Pattern:**
```python
async with state_transaction(student_id) as state:
    state.add_message("user", user_message)
    state.add_message("assistant", response)
    state.increment_facts(3)
    # Automatically commits on context exit
```

---

### 2. Intelligence Layer

#### BaseIntelligenceType (`intelligence/types/base_intelligence_type.py` - 400 lines)

**Purpose:** Abstract base for all Python intelligence implementations

**Key Features:**
- Standardized execute() interface
- Input validation
- Metadata management
- Helper methods for question generation

**Core Structure:**
```python
class BaseIntelligenceType(ABC):
    def __init__(self, metadata: IntelligenceTypeMetadata):
        self.metadata = metadata
        self.type_id = metadata.type_id
        self.name = metadata.name

    @abstractmethod
    async def execute(self, input: IntelligenceInput) -> IntelligenceOutput:
        """Core intelligence logic"""
        pass

    def validate_input(self, input: IntelligenceInput) -> bool
    def get_required_facts(self) -> List[str]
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

#### TYPE-080: Four-Phase Assessment Flow (`type_080_assessment_flow.py` - 609 lines)

**Purpose:** Orchestrate comprehensive 4-phase student assessment

**Hybrid Architecture:**
```python
def __init__(self, intelligence_data=None):
    """Accepts database intelligence data (v2.4.0)"""
    if intelligence_data:
        # HYBRID MODE - Use database metadata
        metadata = IntelligenceTypeMetadata(
            type_id=intelligence_data.type_id,
            fidelity=intelligence_data.coaching_fidelity_score,
            source_sessions=intelligence_data.source_data
        )
        # Store database components
        self._db_framework = intelligence_data.components.framework
        self._db_tactics = intelligence_data.components.tactics
    else:
        # STANDALONE MODE - Use hard-coded metadata
        metadata = IntelligenceTypeMetadata(...)
```

**4-Phase Assessment:**
```python
class AssessmentPhase(Enum):
    DISCOVERY = "discovery"    # Who are you? (identity, passions)
    NARRATIVE = "narrative"    # What's your story? (unique experiences)
    STRATEGY = "strategy"      # What's the plan? (targets, gaps)
    TIME = "time"              # How will you execute? (capacity, priorities)
```

**Phase Requirements:**
- Discovery: 70% of required data (grade, school, interests, activities)
- Narrative: 70% completion (unique experiences, values, challenges)
- Strategy: 75% completion (target schools, gaps, positioning)
- Time: 80% completion (capacity assessment, execution plan)

**Adaptive Questioning:**
- Generates contextually appropriate questions
- Prioritizes missing critical data
- Advances through phases based on completion
- Uses database tactics for question generation (if available)

---

#### TYPE-081: IvyScore Calculation (`type_081_ivyscore_calculation.py` - 630 lines)

**Purpose:** Calculate comprehensive competitiveness score (Crown Jewel - 92% fidelity)

**9-Dimension Rubric:**
1. GPA (0-10): Normalized by school context
2. Test Scores (0-10): Percentile-based scoring
3. Course Rigor (0-10): AP/IB/Honors depth
4. EC Leadership (0-10): Role significance + impact
5. EC Impact (0-10): Measurable outcomes + awards
6. EC Time (0-10): Commitment depth (hours/week × years)
7. Essays (0-10): Voice + insight + differentiation
8. Recommendations (0-10): Strength + specificity
9. Special Factors (0-10): URM, first-gen, adversity, hooks

**Weighted Aggregation:**
- Academic: 40% (GPA + Tests + Rigor)
- Extracurricular: 35% (Leadership + Impact + Time)
- Narrative: 20% (Essays + Recommendations)
- Special: 5% (Hooks and unique factors)

**Tier Assignment:**
- Elite (90-100): Strong admit chance at HYPSM
- Strong (80-89): Competitive at T20, strong at T50
- Competitive (70-79): Realistic shot at T50, strong at T100
- Developing (60-69): Building foundation, T100+ realistic
- Foundation (<60): Significant gaps to address

---

#### TYPE-082: Gap Analysis Matrix (`type_082_gap_analysis_matrix.py` - 447 lines)

**Purpose:** Systematic identification and prioritization of profile gaps

**Gap Classification:**
- **Critical:** Must close for realistic chance (test scores, GPA trend)
- **Important:** Significant impact if closed (leadership, awards)
- **Nice-to-Have:** Incremental improvement (additional APs, minor ECs)

**Action Plan Generation:**
- Estimate time to close each gap
- Sequence actions by dependency and deadline
- Assign concrete next steps
- Set milestones and check-in dates

---

#### TYPE-083: Potential Indicator Extraction (`type_083_potential_indicator.py` - 346 lines)

**Purpose:** Classify student into strategic archetype

**7 Student Archetypes:**
1. Academic Superstar: Perfect stats, research, Olympiads
2. Impact Entrepreneur: Founded initiatives with measurable outcomes
3. Creative Innovator: Arts, design, storytelling excellence
4. STEM Leader: CS/engineering depth + team leadership
5. Community Builder: Service leadership + systemic change
6. Renaissance Scholar: Genuine interdisciplinary excellence
7. Adversity Overcomer: Significant challenges + resilience

---

#### TYPE-084: Mode Switching Engine (`type_084_mode_switching.py` - 341 lines)

**Purpose:** Reality calibration protocol (brutally honest assessment)

**Competitive Context Establishment:**
- Pull historical Naviance data for target schools
- Compare student stats to admitted students
- Calculate admit rate by student tier
- Show competitive landscape visually

**Honest Conversation Protocol:**
- Start with student's self-assessment
- Present data-driven reality
- Acknowledge gap between hope and probability
- Immediately pivot to action plan
- End with what IS possible

---

#### TYPE-085: Rubric Scoring Engine (`type_085_rubric_scoring.py` - 408 lines)

**Purpose:** Narrative coherence audit

**3-Thread Narrative Framework:**
- Thread Identification: Extract connections between activities
- Coherence Assessment: Can AO understand story in 30 seconds?
- Gap Remediation: Fix narrative incoherence issues

**30-Second Clarity Test:**
- Can AO understand your story quickly?
- Does story explain why you chose your activities?
- Does story connect to intended major/career?
- Is voice authentic (not ChatGPT)?
- Does story differentiate from peers?

---

## Agent Layer

### AssessmentAgentV2 (`agents/assessment_agent_v2.py` - 1,197 lines)

**Purpose:** Conduct comprehensive 48-question assessment

**Architecture:**
- Extends BaseAgent (enforces fact-first)
- 4 Phases (Introduction, Core Assessment, Deep Dive, Synthesis)
- 27 Layers (sub-phases within phases)
- 48 Core Questions systematically covering 104 fact kinds
- Hybrid intelligence (loads TYPE-080 from database)

**Phase Gate System:**
```python
PHASES = {
    1: {'name': 'Introduction', 'layers': [1,2,3], 'min_facts': 10},
    2: {'name': 'Core Assessment', 'layers': [4-14], 'min_facts': 40},
    3: {'name': 'Deep Dive', 'layers': [15-23], 'min_facts': 65},
    4: {'name': 'Synthesis', 'layers': [24-27], 'min_facts': 75}
}
```

**Hybrid Intelligence Integration (v2.4.0):**
```python
async def _generate_next_question_with_intelligence(query, facts):
    # Load TYPE-080 from database
    type_080_data = await self.intelligence_registry.get("TYPE-080")

    # Instantiate with database metadata
    type_080 = TYPE080_FourPhaseAssessmentFlow(
        intelligence_data=type_080_data
    )

    # Execute
    output = await type_080.execute(intelligence_input)

    # Log hybrid usage
    self.logger.info(
        f"[HYBRID] Loaded TYPE-080 from database: "
        f"fidelity={type_080_data.coaching_fidelity_score:.0%}"
    )
```

**Question Loop Prevention (v2.1.3):**
- QuestionTracker with 70% similarity threshold
- Normalized question storage
- Fallback question generation if all questions asked

**EQ Enhancement (v2.3.0):**
- AssessmentAgentAdapter wraps responses
- 8.8x response expansion
- 11% celebration rate calibration

**Conversation State:**
- Full conversation history maintained
- State persisted after each interaction
- Debug traces (10 categories): STATE, INTEL, PHASE, DB, LLM, QUESTION, FACT, WELCOME, MESSAGE, API

---

### Other Agents (GamePlan, Execution, Awards, ECs, Programs, Scholarships)

**Common Pattern:**
```python
class [Agent]V2(BaseAgent):
    # Domain-specific intelligence types
    DOMAIN_INTELLIGENCE_IDS = ['TYPE-XXX', 'TYPE-YYY', ...]

    def get_required_facts() -> List[FactCategory]:
        return [FactCategory.STUDENT_PROFILE, ...]

    def get_domain_intelligence_ids() -> List[str]:
        return self.DOMAIN_INTELLIGENCE_IDS

    async def generate_response(query, state) -> str:
        # Load intelligence from database
        # Execute domain-specific logic
        # Return response
```

---

## Services

### EQ Enhancement Service (`services/eq/eq_enhancement_service.py`)

**Purpose:** Real-time coaching quality enhancement (v2.3.0)

**Architecture:**
```python
class EQEnhancementService:
    def __init__(self):
        self.db_utterances = self._load_utterances()  # 1,961 utterances
        self.celebration_target = 0.11                 # 11% celebration rate

    async def enhance(
        self,
        message: str,
        intelligence_type: str,
        context: Dict
    ) -> EnhancedMessage:
        # 1. Load database utterances
        # 2. Select relevant utterances by intelligence type
        # 3. Calculate celebration need
        # 4. Generate enhanced message
        # 5. Track telemetry
```

**Features:**
- 8.8x response expansion (45 words → 396 words avg)
- Celebration calibration (tracks running rate, adjusts to 11% target)
- Intelligence type categorization (coaching, empathy, celebration, validation)
- Database telemetry tracking

**Database Tables:**
- `eq_enhancement_telemetry`: Tracks each enhancement
- `eq_calibration_stats`: Running celebration rate by student

---

### Question Tracker (`services/question_tracker.py`)

**Purpose:** Prevent question loops (v2.1.3)

**Features:**
- Normalize questions (lowercase, strip punctuation)
- 70% similarity threshold using SequenceMatcher
- Track question history by phase and layer
- Fallback question generation

**Usage:**
```python
tracker = QuestionTracker(student_id)

# Before asking question
if not tracker.is_question_asked(question):
    tracker.add_question(question, phase=1, layer=3)
    return question
else:
    return get_unique_fallback(tracker)
```

---

## API Layer

### Main Routes

#### `/api/agents/v2/chat` (POST)

**Purpose:** Chat with any agent

**Request:**
```json
{
  "agent_type": "assessment",
  "student_id": "student-123",
  "student_name": "Huda",
  "message": "I'm interested in computer science"
}
```

**Response:**
```json
{
  "response": "That's wonderful! Computer science is...",
  "agent_type": "assessment",
  "student_id": "student-123",
  "phase": "2",
  "metadata": {
    "facts_collected": 15,
    "current_layer": 8,
    "intelligence_types_used": ["TYPE-080"]
  }
}
```

**Flow:**
1. Get or create agent instance
2. Inject dependencies (FactStore, IntelligenceRegistry)
3. Create AgentQuery
4. Call agent.handle_query()
5. Return AgentResponse

---

#### `/api/auth/login` (POST)

**Purpose:** User authentication with auto-reset

**Auto-Reset Feature (v2.1.2):**
```python
# For new-huda account only
if email == "new-huda@ivylevel.com":
    # Clear all state tables
    tables_to_clear = [
        "question_history",
        "assessment_debug_traces",
        "vital_facts",
        "student_facts",
        "assessment_sessions",
        "fact_observations",
        "eq_enhancement_telemetry",
        "eq_calibration_stats",
    ]
    # Generate new state_version
    state_version = str(uuid.uuid4())
```

---

#### `/api/intelligence/trace` (GET)

**Purpose:** Get intelligence execution traces

**Response:**
```json
{
  "traces": [
    {
      "timestamp": "2025-11-15T23:00:00Z",
      "intelligence_type": "TYPE-080",
      "operation": "execute",
      "input_facts": 15,
      "output_questions": 3,
      "confidence": 0.92
    }
  ]
}
```

---

## Database Schema

### Core Tables

#### `intelligence_type_registry`

**Purpose:** Store all 49 intelligence types with complete metadata

**Schema:**
```sql
CREATE TABLE intelligence_type_registry (
    -- Level 1: Identity
    type_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,  -- UNIVERSAL | DOMAIN_SPECIFIC
    domain TEXT,              -- assessment, gameplan, etc.

    -- Level 2-5: Complete Hierarchy
    components JSONB,         -- framework, tactics, techniques, chips

    -- Provenance
    source_data TEXT[],       -- ["W001", "W004", ...]
    coaching_fidelity_score FLOAT,  -- 0.85-0.92

    -- Metadata
    version TEXT,
    active BOOLEAN,
    created_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ
);
```

**Indexes:**
- `idx_intelligence_type_category` on category
- `idx_intelligence_type_domain` on domain
- `idx_intelligence_type_status` on active

---

#### `conversation_state`

**Purpose:** Store conversation state for each student

**Schema:**
```sql
CREATE TABLE conversation_state (
    student_id TEXT PRIMARY KEY,
    agent_type TEXT,
    current_phase INT,
    current_layer INT,
    facts_collected INT,
    conversation_history JSONB,
    state_version TEXT,
    updated_at TIMESTAMPTZ
);
```

---

#### `question_history`

**Purpose:** Track all questions asked (loop prevention)

**Schema:**
```sql
CREATE TABLE question_history (
    id SERIAL PRIMARY KEY,
    student_id TEXT,
    question_text TEXT,
    question_normalized TEXT,
    phase INT,
    layer INT,
    asked_at TIMESTAMPTZ
);
```

---

#### `eq_enhancement_telemetry`

**Purpose:** Track EQ enhancement metrics

**Schema:**
```sql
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
```

---

#### `eq_calibration_stats`

**Purpose:** Running celebration rate by student

**Schema:**
```sql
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

## Data Flow

### End-to-End Request Flow

```
1. User sends message → Frontend
   POST /api/agents/v2/chat
   {agent_type: "assessment", message: "I love coding"}

2. API Layer → Agent Factory
   - Get or create AssessmentAgentV2 instance
   - Inject FactStore and IntelligenceRegistry

3. Agent → Load State
   - RequestStateManager.load_state(student_id)
   - Load conversation_history, phase, layer

4. Agent → Load Facts
   - FactStore.get_all_facts(student_id)
   - Returns FactSet with all collected facts

5. Agent → Load Intelligence (v2.4.0 HYBRID)
   - IntelligenceRegistry.get("TYPE-080")
   - Query: SELECT * FROM intelligence_type_registry WHERE type_id='TYPE-080'
   - Returns IntelligenceType with JSONB components

6. Agent → Instantiate Intelligence Class
   - TYPE080_FourPhaseAssessmentFlow(intelligence_data)
   - Stores framework, tactics, techniques from database

7. Agent → Execute Intelligence
   - type_080.execute(IntelligenceInput)
   - Returns IntelligenceOutput with next_questions

8. Agent → Generate LLM Response
   - ClaudeClient.chat(system=framework, messages=history)
   - Returns natural language response

9. Agent → EQ Enhancement (v2.3.0)
   - EQEnhancementService.enhance(message)
   - 8.8x expansion, celebration calibration
   - Returns enhanced message

10. Agent → Save State
    - state.add_message("user", user_message)
    - state.add_message("assistant", enhanced_response)
    - state.increment_facts(extracted_facts_count)
    - state.save_state()  # Commits to database

11. Agent → Return Response
    - AgentResponse(response=enhanced_message, metadata={...})

12. API Layer → Frontend
    - Returns JSON response with enhanced message
```

---

## Version History

### v1.6 (Baseline)
- 7 agents (Assessment, GamePlan, Execution, Awards, ECs, Programs, Scholarships)
- Hard-coded Python intelligence
- No database intelligence registry
- Basic fact storage
- No EQ enhancement

### v2.0 (Architecture Refactor)
- BaseAgent primitive (fact-first enforcement)
- Database intelligence registry (49 types)
- 5-level hierarchy (framework, tactics, techniques, chips)
- IntelligenceRegistry with 3-tier caching
- Migration to Pydantic models
- **Gap:** Agents didn't use database registry (discovered in v2.4.0)

### v2.1.2 (Auto-Reset)
- Auto-reset on login for new-huda account
- State versioning
- Clean slate testing capability

### v2.1.3 (Question Loop Prevention)
- QuestionTracker service
- 70% similarity threshold
- Normalized question storage
- Fallback question generation

### v2.3.0 (EQ Enhancement)
- EQEnhancementService with 1,961 database utterances
- 8.8x response expansion
- Celebration calibration (11% target)
- Intelligence type categorization
- Telemetry tracking

### v2.4.0 (Hybrid Architecture Fix) ⭐ **CURRENT**
- **Fixed:** Agents now use database registry
- **Fixed:** Intelligence types accept database metadata
- **Removed:** Standalone Python registry
- **Hybrid Flow Restored:** Database + Python + LLM + EQ
- Complete end-to-end hybrid architecture
- All source code properly architected

---

## Code Statistics

### Lines of Code

**Core Intelligence:** 3,343 lines
- TYPE-080: 609 lines
- TYPE-081: 630 lines
- TYPE-082: 447 lines
- TYPE-083: 346 lines
- TYPE-084: 341 lines
- TYPE-085: 408 lines
- Base + Fact Extractor: 562 lines

**Primitives:** 2,407 lines
- BaseAgent: 470 lines
- FactStore: 502 lines
- IntelligenceRegistry: 356 lines
- IntelligenceType: 317 lines
- RequestStateManager: 422 lines
- Types + Database: 340 lines

**Agents:** 1,197+ lines
- AssessmentAgentV2: 1,197 lines
- Other agents: ~40 lines each (placeholders)

**Total Core Backend:** ~7,754 lines

### Database

**Intelligence Types:** 49 total
- 7 Universal types
- 6 Assessment types
- 6 GamePlan types
- 6 Execution types
- 6 Awards types
- 6 Extracurriculars types
- 6 Programs types
- 6 Scholarships types

**Migrations:** 15 files
- Schema migrations: 6
- Intelligence population: 8
- EQ enhancement: 1

**Source Data:** 8.2MB
- 11 raw assessment transcripts
- 11 structured JSON extractions
- 14 Huda reference files
- Complete provenance from coaching sessions

---

## Key Design Principles

### 1. Hybrid Architecture
- Database stores metadata (frameworks, tactics, techniques)
- Python classes execute coaching logic
- LLM provides natural language
- EQ enhancement adds coaching quality

### 2. Fact-First
- All agents must load facts before responding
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

---

**END OF SPECIFICATION - v2.4.0**

*For architectural diagrams and flow details, see `HYBRID_INTELLIGENCE_ARCHITECTURE_V2.4.md`*
