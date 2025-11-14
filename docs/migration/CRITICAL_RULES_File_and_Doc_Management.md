# 🚨 CRITICAL RULES: File & Documentation Management

**Purpose:** Prevent time-wasting chaos from Claude Code  
**Status:** MANDATORY - These rules are NON-NEGOTIABLE  
**Enforcement:** Pre-commit hooks + manual review

---

## ❌ ISSUE #1: Multiple File Versions Chaos

### The Problem
Claude Code creates multiple versions of same file:
```
❌ BAD:
/backend/agents/
  assessment_agent.py
  assessment_agent_fixed.py
  assessment_agent_new.py
  assessment_agent_v2.py
  assessment_agent_working.py
```

**Result:** Confusion about which file is "real", duplicate code, merge conflicts, wasted time

---

### ✅ THE RULE: One File, One Purpose, No Suffixes

**MANDATORY FILE NAMING CONVENTIONS:**

#### Option A: Modify Existing File (If Possible)
```python
# File: /backend/agents/assessment_agent.py
# DO: Modify this file directly (with feature flags if needed)
# DO NOT: Create assessment_agent_fixed.py, assessment_agent_new.py, etc.

# If adding v2.0 code to existing v1.6 file:
# Add at END of file with clear delimiter:

# ============================================
# V2.0 ADDITIONS - Added [DATE]
# DO NOT MODIFY ABOVE THIS LINE
# ============================================

def new_v2_function():
    """New functionality for v2.0"""
    pass
```

#### Option B: Create New File in v2/ Directory (Preferred for Major Changes)
```
✅ GOOD:
/backend/agents/
  assessment_agent.py           ← v1.6 (UNTOUCHED)
  /v2/
    assessment_agent.py         ← v2.0 (extends BaseAgent)
```

**File structure:**
- Old v1.6 file: REMAINS EXACTLY AS IS
- New v2.0 file: Goes in `/v2/` subdirectory with SAME NAME
- No suffixes (_fixed, _new, _v2, etc.)

#### Option C: Archive Old File (If Replacing Completely)
```
✅ GOOD:
/backend/agents/
  /archive/
    assessment_agent_v1.6_[DATE].py  ← Archived with date
  assessment_agent.py                 ← New version
```

**Archive naming:**
- Format: `{original_name}_v{version}_{YYYY-MM-DD}.py`
- Move to `/archive/` subdirectory
- Include date for reference
- ONE archive per major version change

---

### 🚫 FORBIDDEN FILE NAMING PATTERNS

**Claude Code: You are FORBIDDEN from creating files with these suffixes:**

```
❌ NEVER CREATE:
*_fixed.py
*_new.py
*_working.py
*_updated.py
*_v2.py (unless in /v2/ directory structure)
*_temp.py
*_backup.py
*_old.py
*_test.py (tests go in /tests/ directory)
*_copy.py
*_final.py
*_final_final.py
*_2.py, *_3.py, etc.
```

**If you find yourself wanting to create a file with a suffix, STOP and ask:**
1. Can I modify the existing file? (Option A)
2. Should this go in `/v2/` directory? (Option B)
3. Should I archive the old version? (Option C)

---

### ✅ CORRECT FILE MANAGEMENT WORKFLOW

#### Scenario 1: Small Change to Existing File
```bash
# DO:
1. Modify /backend/agents/assessment_agent.py directly
2. Use feature flags if needed for v2.0 code
3. Commit with clear message

# DO NOT:
1. Create assessment_agent_fixed.py
2. Have multiple versions floating around
```

#### Scenario 2: Major Refactor (v1.6 → v2.0)
```bash
# DO:
1. Create /backend/agents/v2/assessment_agent.py (NEW)
2. Leave /backend/agents/assessment_agent.py untouched
3. Update routing to use feature flag
4. Commit with clear structure

# DO NOT:
1. Create assessment_agent_v2.py in same directory
2. Rename old file to assessment_agent_old.py
```

#### Scenario 3: Complete Replacement
```bash
# DO:
1. Move current file: 
   mv assessment_agent.py archive/assessment_agent_v1.6_2025-11-12.py
2. Create new file with original name:
   touch assessment_agent.py
3. Implement new version
4. Commit with migration note

# DO NOT:
1. Create assessment_agent_new.py alongside old
2. Have multiple "current" versions
```

---

### 🔍 PRE-COMMIT CHECK: File Naming

**Add to `.git/hooks/pre-commit`:**

