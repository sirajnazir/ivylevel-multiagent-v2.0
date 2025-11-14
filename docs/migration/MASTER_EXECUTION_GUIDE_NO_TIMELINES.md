# 🎯 MASTER EXECUTION GUIDE: v1.6 → v2.0 Migration

**Purpose:** Step-by-step workflow without timeline constraints  
**Pace:** As fast as you can execute  
**Status:** FINAL - Ready to Execute

---

## 📦 COMPLETE FILE INVENTORY (10 Documents)

| # | File | Purpose | When to Use |
|---|---|---|-------------|
| 1 | **MASTER_EXECUTION_GUIDE.md** | Complete workflow | Your workflow bible |
| 2 | **EXECUTIVE_SUMMARY.md** | Strategic overview | Decision time |
| 3 | **ENHANCED_MASTER_PROMPT.md** | Complete specifications | Give to Claude |
| 4 | **QUICK_REFERENCE_Checklist.md** | Execution checklist | Daily tracking |
| 5 | **CLAUDE_CODE_TEMPLATE.md** | Per-step template | Copy/fill/use |
| 6 | **CRITICAL_RULES.md** | File/doc management | Reference constantly |
| 7 | **NAMING_CONVENTIONS.md** | v1.6, v2.0, VXPro naming | When writing anything |
| 8 | **PACKAGE_OVERVIEW.md** | How docs work together | Initial orientation |
| 9 | **CLAUDE_OPTIMIZED.md** | Development rules | Daily reference |
| 10 | **SETUP_FIXES.md** | Environment setup | One-time fixes |

---

## 🚀 SEQUENTIAL WORKFLOW

### PHASE 0: DECISION & SETUP

#### Step 0.1: Make Decision
**File to read:** `EXECUTIVE_SUMMARY.md`

**Questions to answer:**
- ✅ Do I trust side-by-side approach over big bang?
- ✅ Am I willing to invest in planning?
- ✅ Do I want instant rollback capability?
- ✅ Is production stability my #1 priority?
- ✅ Will I enforce strict guardrails?

**Decision Point:**
```
✅ APPROVED → Proceed to Step 0.2
❓ QUESTIONS → Discuss with Claude
✏️ MODIFICATIONS → Request changes
```

---

#### Step 0.2: Fix Environment
**File to use:** `SETUP_FIXES.md`

**Tasks:**
1. Fix .zshrc error (line 22)
2. Resolve Claude Code auth conflict
3. Replace CLAUDE.md with CLAUDE_OPTIMIZED.md
4. Verify <40k characters

**Verification:**
```bash
source ~/.zshrc  # No errors
claude           # No warnings
wc -c CLAUDE.md  # <40,000
```

---

#### Step 0.3: Orient to Project
**File to read:** `PACKAGE_OVERVIEW.md`

**Understand:**
- How all 10 documents work together
- The 5 deliverables
- The 6 phases (A-F)
- Success metrics

---

### PHASE 1: DELIVERABLE 1 - Forensic Analysis

#### Step 1.1: Give Claude Context
**File to use:** `ENHANCED_MASTER_PROMPT.md`

**What to do:**
1. Start NEW conversation with Claude
2. Copy/paste ENTIRE contents of Enhanced Master Prompt
3. Add this message:

```
I've given you the Enhanced Master Prompt. We've approved the approach.

Please begin Deliverable 1: Forensic Current State Analysis.

Specifically:
1. Audit database schema (all tables, columns, indexes)
2. Create code inventory (all files in /backend and /frontend)
3. Map data flows (user input → response)
4. Document integration points (API, DB, Frontend)
5. Identify non-negotiables (what MUST be preserved)

Output: /docs/migration/v1.6_current_state_report.md

Our project is at: /Users/snazir/new-ivylevel-multiagent-platform-v1.0
```

---

#### Step 1.2: Claude Performs Analysis
**What Claude does:**

1. **Database Audit:**
   - List all tables
   - Document schema
   - Map relationships

2. **Code Inventory:**
   - All files in /backend
   - Calculate LOC
   - Map dependencies

3. **Data Flow Mapping:**
   - Trace: User input → API → Agent → DB → LLM → Response

4. **Integration Points:**
   - API endpoints
   - Frontend components
   - Database queries

**Output:** `/docs/migration/v1.6_current_state_report.md`

---

#### Step 1.3: Review Analysis
**What to check:**
- [ ] Database tables correct?
- [ ] File inventory complete?
- [ ] Data flows accurate?
- [ ] Integration points identified?

