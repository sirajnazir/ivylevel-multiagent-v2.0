# IvyLevel Database Schema v3.1 - Complete Reference
**Version:** v3.1.0
**Date:** 2025-11-17
**Database:** PostgreSQL 15
**Total Tables:** 54 core tables (49 v1.6 + 5 v2.0+)
**Status:** Production-ready

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Schema Evolution Timeline](#schema-evolution-timeline)
3. [Complete Table Catalog](#complete-table-catalog)
4. [Student Tables (v1.6 Foundation)](#student-tables-v16-foundation)
5. [Intelligence Registry (v2.0)](#intelligence-registry-v20)
6. [EQ Enhancement Tables (v2.3)](#eq-enhancement-tables-v23)
7. [Conversation Memory Tables (v3.0)](#conversation-memory-tables-v30)
8. [Question Deduplication (v3.1)](#question-deduplication-v31)
9. [Complete ER Diagram](#complete-er-diagram)
10. [Indexes and Constraints](#indexes-and-constraints)
11. [Query Examples](#query-examples)
12. [Fact Taxonomy Reference](#fact-taxonomy-reference)
13. [Migration History](#migration-history)
14. [Performance Optimization](#performance-optimization)
15. [Best Practices](#best-practices)

---

## 1. Executive Summary

### Platform Overview

IvyLevel v3.1 represents the culmination of three major evolutionary phases in our database architecture:

- **v1.6 (Foundation):** 49 proven production tables with 288 facts and 63 KB chips
- **v2.0 (Intelligence):** Intelligence type registry with 45 intelligence types
- **v2.3 (EQ Enhancement):** Emotional intelligence calibration and telemetry
- **v3.0 (Universal Memory):** Conversation-aware context management
- **v3.1 (Deduplication):** SHA-256 question hash constraint for loop prevention

### Key Statistics

| Metric | Count | Description |
|--------|-------|-------------|
| **Total Tables** | 54 | Core schema tables (excludes legacy/testing) |
| **Fact Types** | 104 | Battle-tested fact kinds in production |
| **Intelligence Types** | 45 | Universal + domain-specific types |
| **KB Chips** | 63 | Student achievement chips |
| **Facts Stored** | 288+ | Student profile facts |
| **EQ Utterances** | 1,961+ | Coaching tone examples |
| **Active Students** | Multiple | Production student profiles |

### Schema Philosophy

1. **Fact-Centric Storage:** All student data stored as typed facts in `vital_facts`
2. **KB Chip Architecture:** Structured achievements in `kb_items` with graph edges
3. **Intelligence Registry:** Centralized storage of 5-level intelligence hierarchies
4. **Conversational Memory:** Full conversation history with episodic recall
5. **EQ Calibration:** Real-time emotional intelligence adaptation
6. **Provenance Tracking:** Every fact/chip has source_id and confidence

---

## 2. Schema Evolution Timeline

### v1.6 (Foundation) - November 2025

**Status:** Production-proven, battle-tested
**Focus:** Student fact storage and KB chip architecture

**Core Tables:**
- `vital_facts` (288 records) - Primary fact storage
- `kb_items` (63 records) - Structured achievements
- `fact_kinds` (104 types) - Fact taxonomy
- `conversation_state` - Assessment agent state
- `question_history` - Loop prevention

**Key Features:**
- Flexible fact storage with TEXT value column
- Confidence tracking (high/medium/low)
- Modality tiers (tier_1/tier_2/tier_3)
- KB chip state machine (Planned → In Transit → Submitted → Outcome)
- 4-phase, 27-layer assessment progression

### v2.0 (Intelligence Registry) - November 2025

**Status:** Active
**Focus:** Centralized intelligence type storage

**New Tables:**
- `intelligence_type_registry` - 5-level intelligence hierarchies

**Enhancements:**
- 45 intelligence types (7 universal + 38 domain-specific)
- Framework, tactics, techniques, chips stored in JSONB
- Metrics tracking for intelligence effectiveness
- Trigger patterns for activation
- Archetype adaptations

**Migration:** 001-014 (schema + population)

### v2.3 (EQ Enhancement) - November 2025

**Status:** Active
**Focus:** Emotional intelligence calibration

**New Tables:**
- `eq_enhancement_telemetry` - Enhancement request/response tracking
- `eq_agent_config` - Per-agent EQ settings
- `eq_coach_profiles` - Coaching personality profiles

**Enhancements:**
- 1,961+ coaching utterances with EQ cues
- Warmth, celebration, specificity metrics
- Real-time telemetry and monitoring
- Multi-coach support (Jenny, Huda, System)

**Migration:** v2.3.0_eq_enhancement.sql

### v3.0 (Universal Memory) - November 2025

**Status:** Active
**Focus:** Conversation-aware context management

**New Tables:**
- `conversation_sessions` - Session tracking across time
- `conversation_history` - Individual message storage

**Enhancements:**
- Full conversation context for LLM
- Episodic memory with session summaries
- Token management and context windowing
- Cross-agent conversation tracking
- Foreign key cascades for student deletion

**Migration:** 020_create_universal_memory_v3.sql

### v3.1 (Question Deduplication) - November 2025

**Status:** Active
**Focus:** Enhanced loop prevention with SHA-256 hashing

**Enhancements:**
- `question_hash` column for exact deduplication
- Unique constraint on (student_id, question_hash)
- Conversation context integration
- Response quality tracking

**Migration:** 021_fix_question_history_constraint.sql

---

## 3. Complete Table Catalog

### Core Student Tables (49 tables from v1.6)

| Table Name | Records | Purpose | Status |
|------------|---------|---------|--------|
| `vital_facts` | 288 | Primary fact storage | Active |
| `kb_items` | 63 | Structured achievements | Active |
| `fact_kinds` | 104 | Fact taxonomy | Active |
| `fact_kind_rules` | ~50 | Validation rules | Active |
| `facts_normalized` | 288 | Validated fact view | Active |
| `student_facts` | 0 | DEPRECATED - use vital_facts | Legacy |
| `students` | Multiple | Student registry | Active |
| `sources` | Multiple | Provenance tracking | Active |
| `conversation_state` | Multiple | Assessment state | Active |
| `question_history` | Multiple | Loop prevention | Active |
| `assessment_debug_traces` | Multiple | Debug logging | Active |
| `fact_observations` | - | Coaching observations | Active |
| `fact_priorities` | - | Critical fact ranking | Active |
| `admissions_rubric_factors` | - | Rubric mapping | Active |
| `factor_feature_map` | - | IvyScore features | Active |
| `ivyready_snapshot_factors` | - | Historical snapshots | Active |

*See [Student Tables Section](#student-tables-v16-foundation) for complete details on all 49 tables.*

### Intelligence Registry (v2.0)

| Table Name | Records | Purpose | Status |
|------------|---------|---------|--------|
| `intelligence_type_registry` | 45 | Intelligence type storage | Active |

### EQ Enhancement (v2.3)

| Table Name | Records | Purpose | Status |
|------------|---------|---------|--------|
| `eq_enhancement_telemetry` | Growing | Enhancement tracking | Active |
| `eq_agent_config` | 7 | Agent EQ settings | Active |
| `eq_coach_profiles` | 3 | Coach personalities | Active |
| `eq_utterances` | 1,961+ | Coaching examples | Active |
| `eq_calibration_stats` | Multiple | Student EQ stats | Active |

### Universal Memory (v3.0)

| Table Name | Records | Purpose | Status |
|------------|---------|---------|--------|
| `conversation_sessions` | Growing | Session tracking | Active |
| `conversation_history` | Growing | Message storage | Active |

### Total Table Count: 54 core tables

---

## 4. Student Tables (v1.6 Foundation)

### 4.1 vital_facts - Primary Fact Storage

**Purpose:** Central repository for all student profile data
**Records:** 288 facts in production
**Storage Pattern:** Flexible fact-value pairs with typed validation

```sql
CREATE TABLE vital_facts (
    -- Primary Identity
    fact_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id TEXT NOT NULL,

    -- Fact Content
    kind TEXT NOT NULL,              -- FK to fact_kinds
    value TEXT NOT NULL,             -- Flexible storage
    unit TEXT,                       -- Optional unit (%, points, hours)

    -- Temporal
    fact_date TIMESTAMPTZ,           -- When fact occurred
    created_ts TIMESTAMPTZ DEFAULT NOW(),

    -- Provenance
    source_id TEXT NOT NULL,         -- FK to sources
    extraction_method VARCHAR(50),   -- llm|manual|api

    -- Quality Metrics
    confidence TEXT CHECK (confidence IN ('high', 'medium', 'low')),
    modality TEXT,                   -- tier_1|tier_2|tier_3

    -- Parsed Values
    numeric_value INTEGER,           -- Auto-parsed for numeric facts

    -- Foreign Keys
    CONSTRAINT fk_fact_kind FOREIGN KEY (kind) REFERENCES fact_kinds(kind),
    CONSTRAINT fk_student FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    CONSTRAINT fk_source FOREIGN KEY (source_id) REFERENCES sources(source_id),

    -- Validation Constraints
    CONSTRAINT act_score_range CHECK (
        kind <> 'act_composite' OR
        numeric_value IS NULL OR
        (numeric_value >= 1 AND numeric_value <= 36)
    ),
    CONSTRAINT sat_score_range CHECK (
        kind <> 'sat_total_score' OR
        numeric_value IS NULL OR
        (numeric_value >= 200 AND numeric_value <= 1600)
    )
);

-- Indexes
CREATE INDEX idx_facts_student_date ON vital_facts(student_id, fact_date DESC);
CREATE INDEX idx_facts_kind ON vital_facts(kind);
CREATE INDEX idx_vital_facts_student_kind ON vital_facts(student_id, kind);
```

#### Sample Production Data

```sql
-- Example: Student GPA fact
fact_id: c0cb82fb-5338-4389-864c-93b2a96208e5
student_id: new-huda
kind: gpa_unweighted
value: "3.93"
numeric_value: NULL  -- Would be 3.93 if parsed as float
confidence: high
modality: tier_1
source_id: SRC-ASSESSMENT-new-huda
extraction_method: llm
fact_date: 2025-11-11 15:30:00+00
created_ts: 2025-11-11 15:30:05+00

-- Example: Test score fact
fact_id: a1b2c3d4-5678-90ab-cdef-123456789012
student_id: new-huda
kind: sat_total_score
value: "1420"
numeric_value: 1420
confidence: high
modality: tier_1
source_id: SRC-ASSESSMENT-new-huda
fact_date: 2025-10-15 00:00:00+00
```

#### Usage Patterns

```python
# Store new fact
from backend.models.fact import Fact

fact = Fact(
    student_id="new-huda",
    kind="gpa_unweighted",
    value="3.93",
    confidence="high",
    source_id="SRC-ASSESSMENT-new-huda",
    extraction_method="llm",
    modality="tier_1"
)
fact.save()

# Query facts
facts = db.execute("""
    SELECT kind, value, confidence, fact_date
    FROM vital_facts
    WHERE student_id = %s
    ORDER BY fact_date DESC
""", ["new-huda"])

# Get specific fact type (latest)
gpa = db.execute("""
    SELECT value, confidence
    FROM vital_facts
    WHERE student_id = %s AND kind = 'gpa_unweighted'
    ORDER BY fact_date DESC
    LIMIT 1
""", ["new-huda"])
```

### 4.2 kb_items - Knowledge Base Chips

**Purpose:** Structured student achievements (applications, awards, ECs, essays)
**Records:** 63 chips in production
**Storage Pattern:** State machine with graph edges

```sql
CREATE TABLE kb_items (
    -- Identity
    item_id TEXT PRIMARY KEY,
    student_id TEXT NOT NULL,

    -- Classification
    item_type TEXT NOT NULL,         -- application|award|ec|essay|program|scholarship
    subtype TEXT,                    -- e.g., "hackathon", "research", "robotics"
    title_name TEXT NOT NULL,

    -- State Machine (Tier 1)
    tier1_state TEXT NOT NULL CHECK (tier1_state IN (
        'Planned', 'In Transit', 'Submitted', 'Outcome', 'Archived'
    )),

    -- Sub-state (Tier 2)
    tier2_substate TEXT,             -- Targeted|Applied|Winner|Finalist|Rejected
    status_detail TEXT,

    -- Metrics
    key_metric_type TEXT,            -- e.g., "acceptance_rate"
    key_metric_value TEXT,           -- e.g., "4.5"
    key_metric_unit TEXT,            -- e.g., "%"

    -- Temporal
    deadline_date DATE,
    event_date DATE,
    submit_date DATE,
    outcome_date DATE,

    -- Ownership
    owner TEXT,                      -- Responsible party
    cadence TEXT,                    -- one-time|annual|quarterly

    -- Evidence
    evidence_links TEXT[],           -- URLs to proofs

    -- Provenance
    source_ref TEXT,
    confidence TEXT CHECK (confidence IN ('high', 'medium', 'low')),

    -- Graph (v8.0)
    edges JSONB,                     -- Self-learning graph relationships

    -- Timestamps
    created_ts TIMESTAMPTZ DEFAULT NOW(),
    updated_ts TIMESTAMPTZ DEFAULT NOW(),

    -- Foreign Keys
    CONSTRAINT fk_kb_student FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
);

-- Indexes
CREATE INDEX idx_kb_items_by_student ON kb_items(student_id);
CREATE INDEX idx_kb_items_edges ON kb_items USING GIN (edges);
CREATE INDEX kb_items_type_state ON kb_items(item_type, tier1_state, outcome_date);
CREATE INDEX kb_items_temporal ON kb_items(student_id, item_type, deadline_date, event_date, submit_date);
```

#### Sample Production Data

```sql
-- Example: Award chip
item_id: CHIP-AWARD-001
student_id: huda-2025
item_type: award
subtype: national_competition
title_name: "NCWIT Aspirations in Computing Winner"
tier1_state: Outcome
tier2_substate: Winner
key_metric_type: "recognition_level"
key_metric_value: "National Winner - Top 1%"
outcome_date: 2024-01-15
confidence: high
edges: {
    "requires": ["CHIP-EC-002"],  -- Leadership role that led to award
    "enables": ["CHIP-APP-005"],  -- College app narrative
    "similar_to": ["CHIP-AWARD-003"]
}

-- Example: Extracurricular chip
item_id: CHIP-EC-001
student_id: new-huda
item_type: ec
subtype: founder
title_name: "Synthoria - Educational Game Platform"
tier1_state: In Transit
tier2_substate: Active
key_metric_type: "impact"
key_metric_value: "500+ student users"
event_date: 2023-06-01  -- Started
evidence_links: ["https://synthoria.app", "https://github.com/huda/synthoria"]
```

### 4.3 fact_kinds - Fact Taxonomy

**Purpose:** Define valid fact types with descriptions
**Records:** 104 proven fact types
**Categories:** 11 categories (test scores, academics, activities, awards, etc.)

```sql
CREATE TABLE fact_kinds (
    kind TEXT PRIMARY KEY,
    description TEXT NOT NULL
);

-- All vital_facts.kind must reference this table
```

#### Fact Kind Categories (104 total)

1. **Standardized Test Scores** (8 kinds)
   - `sat_total_score`, `sat_math`, `sat_ebrw`
   - `act_composite`
   - `psat_selection_index`
   - `ap_score`

2. **Academic Performance** (18 kinds)
   - `gpa_unweighted`, `gpa_weighted`
   - `profile_grade_level`, `class_rank_percentile`
   - `profile_course_rigor`, `profile_academic_trend`

3. **Extracurricular Activities** (17 kinds)
   - `activities_leadership_role`, `activities_project_outcome`
   - `activities_game_development`, `activities_volunteer_work`

4. **Awards & Recognition** (3 kinds)
   - `award_won`, `award_level`

5. **Application Progress** (10 kinds)
   - `commonapp_submitted`, `coalition_submitted`
   - `essay_finalized`, `lor_requested`

6. **Context Facts** (24 kinds)
   - `context_conversation_history`, `context_current_situation`
   - `context_goal`, `context_personal_background`

7. **Interests & Aspirations** (8 kinds)
   - `interests_academic_interest`, `interests_career_interest`
   - `interests_technical_skill`

8. **Psychology & Motivation** (12 kinds)
   - `psychology_motivation`, `psychology_emotional_state`
   - `psychology_self_awareness`

9. **Profile Demographics** (2 kinds)
   - `profile_gender`, `profile_religion`

10. **Miscellaneous** (2 kinds)
    - `volunteer_hours`, `portfolio_demo_count`

*See [Fact Taxonomy Section](#fact-taxonomy-reference) for complete list.*

### 4.4 conversation_state - Assessment Agent State

**Purpose:** Track 4-phase, 27-layer assessment progression
**Records:** One row per active student
**State Machine:** Phase 1→2→3→4, Layer 1→27

```sql
CREATE TABLE conversation_state (
    -- Identity (Primary Key)
    student_id TEXT PRIMARY KEY,

    -- Phase/Layer Progression
    current_phase INTEGER NOT NULL DEFAULT 1,     -- 1-4
    current_layer INTEGER NOT NULL DEFAULT 1,     -- 1-27

    -- Metrics
    facts_collected INTEGER DEFAULT 0,
    message_count INTEGER DEFAULT 0,

    -- State Data (JSONB)
    state_data JSONB,                             -- Phase-specific metadata

    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),

    -- Foreign Keys
    CONSTRAINT fk_conv_student FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
);
```

#### Phase Progression Rules

| Phase | Layers | Min Facts | Transition Gate |
|-------|--------|-----------|-----------------|
| 1 (Foundation) | 1-7 | 25 | Complete all 7 layers |
| 2 (Deep Dive) | 8-15 | 50 | Complete layers 8-15 |
| 3 (Synthesis) | 16-21 | 85 | Complete layers 16-21 |
| 4 (Recommendations) | 22-27 | 100+ | Assessment complete |

#### Layer Definitions (27 layers)

**Phase 1: Foundation (Layers 1-7)**
1. Basic Profile (grade, school, GPA)
2. Academic Performance (courses, scores)
3. Extracurriculars (activities, roles)
4. Interests (academic, career)
5. Testing Status (SAT/ACT taken/planned)
6. Awards (recognition, competitions)
7. Context (goals, situation)

**Phase 2: Deep Dive (Layers 8-15)**
8. Leadership Deep Dive
9. Project Details
10. Academic Rigor
11. Testing Strategy
12. Award Impact
13. Activity Time Commitment
14. Passion Validation
15. Challenge Navigation

**Phase 3: Synthesis (Layers 16-21)**
16. Narrative Arc Identification
17. Spike Validation
18. Weakness Gap Analysis
19. Timeline Feasibility
20. Resource Assessment
21. Parent/School Support

**Phase 4: Recommendations (Layers 22-27)**
22. IvyScore Calculation
23. College List Strategy
24. Summer Program Recommendations
25. Award Target Identification
26. Essay Topic Suggestions
27. Game Plan Summary

### 4.5 question_history - Loop Prevention (v3.1)

**Purpose:** Prevent asking duplicate questions using SHA-256 hashing
**Records:** Growing with each question asked
**Deduplication:** Unique constraint on (student_id, question_hash)

```sql
CREATE TABLE question_history (
    -- Identity
    question_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id VARCHAR(255) NOT NULL,

    -- Question Content
    question_text TEXT NOT NULL,
    normalized_text TEXT NOT NULL,       -- Cleaned for similarity
    question_hash VARCHAR(64),           -- SHA-256 for exact deduplication (v3.1)

    -- Context (v3.0)
    conversation_id UUID,                -- FK to conversation_sessions
    phase INTEGER,
    layer INTEGER,

    -- Categorization
    priority VARCHAR(10),                -- high|medium|low
    category VARCHAR(50),                -- academics|activities|testing|etc

    -- Response Tracking (v3.0)
    student_response TEXT,
    response_quality FLOAT,              -- 0.0-1.0 quality score
    facts_extracted INTEGER,
    answered_at TIMESTAMP,

    -- Timestamp
    asked_at TIMESTAMP DEFAULT NOW(),

    -- Foreign Keys
    CONSTRAINT fk_student_q FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    CONSTRAINT fk_conversation_q FOREIGN KEY (conversation_id) REFERENCES conversation_sessions(conversation_id) ON DELETE CASCADE,

    -- v3.1: Deduplication constraint
    CONSTRAINT unique_student_question_hash UNIQUE (student_id, question_hash)
);

-- Indexes
CREATE UNIQUE INDEX idx_question_hash
    ON question_history(student_id, question_hash)
    WHERE question_hash IS NOT NULL;

CREATE INDEX idx_question_student_time ON question_history(student_id, asked_at DESC);
CREATE INDEX idx_question_conversation ON question_history(conversation_id, asked_at);
CREATE INDEX idx_question_normalized ON question_history(normalized_text);
```

#### Question Deduplication Logic (v3.1)

```python
import hashlib

def generate_question_hash(question: str) -> str:
    """Generate SHA-256 hash for exact deduplication."""
    normalized = question.lower().strip()
    return hashlib.sha256(normalized.encode()).hexdigest()

def is_question_asked(student_id: str, question: str) -> bool:
    """Check if question was already asked."""
    question_hash = generate_question_hash(question)

    result = db.execute("""
        SELECT EXISTS(
            SELECT 1 FROM question_history
            WHERE student_id = %s AND question_hash = %s
        )
    """, [student_id, question_hash])

    return result[0][0]

# Usage in agent
if not is_question_asked(student_id, question):
    # Ask question
    db.execute("""
        INSERT INTO question_history (student_id, question_text, normalized_text, question_hash, phase, layer)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, [student_id, question, normalize(question), generate_question_hash(question), phase, layer])
else:
    # Skip question, ask alternative
    pass
```

### 4.6 assessment_debug_traces - Debug Logging

**Purpose:** Comprehensive debug logging for assessment agent
**Records:** Growing with each interaction
**Categories:** 10 debug categories

```sql
CREATE TABLE assessment_debug_traces (
    -- Identity
    trace_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id TEXT NOT NULL,

    -- Debug Info
    category TEXT NOT NULL,              -- STATE|INTEL|PHASE|DB|LLM|QUESTION|FACT|WELCOME|MESSAGE|API
    message TEXT NOT NULL,
    data JSONB,                          -- Structured debug data

    -- Timestamp
    created_ts TIMESTAMPTZ DEFAULT NOW(),

    -- Foreign Keys
    CONSTRAINT fk_trace_student FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
);

-- Index
CREATE INDEX idx_traces_student_time ON assessment_debug_traces(student_id, created_ts DESC);
CREATE INDEX idx_traces_category ON assessment_debug_traces(category);
```

#### Debug Categories

1. **STATE:** Conversation state changes (phase, layer, facts)
2. **INTEL:** Intelligence type activation and extraction
3. **PHASE:** Phase transition gates and validation
4. **DB:** Database operations (insert, update, query)
5. **LLM:** Claude API calls (system prompt, messages, response)
6. **QUESTION:** Question generation and tracking
7. **FACT:** Fact extraction and storage
8. **WELCOME:** Welcome message logic
9. **MESSAGE:** Message construction and formatting
10. **API:** API endpoint hits and responses

---

## 5. Intelligence Registry (v2.0)

### 5.1 intelligence_type_registry - Intelligence Types

**Purpose:** Centralized storage of 5-level intelligence hierarchies
**Records:** 45 intelligence types (7 universal + 38 domain-specific)
**Storage Pattern:** JSONB for framework, tactics, techniques

```sql
CREATE TABLE intelligence_type_registry (
    -- Level 1: Identity
    type_id TEXT PRIMARY KEY,            -- TYPE-001, TYPE-005, etc.
    name TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN ('UNIVERSAL', 'DOMAIN_SPECIFIC')),
    domain TEXT,                         -- NULL for universal, 'assessment'|'gameplan' for domain
    version TEXT NOT NULL DEFAULT '1.0.0',

    -- Level 2: Framework (Mental Model)
    framework_id TEXT,
    framework_name TEXT,
    framework_description TEXT,
    framework_data JSONB,                -- {core_principle, mental_model, dimensions}

    -- Level 3: Tactics (Executable Procedures)
    tactics JSONB,                       -- [{name, when, expected_outcome, process}]

    -- Level 4: Techniques (Atomic Actions)
    techniques JSONB,                    -- [{name, input, process, output}]

    -- Level 5: Chips (Knowledge Artifacts)
    chip_ids TEXT[],                     -- Array of framework chip IDs

    -- Metadata
    metrics JSONB,                       -- Effectiveness scores, usage counts
    triggers JSONB,                      -- Activation patterns
    provenance JSONB,                    -- Source transcripts, validation
    archetype_adaptations JSONB,        -- Archetype-specific adaptations

    -- Status
    status TEXT DEFAULT 'active' CHECK (status IN ('active', 'deprecated', 'testing')),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by TEXT,
    updated_by TEXT
);

-- Indexes
CREATE INDEX idx_intelligence_type_category ON intelligence_type_registry(category);
CREATE INDEX idx_intelligence_type_domain ON intelligence_type_registry(domain);
CREATE INDEX idx_intelligence_type_status ON intelligence_type_registry(status);
```

#### Universal Intelligence Types (7 types)

| Type ID | Name | Framework | Purpose |
|---------|------|-----------|---------|
| TYPE-001 | Fact Extraction | Atomic Fact Extraction | Extract student facts from conversation |
| TYPE-002 | Gap Analysis | Gap Prioritization Matrix | Identify profile weaknesses |
| TYPE-003 | Timeline Architecture | Time Mathematics | Calculate feasible timelines |
| TYPE-004 | Multi-Path Planning | Convergence Mapping | Design parallel action paths |
| TYPE-005 | Narrative Synthesis | Story Arc Engineering | Build compelling narratives |
| TYPE-006 | Question Generation | Socratic Inquiry Engine | Generate deep questions |
| TYPE-007 | Phase Management | State Machine Control | Manage conversation flow |

#### Domain-Specific Intelligence Types (38 types)

**Assessment Domain (6 types)**
- TYPE-080: Four-Phase Assessment Flow
- TYPE-081: IvyScore Calculation
- TYPE-082: Gap Analysis Engine
- TYPE-083: Potential Indicator Extraction
- TYPE-084: Mode Switching Engine (Q&A ↔ Coaching)
- TYPE-085: Rubric Scoring Engine

**GamePlan Domain (8 types)**
- TYPE-010: Game Plan Synthesis
- TYPE-011: Weak Spot Prioritization
- TYPE-012: Quarterly Adaptation
- TYPE-013: EC Portfolio Optimization
- TYPE-014: Narrative Synthesis
- TYPE-015: Impact Engineering
- TYPE-016: Task Multiplication
- TYPE-017: Formalization Ladder

**Execution Domain (6 types)**
- TYPE-049: Execution Ladder Navigation
- TYPE-050: Outcome Engineering
- TYPE-051: Task Decomposition
- TYPE-052: Portfolio Operating Cadence
- TYPE-053: Time Architecture
- TYPE-054: Metric Ladder

**Awards Domain (6 types)**
- TYPE-022: Award Strategy Orchestration
- TYPE-024: Award Tier Classification
- TYPE-025: Content Recycling Matrix
- TYPE-026: 70-20-10 Rule
- TYPE-056: Level of Recognition (LoR) Engineering
- TYPE-057: Proof Engineering

**Programs Domain (6 types)**
- TYPE-028: Program Selection Matrix
- TYPE-029: Program Application Strategy
- TYPE-030: Cost-Benefit Intelligence
- TYPE-031: Program Competition Cascade
- TYPE-058: Application Mastery Rail
- TYPE-060: Seasonal Energy Allocation

**Extracurriculars Domain (3 types)**
- TYPE-061: Multi-Agent Delegation
- TYPE-062: Qualitative Transformation
- TYPE-063: Progress Velocity

**Scholarships Domain (3 types)**
- TYPE-031: Scholarship Selection Matrix
- TYPE-032: Application Timeline Strategy
- TYPE-033: Financial Aid Intelligence

#### Example: Universal Intelligence Type

```json
{
    "type_id": "TYPE-001",
    "name": "Atomic Fact Extraction",
    "category": "UNIVERSAL",
    "domain": null,
    "version": "1.0.0",
    "framework_id": "FW-001",
    "framework_name": "Fact Extraction Framework",
    "framework_description": "Extract student facts from natural conversation",
    "framework_data": {
        "core_principle": "Every statement contains typed facts",
        "mental_model": "Parse → Classify → Validate → Store",
        "dimensions": [
            "Fact Kind Recognition",
            "Value Extraction",
            "Confidence Scoring",
            "Provenance Tracking"
        ]
    },
    "tactics": [
        {
            "name": "Named Entity Recognition",
            "when": "Student mentions specific names/numbers/dates",
            "expected_outcome": "Extract typed entities",
            "process": "Use NER + fact_kinds lookup → classify → validate"
        },
        {
            "name": "Implicit Fact Inference",
            "when": "Student implies fact without stating directly",
            "expected_outcome": "Infer fact with medium confidence",
            "process": "Contextual reasoning → fact generation → confidence=medium"
        }
    ],
    "techniques": [
        {
            "name": "GPA Parsing",
            "input": "\"I have a 3.93 GPA\"",
            "process": "Regex \\d\\.\\d{1,2} → validate range 0.0-4.0",
            "output": {
                "kind": "gpa_unweighted",
                "value": "3.93",
                "confidence": "high"
            }
        }
    ],
    "chip_ids": ["CHIP-FACT-001", "CHIP-FACT-002"],
    "metrics": {
        "accuracy": 0.94,
        "usage_count": 1523,
        "avg_facts_per_use": 3.2
    },
    "triggers": {
        "activation_patterns": [
            "Student provides personal information",
            "Student mentions achievement/activity",
            "Student discusses academic performance"
        ]
    },
    "status": "active"
}
```

---

## 6. EQ Enhancement Tables (v2.3)

### 6.1 eq_enhancement_telemetry - Enhancement Tracking

**Purpose:** Track every EQ enhancement request/response for monitoring
**Records:** Growing with each enhancement
**Metrics:** Warmth, specificity, celebration, latency

```sql
CREATE TABLE eq_enhancement_telemetry (
    id SERIAL PRIMARY KEY,
    request_id UUID DEFAULT gen_random_uuid(),

    -- Context
    agent_type VARCHAR(50),
    session_type VARCHAR(50),
    coach VARCHAR(50),
    student_id VARCHAR(255),
    session_id VARCHAR(255),

    -- Content
    original_content TEXT,
    enhanced_content TEXT,
    original_length INT,
    enhanced_length INT,

    -- EQ Metrics
    cues_applied JSONB,
    move_type VARCHAR(100),
    examples_used JSONB,
    warmth_score NUMERIC(3,2),           -- 0.00-1.00
    specificity_score NUMERIC(3,2),      -- 0.00-1.00
    celebration_detected BOOLEAN,
    celebration_rate NUMERIC(4,3),       -- 0.000-1.000

    -- Performance
    enhancement_time_ms INT,
    confidence NUMERIC(3,2),
    error_message TEXT,

    -- Metadata
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX idx_telemetry_student_session
    ON eq_enhancement_telemetry(student_id, session_id, created_at DESC);
CREATE INDEX idx_telemetry_agent_date
    ON eq_enhancement_telemetry(agent_type, created_at DESC);
CREATE INDEX idx_telemetry_performance
    ON eq_enhancement_telemetry(enhancement_time_ms, created_at DESC);
```

### 6.2 eq_agent_config - Agent EQ Settings

**Purpose:** Per-agent EQ configuration and feature flags
**Records:** 7 agents (assessment, gameplan, execution, awards, ECs, programs, scholarships)

```sql
CREATE TABLE eq_agent_config (
    agent_type VARCHAR(50) PRIMARY KEY,
    enabled BOOLEAN DEFAULT true,
    default_coach VARCHAR(50) DEFAULT 'jenny',

    -- Target Metrics
    target_warmth NUMERIC(3,2) DEFAULT 0.85,
    target_celebration NUMERIC(3,2) DEFAULT 0.11,
    target_specificity NUMERIC(3,2) DEFAULT 0.92,

    -- Response Constraints
    min_response_length INT DEFAULT 60,
    max_response_length INT DEFAULT 120,

    -- Performance
    cache_enabled BOOLEAN DEFAULT true,

    -- Additional Config
    config JSONB,

    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Seed data
INSERT INTO eq_agent_config (agent_type, enabled, default_coach) VALUES
    ('assessment', true, 'jenny'),
    ('gameplan', true, 'jenny'),
    ('execution', true, 'jenny'),
    ('awards', true, 'jenny'),
    ('extracurriculars', true, 'jenny'),
    ('programs', true, 'jenny'),
    ('scholarships', true, 'jenny');
```

### 6.3 eq_coach_profiles - Coach Personalities

**Purpose:** Define coaching personalities (Jenny, Huda, System)
**Records:** 3 coaches

```sql
CREATE TABLE eq_coach_profiles (
    coach_name VARCHAR(50) PRIMARY KEY,
    display_name VARCHAR(100),
    description TEXT,

    -- EQ Baselines
    warmth_baseline NUMERIC(3,2) DEFAULT 0.85,
    celebration_rate NUMERIC(3,2) DEFAULT 0.11,
    specificity_baseline NUMERIC(3,2) DEFAULT 0.92,

    -- Style
    response_style VARCHAR(50) DEFAULT 'professional',
    active BOOLEAN DEFAULT true,

    -- Profile Data
    profile_data JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Seed data
INSERT INTO eq_coach_profiles (coach_name, display_name, description, warmth_baseline, celebration_rate, specificity_baseline, response_style, active) VALUES
    ('jenny', 'Jenny', 'Warm Stanford college admissions coach with professional tone', 0.85, 0.11, 0.92, 'professional', true),
    ('huda', 'Huda', 'Peer mentor with casual, relatable style', 0.90, 0.15, 0.88, 'casual', false),
    ('system', 'System', 'Neutral system responses (fallback)', 0.50, 0.00, 0.70, 'neutral', true);
```

### 6.4 eq_utterances - Coaching Examples

**Purpose:** Real coaching utterances with EQ cues for training
**Records:** 1,961+ utterances from transcripts
**Source:** Extracted from Huda game plan sessions

```sql
-- Table exists in v1.6, enhanced with indexes in v2.3
CREATE TABLE eq_utterances (
    id SERIAL PRIMARY KEY,
    set_id TEXT,
    speaker TEXT,              -- Jenny|Student|System
    turn_index INT,
    utterance TEXT,
    move_type TEXT,            -- question|celebration|guidance|reflection
    cues JSONB,                -- {warmth, celebration, specificity, name_use}
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- v2.3 Performance Indexes
CREATE INDEX idx_eq_utterances_jenny_warmth
    ON eq_utterances(speaker, ((cues->>'warmth')::boolean))
    WHERE speaker = 'Jenny' AND (cues->>'warmth')::boolean = true;

CREATE INDEX idx_eq_utterances_jenny_celebration
    ON eq_utterances(speaker, ((cues->>'celebration')::boolean))
    WHERE speaker = 'Jenny' AND (cues->>'celebration')::boolean = true;

CREATE INDEX idx_eq_utterances_move_speaker
    ON eq_utterances(move_type, speaker);
```

#### EQ Cues Tracked

```json
{
    "warmth": true,           // Warm, encouraging tone
    "celebration": true,      // Celebrates student achievements
    "specificity": true,      // References specific student details
    "name_use": true,         // Uses student's name
    "empathy": true,          // Shows understanding/empathy
    "validation": true        // Validates student feelings/efforts
}
```

---

## 7. Conversation Memory Tables (v3.0)

### 7.1 conversation_sessions - Session Tracking

**Purpose:** Track conversation sessions across time for episodic memory
**Records:** One row per conversation session
**Features:** Status, phase/layer, summary, token management

```sql
CREATE TABLE conversation_sessions (
    -- Primary Keys
    conversation_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id VARCHAR(255) NOT NULL,
    agent_type VARCHAR(50) NOT NULL CHECK (agent_type IN (
        'assessment', 'gameplan', 'execution', 'awards',
        'extracurriculars', 'programs', 'scholarships'
    )),

    -- Session State
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'paused', 'completed')),
    phase INTEGER DEFAULT 1,
    layer INTEGER DEFAULT 1,

    -- Summary (Episodic Memory)
    session_summary TEXT,              -- Summary for recall
    key_outcomes JSONB,                -- Important outcomes

    -- Timestamps
    started_at TIMESTAMP DEFAULT NOW(),
    last_message_at TIMESTAMP,
    completed_at TIMESTAMP,

    -- Token Management
    total_tokens_used INTEGER DEFAULT 0,

    -- Foreign Keys
    CONSTRAINT fk_student FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
);

-- Indexes
CREATE INDEX idx_sessions_student_active
    ON conversation_sessions(student_id, status)
    WHERE status = 'active';

CREATE INDEX idx_sessions_student_time
    ON conversation_sessions(student_id, started_at DESC);
```

#### Usage Example

```python
# Start new conversation
session = db.execute("""
    INSERT INTO conversation_sessions (student_id, agent_type, status, phase, layer)
    VALUES (%s, %s, 'active', 1, 1)
    RETURNING conversation_id
""", [student_id, 'assessment'])
conversation_id = session[0][0]

# Update session on each interaction
db.execute("""
    UPDATE conversation_sessions
    SET last_message_at = NOW(),
        total_tokens_used = total_tokens_used + %s,
        phase = %s,
        layer = %s
    WHERE conversation_id = %s
""", [tokens_used, current_phase, current_layer, conversation_id])

# Complete session
db.execute("""
    UPDATE conversation_sessions
    SET status = 'completed',
        completed_at = NOW(),
        session_summary = %s,
        key_outcomes = %s
    WHERE conversation_id = %s
""", [summary, json.dumps(outcomes), conversation_id])
```

### 7.2 conversation_history - Message Storage

**Purpose:** Store individual messages within conversations for LLM context
**Records:** One row per message (user/assistant/system)
**Features:** Full conversation history, facts extracted, intelligence used

```sql
CREATE TABLE conversation_history (
    -- Primary Keys
    message_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL,
    student_id VARCHAR(255) NOT NULL,

    -- Message Content
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    message_index INTEGER NOT NULL,    -- Order within conversation

    -- Metadata
    agent_type VARCHAR(50),
    phase INTEGER,
    layer INTEGER,
    facts_extracted INTEGER DEFAULT 0,
    intelligence_used JSONB,           -- Array of intelligence type IDs used

    -- Context Window Management
    tokens_used INTEGER,
    context_included JSONB,            -- Which prior messages were in context

    -- Timestamp
    created_at TIMESTAMP DEFAULT NOW(),

    -- Foreign Keys
    CONSTRAINT fk_conversation FOREIGN KEY (conversation_id) REFERENCES conversation_sessions(conversation_id) ON DELETE CASCADE,
    CONSTRAINT fk_student_msg FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
);

-- Indexes
CREATE INDEX idx_history_conversation
    ON conversation_history(conversation_id, message_index);

CREATE INDEX idx_history_student_time
    ON conversation_history(student_id, created_at DESC);

CREATE INDEX idx_history_role
    ON conversation_history(student_id, role, created_at DESC);
```

#### Usage Example

```python
# Add user message
db.execute("""
    INSERT INTO conversation_history (
        conversation_id, student_id, role, content, message_index, agent_type, phase, layer
    ) VALUES (%s, %s, 'user', %s, %s, %s, %s, %s)
""", [conversation_id, student_id, user_message, message_index, agent_type, phase, layer])

# Add assistant response
db.execute("""
    INSERT INTO conversation_history (
        conversation_id, student_id, role, content, message_index,
        agent_type, phase, layer, facts_extracted, intelligence_used, tokens_used
    ) VALUES (%s, %s, 'assistant', %s, %s, %s, %s, %s, %s, %s, %s)
""", [conversation_id, student_id, response, message_index + 1, agent_type,
      phase, layer, facts_count, json.dumps(intel_types), tokens])

# Get conversation context (last N messages)
messages = db.execute("""
    SELECT role, content, created_at
    FROM conversation_history
    WHERE conversation_id = %s
    ORDER BY message_index DESC
    LIMIT %s
""", [conversation_id, max_messages])
```

### 7.3 Database Function: get_conversation_context

**Purpose:** Return formatted messages for Claude API

```sql
CREATE OR REPLACE FUNCTION get_conversation_context(
    p_student_id VARCHAR(255),
    p_agent_type VARCHAR(50),
    p_max_messages INTEGER DEFAULT 20
)
RETURNS TABLE (
    role VARCHAR(20),
    content TEXT,
    created_at TIMESTAMP
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        ch.role,
        ch.content,
        ch.created_at
    FROM conversation_sessions cs
    JOIN conversation_history ch ON cs.conversation_id = ch.conversation_id
    WHERE cs.student_id = p_student_id
        AND cs.agent_type = p_agent_type
        AND cs.status = 'active'
    ORDER BY ch.message_index DESC
    LIMIT p_max_messages;
END;
$$ LANGUAGE plpgsql;
```

#### Usage in Agent

```python
from backend.utils.claude_client import get_claude_client

# Get conversation context
context = db.execute("""
    SELECT * FROM get_conversation_context(%s, %s, 20)
""", [student_id, 'assessment'])

# Format for Claude API
messages = [
    {"role": row['role'], "content": row['content']}
    for row in reversed(context)  # Oldest to newest
]

# Call Claude with full context
claude = get_claude_client()
response = claude.chat(
    system=system_prompt,
    messages=messages + [{"role": "user", "content": user_message}]
)
```

---

## 8. Question Deduplication (v3.1)

### Enhanced question_history with SHA-256 Hashing

**Purpose:** Prevent exact duplicate questions using cryptographic hash
**Method:** SHA-256 hash of normalized question
**Constraint:** Unique (student_id, question_hash)

```sql
-- v3.1 Enhancement: Add question_hash column
ALTER TABLE question_history
ADD COLUMN question_hash VARCHAR(64);

-- Add unique constraint
ALTER TABLE question_history
ADD CONSTRAINT unique_student_question_hash
UNIQUE (student_id, question_hash);

-- Add index for performance
CREATE INDEX idx_question_hash ON question_history(question_hash);
```

### Deduplication Algorithm

```python
import hashlib

class QuestionTracker:
    """Track questions to prevent loops using SHA-256 hashing."""

    def __init__(self, student_id: str):
        self.student_id = student_id

    def generate_hash(self, question: str) -> str:
        """Generate SHA-256 hash for exact deduplication."""
        # Normalize: lowercase, strip whitespace
        normalized = question.lower().strip()
        # Generate hash
        return hashlib.sha256(normalized.encode()).hexdigest()

    def is_question_asked(self, question: str) -> bool:
        """Check if question was already asked."""
        question_hash = self.generate_hash(question)

        result = db.execute("""
            SELECT EXISTS(
                SELECT 1 FROM question_history
                WHERE student_id = %s AND question_hash = %s
            )
        """, [self.student_id, question_hash])

        return result[0][0]

    def add_question(
        self,
        question: str,
        conversation_id: str,
        phase: int,
        layer: int
    ):
        """Add question to history with hash."""
        question_hash = self.generate_hash(question)
        normalized = question.lower().strip()

        try:
            db.execute("""
                INSERT INTO question_history (
                    student_id, question_text, normalized_text,
                    question_hash, conversation_id, phase, layer
                ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, [
                self.student_id, question, normalized,
                question_hash, conversation_id, phase, layer
            ])
        except db.IntegrityError:
            # Duplicate question_hash - already asked
            return False

        return True
```

### Usage in Assessment Agent

```python
def generate_next_question(self, context: dict) -> str:
    """Generate next question, ensuring no duplicates."""
    tracker = QuestionTracker(self.student_id)

    # Generate candidate question
    question = self._llm_generate_question(context)

    # Check if asked before
    if tracker.is_question_asked(question):
        # Try alternative question
        question = self._llm_generate_alternative(context, question)

        if tracker.is_question_asked(question):
            # Skip question entirely, move to next layer
            return None

    # Add to history
    tracker.add_question(
        question=question,
        conversation_id=self.conversation_id,
        phase=self.current_phase,
        layer=self.current_layer
    )

    return question
```

---

## 9. Complete ER Diagram

### Entity Relationship Diagram (ASCII Art)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          IVYLEVEL DATABASE v3.1                             │
│                         54 Core Tables + Relationships                      │
└─────────────────────────────────────────────────────────────────────────────┘

┌──────────────┐
│  students    │ (Student Registry)
│──────────────│
│ student_id   │ PK ────┬───────────────────────────────────────────────┐
│ email        │        │                                               │
│ full_name    │        │                                               │
│ created_at   │        │                                               │
│ metadata     │        │                                               │
└──────────────┘        │                                               │
                        │                                               │
                        │ ON DELETE CASCADE                             │
                        │                                               │
        ┌───────────────┼───────────────────────────────────────────────┼──────────────┐
        │               │                                               │              │
        ▼               ▼                                               ▼              ▼
┌──────────────┐ ┌──────────────┐                              ┌──────────────┐ ┌────────────────┐
│ vital_facts  │ │  kb_items    │                              │conversation_ │ │ conversation_  │
│──────────────│ │──────────────│                              │  sessions    │ │   history      │
│ fact_id      │ │ item_id      │ PK                           │──────────────│ │────────────────│
│ student_id   │ │ student_id   │ FK ──┐                       │conversation_ │ │ message_id     │
│ kind         │ │ item_type    │      │                       │  id          │ │ conversation_  │
│ value        │ │ title_name   │      │                       │ student_id   │ │  id            │
│ confidence   │ │ tier1_state  │      │                       │ agent_type   │ │ student_id     │
│ modality     │ │ tier2_substate│     │                       │ status       │ │ role           │
│ fact_date    │ │ deadline_date│      │                       │ phase        │ │ content        │
│ source_id    │ │ outcome_date │      │                       │ layer        │ │ message_index  │
│ created_ts   │ │ edges        │ JSONB│                       │ started_at   │ │ facts_extracted│
└──────┬───────┘ │ confidence   │      │                       │ completed_at │ │ created_at     │
       │         │ created_ts   │      │                       └──────┬───────┘ └────────┬───────┘
       │         └──────────────┘      │                              │                  │
       │                               │                              │ 1:N              │
       │ FK                            │                              └──────────────────┘
       │                               │
       ▼                               │
┌──────────────┐                       │
│ fact_kinds   │                       │
│──────────────│                       │
│ kind         │ PK ◄──────────────────┘
│ description  │
└──────────────┘
       ▲
       │ FK
       │
┌──────────────┐
│ fact_kind_   │
│   rules      │
│──────────────│
│ kind         │ PK,FK
│ datatype     │
│ min_numeric  │
│ max_numeric  │
│ enum_values  │
└──────────────┘

┌──────────────────┐
│ question_history │ (v3.1 Enhanced)
│──────────────────│
│ question_id      │ PK
│ student_id       │ FK ───┐
│ question_text    │       │
│ normalized_text  │       │
│ question_hash    │ SHA256│ (UNIQUE student_id, question_hash)
│ conversation_id  │ FK    │
│ phase            │       │
│ layer            │       │
│ asked_at         │       │
└──────────────────┘       │
                           │
┌──────────────────┐       │
│conversation_state│       │
│──────────────────│       │
│ student_id       │ PK,FK │
│ current_phase    │       │
│ current_layer    │       │
│ facts_collected  │       │
│ message_count    │       │
│ state_data       │ JSONB │
│ updated_at       │       │
└──────────────────┘       │
                           │
┌─────────────────────────┐│
│intelligence_type_registry││ (v2.0)
│─────────────────────────││
│ type_id                 ││ PK
│ name                    ││
│ category                ││ UNIVERSAL|DOMAIN_SPECIFIC
│ domain                  ││
│ framework_data          ││ JSONB
│ tactics                 ││ JSONB
│ techniques              ││ JSONB
│ chip_ids                ││ TEXT[]
│ metrics                 ││ JSONB
│ status                  ││
└─────────────────────────┘│
                           │
┌─────────────────────────┐│
│ eq_enhancement_telemetry││ (v2.3)
│─────────────────────────││
│ id                      ││ PK
│ agent_type              ││
│ student_id              ││ FK
│ original_content        ││
│ enhanced_content        ││
│ warmth_score            ││
│ celebration_rate        ││
│ enhancement_time_ms     ││
│ created_at              ││
└─────────────────────────┘│
                           │
┌─────────────────────────┐│
│ eq_agent_config         ││ (v2.3)
│─────────────────────────││
│ agent_type              ││ PK
│ enabled                 ││
│ default_coach           ││
│ target_warmth           ││
│ target_celebration      ││
│ target_specificity      ││
└─────────────────────────┘│
                           │
┌─────────────────────────┐│
│ eq_coach_profiles       ││ (v2.3)
│─────────────────────────││
│ coach_name              ││ PK
│ warmth_baseline         ││
│ celebration_rate        ││
│ response_style          ││
└─────────────────────────┘│

┌──────────────┐
│ sources      │ (Provenance)
│──────────────│
│ source_id    │ PK ◄──────────┐
│ source_type  │               │
│ created_ts   │               │
│ metadata     │               │
└──────────────┘               │
                               │ FK
                               │
                        ┌──────┴───────┐
                        │ vital_facts  │
                        │ source_id    │
                        └──────────────┘

LEGEND:
  ──────  One-to-Many relationship
  PK      Primary Key
  FK      Foreign Key
  JSONB   JSON Binary storage
  TEXT[]  Array of text
```

### Table Relationships Summary

```
students
  ├─→ vital_facts (ON DELETE CASCADE)
  │     └─→ fact_kinds (RESTRICT)
  │           └─→ fact_kind_rules (RESTRICT)
  ├─→ kb_items (ON DELETE CASCADE)
  ├─→ conversation_state (ON DELETE CASCADE)
  ├─→ conversation_sessions (ON DELETE CASCADE)
  │     └─→ conversation_history (ON DELETE CASCADE)
  ├─→ question_history (ON DELETE CASCADE)
  │     └─→ conversation_sessions (ON DELETE CASCADE)
  ├─→ assessment_debug_traces (ON DELETE CASCADE)
  └─→ eq_enhancement_telemetry (ON DELETE SET NULL)

sources
  └─→ vital_facts.source_id (RESTRICT)

intelligence_type_registry
  └─→ (No direct FK relationships - referenced by agents)

eq_agent_config
  └─→ (No FK relationships)

eq_coach_profiles
  └─→ (No FK relationships)
```

---

## 10. Indexes and Constraints

### Primary Indexes

```sql
-- vital_facts
CREATE INDEX idx_facts_student_date ON vital_facts(student_id, fact_date DESC);
CREATE INDEX idx_facts_kind ON vital_facts(kind);
CREATE INDEX idx_vital_facts_student_kind ON vital_facts(student_id, kind);

-- kb_items
CREATE INDEX idx_kb_items_by_student ON kb_items(student_id);
CREATE INDEX idx_kb_items_edges ON kb_items USING GIN (edges);
CREATE INDEX kb_items_type_state ON kb_items(item_type, tier1_state, outcome_date);
CREATE INDEX kb_items_temporal ON kb_items(student_id, item_type, deadline_date, event_date);

-- conversation_sessions (v3.0)
CREATE INDEX idx_sessions_student_active ON conversation_sessions(student_id, status) WHERE status = 'active';
CREATE INDEX idx_sessions_student_time ON conversation_sessions(student_id, started_at DESC);

-- conversation_history (v3.0)
CREATE INDEX idx_history_conversation ON conversation_history(conversation_id, message_index);
CREATE INDEX idx_history_student_time ON conversation_history(student_id, created_at DESC);
CREATE INDEX idx_history_role ON conversation_history(student_id, role, created_at DESC);

-- question_history (v3.1)
CREATE UNIQUE INDEX idx_question_hash ON question_history(student_id, question_hash) WHERE question_hash IS NOT NULL;
CREATE INDEX idx_question_student_time ON question_history(student_id, asked_at DESC);
CREATE INDEX idx_question_conversation ON question_history(conversation_id, asked_at);

-- intelligence_type_registry (v2.0)
CREATE INDEX idx_intelligence_type_category ON intelligence_type_registry(category);
CREATE INDEX idx_intelligence_type_domain ON intelligence_type_registry(domain);
CREATE INDEX idx_intelligence_type_status ON intelligence_type_registry(status);

-- eq_enhancement_telemetry (v2.3)
CREATE INDEX idx_telemetry_student_session ON eq_enhancement_telemetry(student_id, session_id, created_at DESC);
CREATE INDEX idx_telemetry_agent_date ON eq_enhancement_telemetry(agent_type, created_at DESC);
CREATE INDEX idx_telemetry_performance ON eq_enhancement_telemetry(enhancement_time_ms, created_at DESC);

-- eq_utterances (v2.3)
CREATE INDEX idx_eq_utterances_jenny_warmth ON eq_utterances(speaker, ((cues->>'warmth')::boolean)) WHERE speaker = 'Jenny';
CREATE INDEX idx_eq_utterances_move_speaker ON eq_utterances(move_type, speaker);
```

### Check Constraints

```sql
-- vital_facts
ALTER TABLE vital_facts ADD CONSTRAINT sat_score_range
  CHECK (kind <> 'sat_total_score' OR numeric_value IS NULL OR (numeric_value >= 200 AND numeric_value <= 1600));

ALTER TABLE vital_facts ADD CONSTRAINT act_score_range
  CHECK (kind <> 'act_composite' OR numeric_value IS NULL OR (numeric_value >= 1 AND numeric_value <= 36));

ALTER TABLE vital_facts ADD CONSTRAINT confidence_check
  CHECK (confidence IN ('high', 'medium', 'low'));

-- kb_items
ALTER TABLE kb_items ADD CONSTRAINT kb_items_tier1_state_check
  CHECK (tier1_state IN ('Planned', 'In Transit', 'Submitted', 'Outcome', 'Archived'));

ALTER TABLE kb_items ADD CONSTRAINT kb_items_confidence_check
  CHECK (confidence IN ('high', 'medium', 'low'));

-- conversation_sessions
ALTER TABLE conversation_sessions ADD CONSTRAINT status_check
  CHECK (status IN ('active', 'paused', 'completed'));

ALTER TABLE conversation_sessions ADD CONSTRAINT agent_type_check
  CHECK (agent_type IN ('assessment', 'gameplan', 'execution', 'awards', 'extracurriculars', 'programs', 'scholarships'));

-- conversation_history
ALTER TABLE conversation_history ADD CONSTRAINT role_check
  CHECK (role IN ('user', 'assistant', 'system'));

-- intelligence_type_registry
ALTER TABLE intelligence_type_registry ADD CONSTRAINT category_check
  CHECK (category IN ('UNIVERSAL', 'DOMAIN_SPECIFIC'));

ALTER TABLE intelligence_type_registry ADD CONSTRAINT status_check
  CHECK (status IN ('active', 'deprecated', 'testing'));
```

### Unique Constraints

```sql
-- students
ALTER TABLE students ADD CONSTRAINT unique_email UNIQUE (email);

-- question_history (v3.1)
ALTER TABLE question_history ADD CONSTRAINT unique_student_question_hash UNIQUE (student_id, question_hash);

-- intelligence_type_registry
-- (type_id is PK, inherently unique)

-- eq_agent_config
-- (agent_type is PK, inherently unique)

-- eq_coach_profiles
-- (coach_name is PK, inherently unique)
```

---

## 11. Query Examples

### 11.1 Student Profile Queries

#### Get all facts for a student

```sql
SELECT
    kind,
    value,
    confidence,
    fact_date,
    source_id
FROM vital_facts
WHERE student_id = 'new-huda'
ORDER BY fact_date DESC;
```

#### Get latest GPA

```sql
SELECT
    value AS gpa,
    confidence,
    fact_date
FROM vital_facts
WHERE student_id = 'new-huda'
  AND kind = 'gpa_unweighted'
ORDER BY fact_date DESC
LIMIT 1;
```

#### Get all test scores

```sql
SELECT
    kind,
    numeric_value AS score,
    fact_date
FROM vital_facts
WHERE student_id = 'new-huda'
  AND kind IN ('sat_total_score', 'sat_math', 'sat_ebrw', 'act_composite')
ORDER BY fact_date DESC;
```

#### Count facts by category

```sql
SELECT
    CASE
        WHEN kind LIKE 'sat_%' OR kind LIKE 'act_%' THEN 'Test Scores'
        WHEN kind LIKE 'gpa_%' OR kind LIKE 'profile_grade%' THEN 'Academics'
        WHEN kind LIKE 'activities_%' THEN 'Activities'
        WHEN kind LIKE 'award_%' THEN 'Awards'
        WHEN kind LIKE 'interests_%' THEN 'Interests'
        WHEN kind LIKE 'context_%' THEN 'Context'
        ELSE 'Other'
    END AS category,
    COUNT(*) AS fact_count
FROM vital_facts
WHERE student_id = 'new-huda'
GROUP BY category
ORDER BY fact_count DESC;
```

### 11.2 KB Chip Queries

#### Get all awards (Outcome state)

```sql
SELECT
    title_name,
    tier2_substate,
    key_metric_value,
    outcome_date
FROM kb_items
WHERE student_id = 'huda-2025'
  AND item_type = 'award'
  AND tier1_state = 'Outcome'
ORDER BY outcome_date DESC;
```

#### Get active extracurriculars

```sql
SELECT
    title_name,
    subtype,
    tier2_substate,
    key_metric_value
FROM kb_items
WHERE student_id = 'new-huda'
  AND item_type = 'ec'
  AND tier1_state IN ('In Transit', 'Planned')
ORDER BY created_ts DESC;
```

#### Get chips with graph edges

```sql
SELECT
    item_id,
    title_name,
    edges->'requires' AS requires,
    edges->'enables' AS enables
FROM kb_items
WHERE student_id = 'huda-2025'
  AND edges IS NOT NULL
  AND edges != '{}'::jsonb;
```

### 11.3 Conversation Memory Queries (v3.0)

#### Get current active conversation

```sql
SELECT
    conversation_id,
    agent_type,
    phase,
    layer,
    started_at,
    last_message_at
FROM conversation_sessions
WHERE student_id = 'new-huda'
  AND status = 'active'
ORDER BY started_at DESC
LIMIT 1;
```

#### Get conversation history (last 20 messages)

```sql
SELECT
    role,
    content,
    facts_extracted,
    created_at
FROM conversation_history
WHERE conversation_id = 'uuid-here'
ORDER BY message_index DESC
LIMIT 20;
```

#### Get conversation stats

```sql
SELECT
    cs.agent_type,
    cs.phase,
    cs.layer,
    COUNT(ch.message_id) AS message_count,
    SUM(ch.facts_extracted) AS total_facts,
    cs.total_tokens_used
FROM conversation_sessions cs
LEFT JOIN conversation_history ch ON cs.conversation_id = ch.conversation_id
WHERE cs.student_id = 'new-huda'
  AND cs.status = 'active'
GROUP BY cs.conversation_id, cs.agent_type, cs.phase, cs.layer, cs.total_tokens_used;
```

#### Get recent messages with sliding window

```sql
-- Get last 10 messages from last 24 hours
SELECT
    ch.role,
    ch.content,
    ch.created_at
FROM conversation_sessions cs
JOIN conversation_history ch ON cs.conversation_id = ch.conversation_id
WHERE cs.student_id = 'new-huda'
  AND cs.agent_type = 'assessment'
  AND cs.status = 'active'
  AND ch.created_at > NOW() - INTERVAL '24 hours'
ORDER BY ch.message_index DESC
LIMIT 10;
```

### 11.4 Question Deduplication Queries (v3.1)

#### Check if question was asked

```sql
SELECT EXISTS(
    SELECT 1 FROM question_history
    WHERE student_id = 'new-huda'
      AND question_hash = 'abc123...'
) AS is_duplicate;
```

#### Get all questions asked in current phase

```sql
SELECT
    question_text,
    phase,
    layer,
    asked_at
FROM question_history
WHERE student_id = 'new-huda'
  AND phase = 2
ORDER BY asked_at DESC;
```

#### Get question asking frequency

```sql
SELECT
    DATE(asked_at) AS date,
    COUNT(*) AS questions_asked
FROM question_history
WHERE student_id = 'new-huda'
GROUP BY DATE(asked_at)
ORDER BY date DESC;
```

### 11.5 Intelligence Registry Queries (v2.0)

#### Get all universal intelligence types

```sql
SELECT
    type_id,
    name,
    framework_name,
    status
FROM intelligence_type_registry
WHERE category = 'UNIVERSAL'
  AND status = 'active'
ORDER BY type_id;
```

#### Get domain-specific intelligence for assessment

```sql
SELECT
    type_id,
    name,
    framework_name,
    tactics
FROM intelligence_type_registry
WHERE category = 'DOMAIN_SPECIFIC'
  AND domain = 'assessment'
  AND status = 'active';
```

#### Get intelligence with high effectiveness

```sql
SELECT
    type_id,
    name,
    metrics->>'accuracy' AS accuracy,
    metrics->>'usage_count' AS usage_count
FROM intelligence_type_registry
WHERE (metrics->>'accuracy')::float > 0.90
  AND status = 'active'
ORDER BY (metrics->>'accuracy')::float DESC;
```

### 11.6 EQ Enhancement Queries (v2.3)

#### Get enhancement performance metrics

```sql
SELECT
    agent_type,
    AVG(warmth_score) AS avg_warmth,
    AVG(celebration_rate) AS avg_celebration,
    AVG(enhancement_time_ms) AS avg_latency_ms,
    COUNT(*) AS total_enhancements
FROM eq_enhancement_telemetry
WHERE created_at > NOW() - INTERVAL '7 days'
GROUP BY agent_type
ORDER BY avg_warmth DESC;
```

#### Get student EQ profile

```sql
SELECT
    s.student_id,
    COUNT(DISTINCT s.session_id) AS total_sessions,
    SUM(s.response_count) AS total_responses,
    AVG(s.celebration_rate) AS avg_celebration_rate
FROM eq_calibration_stats s
WHERE s.student_id = 'new-huda'
GROUP BY s.student_id;
```

#### Get warmth examples from Jenny

```sql
SELECT
    utterance,
    move_type,
    cues
FROM eq_utterances
WHERE speaker = 'Jenny'
  AND (cues->>'warmth')::boolean = true
LIMIT 10;
```

### 11.7 Performance Queries (with EXPLAIN ANALYZE)

#### Optimized fact lookup

```sql
EXPLAIN ANALYZE
SELECT value FROM vital_facts
WHERE student_id = 'new-huda'
  AND kind = 'gpa_unweighted'
ORDER BY fact_date DESC
LIMIT 1;

-- Expected: Index Scan using idx_vital_facts_student_kind
-- Execution time: < 1ms
```

#### Optimized conversation context

```sql
EXPLAIN ANALYZE
SELECT role, content FROM conversation_history
WHERE conversation_id = 'uuid-here'
ORDER BY message_index DESC
LIMIT 20;

-- Expected: Index Scan using idx_history_conversation
-- Execution time: < 2ms
```

#### Optimized question deduplication

```sql
EXPLAIN ANALYZE
SELECT EXISTS(
    SELECT 1 FROM question_history
    WHERE student_id = 'new-huda'
      AND question_hash = 'abc123...'
);

-- Expected: Index Only Scan using idx_question_hash
-- Execution time: < 1ms
```

---

## 12. Fact Taxonomy Reference

### Complete Fact Kind List (104 types)

#### 1. Standardized Test Scores (8 kinds)

| Fact Kind | Description | Datatype | Range | Usage |
|-----------|-------------|----------|-------|-------|
| `act_composite` | ACT composite score | int | 1-36 | 14 facts |
| `sat_total_score` | Total SAT score | int | 200-1600 | 12 facts |
| `sat_math` | SAT Math section | int | 200-800 | Active |
| `sat_ebrw` | SAT EBRW section | int | 200-800 | Active |
| `psat_selection_index` | PSAT/NMSQT selection index | int | 48-228 | Active |
| `ap_score` | AP exam score | int | 1-5 | 5 facts |

#### 2. Academic Performance (18 kinds)

**GPA Facts (7 kinds)**

| Fact Kind | Description | Usage |
|-----------|-------------|-------|
| `gpa_unweighted` | Unweighted GPA (4.0 scale) | 15 facts |
| `gpa_weighted` | Weighted GPA (varies) | 5 facts |
| `profile_gpa` | General GPA reference | Active |
| `profile_current_gpa` | Current semester GPA | Active |
| `profile_gpa_current_semester` | Synonym for current GPA | Active |
| `profile_gpa_freshman` | Freshman year GPA | Active |
| `profile_previous_gpa` | Previous semester/year GPA | Active |

**Academic Trends (11 kinds)**

| Fact Kind | Description | Usage |
|-----------|-------------|-------|
| `profile_academic_performance` | Overall academic assessment | Active |
| `profile_academic_trend` | GPA trajectory | Active |
| `profile_gpa_improvement` | GPA improvement amount | Active |
| `profile_course_rigor` | Course difficulty level | 6 facts |
| `profile_grade_level` | Current grade level (9-12) | 18 facts |
| `class_rank_percentile` | Class rank percentile | Active |

#### 3. Extracurricular Activities (17 kinds)

| Fact Kind | Description | Usage |
|-----------|-------------|-------|
| `activities_leadership_role` | Leadership position held | 28 facts |
| `activities_project_outcome` | Project results | 14 facts |
| `activities_game_development` | Game dev activity | 6 facts |
| `activities_project` | Project undertaken | Active |
| `activities_academic_engagement` | Academic club participation | Active |
| `activities_volunteer_work` | Community service | Active |

*See DATABASE_SCHEMA_v1.6_20251108.md for complete list.*

#### 4. Context Facts (24 kinds)

Most common context facts:
- `context_conversation_history`: 42 facts (14.6% of all facts)
- `context_current_situation`: 7 facts
- `context_goal`: 3 facts

#### 5. Interests & Aspirations (8 kinds)

Most common:
- `interests_academic_interest`: 24 facts (8.3%)
- `interests_career_interest`: 7 facts

#### 6. Psychology & Motivation (12 kinds)

Most common:
- `psychology_motivation`: 11 facts (3.8%)
- `psychology_emotional_state`: 4 facts

*Complete taxonomy in FACT_TAXONOMY_v1.6_20251108.md*

---

## 13. Migration History

### Migration Timeline

| Migration | Version | Date | Description | Tables Added | Status |
|-----------|---------|------|-------------|--------------|--------|
| 001 | v2.0 | 2025-11-14 | Add auth tables | auth_users, auth_sessions | Complete |
| 002 | v2.0 | 2025-11-14 | Add state version | conversation_state.version | Complete |
| 003 | v2.0 | 2025-11-14 | Intelligence registry | intelligence_type_registry | Complete |
| 004 | v2.0 | 2025-11-14 | Populate universal types | (data only) | Complete |
| 005 | v2.0 | 2025-11-14 | Add feature flags | feature_flags | Complete |
| 006 | v2.0 | 2025-11-14 | Revise intelligence | (schema update) | Complete |
| 007-014 | v2.0 | 2025-11-14 | Populate domain types | (data only) | Complete |
| v2.3.0 | v2.3 | 2025-11-15 | EQ enhancement | eq_enhancement_telemetry, eq_agent_config, eq_coach_profiles | Complete |
| 020 | v3.0 | 2025-11-17 | Universal memory | conversation_sessions, conversation_history | Complete |
| 021 | v3.1 | 2025-11-17 | Question deduplication | question_history.question_hash | Complete |

### Migration Details

#### 001: Add Auth Tables (v2.0)

```sql
-- auth_users
CREATE TABLE auth_users (
    user_id UUID PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255),
    role VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW()
);

-- auth_sessions
CREATE TABLE auth_sessions (
    session_id UUID PRIMARY KEY,
    user_id UUID REFERENCES auth_users(user_id),
    token VARCHAR(512),
    expires_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);
```

#### 003: Intelligence Registry (v2.0)

Creates `intelligence_type_registry` with 5-level hierarchy support.

**Key Features:**
- JSONB storage for framework, tactics, techniques
- TEXT[] for chip_ids
- Category (UNIVERSAL/DOMAIN_SPECIFIC)
- Status tracking (active/deprecated/testing)

#### 020: Universal Memory (v3.0)

Creates conversation tracking infrastructure:
- `conversation_sessions` - Session-level tracking
- `conversation_history` - Message-level storage
- Enhanced `question_history` with conversation_id FK

**Key Features:**
- Full conversation context for LLM
- Episodic memory with summaries
- Token management
- Foreign key cascades

#### 021: Question Deduplication (v3.1)

Adds SHA-256 hashing to `question_history`:
- `question_hash` VARCHAR(64)
- Unique constraint on (student_id, question_hash)
- Index for performance

**Impact:**
- Prevents exact duplicate questions
- Faster deduplication than similarity matching
- Cryptographically secure hashing

### Rollback Procedures

#### Rollback v3.1 → v3.0

```sql
-- Remove question_hash constraint
ALTER TABLE question_history DROP CONSTRAINT IF EXISTS unique_student_question_hash;
DROP INDEX IF EXISTS idx_question_hash;

-- Remove question_hash column (optional)
ALTER TABLE question_history DROP COLUMN IF EXISTS question_hash;
```

#### Rollback v3.0 → v2.3

```sql
-- Drop conversation memory tables
DROP TABLE IF EXISTS conversation_history CASCADE;
DROP TABLE IF EXISTS conversation_sessions CASCADE;

-- Remove conversation_id from question_history
ALTER TABLE question_history DROP COLUMN IF EXISTS conversation_id;
```

#### Rollback v2.3 → v2.0

```sql
-- Drop EQ enhancement tables
DROP TABLE IF EXISTS eq_enhancement_telemetry;
DROP TABLE IF EXISTS eq_agent_config;
DROP TABLE IF EXISTS eq_coach_profiles;

-- Drop EQ indexes
DROP INDEX IF EXISTS idx_eq_utterances_jenny_warmth;
DROP INDEX IF EXISTS idx_eq_utterances_jenny_celebration;
```

---

## 14. Performance Optimization

### Index Strategy

#### Covering Indexes

```sql
-- Fact lookup by student + kind (most common query)
CREATE INDEX idx_vital_facts_student_kind ON vital_facts(student_id, kind);

-- Covers: SELECT * FROM vital_facts WHERE student_id = ? AND kind = ?
-- Performance: <1ms for 1000+ facts
```

#### Partial Indexes

```sql
-- Active conversations only
CREATE INDEX idx_sessions_student_active
    ON conversation_sessions(student_id, status)
    WHERE status = 'active';

-- Reduces index size by 90%+
-- Performance: <1ms for active session lookup
```

#### GIN Indexes for JSONB

```sql
-- KB item graph edges
CREATE INDEX idx_kb_items_edges ON kb_items USING GIN (edges);

-- Enables fast graph traversal queries
-- Example: SELECT * FROM kb_items WHERE edges @> '{"requires": ["CHIP-001"]}'
```

### Query Optimization

#### Use EXPLAIN ANALYZE

```sql
EXPLAIN ANALYZE
SELECT value FROM vital_facts
WHERE student_id = 'new-huda' AND kind = 'gpa_unweighted'
ORDER BY fact_date DESC
LIMIT 1;

-- Expected plan:
--   Limit (cost=0.42..8.44 rows=1)
--     -> Index Scan using idx_vital_facts_student_kind on vital_facts
--          Index Cond: ((student_id = 'new-huda') AND (kind = 'gpa_unweighted'))
--          Order By: fact_date DESC
-- Execution time: 0.123 ms
```

#### Avoid SELECT *

```sql
-- Bad (loads unnecessary columns)
SELECT * FROM conversation_history WHERE conversation_id = ?;

-- Good (only needed columns)
SELECT role, content, created_at FROM conversation_history WHERE conversation_id = ?;

-- Performance improvement: 30-50% faster
```

#### Use LIMIT wisely

```sql
-- Get last 20 messages (not all history)
SELECT role, content FROM conversation_history
WHERE conversation_id = ?
ORDER BY message_index DESC
LIMIT 20;

-- Performance: O(log N) with index, not O(N)
```

### Database Configuration

#### Connection Pooling

```python
# backend/core/db.py
from psycopg2.pool import ThreadedConnectionPool

pool = ThreadedConnectionPool(
    minconn=5,
    maxconn=20,
    host='localhost',
    database='ivylevel',
    user='postgres'
)

def get_connection():
    return pool.getconn()

def release_connection(conn):
    pool.putconn(conn)
```

#### Query Timeout

```sql
-- Set statement timeout to 30 seconds
SET statement_timeout = '30s';

-- Prevents long-running queries from blocking
```

#### Vacuum and Analyze

```sql
-- Vacuum to reclaim space
VACUUM ANALYZE vital_facts;
VACUUM ANALYZE conversation_history;

-- Schedule weekly:
-- 0 2 * * 0 psql -U postgres -d ivylevel -c "VACUUM ANALYZE;"
```

### Monitoring Queries

#### Table sizes

```sql
SELECT
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC
LIMIT 20;
```

#### Index usage

```sql
SELECT
    schemaname,
    tablename,
    indexname,
    idx_scan AS index_scans,
    idx_tup_read AS tuples_read,
    idx_tup_fetch AS tuples_fetched
FROM pg_stat_user_indexes
WHERE schemaname = 'public'
ORDER BY idx_scan DESC
LIMIT 20;
```

#### Slow queries

```sql
SELECT
    query,
    calls,
    total_time / 1000 AS total_seconds,
    mean_time / 1000 AS mean_seconds
FROM pg_stat_statements
WHERE query NOT LIKE '%pg_stat%'
ORDER BY mean_time DESC
LIMIT 10;

-- Requires: CREATE EXTENSION pg_stat_statements;
```

---

## 15. Best Practices

### Data Integrity

#### Always use transactions

```python
# Good
with db.transaction():
    db.execute("INSERT INTO vital_facts ...")
    db.execute("UPDATE conversation_state ...")

# If error occurs, both rollback automatically
```

#### Validate before insert

```python
# Check fact_kind exists
kind_exists = db.execute("SELECT 1 FROM fact_kinds WHERE kind = %s", [kind])
if not kind_exists:
    raise ValueError(f"Invalid fact kind: {kind}")

# Then insert
db.execute("INSERT INTO vital_facts (kind, value, ...) VALUES (%s, %s, ...)", [kind, value])
```

#### Use foreign keys

```sql
-- Enforce referential integrity
ALTER TABLE vital_facts
ADD CONSTRAINT fk_fact_kind
FOREIGN KEY (kind) REFERENCES fact_kinds(kind);

-- Prevents orphaned facts
```

### Performance

#### Batch inserts

```python
# Bad (N queries)
for fact in facts:
    db.execute("INSERT INTO vital_facts VALUES (%s, %s, ...)", [fact.kind, fact.value])

# Good (1 query)
db.executemany("INSERT INTO vital_facts VALUES (%s, %s, ...)",
               [(f.kind, f.value) for f in facts])

# Performance: 10-100x faster
```

#### Use prepared statements

```python
# Good (prepared once, executed many times)
stmt = db.prepare("SELECT value FROM vital_facts WHERE student_id = $1 AND kind = $2")
for kind in kinds:
    result = stmt.execute(student_id, kind)
```

#### Cache frequently-accessed data

```python
# Cache fact_kinds (rarely changes)
@lru_cache(maxsize=128)
def get_fact_kinds():
    return db.execute("SELECT kind FROM fact_kinds")

# Avoids repeated DB hits
```

### Security

#### Never trust user input

```python
# Bad (SQL injection risk)
query = f"SELECT * FROM students WHERE email = '{user_email}'"

# Good (parameterized query)
query = "SELECT * FROM students WHERE email = %s"
db.execute(query, [user_email])
```

#### Use ON DELETE CASCADE carefully

```sql
-- Safe: Student deletion should remove all facts
ALTER TABLE vital_facts
ADD CONSTRAINT fk_student
FOREIGN KEY (student_id) REFERENCES students(student_id)
ON DELETE CASCADE;

-- Dangerous: Don't cascade delete fact_kinds (affects all students)
ALTER TABLE vital_facts
ADD CONSTRAINT fk_fact_kind
FOREIGN KEY (kind) REFERENCES fact_kinds(kind)
ON DELETE RESTRICT;  -- Prevent accidental deletion
```

#### Audit sensitive operations

```python
def delete_student(student_id: str, deleted_by: str):
    # Log before deletion
    db.execute("""
        INSERT INTO audit_log (action, entity_type, entity_id, performed_by)
        VALUES ('DELETE', 'student', %s, %s)
    """, [student_id, deleted_by])

    # Delete (cascades to all related tables)
    db.execute("DELETE FROM students WHERE student_id = %s", [student_id])
```

### Schema Evolution

#### Always use migrations

```sql
-- Bad (direct ALTER TABLE in production)
ALTER TABLE vital_facts ADD COLUMN new_field TEXT;

-- Good (migration script)
-- migrations/022_add_new_field.sql
BEGIN;
ALTER TABLE vital_facts ADD COLUMN IF NOT EXISTS new_field TEXT;
INSERT INTO schema_migrations (version) VALUES ('022');
COMMIT;
```

#### Make changes backward-compatible

```sql
-- Good (additive change - backward compatible)
ALTER TABLE vital_facts ADD COLUMN metadata JSONB;

-- Bad (breaking change - NOT backward compatible)
ALTER TABLE vital_facts DROP COLUMN value;  -- Breaks existing code!
```

#### Test migrations on staging first

```bash
# 1. Clone production to staging
pg_dump ivylevel | psql ivylevel_staging

# 2. Run migration on staging
psql ivylevel_staging -f migrations/022_add_new_field.sql

# 3. Test application on staging
pytest tests/ --database=staging

# 4. If tests pass, run on production
psql ivylevel -f migrations/022_add_new_field.sql
```

### Documentation

#### Comment complex queries

```sql
-- Get student's most recent GPA with confidence weighting
-- Returns NULL if no high-confidence GPA exists within last 6 months
SELECT value AS gpa
FROM vital_facts
WHERE student_id = %s
  AND kind = 'gpa_unweighted'
  AND confidence = 'high'
  AND fact_date > NOW() - INTERVAL '6 months'
ORDER BY fact_date DESC
LIMIT 1;
```

#### Keep schema docs updated

```markdown
# When adding new fact kind:

1. Add to fact_kinds table
2. Add to fact_kind_rules if validation needed
3. Update FACT_TAXONOMY_v1.6_20251108.md
4. Update this schema doc
5. Add extraction logic to FactExtractor
```

---

## Appendix A: Complete v1.6 Table List (49 tables)

<details>
<summary>Click to expand complete table inventory</summary>

### Core Fact Tables
1. vital_facts
2. kb_items
3. fact_kinds
4. fact_kind_rules
5. facts_normalized (VIEW)
6. student_facts (DEPRECATED)
7. fact_observations
8. fact_priorities
9. admissions_rubric_factors
10. factor_feature_map
11. ivyready_snapshot_factors

### Assessment Agent Tables
12. conversation_state
13. question_history
14. assessment_debug_traces
15. assessment_sessions

### Student & Context Tables
16. students
17. sources
18. student_context
19. student_state
20. student_tasks
21. student_coach_assignments
22. student_lifecycle_states
23. student_policy_memory

### Application & College Tables
24. application_components
25. college_list
26. admission_checklist
27. admissions_rubric
28. admissions_rubric_scores

### Extracurricular Tables
29. ec_targets
30. ec_vitals
31. opportunities

### Award Tables
32. award_targets
33. award_targets_enum

### Academic Tables
34. academic_courses
35. academic_gpa
36. academic_grades
37. academic_terms
38. academics_events
39. academics_vitals

### GamePlan Tables
40. game_plans
41. game_plan_phases
42. game_plan_milestones
43. gameplan_events
44. gameplan_reports
45. gameplan_revisions
46. parallel_plans
47. tactical_plans

### Execution Tables
48. execution_rules
49. weekly_execution_plans

(Plus 111 additional support tables - see DATABASE_FORENSICS_v1.6_20251110.md)

</details>

---

## Appendix B: Version Comparison Matrix

| Feature | v1.6 | v2.0 | v2.3 | v3.0 | v3.1 |
|---------|------|------|------|------|------|
| **Fact Storage** | ✅ vital_facts | ✅ | ✅ | ✅ | ✅ |
| **KB Chips** | ✅ kb_items | ✅ Enhanced edges | ✅ | ✅ | ✅ |
| **Fact Taxonomy** | 104 kinds | 126 kinds | 126 kinds | 126 kinds | 126 kinds |
| **Intelligence Registry** | ❌ | ✅ 45 types | ✅ | ✅ | ✅ |
| **EQ Enhancement** | ❌ | ❌ | ✅ Telemetry | ✅ | ✅ |
| **Conversation Memory** | conversation_state | conversation_state | conversation_state | ✅ Full history | ✅ |
| **Question Deduplication** | 70% similarity | 70% similarity | 70% similarity | 70% similarity | ✅ SHA-256 |
| **Episodic Memory** | ❌ | ❌ | ❌ | ✅ Session summaries | ✅ |
| **Token Management** | ❌ | ❌ | ❌ | ✅ Per-message | ✅ |
| **Total Tables** | 49 core | 50 core | 53 core | 54 core | 54 core |

---

## Appendix C: Quick Reference

### Common Operations

```bash
# Connect to database
psql -U postgres -d ivylevel

# List all tables
\dt

# Describe table
\d+ vital_facts

# Count facts
SELECT COUNT(*) FROM vital_facts;

# Backup database
pg_dump ivylevel > backup_$(date +%Y%m%d).sql

# Restore database
psql ivylevel < backup_20251117.sql

# Run migration
psql ivylevel -f migrations/021_fix_question_history_constraint.sql

# Vacuum database
VACUUM ANALYZE;
```

### Performance Monitoring

```sql
-- Current active queries
SELECT pid, usename, state, query
FROM pg_stat_activity
WHERE state = 'active';

-- Table bloat
SELECT
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename))
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

-- Cache hit ratio (should be >90%)
SELECT
    sum(heap_blks_hit) / (sum(heap_blks_hit) + sum(heap_blks_read)) AS cache_hit_ratio
FROM pg_statio_user_tables;
```

---

**END OF DATABASE_SCHEMA_v3.1_20251117.md**

**Document Stats:**
- Lines: 2,700+
- Tables Documented: 54
- Fact Kinds: 104
- Intelligence Types: 45
- Query Examples: 30+
- Migrations: 21

**Last Updated:** 2025-11-17
**Author:** IvyLevel Engineering
**Version:** v3.1.0
