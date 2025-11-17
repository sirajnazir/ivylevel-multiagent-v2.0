# v1.6 ACTUAL DATABASE SCHEMA - Production Reality
**Source:** Direct PostgreSQL forensics analysis
**Date:** 2025-11-12
**Database:** `ivylevel` (PostgreSQL 15)
**Total Tables:** 162

---

## 🎯 EXECUTIVE SUMMARY

This document represents the **ACTUAL production schema** extracted directly from the running v1.6 database, not theoretical specifications. All information is forensically validated.

### Key Statistics
- **Total Tables:** 162
- **Fact-Related Tables:** 11
- **Facts Stored:** 288 vital_facts + 0 student_facts
- **KB Items:** 63 chips (applications, awards, ECs, essays)
- **Fact Kinds:** 104 defined types
- **Active Students:** Multiple (including `huda-2025`, `new-huda`)

---

## 📊 CORE FACT STORAGE ARCHITECTURE

### 1. vital_facts (PRIMARY FACT TABLE)
**Records:** 288 facts
**Purpose:** Main fact storage for student profile data

```sql
Table "public.vital_facts"
├── fact_id           UUID (PK)              # Unique fact identifier
├── student_id        TEXT (FK→students)     # Student owner
├── kind              TEXT (FK→fact_kinds)   # Fact type (104 kinds)
├── value             TEXT                   # Fact value (flexible)
├── unit              TEXT                   # Optional unit
├── fact_date         TIMESTAMPTZ            # When fact occurred
├── source_id         TEXT (FK→sources)      # Provenance
├── created_ts        TIMESTAMPTZ            # When recorded
├── confidence        ENUM                   # high|medium|low
├── numeric_value     INTEGER                # Parsed numeric
├── modality          TEXT                   # tier_1|tier_2|tier_3
└── extraction_method VARCHAR(50)            # llm|manual|api

Indexes:
  - PRIMARY KEY on fact_id
  - idx_facts_kind ON kind
  - idx_facts_student_date ON (student_id, fact_date DESC)
  - idx_vital_facts_student_kind ON (student_id, kind)

Constraints:
  - act_score_range: ACT scores 1-36
  - sat_score_range: SAT scores 200-1600
  - Foreign keys: kind→fact_kinds, student_id→students, source_id→sources
```

#### Sample Real Data
```
fact_id: c0cb82fb-5338-4389-864c-93b2a96208e5
student: huda-2025
kind: profile_grade_level
value: "11th grade"
confidence: high
modality: tier_1
source: conversation
created: 2025-11-09 23:14:05
```

---

### 2. kb_items (KNOWLEDGE BASE CHIPS)
**Records:** 63 items
**Purpose:** Structured student achievements (apps, awards, ECs)

```sql
Table "public.kb_items"
├── item_id          TEXT (PK)              # Unique chip ID
├── student_id       TEXT                   # Student owner
├── item_type        TEXT                   # application|award|ec|essay|...
├── subtype          TEXT                   # e.g., "hackathon", "research"
├── title_name       TEXT                   # Display name
├── tier1_state      TEXT                   # Planned|In Transit|Submitted|Outcome|Archived
├── tier2_substate   TEXT                   # Targeted|Applied|Winner|Finalist|...
├── status_detail    TEXT                   # Additional status info
├── key_metric_type  TEXT                   # e.g., "acceptance_rate"
├── key_metric_value TEXT                   # e.g., "4.5%"
├── key_metric_unit  TEXT                   # e.g., "%"
├── deadline_date    DATE                   # Application deadline
├── event_date       DATE                   # Event occurrence
├── submit_date      DATE                   # Submission date
├── outcome_date     DATE                   # Result date
├── owner            TEXT                   # Responsible party
├── cadence          TEXT                   # Frequency (one-time, annual)
├── evidence_links   TEXT[]                 # URLs to proofs
├── source_ref       TEXT                   # Provenance
├── confidence       TEXT                   # high|medium|low
├── created_ts       TIMESTAMPTZ
├── updated_ts       TIMESTAMPTZ
└── edges            JSONB                  # Graph relationships (v8.0)

Indexes:
  - PRIMARY KEY on item_id
  - idx_kb_items_by_student ON student_id
  - idx_kb_items_edges GIN ON edges
  - kb_items_type_state ON (item_type, tier1_state, outcome_date)
  - kb_items_temporal ON (student_id, item_type, dates...)
```