```bash
#!/bin/bash

echo "🔍 Checking for forbidden file suffixes..."

# Check for forbidden suffixes
forbidden_files=$(git diff --cached --name-only | grep -E '_(fixed|new|working|updated|temp|backup|old|copy|final|test|[0-9]+)\.(py|ts|js|jsx)$')

if [ -n "$forbidden_files" ]; then
    echo "❌ ERROR: Forbidden file suffixes detected:"
    echo "$forbidden_files"
    echo ""
    echo "RULES:"
    echo "  - Modify existing file directly (Option A)"
    echo "  - Create in /v2/ directory (Option B)"
    echo "  - Archive old version (Option C)"
    echo ""
    echo "DO NOT create files with suffixes: _fixed, _new, _working, etc."
    exit 1
fi

echo "✅ File naming check passed"
```

---

## ❌ ISSUE #2: Documentation Chaos

### The Problem
Random docs scattered everywhere:
```
❌ BAD:
/project-root/
  analysis.md
  thoughts.md
  notes_v2.md
  gap_analysis.md
  implementation_plan_fixed.md
  TODO.txt
  NOTES_FINAL.md
  ...  (50+ random files)
```

**Result:** Can't find anything, duplicate docs, outdated info, cluttered root

---

### ✅ THE RULE: Clean Root, Organized Subfolders

**MANDATORY DOCUMENTATION STRUCTURE:**

```
/project-root/
├── README.md                    ✅ MASTER: Project overview
├── CHANGELOG.md                 ✅ MASTER: Version history
├── MIGRATION_STATUS.md          ✅ MASTER: Current migration state
│
├── /docs/                       📁 All other docs go here
│   ├── /specs/                  📁 Technical specifications
│   │   ├── TECH_SPEC.md         → Technical architecture
│   │   ├── ARCHITECTURE.md      → System architecture
│   │   ├── DATABASE_SPEC.md     → Database schema & design
│   │   ├── DATA_MODEL.md        → Data models & relationships
│   │   ├── INTELLIGENCE_SPEC.md → Intelligence types & framework
│   │   └── API_SPEC.md          → API contracts & endpoints
│   │
│   ├── /migration/              📁 Migration-specific docs
│   │   ├── v1.6_current_state_report.md
│   │   ├── gap_analysis_with_optimizations.md
│   │   ├── baby_step_migration_plan.md
│   │   ├── claude_code_guardrails.md
│   │   └── implementation_tracker.md  → Living document (see below)
│   │
│   ├── /adr/                    📁 Architecture Decision Records
│   │   ├── 001-side-by-side-architecture.md
│   │   ├── 002-feature-flags.md
│   │   └── TEMPLATE.md          → Template for new ADRs
│   │
│   ├── /guides/                 📁 How-to guides
│   │   ├── development_setup.md
│   │   ├── deployment_guide.md
│   │   ├── testing_guide.md
│   │   └── troubleshooting.md
│   │
│   ├── /meeting-notes/          📁 Meeting notes (date-stamped)
│   │   ├── 2025-11-12-kickoff.md
│   │   └── 2025-11-15-planning.md
│   │
│   └── /archive/                📁 Outdated/superseded docs
│       └── old_migration_plan_v1.md
│
├── /backend/                    📁 Source code
├── /frontend/                   📁 Source code
└── /tests/                      📁 Test files
```

---

### 📋 MASTER FILES (Root Level Only)

**Only 3 files allowed in project root:**

#### 1. README.md
```markdown
# IvyLevel Multi-Agent Platform

**Current Version:** v1.6 (migrating to v2.0)  
**Migration Status:** Phase A - Week 3 of 14  
**Last Updated:** 2025-11-12

## Quick Links
- [Technical Specs](docs/specs/)
- [Migration Plan](docs/migration/baby_step_migration_plan.md)
- [Implementation Tracker](docs/migration/implementation_tracker.md)
- [Architecture Decisions](docs/adr/)

## Current Sprint
- ✅ Step A1: Feature flags (complete)
- 🚧 Step A2: BaseAgent (in progress)
- ⏳ Step A3: AssessmentAgentV2 (next)

## Quick Start
[Development setup instructions]
```

#### 2. CHANGELOG.md
```markdown
# Changelog

All notable changes to this project will be documented in this file.

## [v2.0.0-step-A1] - 2025-11-12
### Added
- Feature flag system for v1.6/v2.0 toggle
- Feature flags database table
- API endpoints for flag management

### Changed
- None

### Validation
- ✅ All 6 gates passed
- ✅ v1.6 unaffected
- ✅ Performance: <50ms overhead

## [v1.6.0] - 2025-11-10
[Previous stable version]
```

