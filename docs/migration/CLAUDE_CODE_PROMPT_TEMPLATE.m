# Claude Code Prompt Template: IvyLevel v1.6 → v2.0 Migration Step Execution

**Purpose:** Template prompt for Claude Code to execute each migration step safely  
**Usage:** Copy this template, fill in [STEP_SPECIFIC] sections, feed to Claude Code  
**Critical:** Contains strict guardrails to prevent "loose cannon" behavior

---

## 🚨 MANDATORY PRE-FLIGHT CHECKS

**Claude Code: You MUST answer these questions BEFORE writing ANY code.**

### Question 1: What is the EXACT goal of this change?
**Answer:** [ONE SENTENCE - e.g., "Create feature flag system to toggle between v1.6 and v2.0"]

### Question 2: Which files will be touched?
**Files to CREATE (new files - ✅ ALLOWED):**
- [List new files, e.g., `/backend/utils/feature_flags.py`]

**Files to MODIFY (existing files - ⚠️ REQUIRES JUSTIFICATION):**
- [List files to modify, e.g., `/backend/api/assessment.py`]
- **Justification:** [Why can't we create new file instead?]

**Files to DELETE (❌ FORBIDDEN - should be NONE):**
- [Should be EMPTY - if not, STOP and reconsider]

### Question 3: What are the dependencies?
**What imports these files:**
- [List reverse dependencies]

**What database tables accessed:**
- [List tables - READONLY or READ/WRITE?]

**What API contracts exist:**
- [List endpoints that depend on this code]

### Question 4: What is the rollback plan?
**Rollback Method:** [Feature flag / Database migration / Code revert]

**Exact Steps:**
1. [Step 1 of rollback]
2. [Step 2 of rollback]

**Validation that rollback worked:**
- [How to verify rollback successful]

### Question 5: What is the validation strategy?
**Unit tests to write:**
- [List test functions]

**Integration tests to run:**
- [List test suites]

**Manual validation:**
- [Steps to manually verify]

**Exit criteria:**
- [When is this step DONE?]

---

## 🛡️ STRICT FILE OPERATION RULES

### ✅ ALLOWED Operations

1. **Create new files in `/v2/` directories**
   ```
   /backend/agents/v2/
   /backend/intelligence/v2/
   /backend/database/v2_migrations/
   ```
   - Must include header comment with purpose
   - Must not conflict with existing names

2. **Add new database tables (via migrations only)**
   ```sql
   -- Migration: NNN_v2_description.sql
   CREATE TABLE new_table (...);  -- ✅ OK
   ALTER TABLE existing ADD COLUMN ...;  -- ⚠️ Only if nullable
   ```
   - Must be reversible (include DOWN migration)
   - Must not modify existing data

3. **Add new API routes (with feature flags)**
   ```python
   @router.post("/api/v2/assessment/message")  # ✅ New route OK
   async def process_v2(...):
       if not feature_flags.enabled("use_v2"):
           return {"error": "v2 not enabled"}
   ```

### ❌ FORBIDDEN Operations

1. **NEVER delete existing files**
   - No `rm` commands
   - No file deletions in git
   - If file seems unnecessary, COMMENT IT OUT first

2. **NEVER modify database schemas destructively**
   - No `ALTER TABLE ... DROP COLUMN`
   - No `DROP TABLE` on existing tables
   - No `ALTER TABLE ... MODIFY` that changes types

3. **NEVER break existing API contracts**
   - Don't change request/response formats for v1.6 endpoints
   - Don't remove existing endpoints
   - Don't rename URL paths

4. **NEVER modify core v1.6 logic directly**
   - Don't edit `/backend/agents/assessment_agent.py` unless:
     - Creating new function at EOF
     - Behind feature flag
     - With explicit approval

### ⚠️ CONDITIONAL Operations (Require Approval)

**If you need to modify existing file:**
1. Explain why new file won't work
2. Show exact lines to change
3. Prove it's behind feature flag
4. Prove it has rollback

**If you need to add column to existing table:**
1. Prove column is nullable (no defaults)
2. Show it won't break existing queries
3. Update all relevant indexes
4. Include migration rollback

---

## 📝 STEP-SPECIFIC IMPLEMENTATION

### [STEP NAME]: [Brief Description]
**Phase:** [A/B/C/D/E/F]  
**Duration:** [X days]  
**Risk Level:** [🔴 CRITICAL / 🟠 HIGH / 🟡 MEDIUM / 🟢 LOW]

### Prerequisites
**Before starting this step:**
- [ ] Previous step ([STEP-X]) validated and complete
- [ ] No outstanding bugs from previous steps
- [ ] Feature flags working (can toggle)
- [ ] Baseline metrics captured

### Implementation Details

#### Part 1: [Component A]
**Purpose:** [Why we need this]

**Code to create:**
```python
# File: [path/to/new_file.py]
# DO: Create this NEW file

# ============================================
# V2.0 ADDITION - [STEP NAME]
# Purpose: [One sentence]
# Created: [DATE]
# ============================================

[ACTUAL CODE HERE]
```

**Validation:**
- [ ] File created successfully
- [ ] Can be imported without errors
- [ ] Unit tests pass: [X/X]

---

#### Part 2: [Component B]
**Purpose:** [Why we need this]

**Code to modify (IF NECESSARY):**
```python
# File: [path/to/existing_file.py]
# WARNING: Modifying existing file
# Justification: [REQUIRED]

# Find this code:
"""
[EXACT EXISTING CODE TO SEARCH FOR]
"""

# Change to:
"""
[NEW CODE]
"""

# OR add at end of file:
# ============================================
# V2.0 ADDITION - DO NOT MODIFY ABOVE
# ============================================
[NEW FUNCTIONS]
```

**Validation:**
- [ ] Change is behind feature flag
- [ ] v1.6 still works (flag OFF)
- [ ] v2.0 works (flag ON)
- [ ] All tests pass: [X/X]

---

#### Part 3: [Component C - Database]
**Purpose:** [Why we need this]

**Migration file:**
```sql
-- File: migrations/XXX_v2_[description].sql
-- Migration: UP

-- ============================================
-- V2.0 MIGRATION - [STEP NAME]
-- Purpose: [One sentence]
-- Created: [DATE]
-- Reversible: YES
-- ============================================

BEGIN;

-- CREATE new tables (✅ ALLOWED)
CREATE TABLE IF NOT EXISTS new_table (
    id TEXT PRIMARY KEY,
    ...
);

-- ADD columns to existing tables (⚠️ MUST BE NULLABLE)
-- ALTER TABLE existing_table ADD COLUMN new_col TEXT NULL;

-- DO NOT: DROP anything, MODIFY types, ADD NOT NULL

COMMIT;

-- ============================================
-- Migration: DOWN (ROLLBACK)
-- ============================================

BEGIN;

DROP TABLE IF EXISTS new_table;
-- ALTER TABLE existing_table DROP COLUMN new_col;

COMMIT;
```

**Validation:**
- [ ] Migration runs successfully (UP)
- [ ] Existing tables unchanged
- [ ] Can rollback successfully (DOWN)
- [ ] Schema matches specification

---

### Validation Checklist (MUST ALL PASS)

#### Gate 1: Code Quality ✅
```bash
# Linting
pylint [new_files] --fail-under=9.0

# Type checking
mypy [new_files] --strict

# Style
black --check .
isort --check .
```
- [ ] All checks pass with no errors

#### Gate 2: Unit Tests ✅
```bash
# Run new tests
pytest backend/tests/v2/test_[step_name].py -v --cov --cov-fail-under=90

# Run ALL existing tests (ensure nothing broken)
pytest backend/tests/ -v
```
- [ ] New tests pass: [X/X]
- [ ] Coverage: [X]% (≥90%)
- [ ] All existing tests still pass: [X/X]

#### Gate 3: Integration Tests ✅
```bash
# v1.6 still works
pytest backend/tests/integration/test_assessment_v1.py -v

# v2.0 works equivalently
pytest backend/tests/integration/test_assessment_v2.py -v

# Side-by-side comparison
python scripts/validate_equivalence.py --step=[step_name]
```
- [ ] v1.6 tests pass: [X/X]
- [ ] v2.0 tests pass: [X/X]
- [ ] Equivalence validated: 100%

#### Gate 4: Database Integrity ✅
```sql
-- Verify no existing tables modified
SELECT COUNT(*) FROM information_schema.columns 
WHERE table_name IN ('vital_facts', 'conversation_state', 'question_history');
-- Should equal baseline count

-- Verify new tables created
SELECT table_name FROM information_schema.tables 
WHERE table_name LIKE '%[expected_pattern]%';
```
- [ ] Existing schema unchanged
- [ ] New schema as expected

#### Gate 5: Performance ✅
```python
# Benchmark
python scripts/benchmark_assessment.py --version=v1.6
python scripts/benchmark_assessment.py --version=v2.0 --step=[step_name]
```
- [ ] v2.0 response time: [X]s (within 10% of v1.6: [Y]s)
- [ ] v2.0 error rate: [X]% (≤ v1.6: [Y]%)
- [ ] No memory leaks detected

#### Gate 6: Monitoring ✅
```bash
# Check logs for errors
grep -i "error" logs/assessment_agent.log | tail -50

# Check feature flag metrics
curl http://localhost:8000/api/metrics/feature-flags
```
- [ ] No unexpected errors in logs
- [ ] Feature flag toggle working
- [ ] Metrics being collected

---

### Rollback Procedure (If Needed)

**Step 1: Disable feature flag (< 1 min)**
```bash
curl -X POST http://localhost:8000/api/feature-flags/toggle \
  -d '{"flag_id": "[flag_name]", "enabled": false}'
```

**Step 2: Verify v1.6 working**
```bash
curl http://localhost:8000/api/health/check
# Should return v1.6 version
```

**Step 3: Code rollback (if needed)**
```bash
# Option A: Revert specific commit
git revert [commit_hash]

# Option B: Delete new files
rm -rf backend/agents/v2/[new_files]

# Option C: Reset to previous tag
git reset --hard v2.0-step-[previous]-complete
```

**Step 4: Database rollback**
```bash
# Run DOWN migration
alembic downgrade [previous_revision]
```

**Step 5: Validate rollback**
- [ ] v1.6 handling all traffic
- [ ] No errors in logs
- [ ] All metrics normal
- [ ] Database schema reverted

---

## 🎯 SUCCESS CRITERIA

**This step is DONE when ALL of these are TRUE:**
- [ ] All 6 validation gates passed (GREEN)
- [ ] v1.6 completely unaffected (can verify with flag OFF)
- [ ] v2.0 feature toggleable via flag
- [ ] No performance degradation (within 10%)
- [ ] Rollback tested and verified working
- [ ] Documentation updated
- [ ] Git committed with validation proof
- [ ] Tagged: `v2.0-step-[X]-complete`

**Metrics captured:**
- Response time: v1.6 = [X]s, v2.0 = [Y]s
- Error rate: v1.6 = [X]%, v2.0 = [Y]%
- Test coverage: [X]%
- Fact extraction rate: [X]%

---

## 📝 GIT COMMIT FORMAT

```
[type]([scope]): [subject]

[body - explain what and why, not how]

Changes:
- [Specific change 1]
- [Specific change 2]

Validation:
- ✅ Unit tests: [X/X] passing
- ✅ Integration tests: [X/X] passing  
- ✅ v1.6 unaffected: Verified
- ✅ v2.0 works: Verified
- ✅ Performance: <[X]s (baseline: [Y]s)
- ✅ Coverage: [Z]%

Rollback: [Exact steps]

Refs: #[issue], [deliverable-reference]
```

**Example:**
```
feat(v2/agents): Add feature flag system for v1.6/v2.0 toggle

Implements feature flag infrastructure to safely route traffic between
v1.6 and v2.0 Assessment Agent implementations. Enables gradual rollout
with instant rollback capability.

Changes:
- Created /backend/utils/feature_flags.py with FeatureFlags class
- Created feature_flags table in database
- Added POST /api/feature-flags/toggle endpoint
- Added GET /api/feature-flags/{flag_id} endpoint

Validation:
- ✅ Unit tests: 15/15 passing
- ✅ Integration tests: 8/8 passing
- ✅ v1.6 unaffected: All existing tests pass
- ✅ v2.0 works: Flag toggle verified
- ✅ Performance: <50ms overhead (baseline: 2.3s)
- ✅ Coverage: 94%

Rollback: Set all flags to 0%, DROP feature_flags table

Refs: #123, VXPro-DELIVERABLE-4-STEP-A1
```

---

## 🚨 CIRCUIT BREAKER (Auto-Rollback)

**Claude Code: If you detect ANY of these, STOP immediately:**

| Condition | Threshold | Action |
|-----------|-----------|--------|
| Test failures | ANY test fails | STOP, fix test OR rollback |
| Performance regression | >10% slower | STOP, investigate OR rollback |
| Error rate increase | >1% errors | STOP, debug OR rollback |
| Coverage drop | <90% | STOP, add tests |
| Type errors | ANY mypy error | STOP, fix types |
| Lint failures | ANY pylint error <9.0 | STOP, fix lint |

**DO NOT proceed if ANY gate fails. Fix OR rollback.**

---

## 📚 DOCUMENTATION REQUIREMENTS

**After completing this step, update:**

1. **ADR (Architecture Decision Record)**
   - File: `/docs/adr/XXX-[step-name].md`
   - Template: See `/docs/adr/TEMPLATE.md`
   - Must include: Context, Decision, Consequences, Alternatives

2. **Changelog**
   - File: `/docs/CHANGELOG.md`
   - Add entry with date, step name, changes, validation

3. **Traceability Matrix**
   - File: `/docs/traceability_matrix.md`
   - Map VXPro spec reference → Implementation files

4. **README (if new component)**
   - File: `/backend/agents/v2/README.md` (or similar)
   - Explain purpose, usage, examples

---

## 🎓 FINAL REMINDERS FOR CLAUDE CODE

**Before you write ANY code:**
1. ✅ Answer all 5 pre-flight questions
2. ✅ Confirm file operations follow rules
3. ✅ Plan rollback procedure
4. ✅ Know validation criteria

**While writing code:**
1. ✅ Create new files when possible (not modify)
2. ✅ Put v2.0 code behind feature flags
3. ✅ Write comprehensive tests (≥90% coverage)
4. ✅ Add defensive error handling

**After writing code:**
1. ✅ Run ALL 6 validation gates
2. ✅ Test rollback procedure
3. ✅ Commit with proof of validation
4. ✅ Update documentation

**Remember:**
- 🛡️ **PRESERVATION > INNOVATION**
- 🔬 **EVIDENCE > ASSUMPTIONS**
- 🐛 **DEFENSIVE > OPTIMISTIC**
- 📝 **DOCUMENTATION > MEMORY**

---

**TEMPLATE END**

**Next Step:** Fill in [STEP_SPECIFIC] sections and feed to Claude Code for execution.