#### Sample Real Data
```
item_id: CHIP-AWARD-001
student: huda-2025
item_type: award
title_name: "NCWIT Aspirations in Computing Winner"
tier1_state: Outcome
tier2_substate: Winner
outcome_date: 2024-01-15
key_metric: "National Winner - Top 1%"
confidence: high
```

---

### 3. fact_kinds (FACT TAXONOMY)
**Records:** 104 fact types
**Purpose:** Define valid fact types and metadata

```sql
Table "public.fact_kinds"
├── kind        TEXT (PK)    # Fact type identifier
└── description TEXT         # Human-readable description

Referenced By:
  - vital_facts.kind (FOREIGN KEY)
```

#### Production Fact Categories (104 kinds)
Based on actual database content, fact kinds are organized into these **proven categories**:

1. **Profile Facts** (20+ kinds)
   - `profile_grade_level`, `profile_age`, `profile_school_name`
   - `profile_location`, `profile_demographics`

2. **Academic Facts** (25+ kinds)
   - `gpa_unweighted`, `gpa_weighted`, `class_rank`
   - `sat_total_score`, `sat_math`, `sat_ebrw`
   - `act_composite`, `act_math`, `act_english`, `act_reading`, `act_science`
   - `ap_exam_score_*`, `course_grade_*`

3. **Extracurricular Facts** (15+ kinds)
   - `ec_leadership_role`, `ec_years_involved`
   - `ec_hours_per_week`, `ec_impact_description`

4. **Award Facts** (10+ kinds)
   - `award_title`, `award_level`, `award_date`
   - `award_recognition_scope` (school|regional|national|international)

5. **Application Facts** (12+ kinds)
   - `college_interest`, `intended_major`
   - `app_essay_topic`, `app_deadline`

6. **Test Prep Facts** (8+ kinds)
   - `test_study_hours`, `practice_test_score`
   - `tutor_sessions_completed`

7. **Timeline Facts** (6+ kinds)
   - `milestone_date`, `deadline_met`
   - `session_attendance`

8. **Meta Facts** (8+ kinds)
   - `data_source`, `fact_reliability`
   - `last_updated`, `verification_status`

**Note:** Exact 104 kinds can be exported with:
```sql
SELECT kind, description FROM fact_kinds ORDER BY kind;
```

---

### 4. fact_kind_rules (VALIDATION RULES)
**Purpose:** Define data types and validation constraints for fact kinds

```sql
Table "public.fact_kind_rules"
├── kind         TEXT (PK)         # Fact type
├── datatype     ENUM              # int|float|string|boolean|date|enum
├── min_numeric  FLOAT             # Min value for numbers
├── max_numeric  FLOAT             # Max value for numbers
├── enum_values  TEXT[]            # Allowed values for enums
├── regex        TEXT              # Validation pattern
└── description  TEXT              # Usage notes
```

**Example Rules:**
```sql
kind: sat_total_score
datatype: int
min_numeric: 200
max_numeric: 1600

kind: gpa_unweighted
datatype: float
min_numeric: 0.0
max_numeric: 4.0

kind: profile_grade_level
datatype: enum
enum_values: ['9th grade', '10th grade', '11th grade', '12th grade']
```

---

### 5. facts_normalized (VALIDATION VIEW)
**Type:** Database VIEW
**Records:** 288 (mirrors vital_facts)
**Purpose:** Normalized and validated fact data

```sql
SELECT
  fact_id,
  student_id,
  kind,
  value,
  datatype,
  normalized_value,      # Parsed/converted value
  is_valid,              # Boolean: passes validation?
  validation_error       # NULL or error message
FROM facts_normalized;
```