#### 3. MIGRATION_STATUS.md
```markdown
# Migration Status Dashboard

**Last Updated:** 2025-11-12 14:30  
**Overall Progress:** 8% (2/25 steps complete)

## Current Phase: A - Infrastructure (Week 3-4)
- ✅ Step A1: Feature flags (Day 1) - COMPLETE
- 🚧 Step A2: BaseAgent (Day 2-3) - IN PROGRESS
- ⏳ Step A3: AssessmentAgentV2 (Day 4-5) - NOT STARTED

## Health Metrics
| Metric | v1.6 | v2.0 | Status |
|--------|------|------|--------|
| Response time | 2.3s | N/A | ⏳ |
| Error rate | 0% | N/A | ⏳ |
| Fact extraction | 100% | N/A | ⏳ |

## Blockers
- None

## Next Actions
1. Complete BaseAgent implementation
2. Write unit tests (target 90%+ coverage)
3. Validate v1.6 unaffected

[More detailed tracking in docs/migration/implementation_tracker.md]
```

---

### 🚫 FORBIDDEN IN PROJECT ROOT

**Claude Code: You are FORBIDDEN from creating these in project root:**

```
❌ NEVER CREATE IN ROOT:
analysis.md
notes.md
thoughts.md
todo.txt
TODO.md
ideas.md
scratch.md
temp.md
test.md
old_*.md
new_*.md
*_backup.md
*_old.md
random_file_name.md
```

**If you need to create a doc, it MUST go in appropriate `/docs/` subfolder.**

---

### ✅ CORRECT DOCUMENTATION WORKFLOW

#### Scenario 1: Need to Write Analysis
```bash
# DO:
Create: /docs/migration/gap_analysis_with_optimizations.md

# DO NOT:
Create: /project-root/gap_analysis.md
Create: /project-root/analysis.md
Create: /project-root/gap_analysis_fixed.md
```

#### Scenario 2: Need to Write Meeting Notes
```bash
# DO:
Create: /docs/meeting-notes/2025-11-12-migration-planning.md

# DO NOT:
Create: /project-root/meeting_notes.md
Create: /project-root/notes_11_12.txt
```

#### Scenario 3: Need to Write ADR
```bash
# DO:
Create: /docs/adr/003-circuit-breakers.md

# DO NOT:
Create: /project-root/adr_circuit_breakers.md
Create: /docs/adr/circuit_breakers_new.md
```

#### Scenario 4: Doc Becomes Outdated
```bash
# DO:
Move: /docs/migration/old_plan.md → /docs/archive/old_plan_2025-11-01.md

# DO NOT:
Rename: old_plan.md → old_plan_old.md
Leave: Multiple versions in same directory
```

---

### 🔍 PRE-COMMIT CHECK: Documentation Structure

**Add to `.git/hooks/pre-commit`:**

```bash
#!/bin/bash

echo "🔍 Checking documentation structure..."

# Check for forbidden files in root
forbidden_root=$(git diff --cached --name-only | grep -E '^[^/]+\.md$' | grep -v -E '^(README|CHANGELOG|MIGRATION_STATUS)\.md$')

if [ -n "$forbidden_root" ]; then
    echo "❌ ERROR: Markdown files not allowed in project root:"
    echo "$forbidden_root"
    echo ""
    echo "RULES:"
    echo "  - Only README.md, CHANGELOG.md, MIGRATION_STATUS.md allowed in root"
    echo "  - All other docs must go in /docs/ subfolders"
    echo ""
    echo "Move to:"
    echo "  - /docs/specs/ (technical specs)"
    echo "  - /docs/migration/ (migration docs)"
    echo "  - /docs/adr/ (architecture decisions)"
    echo "  - /docs/guides/ (how-to guides)"
    exit 1
fi

echo "✅ Documentation structure check passed"
```

---

## ❌ ISSUE #3: Missing Progress Tracking

### The Problem
No systematic tracking of:
- What's implemented vs what's planned
- Test results per step
- Version control history
- Migration backlog

**Result:** Don't know where we are, can't see progress, repeat work

---

### ✅ THE RULE: Living Specs That Track Everything

**MANDATORY TRACKING DOCUMENTS:**

### 1. Implementation Tracker (Living Document)

**File:** `/docs/migration/implementation_tracker.md`

**Updates:** After EVERY step completion