**Approval:**
```
✅ "Report looks good. Proceed to Deliverable 2."
❌ "Need corrections: [list issues]"
```

---

### PHASE 2: DELIVERABLE 2 - Gap Analysis

#### Step 2.1: Request Gap Analysis

**Send to Claude:**
```
Approved Deliverable 1. Now begin Deliverable 2: Gap & Impact Analysis.

For EACH VXPro v1.0 component:
1. Document v1.6 current state
2. Document v2.0 target state (from VXPro specs)
3. Assess gap severity (🔴🟠🟡🟢)
4. Calculate impact (pros, cons, breaking changes, effort)
5. Propose smart optimization (if lower-risk alternative exists)
6. Give recommendation (implement as-is OR use optimization)

Components:
- BaseAgent Abstract Class
- IntelligenceRegistry
- Two-Stream Model
- Archetype System
- Framework Chips

Also create:
- Risk matrix
- Critical path
- Optimization opportunities

Output: /docs/migration/gap_analysis_with_optimizations.md
```

---

#### Step 2.2: Claude Performs Gap Analysis

**For each component:**
1. Read current v1.6 implementation
2. Read VXPro v1.0 target spec
3. Identify gaps
4. Assess risks
5. Propose optimizations

**Output:** `/docs/migration/gap_analysis_with_optimizations.md`

---

#### Step 2.3: Review & Approve

**Check:**
- [ ] Current state accurate?
- [ ] Target state matches VXPro v1.0?
- [ ] Risks reasonable?
- [ ] Optimizations make sense?
- [ ] Recommendations sound?

**Approval:**
```
✅ "Gap analysis approved. Proceed to Deliverable 3."
❌ "Revise recommendations for: [components]"
```

---

### PHASE 3: DELIVERABLE 3 - Baby-Step Plan

#### Step 3.1: Request Baby-Step Plan

**Send to Claude:**
```
Approved Deliverable 2. Now begin Deliverable 3: Baby-Step Implementation Plan.

Create detailed plan with:
- 50-100 atomic steps
- Organized into 6 phases (A-F)
- Each step includes:
  * Clear purpose
  * Exact actions (what files to create/modify)
  * DO/DON'T rules
  * Validation criteria (6 gates)
  * Rollback procedure
  * Exit criteria
  * Risk level

Output: /docs/migration/baby_step_migration_plan.md
```

---

#### Step 3.2: Claude Creates Plan

**Breaks each phase into granular steps:**

Example step format:
```markdown
### Step A1: Feature Flag System

**Purpose:** Enable v1.6/v2.0 toggling

**Actions:**
1. Create /backend/utils/feature_flags.py
2. Create feature_flags table
3. Add API endpoints

**Validation (6 gates):**
1. Code quality: pylint, mypy
2. Unit tests: 90%+ coverage
3. Integration tests: v1.6 still works
4. DB integrity: no existing tables modified
5. Performance: <1ms overhead
6. Monitoring: no errors

**Rollback:** [specific commands]

**Exit Criteria:**
- Can toggle flag 0% ↔ 100%
- v1.6 works with flag OFF
- All gates GREEN

**Risk:** 🟢 LOW
```

**Output:** `/docs/migration/baby_step_migration_plan.md`

---

#### Step 3.3: Review Plan

**Check:**
- [ ] Steps granular enough?
- [ ] Dependencies clear?
- [ ] Validation comprehensive?
- [ ] Rollback procedures explicit?

**Approval:**
```
✅ "Plan approved. Proceed to Deliverable 4."
❌ "Adjust: [your feedback]"
```

---

### PHASE 4: DELIVERABLE 4 - Guardrails

#### Step 4.1: Review Critical Rules
**Files to read:**
1. `CRITICAL_RULES_File_and_Doc_Management.md`
2. `OFFICIAL_NAMING_CONVENTIONS.md`

**Understand:**
- No file suffixes
- Clean root, organized docs
- Living specs
- v1.6, v2.0, VXPro v1.0 naming

---

#### Step 4.2: Request Guardrail Documentation

**Send to Claude:**
```
Approved Deliverable 3. Now begin Deliverable 4: Claude Code Guardrail System.

Document comprehensive guardrails:
1. Pre-flight checklist (5 questions)
2. File operation rules (✅ ❌ ⚠️)
3. Git workflow rules
4. Circuit breakers (auto-rollback triggers)
5. Integration with Critical Rules document

Reference:
- CRITICAL_RULES_File_and_Doc_Management.md
- OFFICIAL_NAMING_CONVENTIONS.md

Output: /docs/migration/claude_code_guardrails.md
```

---

#### Step 4.3: Approve Guardrails