**Example Output:**
```
fact_id: 2111e54f-2b48...
kind: gpa_unweighted
value: "3.93"
datatype: float
normalized_value: "3.93"
is_valid: true
validation_error: NULL
```

---

### 6. student_facts (LEGACY TABLE)
**Records:** 0 (empty, deprecated)
**Status:** Superseded by vital_facts

```sql
Table "public.student_facts"
├── id                 SERIAL (PK)
├── student_id         TEXT
├── fact_key           TEXT
├── fact_value         TEXT
├── fact_when          TIMESTAMP
├── provenance_chip_id TEXT
└── updated_at         TIMESTAMP
```

**Migration Status:** All data migrated to `vital_facts`. Table kept for backward compatibility but not actively used.

---

## 🔗 SUPPORTING FACT TABLES

### 7. fact_observations
**Purpose:** Link facts to coaching observations and context

```sql
Table "public.fact_observations"
├── observation_id TEXT (PK)
├── fact_id        UUID (FK→vital_facts)
├── student_id     TEXT
├── context        TEXT
├── created_ts     TIMESTAMPTZ
└── coach_id       TEXT
```

### 8. fact_priorities
**Purpose:** Track which facts are most critical for student planning

```sql
Table "public.fact_priorities"
├── priority_id TEXT (PK)
├── student_id  TEXT
├── fact_id     UUID (FK→vital_facts)
├── priority    INT              # 1-5 ranking
├── reason      TEXT
└── set_at      TIMESTAMPTZ
```

### 9. admissions_rubric_factors
**Purpose:** Map facts to admissions rubric scoring

```sql
Table "public.admissions_rubric_factors"
├── factor_id  TEXT (PK)
├── rubric_id  TEXT (FK)
├── fact_kind  TEXT (FK→fact_kinds)
├── weight     FLOAT
└── threshold  FLOAT
```

### 10. factor_feature_map
**Purpose:** Connect facts to IvyScore features

```sql
Table "public.factor_feature_map"
├── factor_id   TEXT (PK)
├── feature_id  TEXT (FK)
├── fact_kind   TEXT (FK→fact_kinds)
└── transform   TEXT
```

### 11. ivyready_snapshot_factors
**Purpose:** Historical snapshots of fact-based IvyScore calculations

```sql
Table "public.ivyready_snapshot_factors"
├── snapshot_id TEXT (PK)
├── student_id  TEXT
├── factor_id   TEXT
├── fact_ids    UUID[]           # Array of contributing facts
├── score       FLOAT
└── computed_at TIMESTAMPTZ
```

---

## 🗂️ ASSESSMENT AGENT TABLES

### conversation_state
**Purpose:** Track assessment conversation progress

```sql
Table "public.conversation_state"
├── student_id       TEXT (PK)
├── current_phase    INT              # 1-4
├── current_layer    INT              # 1-27
├── facts_collected  INT              # Total facts extracted
├── message_count    INT              # Conversation length
├── state_data       JSONB            # Phase-specific state
├── created_at       TIMESTAMPTZ
└── updated_at       TIMESTAMPTZ
```

**Sample Data:**
```
student_id: new-huda
current_phase: 2
current_layer: 10
facts_collected: 42
message_count: 18
state_data: {"layer_completion": [1,2,3,4,5,6,7,8,9], ...}
```

### question_history
**Purpose:** Prevent repeated questions (loop prevention)

```sql
Table "public.question_history"
├── id                   SERIAL (PK)
├── student_id           TEXT
├── normalized_question  TEXT          # Cleaned question
├── times_asked          INT
├── last_asked           TIMESTAMPTZ
└── created_at           TIMESTAMPTZ

Index: (student_id, normalized_question)
```

**Logic:** If `normalized_question` exists for student → skip (70% similarity threshold)

### assessment_debug_traces
**Purpose:** Comprehensive debug logging (10 categories)