```markdown
# Implementation Tracker - IvyLevel v1.6 → v2.0

**Last Updated:** 2025-11-12 14:30  
**Overall Progress:** 8% (2/25 completed)

---

## Phase A: Infrastructure (Week 3-4)

### Step A1: Feature Flag System ✅ COMPLETE
**Status:** 🟢 DONE  
**Completed:** 2025-11-12  
**Duration:** 1 day (planned: 1 day)  

#### Implementation Details
- **Files Created:**
  - `/backend/utils/feature_flags.py` (245 LOC)
  - `/backend/database/migrations/001_feature_flags.sql`
  - `/backend/api/routes/feature_flags.py` (120 LOC)

- **Files Modified:**
  - None (all new files)

- **Database Changes:**
  - Created `feature_flags` table (7 columns)
  - Added indexes: `idx_feature_flags_enabled`, `idx_feature_flags_name`

#### Testing Results
- **Unit Tests:** 15/15 passing (100%)
- **Integration Tests:** 8/8 passing (100%)
- **Coverage:** 94%
- **Performance:** <50ms overhead (baseline: 2.3s)

#### Validation Gates
- ✅ Gate 1: Code Quality - PASS (pylint 9.2/10)
- ✅ Gate 2: Unit Tests - PASS (15/15)
- ✅ Gate 3: Integration Tests - PASS (8/8)
- ✅ Gate 4: Database Integrity - PASS (no existing tables modified)
- ✅ Gate 5: Performance - PASS (<50ms overhead)
- ✅ Gate 6: Monitoring - PASS (no errors in logs)

#### Version Control
- **Commit:** `abc123f`
- **Tag:** `v2.0-step-A1-complete`
- **PR:** #45 (approved by Siraj)
- **Deployed to:** Dev environment

#### Issues & Resolution
- None

#### Rollback Plan
```bash
# Disable all flags
UPDATE feature_flags SET enabled = false;

# Drop table
DROP TABLE feature_flags;

# Revert commit
git revert abc123f
```

---

### Step A2: BaseAgent Abstract Class 🚧 IN PROGRESS
**Status:** 🟡 IN PROGRESS (60% complete)  
**Started:** 2025-11-12  
**Expected Completion:** 2025-11-13  
**Assignee:** Claude Code + Siraj (review)

#### Implementation Details
- **Files Created:**
  - `/backend/agents/v2/base_agent.py` (380 LOC - in progress)
  - `/backend/agents/v2/__init__.py`

- **Files Modified:**
  - None

- **Database Changes:**
  - None (uses existing tables)

#### Testing Results
- **Unit Tests:** 8/12 passing (67% - in progress)
- **Integration Tests:** Not started
- **Coverage:** 78% (target: 90%)

#### Current Blockers
- Need to implement `_enforce_fact_loading()` method
- Need to add error handling for missing facts

#### Next Actions
1. Complete `_enforce_fact_loading()` (2 hours)
2. Write remaining unit tests (3 hours)
3. Run integration tests
4. Code review with Siraj

---

### Step A3: AssessmentAgentV2 ⏳ NOT STARTED
**Status:** ⏳ PLANNED  
**Planned Start:** 2025-11-14  
**Estimated Duration:** 2 days  

#### Dependencies
- ✅ Step A1: Feature flags (complete)
- 🚧 Step A2: BaseAgent (in progress)

#### Planned Implementation
- Create `/backend/agents/v2/assessment_agent_v2.py`
- Extend BaseAgent
- Implement same interface as v1.6 for compatibility
- Add routing logic in API

#### Success Criteria
- Shadow mode shows 100% equivalence with v1.6
- All 6 validation gates pass
- Can toggle between v1.6 and v2.0 via feature flag

---

## Phase B: Registry Infrastructure (Week 5-6) ⏳ NOT STARTED

[Future phases listed with estimated dates]

---

## Summary Statistics

### Overall Progress
- **Total Steps:** 25
- **Completed:** 2 (8%)
- **In Progress:** 1 (4%)
- **Blocked:** 0
- **Not Started:** 22 (88%)

### Time Tracking
- **Estimated Total:** 60 days
- **Elapsed:** 2 days
- **On Track:** Yes (+0 days ahead of schedule)

### Quality Metrics
- **Average Test Coverage:** 86% (target: 90%)
- **Average Validation Gate Pass Rate:** 100%
- **Rollbacks Required:** 0

### Risk Status
- 🟢 On track, no blockers
```

---

### 2. Test Results Log (Living Document)

**File:** `/docs/migration/test_results_log.md`

**Updates:** After EVERY test run

```markdown
# Test Results Log

---

## 2025-11-12 14:30 - Step A1: Feature Flags

### Unit Tests
```bash
$ pytest backend/tests/v2/test_feature_flags.py -v --cov