**Verify:**
- [ ] References Critical Rules?
- [ ] Complete coverage?
- [ ] Clear enforcement?

**Approval:**
```
✅ "Guardrails approved. Proceed to Deliverable 5."
```

---

### PHASE 5: DELIVERABLE 5 - Automation

#### Step 5.1: Request Automation Setup

**Send to Claude:**
```
Approved Deliverable 4. Now begin Deliverable 5: Validation & Deployment System.

Create:
1. Pre-commit hooks (file naming, doc structure)
2. CI/CD pipeline (GitHub Actions)
3. Validation scripts:
   - validate_equivalence.py (v1.6 vs v2.0)
   - intelligence_evaluation.py (Jenny fidelity)
   - gradual_rollout.py (0% → 100%)
   - shadow_mode_tester.py (parallel testing)
4. Monitoring dashboards
5. Living documentation system

Output:
- .git/hooks/pre-commit
- .github/workflows/ci.yml
- scripts/ directory
- /docs/migration/implementation_tracker.md (template)
- /docs/migration/test_results_log.md (template)
```

---

#### Step 5.2: Test Automation

**Verify:**
1. Pre-commit hook catches violations
2. Validation scripts work
3. CI/CD pipeline runs

**Approval:**
```
✅ "Automation complete. Ready for implementation."
```

---

### PHASE 6: IMPLEMENTATION (Phases A-F)

**This is where you execute 50-100 baby steps**

---

## 🔄 STEP-BY-STEP EXECUTION PATTERN

**For EVERY step (repeat 50-100 times):**

### A. Prepare Step Context

**What to do:**
1. Open `CLAUDE_CODE_PROMPT_TEMPLATE.md`
2. Copy template
3. Fill in [STEP_SPECIFIC] sections:
   - Step name
   - Phase
   - Risk level
   - Actions to take
   - Files to create/modify
   - Validation criteria
   - Rollback procedure

---

### B. Start Claude Code Session

```bash
claude-code start
cd /Users/snazir/new-ivylevel-multiagent-platform-v1.0
```

---

### C. Give Claude Code Context

**Send this:**
```
I'm implementing Step [X] of our v1.6 → v2.0 migration.

CRITICAL RULES TO ACKNOWLEDGE:

From CRITICAL_RULES:
1. NO file suffixes (_fixed, _new, etc.)
2. NO random docs in root
3. UPDATE implementation_tracker.md after every change

From NAMING_CONVENTIONS:
- v1.6 = current platform
- v2.0 = target platform
- VXPro v1.0 = specifications

Now here's the step:

[PASTE YOUR FILLED TEMPLATE]

Please acknowledge critical rules, then proceed.
```

---

### D. Claude Code Implements

**Claude Code will:**
1. Acknowledge rules
2. Create files (correct locations)
3. Write code (following guardrails)
4. Write tests (≥90% coverage)
5. Run validation (6 gates)
6. Update tracking docs
7. Commit with validation proof

---

### E. Monitor Progress

**Watch for:**
✅ Good signs:
- "Created /backend/agents/v2/..." ✓
- "Running unit tests... 15/15 passed" ✓
- "Coverage: 94%" ✓
- "Updated implementation_tracker.md" ✓

❌ Red flags:
- "Created assessment_agent_fixed.py" ✗
- "Modified assessment_agent.py" without justification ✗
- "Skipping tests" ✗
- "4 tests failed but continuing..." ✗

**If red flags:** STOP → Rollback → Fix

---

### F. Validate Completion

**Run checks:**
```bash
# Files created correctly
ls -la /backend/agents/v2/

# Tests pass
pytest backend/tests/v2/test_feature.py -v

# Coverage ≥90%
pytest --cov=backend --cov-report=term

# v1.6 still works
pytest backend/tests/integration/test_v1.py -v

# Tracking updated
cat docs/migration/implementation_tracker.md

# Commit proper
git log -1
```

---

### G. Approve or Reject

**If validation passed:**
```
✅ Step [X] APPROVED

Validation results:
- ✅ Files created correctly
- ✅ Tests passing
- ✅ Coverage ≥90%
- ✅ v1.6 unaffected
- ✅ Tracking updated
- ✅ Commit proper

Proceed to Step [X+1].
```

**If failed:**
```
❌ Step [X] REJECTED

Issues:
- [List issues]

Fix and re-validate.
```

---

### H. Update Checklist

**In QUICK_REFERENCE_Checklist.md:**
```markdown
#### Step [X]: [Name] ✅ COMPLETE
- [x] Created files
- [x] Tests passing
- [x] Validation gates passed

Progress: [X]/[Total] steps complete
```