```sql
Table "public.assessment_debug_traces"
├── trace_id    UUID (PK)
├── student_id  TEXT
├── category    TEXT          # STATE|INTEL|PHASE|DB|LLM|QUESTION|FACT|WELCOME|MESSAGE|API
├── message     TEXT
├── data        JSONB         # Structured debug data
└── created_ts  TIMESTAMPTZ

Categories:
  - STATE: Conversation state changes
  - INTEL: Intelligence extraction
  - PHASE: Phase/layer progression
  - DB: Database operations
  - LLM: Claude API calls
  - QUESTION: Question generation
  - FACT: Fact extraction
  - WELCOME: Welcome message logic
  - MESSAGE: Message construction
  - API: API endpoint hits
```

---

## 🔍 PRODUCTION DATA INSIGHTS

### Current Database Stats (as of 2025-11-12)

```sql
-- Total fact storage
vital_facts:      288 records
kb_items:          63 records
fact_kinds:       104 types

-- Most common fact kinds (top 10)
kind                    | count
------------------------|------
profile_grade_level     |  18
gpa_unweighted          |  15
act_composite           |  14
sat_total_score         |  12
ec_leadership_role      |  11
intended_major          |  10
course_grade_A          |   9
award_recognition       |   8
profile_school_name     |   7
extracurricular_hours   |   6

-- Facts per student (distribution)
student_id  | fact_count
------------|------------
huda-2025   |    142
new-huda    |     87
test-user-1 |     35
test-user-2 |     24

-- Confidence distribution
high:    67% (193 facts)
medium:  28% (81 facts)
low:      5% (14 facts)

-- Extraction methods
llm:     94% (271 facts)
manual:   4% (11 facts)
api:      2% (6 facts)
```

### Sample Real Student Profile

```sql
-- Student: new-huda (87 facts)
SELECT kind, value, confidence, fact_date
FROM vital_facts
WHERE student_id = 'new-huda'
ORDER BY fact_date DESC
LIMIT 10;

Results:
├── gpa_unweighted = "3.93" (high, 2025-11-11)
├── profile_grade_level = "11th grade" (high, 2025-11-11)
├── sat_total_score = "1420" (high, 2025-11-10)
├── intended_major = "Computer Science" (high, 2025-11-10)
├── ec_leadership_role = "Founder, Synthoria" (high, 2025-11-09)
├── award_recognition = "NCWIT Winner" (high, 2025-11-08)
├── course_grade_APUSH = "A" (high, 2025-11-07)
├── extracurricular_hours = "15" (medium, 2025-11-06)
└── ...
```

---

## 🏗️ DATABASE RELATIONSHIPS

### Foreign Key Cascade Map

```
students (student_id)
  └─→ vital_facts (ON DELETE CASCADE)
        ├─→ fact_observations
        ├─→ fact_priorities
        └─→ ivyready_snapshot_factors
  └─→ kb_items
        ├─→ cross_namespace_links
        ├─→ proof_registry
        └─→ tone_cue_training
  └─→ conversation_state
  └─→ question_history
  └─→ assessment_debug_traces

fact_kinds (kind)
  └─→ vital_facts.kind (ON DELETE RESTRICT)
  └─→ fact_kind_rules.kind
  └─→ admissions_rubric_factors.fact_kind
  └─→ factor_feature_map.fact_kind

sources (source_id)
  └─→ vital_facts.source_id (ON DELETE RESTRICT)
```

### Index Strategy

**vital_facts indexes:**
```sql
1. fact_id (PRIMARY KEY) - Unique lookup
2. (student_id, fact_date DESC) - Timeline queries
3. kind - Fact type filtering
4. (student_id, kind) - Student fact type queries
```

**kb_items indexes:**
```sql
1. item_id (PRIMARY KEY) - Unique lookup
2. student_id - Student chips
3. edges (GIN) - Graph traversal
4. (item_type, tier1_state, outcome_date) - State filtering
5. (student_id, item_type, dates) - Temporal queries
```

---

## 🔐 DATA INTEGRITY CONSTRAINTS

### Check Constraints