test_create_flag ................................. PASSED
test_update_flag ................................. PASSED
test_delete_flag ................................. PASSED
test_evaluate_flag_percentage .................... PASSED
test_evaluate_flag_segments ...................... PASSED
test_evaluate_flag_conditions .................... PASSED
test_cache_invalidation .......................... PASSED
test_default_flags ............................... PASSED
test_rollout_percentage .......................... PASSED
test_concurrent_updates .......................... PASSED
test_feature_flag_api_create ..................... PASSED
test_feature_flag_api_toggle ..................... PASSED
test_feature_flag_api_get ........................ PASSED
test_feature_flag_api_list ....................... PASSED
test_feature_flag_api_delete ..................... PASSED

15 passed, 0 failed, 0 skipped
Coverage: 94%
Duration: 2.3s
```

### Integration Tests
```bash
$ pytest backend/tests/integration/test_feature_flags_integration.py -v

test_v1_routing_when_flag_off .................... PASSED
test_v2_routing_when_flag_on ..................... PASSED
test_gradual_rollout_10_percent .................. PASSED
test_gradual_rollout_50_percent .................. PASSED
test_rollback_to_v1 .............................. PASSED
test_flag_toggle_no_downtime ..................... PASSED
test_flag_persistence_across_restarts ............ PASSED
test_concurrent_requests_different_flags ......... PASSED

8 passed, 0 failed, 0 skipped
Duration: 5.7s
```

### Performance Benchmark
```bash
$ python scripts/benchmark_feature_flags.py

Flag evaluation time: 0.3ms (P50), 0.8ms (P95)
Overhead vs direct routing: <1ms
Memory usage: +2MB (negligible)
✅ Performance: PASS
```

---

## 2025-11-12 10:15 - Step A2: BaseAgent (In Progress)

### Unit Tests
```bash
$ pytest backend/tests/v2/test_base_agent.py -v --cov

test_abstract_methods ............................ PASSED
test_fact_loading_enforcement .................... PASSED
test_insufficient_facts_handling ................. PASSED
test_intelligence_orchestration .................. PASSED
test_universal_intelligence_loading .............. PASSED
test_domain_intelligence_loading ................. PASSED
test_response_synthesis .......................... PASSED
test_error_handling .............................. PASSED
test_logging ..................................... FAILED ❌
test_metrics_collection .......................... FAILED ❌
test_feature_flag_integration .................... FAILED ❌
test_cache_utilization ........................... FAILED ❌

8 passed, 4 failed, 0 skipped
Coverage: 78% (target: 90%)
Duration: 1.8s
```

**Failed Tests Analysis:**
- `test_logging`: Missing log entries for fact loading
- `test_metrics_collection`: Metrics not being recorded
- `test_feature_flag_integration`: Flag check not implemented
- `test_cache_utilization`: Cache not being used

**Action Items:**
1. Add logging to `_load_facts()` method
2. Implement metrics collection
3. Add feature flag check in `handleQuery()`
4. Implement Redis caching

---

[Additional test runs as we progress]
```

---

### 3. Database Schema Tracker (Living Document)

**File:** `/docs/specs/DATABASE_SCHEMA_TRACKER.md`

**Updates:** After EVERY database change