---

## 🎯 PHASE BREAKDOWN

### Phase A: Infrastructure
**Steps:** ~10-15
- Feature flag system
- Feature flag UI
- Database migrations
- Backward compatibility layer
- Monitoring setup

### Phase B: Registries
**Steps:** ~8-10
- IntelligenceRegistry
- AgentRegistry
- ArchetypeRegistry
- Framework chip registry

### Phase C: Intelligence Types
**Steps:** ~15-20
- Port 46 intelligence types
- Validation for each
- Integration tests

### Phase D: Two-Stream Model
**Steps:** ~8-12
- Content intelligence stream
- Emotional intelligence stream
- Stream orchestration

### Phase E: Archetypes
**Steps:** ~10-15
- 11 archetype implementations
- Archetype detection
- Personalization engine

### Phase F: Framework Chips
**Steps:** ~8-10
- Chip implementation
- Semantic search
- Integration with agents

---

## 🎉 LAUNCH PHASE

### Shadow Mode
**Enable shadow mode:**
```bash
curl -X POST http://localhost:8000/api/feature-flags/toggle \
  -d '{"flag_id": "use_base_agent", "rollout": 0}'

python scripts/shadow_mode_tester.py --duration=72h
```

**Exit criteria:**
- 100% equivalence v1.6 vs v2.0
- No errors
- Performance within 10%

---

### Gradual Rollout

**Rollout stages:**
1. 10% → Monitor
2. 25% → Monitor
3. 50% → Monitor
4. 100% → LAUNCH! 🎉

**For each stage:**
```bash
python scripts/gradual_rollout.py --percentage=[X]
# Monitor for issues
# If healthy → Next stage
# If issues → Rollback to 0%
```

---

### 100% Production

**Final checks:**
```bash
python scripts/validate_v2_production_ready.py
```

**Team approval:**
- [ ] Engineering sign-off
- [ ] Siraj approval
- [ ] QA verification

**Deploy:**
```bash
python scripts/gradual_rollout.py --percentage=100
```

**Monitor intensively:**
- Watch dashboards
- Check error logs
- Track user feedback

**CELEBRATE! 🎉**

---

## 🚨 EMERGENCY PROCEDURES

### Immediate Rollback

```bash
# Disable v2.0 (takes <1 min)
curl -X POST http://localhost:8000/api/feature-flags/toggle \
  -d '{"flag_id": "use_base_agent", "enabled": false}'

# Verify v1.6 active
curl http://localhost:8000/api/health/check
```

### Code Rollback

```bash
# Revert last commit
git revert [bad-commit]

# OR reset to last good state
git reset --hard [last-good-tag]

# Database rollback
alembic downgrade [revision]
```

---

## 📋 CONTINUOUS MONITORING

### Daily Checks
```bash
# Check current step
cat docs/migration/implementation_tracker.md | grep "IN PROGRESS"

# Review test results
cat docs/migration/test_results_log.md | tail -50

# Check git log
git log --oneline --since="1 day ago"
```

---

## ✅ SUCCESS METRICS

**Track throughout:**
- Steps completed
- Test coverage ≥90%
- v1.6 tests 100% passing
- Performance ≤10% regression
- Error rate <1%
- Fact extraction ≥100%
- Jenny fidelity ≥85%

---

## 🎯 QUICK REFERENCE

**File Usage:**
- **MASTER_EXECUTION_GUIDE** (this file) - Main workflow
- **QUICK_REFERENCE_Checklist** - Daily tracking
- **CLAUDE_CODE_TEMPLATE** - Per-step template
- **CRITICAL_RULES** - File/doc management
- **NAMING_CONVENTIONS** - v1.6, v2.0, VXPro v1.0
- **CLAUDE_OPTIMIZED** - Development rules

**Commands:**
```bash
# Start work
./scripts/start-dev.sh

# Run tests
pytest backend/tests -v

# Check compliance
find . -name "*_v2*" | grep -v "backups/"

# Stop work
./scripts/stop-dev.sh
```

---

## 🚀 READY TO START?

**Your action plan:**

1. **First:** Fix environment (SETUP_FIXES.md)
2. **Next:** Read this guide
3. **Then:** Give Claude ENHANCED_MASTER_PROMPT
4. **Execute:** Follow workflow step-by-step
5. **Result:** v2.0 in production! 🎉

**GO AS FAST AS YOU CAN EXECUTE**

---

**END OF MASTER EXECUTION GUIDE**

**Execute at your own pace - no artificial timeline constraints.**