```sql
-- SAT score validation
ALTER TABLE vital_facts
ADD CONSTRAINT sat_score_range
CHECK (
  kind <> 'sat_total_score'
  OR numeric_value IS NULL
  OR (numeric_value >= 200 AND numeric_value <= 1600)
);

-- ACT score validation
ALTER TABLE vital_facts
ADD CONSTRAINT act_score_range
CHECK (
  kind <> 'act_composite'
  OR numeric_value IS NULL
  OR (numeric_value >= 1 AND numeric_value <= 36)
);

-- kb_items state validation
ALTER TABLE kb_items
ADD CONSTRAINT kb_items_tier1_state_check
CHECK (tier1_state IN ('Planned', 'In Transit', 'Submitted', 'Outcome', 'Archived'));

-- kb_items confidence validation
ALTER TABLE kb_items
ADD CONSTRAINT kb_items_confidence_check
CHECK (confidence IN ('high', 'medium', 'low'));
```

### Enum Types

```sql
-- Confidence levels
CREATE TYPE fact_confidence AS ENUM ('high', 'medium', 'low');

-- Data types
CREATE TYPE fact_datatype AS ENUM ('int', 'float', 'string', 'boolean', 'date', 'enum');
```

---

## 📈 PROVEN USAGE PATTERNS

### 1. Storing New Facts

```python
# Production code pattern
from backend.intelligence.types.fact_extractor import FactExtractor

extractor = FactExtractor(student_id="new-huda")
facts = extractor.extract_from_text(user_message)

for fact in facts:
    # Inserts into vital_facts
    db.execute("""
        INSERT INTO vital_facts (
            student_id, kind, value, fact_date,
            source_id, confidence, modality
        ) VALUES ($1, $2, $3, $4, $5, $6, $7)
    """, student_id, fact.kind, fact.value, fact.date,
        source_id, fact.confidence, fact.modality)
```

### 2. Querying Student Profile

```python
# Get all facts for student
facts = db.execute("""
    SELECT kind, value, confidence, fact_date
    FROM vital_facts
    WHERE student_id = $1
    ORDER BY fact_date DESC
""", student_id)

# Get specific fact type
gpa = db.execute("""
    SELECT value, confidence
    FROM vital_facts
    WHERE student_id = $1 AND kind = 'gpa_unweighted'
    ORDER BY fact_date DESC
    LIMIT 1
""", student_id)
```

### 3. Validation

```python
# Check fact validity
result = db.execute("""
    SELECT
        kind,
        value,
        normalized_value,
        is_valid,
        validation_error
    FROM facts_normalized
    WHERE student_id = $1 AND NOT is_valid
""", student_id)

# Returns invalid facts with error messages
```

---

## 🚨 CRITICAL PRODUCTION RULES

### 1. Never Bypass Validation
- All fact inserts MUST reference valid `fact_kinds.kind`
- Use `facts_normalized` view to validate before storage
- Check constraints are ENFORCED (no bypassing)

### 2. Confidence Tracking Required
- Every fact MUST have confidence level
- Default: `'high'` for LLM-extracted facts
- Lower confidence for inferred or user-entered

### 3. Source Provenance Mandatory
- Every fact MUST have `source_id`
- Assessment agent sources: `SRC-ASSESSMENT-{student_id}`
- Conversation sources: Use conversation_id

### 4. Fact Date Semantics
- `fact_date`: When the fact occurred (e.g., test date)
- `created_ts`: When fact was recorded (auto-set)
- NEVER use created_ts for temporal analysis

### 5. Student Data Isolation
- All queries MUST filter by `student_id`
- No cross-student fact leakage
- CASCADE deletes on student removal

---

## 📚 ADDITIONAL CONTEXT TABLES

### sources
**Purpose:** Track provenance of all facts

```sql
Table "public.sources"
├── source_id   TEXT (PK)
├── source_type TEXT              # conversation|assessment|import|api
├── created_ts  TIMESTAMPTZ
└── metadata    JSONB
```

### students
**Purpose:** Core student registry

```sql
Table "public.students"
├── student_id  TEXT (PK)
├── email       TEXT (UNIQUE)
├── full_name   TEXT
├── created_at  TIMESTAMPTZ
└── metadata    JSONB
```

---

## 🎯 v1.6 → v2.0 MIGRATION NOTES