```markdown
# Database Schema Tracker

**Last Updated:** 2025-11-12 14:30  
**Current Version:** v1.6.1 (migrating to v2.0)

---

## Schema Change Log

### v2.0-step-A1 (2025-11-12) - Feature Flags

#### Added Tables
```sql
CREATE TABLE feature_flags (
    flag_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    enabled BOOLEAN DEFAULT FALSE,
    rollout_percentage INTEGER DEFAULT 0,
    target_segments TEXT[],
    conditions JSONB,
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

#### Added Indexes
- `idx_feature_flags_enabled` on `enabled`
- `idx_feature_flags_name` on `name`

#### Migration Files
- UP: `/backend/database/migrations/001_feature_flags.sql`
- DOWN: Revert with `DROP TABLE feature_flags;`

#### Impact Assessment
- ✅ No existing tables modified
- ✅ No existing data affected
- ✅ Reversible (can drop table)
- ✅ Performance: No impact on existing queries

---

### v1.6.0 (2025-11-10) - Baseline

#### Existing Tables (DO NOT MODIFY)
1. **vital_facts** (104 fact kinds)
   - Primary key: `id`
   - Foreign keys: `student_id`
   - Indexes: 5
   - Row count: ~15,000

2. **conversation_state**
   - Primary key: `conversation_id`
   - Foreign keys: `student_id`
   - Indexes: 3
   - Row count: ~500

3. **question_history**
   - Primary key: `id`
   - Foreign keys: `conversation_id`
   - Indexes: 4
   - Row count: ~8,000

4. [Other existing tables...]

---

## Upcoming Changes (Planned)

### v2.0-step-B1 (Week 5) - Registry Tables
- Create `intelligence_type_registry`
- Create `framework_chip_registry`
- Create `archetype_registry`
- No modifications to existing tables

[Continue listing planned changes]
```

---

### 4. Version Control Log (Living Document)

**File:** `/docs/migration/version_control_log.md`

**Updates:** After EVERY commit

```markdown
# Version Control Log

---

## 2025-11-12 14:30 - Step A1 Complete

**Commit:** `abc123f`  
**Tag:** `v2.0-step-A1-complete`  
**Branch:** `feature/v2-feature-flags`  
**Author:** Claude Code  
**Reviewer:** Siraj (approved)  

### Commit Message
```
feat(v2/flags): Add feature flag system for v1.6/v2.0 toggle

Implements feature flag infrastructure to safely route traffic between
v1.6 and v2.0 Assessment Agent implementations.

Changes:
- Created /backend/utils/feature_flags.py (245 LOC)
- Created feature_flags table in database
- Added POST /api/feature-flags/toggle endpoint
- Added GET /api/feature-flags/{flag_id} endpoint

Validation:
- ✅ Unit tests: 15/15 passing
- ✅ Integration tests: 8/8 passing
- ✅ v1.6 unaffected: Verified
- ✅ Performance: <50ms overhead
- ✅ Coverage: 94%

Rollback: Set all flags to 0%, DROP feature_flags table

Refs: #45, VXPro-DELIVERABLE-4-STEP-A1
```

### Files Changed
```
A  backend/utils/feature_flags.py                    +245
A  backend/database/migrations/001_feature_flags.sql +42
A  backend/api/routes/feature_flags.py               +120
A  backend/tests/v2/test_feature_flags.py            +380
A  backend/tests/integration/test_feature_flags_integration.py +215
M  docs/migration/implementation_tracker.md          +65
M  docs/migration/test_results_log.md                +45
M  README.md                                         +3
M  CHANGELOG.md                                      +15
```

### Deployment
- **Environment:** Development
- **Deployed At:** 2025-11-12 14:35
- **Status:** ✅ Successful
- **Rollout:** 0% (shadow mode)

---

## 2025-11-12 10:15 - Step A2 Started

**Commit:** `def456a`  
**Branch:** `feature/v2-base-agent`  
**Author:** Claude Code  
**Status:** 🚧 Work in progress

### Commit Message
```
wip(v2/agents): Initial BaseAgent implementation (60% complete)

Started implementation of abstract BaseAgent class.
Currently implementing fact-loading enforcement.

Changes:
- Created /backend/agents/v2/base_agent.py (partial)
- Added unit tests (8/12 passing)

Next:
- Complete _enforce_fact_loading() method
- Add error handling
- Reach 90%+ test coverage
```

### Files Changed
```
A  backend/agents/v2/base_agent.py                   +380
A  backend/agents/v2/__init__.py                     +15
A  backend/tests/v2/test_base_agent.py               +290
M  docs/migration/implementation_tracker.md          +35
```

---

[Continue logging every commit]
```

---

### 5. Specs Master Index (Living Document)

**File:** `/docs/specs/MASTER_INDEX.md`

**Purpose:** Single source of truth for all specs

```markdown
# Specs Master Index

**Last Updated:** 2025-11-12 14:30

---

## Core Specifications

### 1. Technical Specification
**File:** `/docs/specs/TECH_SPEC.md`  
**Last Updated:** 2025-11-12  
**Version:** v2.0 (draft)  
**Status:** 🟡 In Progress (Step A2)

**Sections:**
- [x] System Overview
- [x] Technology Stack
- [x] Development Environment
- [x] CI/CD Pipeline
- [ ] Deployment Architecture (pending)
- [ ] Monitoring & Logging (pending)

---

### 2. Architecture Specification
**File:** `/docs/specs/ARCHITECTURE.md`  
**Last Updated:** 2025-11-12  
**Version:** v2.0 (draft)  
**Status:** ✅ Complete (for Phase A)

**Sections:**
- [x] High-Level Architecture
- [x] BaseAgent Pattern
- [x] IntelligenceRegistry Pattern
- [x] Feature Flag System
- [x] Side-by-Side Architecture
- [ ] Multi-Agent Orchestration (pending Phase C)
- [ ] Two-Stream Model (pending Phase D)

---

### 3. Database Specification
**File:** `/docs/specs/DATABASE_SPEC.md`  
**Last Updated:** 2025-11-12  
**Version:** v1.6.1 → v2.0  
**Status:** 🟡 In Progress

**Sections:**
- [x] Existing v1.6 Schema (baseline)
- [x] v2.0 Step A1: Feature flags table
- [ ] v2.0 Step B1: Registry tables (pending)
- [ ] v2.0 Step C1: Intelligence types (pending)

**Schema Change Log:** See `/docs/specs/DATABASE_SCHEMA_TRACKER.md`

---

### 4. Data Model Specification
**File:** `/docs/specs/DATA_MODEL.md`  
**Last Updated:** 2025-11-10  
**Version:** v1.6  
**Status:** ✅ Current (no changes in Phase A)

**Sections:**
- [x] Student Model
- [x] Fact Model (104 kinds)
- [x] Conversation Model
- [x] Assessment Session Model

---

### 5. Intelligence Specification
**File:** `/docs/specs/INTELLIGENCE_SPEC.md`  
**Last Updated:** 2025-11-11  
**Version:** v2.0 (from VXPro deliverables)  
**Status:** 📖 Reference (implementation pending)

**Sections:**
- [x] 5-Level Hierarchy (Type → Framework → Tactic → Technique → Chip)
- [x] 46 Intelligence Types Taxonomy
- [x] 7 Universal Types
- [x] 6 Assessment-Specific Types
- [ ] Implementation Status (tracking per type)

**Implementation Tracking:** See `/docs/migration/intelligence_implementation_tracker.md`

---

### 6. API Specification
**File:** `/docs/specs/API_SPEC.md`  
**Last Updated:** 2025-11-12  
**Version:** v1.6 + v2.0 additions  
**Status:** 🟡 In Progress

**Sections:**
- [x] v1.6 Endpoints (existing)
- [x] Authentication
- [x] v2.0 Feature Flags Endpoints
- [ ] v2.0 Assessment v2 Endpoints (pending Step A3)
- [ ] v2.0 Intelligence Endpoints (pending Phase B)

---

### 7. End-to-End Flow Specification
**File:** `/docs/specs/E2E_FLOW_SPEC.md`  
**Last Updated:** 2025-11-12  
**Version:** v2.0 (draft)  
**Status:** 🟡 In Progress

**Sections:**
- [x] v1.6 Assessment Flow (baseline)
- [x] v2.0 Routing Decision Flow (with feature flags)
- [ ] v2.0 BaseAgent Flow (pending Step A2)
- [ ] v2.0 Intelligence Orchestration Flow (pending Phase B)
- [ ] v2.0 Two-Stream Synthesis Flow (pending Phase D)

**Flow Diagrams:** See `/docs/specs/flow-diagrams/`

---

## Migration-Specific Specs

### 8. Migration Backlog
**File:** `/docs/migration/implementation_tracker.md`  
**Updates:** Real-time  
**Status:** 8% complete (2/25 steps)

**Tracking:**
- Step-by-step implementation status
- Test results per step
- Version control commits per step
- Blockers and resolutions

### 9. Gap Analysis
**File:** `/docs/migration/gap_analysis_with_optimizations.md`  
**Created:** 2025-11-11  
**Status:** ✅ Complete (reference)

**Sections:**
- Component-by-component gaps
- Risk assessment
- Smart optimizations
- Critical path

### 10. Baby-Step Plan
**File:** `/docs/migration/baby_step_migration_plan.md`  
**Created:** 2025-11-11  
**Status:** ✅ Complete (reference)

**Sections:**
- 50-100 atomic implementation steps
- Validation criteria per step
- Rollback procedures
- Timeline estimates

---

## Quick Reference

| Spec | For What | Status | Next Update |
|------|----------|--------|-------------|
| TECH_SPEC | Infrastructure | 🟡 In Progress | After Step A3 |
| ARCHITECTURE | System design | ✅ Current | After Phase B |
| DATABASE_SPEC | Schema | 🟡 In Progress | After Step B1 |
| DATA_MODEL | Data structures | ✅ Current | No changes Phase A |
| INTELLIGENCE_SPEC | Coaching intelligence | 📖 Reference | After Phase C |
| API_SPEC | Endpoints | 🟡 In Progress | After Step A3 |
| E2E_FLOW_SPEC | User flows | 🟡 In Progress | After Phase A |
| implementation_tracker | Progress | 🔄 Real-time | Every step |

---

## Maintenance Rules

1. **Update frequency:**
   - Implementation tracker: After every step
   - Test results log: After every test run
   - Version control log: After every commit
   - Schema tracker: After every database change
   - Master specs: At end of each phase

2. **Who updates:**
   - Claude Code: Auto-updates implementation_tracker, test_results_log
   - Human review: Approves updates, corrects if needed
   - Both: Collaborate on architecture decisions (ADRs)

3. **Quality checks:**
   - All specs must have "Last Updated" date
   - All specs must have version number
   - All specs must have status indicator
   - All cross-references must be valid

---

**END OF MASTER INDEX**
```

---

## 🔍 PRE-COMMIT CHECK: All Three Issues

**Complete pre-commit hook** (add to `.git/hooks/pre-commit`):

```bash
#!/bin/bash

echo "🚀 Running IvyLevel pre-commit checks..."
echo ""

# ============================================
# CHECK 1: File Naming
# ============================================
echo "🔍 Check 1/3: File naming conventions..."

forbidden_files=$(git diff --cached --name-only | grep -E '_(fixed|new|working|updated|temp|backup|old|copy|final|test|[0-9]+)\.(py|ts|js|jsx|md)$')

if [ -n "$forbidden_files" ]; then
    echo "❌ FAILED: Forbidden file suffixes detected:"
    echo "$forbidden_files"
    echo ""
    echo "RULES:"
    echo "  - Modify existing file directly (Option A)"
    echo "  - Create in /v2/ directory with same name (Option B)"
    echo "  - Archive old version to /archive/ (Option C)"
    echo ""
    exit 1
fi

echo "✅ PASSED: File naming"
echo ""

# ============================================
# CHECK 2: Documentation Structure
# ============================================
echo "🔍 Check 2/3: Documentation structure..."

forbidden_root=$(git diff --cached --name-only | grep -E '^[^/]+\.md$' | grep -v -E '^(README|CHANGELOG|MIGRATION_STATUS)\.md$')

if [ -n "$forbidden_root" ]; then
    echo "❌ FAILED: Markdown files not allowed in project root:"
    echo "$forbidden_root"
    echo ""
    echo "RULES:"
    echo "  - Only README.md, CHANGELOG.md, MIGRATION_STATUS.md in root"
    echo "  - All other docs go in /docs/ subfolders"
    echo ""
    exit 1
fi

echo "✅ PASSED: Documentation structure"
echo ""

# ============================================
# CHECK 3: Tracking Documents Updated
# ============================================
echo "🔍 Check 3/3: Tracking documents updated..."

# Get list of changed code files
code_changes=$(git diff --cached --name-only | grep -E '\.(py|ts|js|jsx)$')

if [ -n "$code_changes" ]; then
    # Check if tracking docs are also updated
    tracker_updated=$(git diff --cached --name-only | grep 'docs/migration/implementation_tracker.md')
    
    if [ -z "$tracker_updated" ]; then
        echo "⚠️  WARNING: Code changed but implementation_tracker.md not updated"
        echo "Changed files:"
        echo "$code_changes"
        echo ""
        echo "REMINDER: Update /docs/migration/implementation_tracker.md"
        echo ""
        read -p "Continue anyway? (y/n) " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    fi
fi

echo "✅ PASSED: Tracking documents"
echo ""

# ============================================
# ALL CHECKS PASSED
# ============================================
echo "🎉 All pre-commit checks passed!"
echo ""
```

---

## 📋 SUMMARY: The 3 Critical Rules

### Rule #1: One File, One Purpose, No Suffixes
- ✅ Modify existing file directly (with feature flags)
- ✅ Create in `/v2/` with SAME name
- ✅ Archive old to `/archive/` with date
- ❌ NEVER create: `*_fixed.py`, `*_new.py`, `*_v2.py` (in same dir)

### Rule #2: Clean Root, Organized Subfolders
- ✅ Root: Only `README.md`, `CHANGELOG.md`, `MIGRATION_STATUS.md`
- ✅ Everything else: `/docs/` subfolders
- ❌ NEVER create random `.md` files in root

### Rule #3: Living Specs That Track Everything
- ✅ Update `implementation_tracker.md` after every step
- ✅ Update `test_results_log.md` after every test
- ✅ Update `version_control_log.md` after every commit
- ✅ Update `DATABASE_SCHEMA_TRACKER.md` after schema changes
- ✅ Maintain `MASTER_INDEX.md` as single source of truth

---

## ✅ Claude Code Acknowledgment Required

**Before ANY code changes, Claude Code must respond:**

```
✅ CRITICAL RULES ACKNOWLEDGED:

Rule #1: File Naming
- I will NOT create files with suffixes (_fixed, _new, etc.)
- I will either: modify existing, create in /v2/, or archive old

Rule #2: Documentation
- I will NOT create random .md files in project root
- I will put all docs in /docs/ subfolders

Rule #3: Tracking
- I will update implementation_tracker.md after every step
- I will update test_results_log.md after every test
- I will update version_control_log.md after every commit
- I will update DATABASE_SCHEMA_TRACKER.md after schema changes

I understand these rules are NON-NEGOTIABLE.
```

---

**END OF CRITICAL RULES**