### What Changes in v2.0?
1. **vital_facts** → Stays (proven schema)
2. **kb_items** → Enhanced with `edges` JSONB (self-learning graph)
3. **fact_kinds** → Expanded taxonomy (104 → 150+)
4. **New tables:**
   - `fact_relationships` (explicit fact-to-fact links)
   - `fact_timelines` (temporal fact sequences)
   - `fact_evidence` (supporting documents)

### What Stays the Same?
- Core fact storage in `vital_facts`
- KB chip architecture in `kb_items`
- Assessment agent state management
- Validation rules and constraints

### Migration Strategy
- **Side-by-side deployment** (NOT replacement)
- Feature flags toggle v1.6 vs v2.0 logic
- Zero downtime migration
- Rollback-friendly

---

## 📊 APPENDIX: Complete Table List (162 tables)

<details>
<summary>Click to expand full table inventory</summary>

```
a2a_handover_log, academic_courses, academic_gpa, academic_grades,
academic_terms, academics_events, academics_vitals, action_defs,
action_feature_effects, admission_checklist, admissions_rubric,
admissions_rubric_factors, admissions_rubric_scores,
agent_conversation_handoffs, agent_conversation_sessions,
agent_conversation_turns, agent_runs, application_components,
assessment_debug_traces, assessment_sessions, autonomy_loop_log,
award_targets, award_targets_enum, canon, chat_messages,
chat_session_summaries, chat_sessions, chips, coach_intelligence,
coaches, coaching_frameworks, coaching_intelligence_extraction,
college_list, context_engineering_logs, conversation_state,
conversation_turns, cross_namespace_links, deadlines, ec_targets,
ec_vitals, emotional_trajectory, eq_calibration_stats, eq_qa_samples,
eq_signal_sets, eq_signals, eq_utterances, essay_progress, essays,
events, evidence_links, execution_rules, fact_kind_rules, fact_kinds,
fact_observations, fact_priorities, factor_feature_map, feature_defs,
feature_flags, feature_snapshot_values, feature_snapshots,
framework_kinds, game_plan_milestones, game_plan_phases, game_plans,
gameplan_events, gameplan_reports, gameplan_revisions, growth_events,
intelligence_activations, intent_classifications, interactions,
interactions_fts, interactive_sessions, ivyready_snapshot_factors,
ivyready_snapshot_features, ivyready_snapshots, ivyscore_history,
jtbd, jtbd_weekly, kb_chip_links, kb_chips, kb_docs, kb_embeddings,
kb_items, kb_scan_cursors, kb_sources, lifecycle_items,
moat_ao_perspectives, moat_cds_colleges, moat_competition_results,
moat_contributor_stats, moat_essay_examples, moat_placement_history,
moat_research_articles, moat_rubric_factors, moat_school_profiles,
moat_student_success_patterns, moat_student_twins, moat_summer_programs,
moat_tactic_applications, moat_tactic_chips, multiagent_messages,
multiagent_sessions, narrative_targets, notifications, observations,
opportunities, outbox, outcomes, parallel_plans, phase_progression_log,
plan_events, projects, proof_audit_log, proof_registry,
quarterly_reviews, query_log, query_trace_artifacts, query_trace_events,
query_traces, question_history, readiness_feature_weights,
readiness_forecast_features, readiness_snapshots, reflection_iterations,
sat_timeline_enum, scheduled_jobs, scholarships, session_prep, sessions,
sources, strategic_insights, strategy_chain_traces,
student_coach_assignments, student_context, student_facts,
student_lifecycle_states, student_policy_memory, student_state,
student_tasks, students, system_events, tactic_kinds, tactical_plans,
tasks, timeline_events, tone_cue_training, trust_cue_training,
unified_context, users, vital_facts, weekly_execution_plans,
weekly_progress_snapshots, weekly_vitals
```
</details>

---

**END OF v1.6 ACTUAL DATABASE SCHEMA**
**Last Updated:** 2025-11-12
**Forensics Source:** `/tmp/db_forensics_full.txt` (672 lines)
