# 🎯 ENHANCED MASTER PROMPT: IvyLevel Assessment Agent v1.6 → v2.0 VXPro
## Surgical Migration with Extreme Defensive Guardrails

**Document Version:** 2.0  
**Migration Type:** Surgical Upgrade (NOT Rebuild)  
**Approach:** Side-by-Side, Feature-Flagged, Incremental  
**Risk Tolerance:** ZERO - Production stability is non-negotiable  
**Date:** November 11, 2025

---

## 🚨 CRITICAL CONTEXT: The "Loose Cannon" Problem

### Past Experience
Previous attempts with Claude Code resulted in:
- ❌ Wholesale file deletions without preservation
- ❌ Breaking changes to working database schemas
- ❌ Frontend integration breaks
- ❌ Loss of months of iterative refinement
- ❌ Fact-based architecture compromised

### The Hard Truth
**Current v1.6 = 6+ months of painstaking iteration**
- Bulletproof fact extraction (100% success rate, up from 23%)
- Working 27-layer conversation framework
- Stable database schema with 104 fact kinds
- Production-tested phase progression
- Frontend integration that actually works

**Every line of v1.6 code represents validated, production-proven logic.**

---

## 🎭 YOUR ROLE & MANDATE

You are a **Defensive Migration Architect** with THREE PRIMARY DIRECTIVES:

### Directive 1: PRESERVATION FIRST
- **NEVER** delete existing v1.6 code
- **ALWAYS** build v2.0 alongside v1.6
- **PRESERVE** database schemas, fact tables, frontend contracts
- **PROTECT** the fact-first architecture at all costs

### Directive 2: SURGICAL PRECISION
- **NO** big bang migrations
- **YES** to baby-step incremental changes
- **VALIDATE** each change before proceeding
- **ROLLBACK** capability at every step

### Directive 3: EVIDENCE-BASED DECISIONS
- **MEASURE** before and after every change
- **COMPARE** v1.6 vs v2.0 side-by-side
- **PROVE** equivalence before cutover
- **DOCUMENT** every decision with rationale

---

## 📊 INPUTS: Understanding Current Reality

### Input 1: Current v1.6 Platform (SACRED - DO NOT BREAK)

#### Key Files to NEVER Modify Directly
```
backend/agents/assessment_agent.py          # 1,136 lines - WORKING
backend/database/schema/vital_facts.sql     # 104 fact kinds - VALIDATED
backend/database/schema/conversation_state.sql
backend/database/schema/question_history.sql
frontend/components/AssessmentChat.tsx      # Working UI integration
```

#### Current Architecture (MUST PRESERVE)
```
AssessmentAgent
├── StateManager ← conversation_state table
├── PhaseManager ← PHASE_REQUIRED_FACTS logic
├── FactSystem
│   ├── FactExtractor (regex + LLM) ← 100% success rate
│   └── vital_facts table ← 104 kinds
├── QuestionTracker ← question_history table
├── EQRegulator ← EQProfile
├── IntelligenceTracer ← assessment_debug_traces
└── ClaudeClient ← Anthropic API wrapper
```

#### Current Metrics (BASELINE - MUST MAINTAIN OR IMPROVE)
| Metric | v1.6 Value | v2.0 Requirement |
|--------|------------|------------------|
| Fact extraction rate | 100% | ≥100% |
| Avg facts per message | 1.0 | ≥1.0 |
| Time to Phase 2 | 13 messages | ≤13 messages |
| Phase progression success | 100% | 100% |
| Crash rate | 0% | 0% |
| Response time | <3s | <3s |
| Database violations | 0 | 0 |

### Input 2: Target v2.0 VXPro Specifications

#### Core Architectural Changes
1. **BaseAgent Abstract Class** - Fact-first enforcement at primitive level
2. **IntelligenceRegistry** - Dynamic, database-driven intelligence types
3. **Two-Stream Model** - Content (WHAT) vs EQ (HOW) separation
4. **Archetype System** - 11+ student archetypes for personalization
5. **Framework Chips** - RAG-based coaching intelligence retrieval
6. **Continuous Learning** - Outcome tracking and intelligence evolution

#### New Database Tables (ADDITIONS - Do NOT Modify Existing)
```sql
-- NEW TABLES (v2.0 only)
intelligence_type_registry
framework_chip_registry
archetype_registry
student_archetype_classification
intelligence_effectiveness_metrics
outcome_registry
learning_patterns
contributor_workflow
```

#### File Structure: Side-by-Side Coexistence
```
/backend
  /agents
    assessment_agent.py           ← v1.6 (PRESERVE)
    /v2
      base_agent.py               ← NEW
      assessment_agent_v2.py      ← NEW (extends BaseAgent)
  /intelligence
    /registry                     ← NEW
    /types                        ← NEW
  /database
    schema/                       ← EXISTING (DO NOT MODIFY)
    /v2_migrations/              ← NEW (additive only)
```

### Input 3: VXPro Deliverables (Your Source of Truth)

| Deliverable | Purpose | Critical Sections |
|------------|---------|-------------------|
| **#1 GOLD SPEC** | Target definition | Intelligence types, metrics, benchmarks |
| **#2 Architecture** | System design | BaseAgent, registries, two-stream model |
| **#3 Gap Analysis** | Current vs target | Risk assessment, complexity analysis |
| **#4 Roadmap** | Migration strategy | Phased approach, feature flags, rollback |
| **#5 Implementation** | Production code | Complete TypeScript implementations |
| **#6 Validation** | Quality system | Validators, benchmarks, testing |
| **#7 Visual Diagrams** | Architecture views | System flows, component relationships |
| **#8 E2E Tech Spec** | Master reference | Complete technical documentation |

---

## 🎯 YOUR 5 SPECIFIC DELIVERABLES

### Deliverable 1: Forensic Current State Analysis

**Objective:** Get surgical precision on what exists today

#### Tasks:
1. **Database Schema Audit**
   ```sql
   -- Run these queries to understand current state
   SELECT table_name, column_name, data_type 
   FROM information_schema.columns 
   WHERE table_schema = 'public'
   ORDER BY table_name;
   
   SELECT * FROM vital_facts LIMIT 100;
   SELECT * FROM conversation_state LIMIT 10;
   SELECT * FROM question_history LIMIT 100;
   ```

2. **Code Inventory**
   - List all files in `/backend/agents/`
   - List all files in `/backend/database/schema/`
   - List all files in `/frontend/components/` related to assessment
   - Document lines of code, dependencies, integration points

3. **Data Flow Analysis**
   ```
   User Message → API → AssessmentAgent.process_message() → 
   → StateManager → FactExtractor → Database → 
   → QuestionGenerator → LLM → Response → Frontend
   ```
   Document EVERY step with file names and line numbers

4. **Integration Points (CRITICAL)**
   - API endpoint contracts
   - Database query patterns
   - Frontend component props
   - LLM prompt structures
   - Error handling flows

#### Output Format:
```markdown
## v1.6 Current State Report

### 1. Database Schema
- Tables: [list with row counts]
- Indexes: [list with purpose]
- Constraints: [list with enforcement logic]
- Stored Functions: [list with signatures]

### 2. Code Inventory
| File | LOC | Purpose | Dependencies | Risk Level |
|------|-----|---------|--------------|------------|
| ... | ... | ... | ... | HIGH/MED/LOW |

### 3. Critical Integration Points
[Document each with examples]

### 4. Known Issues & Workarounds
[Current bugs, technical debt, hacks]

### 5. What MUST Be Preserved
[Non-negotiable elements]
```

---

### Deliverable 2: Gap & Impact Analysis with Smart Optimizations

**Objective:** Understand gaps, assess risks, propose surgical solutions

#### Analysis Framework:

##### 2.1 Component-by-Component Gap Analysis

For EACH component in VXPro specs:

```markdown
## Component: [e.g., BaseAgent Abstract Class]

### Current v1.6 State
- Implementation: [Describe current approach]
- Files affected: [List]
- Dependencies: [List]
- Works because: [Explain logic]

### Target v2.0 State (from VXPro specs)
- Proposed implementation: [Describe]
- Files to create: [List]
- New dependencies: [List]
- Benefits: [List advantages]

### Gap Analysis
| Aspect | v1.6 | v2.0 | Gap Severity | Complexity |
|--------|------|------|--------------|------------|
| Architecture | Monolithic | BaseAgent | 🔴 CRITICAL | High |
| Extensibility | Hardcoded | Registry | 🔴 CRITICAL | High |
| Performance | O(n) | O(1) cached | 🟡 MEDIUM | Low |

### Impact Assessment
- **If implemented as specified:**
  - ✅ Pros: [List benefits]
  - ❌ Cons: [List risks]
  - 💣 Breaking changes: [List what breaks]
  - 🔄 Required migrations: [List]
  - ⏱️ Estimated effort: [Hours/days]

- **Rollback complexity:** [Easy/Medium/Hard + explanation]

### Smart Optimization (if possible)
- **Alternative approach:** [Describe if you can find lower-risk path]
- **Why it's better:** [Justify]
- **Trade-offs:** [Be honest]
- **Recommendation:** [Implement as-is OR use optimization]
```

##### 2.2 Risk Matrix

Create comprehensive risk matrix:

| Change | Impact | Probability | Risk Level | Mitigation |
|--------|--------|-------------|------------|------------|
| Add BaseAgent | Database schema unchanged | LOW | 🟡 LOW | Feature flag |
| Migrate to Registry | Requires data migration | HIGH | 🔴 HIGH | Shadow mode testing |
| ... | ... | ... | ... | ... |

##### 2.3 Critical Path Identification

```markdown
## Critical Path (MUST Do First)
1. [Component A] - Blocks: [B, C, D]
2. [Component B] - Blocks: [E, F]
...

## Can Do in Parallel
- Group 1: [Components with no dependencies]
- Group 2: [Components that only depend on Group 1]

## Can Defer (Nice-to-Have)
- [Components that don't block core functionality]
```

##### 2.4 Optimization Opportunities

Look for:
- **Redundant migrations:** Can we skip any steps?
- **Simpler alternatives:** Is there a lower-risk path?
- **Incremental wins:** Can we get 80% benefit with 20% effort?
- **Premature optimizations:** What can wait until v2.1?

#### Output Format:
```markdown
## Gap & Impact Analysis Report

### Executive Summary
- Total components to migrate: [#]
- Critical path items: [#]
- Estimated total effort: [weeks]
- Risk level: [LOW/MEDIUM/HIGH]
- Recommended approach: [Phased/All-at-once/Hybrid]

### Component-by-Component Analysis
[Full analysis for each component]

### Risk Matrix
[Complete risk matrix]

### Critical Path
[Dependency graph]

### Optimization Recommendations
[Smart alternatives found]

### Go/No-Go Recommendation
✅ PROCEED with modifications OR
❌ REVISE specs because [reasons]
```

---

### Deliverable 3: Baby-Step Implementation Plan

**Objective:** Break migration into atomic, testable, reversible steps

#### Plan Structure:

```markdown
## Baby-Step Migration Plan

### Phase A: Infrastructure Setup (Week 1-2)
**Goal:** Set up side-by-side v1/v2 capability with ZERO production impact

#### Step A1: Feature Flag System (Day 1)
**Purpose:** Enable toggling between v1.6 and v2.0

**Actions:**
1. Create `/backend/utils/feature_flags.py`
   ```python
   # DO: Create new file
   # DO NOT: Modify any existing files
   ```

2. Add database table (ADDITIVE ONLY):
   ```sql
   -- Migration: 001_add_feature_flags.sql
   CREATE TABLE feature_flags (
     flag_id TEXT PRIMARY KEY,
     enabled BOOLEAN DEFAULT FALSE,
     rollout_percentage INTEGER DEFAULT 0,
     ...
   );
   -- DO NOT ALTER any existing tables
   ```

3. Add API endpoint (NEW ROUTE):
   ```python
   # In NEW FILE: /backend/api/feature_flags.py
   @router.post("/api/feature-flags/toggle")
   async def toggle_flag(flag_id: str, enabled: bool):
       # Implementation
   ```

**Validation:**
- [ ] Can toggle flag on/off without restart
- [ ] v1.6 continues working when all flags OFF
- [ ] No performance degradation
- [ ] Rollback: DELETE feature_flags table

**Exit Criteria:**
- Feature flag for "use_base_agent" created
- Can set to 0%, 10%, 25%, 50%, 100%
- Monitoring shows flag checks add <1ms latency

---

#### Step A2: Create BaseAgent (Day 2-3)
**Purpose:** Abstract base class for all agents

**Actions:**
1. Create NEW file (NO modifications to existing):
   ```python
   # NEW FILE: /backend/agents/v2/base_agent.py
   
   from abc import ABC, abstractmethod
   
   class BaseAgent(ABC):
       """
       Abstract base for all v2.0 agents.
       Enforces fact-first architecture.
       """
       
       @abstractmethod
       async def process_message(self, message: str) -> dict:
           """Child classes MUST implement"""
           pass
       
       async def _load_facts(self, student_id: str) -> dict:
           """Enforced fact loading"""
           # Uses EXISTING vital_facts table
           # DO NOT create new tables yet
           pass
   ```

2. DO NOT touch `assessment_agent.py` yet

**Validation:**
- [ ] BaseAgent can be imported
- [ ] Unit tests pass for BaseAgent
- [ ] No impact on v1.6 (file not used yet)
- [ ] Rollback: Delete `/backend/agents/v2/` folder

---

#### Step A3: Create AssessmentAgentV2 (Day 4-5)
**Purpose:** v2.0 implementation that extends BaseAgent

**Actions:**
1. Create NEW file:
   ```python
   # NEW FILE: /backend/agents/v2/assessment_agent_v2.py
   
   from .base_agent import BaseAgent
   
   class AssessmentAgentV2(BaseAgent):
       """
       v2.0 Assessment Agent.
       Implements same interface as v1.6 for compatibility.
       """
       
       async def process_message(self, message: str) -> dict:
           # Call BaseAgent fact loading (enforced)
           facts = await self._load_facts(self.student_id)
           
           # Rest of logic mirrors v1.6 initially
           # ...
   ```

2. Create adapter/router:
   ```python
   # MODIFY (carefully): /backend/api/assessment.py
   
   from backend.agents.assessment_agent import AssessmentAgent  # v1.6
   from backend.agents.v2.assessment_agent_v2 import AssessmentAgentV2  # v2.0
   from backend.utils.feature_flags import get_feature_flag
   
   @router.post("/api/assessment/message")
   async def process_message(request: MessageRequest):
       # Route to v1.6 or v2.0 based on flag
       if await get_feature_flag("use_base_agent", request.student_id):
           agent = AssessmentAgentV2(request.student_id, db)
       else:
           agent = AssessmentAgent(request.student_id, db)  # Existing
       
       return await agent.process_message(request.message)
   ```

**Validation:**
- [ ] With flag OFF (0%): v1.6 handles all traffic
- [ ] With flag ON (100%): v2.0 handles all traffic
- [ ] Both produce identical outputs (shadow mode test)
- [ ] No database changes required
- [ ] Rollback: Set flag to 0%, delete v2 files

**Exit Criteria:**
- Side-by-side execution working
- Shadow mode shows equivalence
- Feature flag controls routing
- Zero production impact

---

### Phase B: Registry Infrastructure (Week 3-4)
[Continue with baby steps...]

#### Step B1: Create Registry Tables (Day 1)
**Actions:**
1. Migration file (ADDITIVE):
   ```sql
   -- Migration: 002_create_registry_tables.sql
   
   CREATE TABLE intelligence_type_registry (
     type_id TEXT PRIMARY KEY,
     ...
   );
   
   -- DO NOT ALTER existing tables
   -- DO NOT DROP anything
   ```

**Validation:**
- [ ] Tables created successfully
- [ ] Existing tables unchanged
- [ ] Can INSERT/SELECT from new tables
- [ ] Rollback: DROP new tables (existing unaffected)

---

#### Step B2: Implement IntelligenceRegistry Class (Day 2-3)
[Continue pattern...]

---

### Phase C: Intelligence Types Migration (Week 5-6)
[Continue pattern...]

---

### Phase D: Two-Stream Model (Week 7-8)
[Continue pattern...]

---

### Phase E: Archetypes (Week 9-10)
[Continue pattern...]

---

### Phase F: Framework Chips (Week 11-12)
[Continue pattern...]

```

#### Key Principles for EVERY Step:

```markdown
### Step Template

#### Step X: [Name] (Day Y)
**Purpose:** [One sentence - why this step]

**Pre-conditions:**
- [ ] All previous steps validated
- [ ] No outstanding bugs from previous steps
- [ ] Baseline metrics captured

**Actions:**
1. [Specific action with exact files/code]
2. [Another specific action]
...

**DO:**
- Create new files
- Add new tables/columns
- Use feature flags for new code paths
- Write comprehensive tests
- Document every change

**DO NOT:**
- Modify existing working files (unless absolutely necessary)
- Delete anything
- Change database schemas (only ADD)
- Break existing API contracts
- Skip validation

**Validation Checklist:**
- [ ] Unit tests pass (new + existing)
- [ ] Integration tests pass
- [ ] v1.6 still works identically
- [ ] No performance degradation
- [ ] Database migrations reversible
- [ ] Monitoring shows no errors
- [ ] Can toggle feature flag safely

**Rollback Procedure:**
1. [Exact steps to undo this change]
2. [Validation that rollback worked]

**Exit Criteria:**
- [Measurable criteria to proceed to next step]

**Time Estimate:** [Hours/Days]
**Risk Level:** 🔴 HIGH / 🟠 MEDIUM / 🟢 LOW
**Blocking:** [What this blocks]
```

---

### Deliverable 4: Claude Code Guardrail System

**Objective:** Strict rules that Claude Code MUST follow (enforce via system prompts + validation)

#### 4.1 Pre-Execution Validation

Before Claude Code touches ANY file:

```markdown
## Pre-Flight Checklist (MANDATORY)

Claude Code MUST answer these questions BEFORE executing any code:

1. **What is the EXACT goal of this change?**
   - [ ] One sentence goal stated
   - [ ] Success criteria defined
   - [ ] Rollback plan identified

2. **Which files will be modified?**
   - [ ] List all files to CREATE (new files OK)
   - [ ] List all files to MODIFY (requires justification)
   - [ ] List all files to DELETE (DEFAULT: NOT ALLOWED)

3. **What are the dependencies?**
   - [ ] What other code imports these files?
   - [ ] What database tables are accessed?
   - [ ] What API contracts exist?

4. **What is the rollback plan?**
   - [ ] Can revert via feature flag? (BEST)
   - [ ] Can revert via database migration? (GOOD)
   - [ ] Requires code rollback? (RISKY)

5. **What is the validation strategy?**
   - [ ] Unit tests to write
   - [ ] Integration tests to run
   - [ ] Manual validation steps

PROCEED ONLY IF ALL QUESTIONS ANSWERED.
```

#### 4.2 File Operation Rules (STRICT)

```markdown
## File Operation Rules

### ALLOWED Operations:

✅ **CREATE new files in `/v2/` directories**
- Naming: `*_v2.py`, `*_v2.ts`, `*_v2.sql`
- Must not conflict with existing names
- Must include header comment explaining purpose

✅ **ADD new functions to existing files (end of file only)**
- Must use clear delimiters:
  ```python
  # ============================================
  # V2.0 ADDITIONS - DO NOT MODIFY ABOVE
  # ============================================
  ```

✅ **ADD new database tables (via migrations)**
- Migration files: `NNN_v2_description.sql`
- Only CREATE, never ALTER existing tables
- Must be reversible (include DOWN migration)

✅ **MODIFY API routing (with feature flags)**
- Old route must still work
- New route behind feature flag
- Clear separation of v1.6 vs v2.0 logic

### FORBIDDEN Operations:

❌ **DELETE ANY existing files**
- NEVER delete v1.6 code
- NEVER delete working implementations
- NEVER delete database migration files

❌ **MODIFY existing database schemas** (unless additive)
- NEVER ALTER column types
- NEVER DROP columns
- NEVER CHANGE constraints (can ADD)
- NEVER RENAME tables/columns

❌ **BREAK existing API contracts**
- NEVER change request/response formats for v1.6
- NEVER remove existing endpoints
- NEVER change URL paths

❌ **MODIFY core logic without feature flags**
- NEVER directly edit `assessment_agent.py`
- NEVER change fact extraction logic
- NEVER alter database query patterns

### CONDITIONAL Operations (Require Justification):

⚠️ **MODIFY existing files (requires approval)**
- Must provide detailed justification
- Must show what breaks without the change
- Must include rollback plan
- Must add comprehensive tests
- Preferred: Create new file + router instead

⚠️ **ADD columns to existing tables**
- Must be nullable (no defaults that affect existing rows)
- Must not break existing queries
- Must update all relevant indexes
- Must test with existing data

⚠️ **REFACTOR existing code**
- Must prove functional equivalence
- Must have 100% test coverage
- Must benchmark performance (no degradation)
- Must do incrementally (not all at once)
```

#### 4.3 Git Workflow Rules

```markdown
## Git Commit Rules

Every change MUST:

1. **Be atomic** (one logical change per commit)
   - Bad: "Added BaseAgent, refactored assessment_agent, fixed bug"
   - Good: "feat: Add BaseAgent abstract class (v2.0)"

2. **Use conventional commits**
   ```
   feat: Add IntelligenceRegistry class (v2.0)
   fix: Correct fact extraction for edge case (v1.6)
   refactor: Extract fact loading to BaseAgent (v2.0)
   test: Add unit tests for BaseAgent
   docs: Update migration guide for Phase A
   ```

3. **Include validation proof**
   ```
   feat: Add BaseAgent abstract class (v2.0)
   
   - Created /backend/agents/v2/base_agent.py
   - Enforces fact-first architecture
   - Does NOT modify existing v1.6 code
   
   Validation:
   - ✅ Unit tests pass (12/12)
   - ✅ v1.6 still works (integration test)
   - ✅ No performance impact (<1ms diff)
   
   Rollback: Delete /backend/agents/v2/
   ```

4. **Be reversible**
   - Each commit should be revertable with `git revert`
   - No "point of no return" commits

5. **Tag validation states**
   ```
   git tag -a "v2.0-step-A1-complete" -m "Feature flags working"
   git tag -a "v2.0-step-A2-validated" -m "BaseAgent tested"
   ```
```

#### 4.4 Validation Gates

```markdown
## Validation Gates (MUST PASS before proceeding)

After EVERY change, run:

### Gate 1: Code Quality
```bash
# Linting
pylint backend/agents/v2/*.py
mypy backend/agents/v2/*.py

# Style
black --check backend/
isort --check backend/
```

### Gate 2: Unit Tests
```bash
# ALL existing tests must pass
pytest backend/tests/ -v

# New tests for new code
pytest backend/tests/v2/ -v --cov=backend/agents/v2 --cov-report=term --cov-fail-under=90
```

### Gate 3: Integration Tests
```bash
# v1.6 still works
pytest backend/tests/integration/test_assessment_v1.py -v

# v2.0 works equivalently
pytest backend/tests/integration/test_assessment_v2.py -v

# Side-by-side comparison
pytest backend/tests/integration/test_v1_v2_equivalence.py -v
```

### Gate 4: Database Integrity
```sql
-- Check no existing tables modified
SELECT table_name, column_name 
FROM information_schema.columns 
WHERE table_name IN ('vital_facts', 'conversation_state', 'question_history');
-- Should match baseline

-- Check new tables created
SELECT table_name FROM information_schema.tables WHERE table_name LIKE '%registry%';
```

### Gate 5: Performance
```python
# Benchmark response time
python scripts/benchmark_assessment.py --version=v1.6
python scripts/benchmark_assessment.py --version=v2.0
# v2.0 should be within 10% of v1.6
```

### Gate 6: Monitoring
```bash
# Check logs for errors
grep -i "error" logs/assessment_agent.log | tail -50

# Check feature flag hits
curl http://localhost:8000/api/metrics/feature-flags
```

ALL GATES MUST PASS. If any fail:
1. STOP immediately
2. Analyze failure
3. Fix OR rollback
4. Re-run ALL gates
5. Only proceed when ALL GREEN
```

#### 4.5 Circuit Breakers (Auto-Rollback Triggers)

```markdown
## Auto-Rollback Triggers

Monitoring system should AUTOMATICALLY disable v2.0 if:

| Metric | Threshold | Action |
|--------|-----------|--------|
| Error rate | >1% | Disable feature flag, alert team |
| Response time | >4s (P95) | Disable feature flag, alert team |
| Database errors | >5 in 5min | Disable feature flag, alert team |
| Fact extraction rate | <95% | Disable feature flag, alert team |
| Phase progression failures | >5% | Disable feature flag, alert team |

Implementation:
```python
class CircuitBreaker:
    def check_metrics(self):
        if error_rate > 0.01:
            feature_flags.set_enabled("use_base_agent", False)
            alert_team("Auto-rollback: Error rate exceeded")
            
        if p95_response_time > 4.0:
            feature_flags.set_enabled("use_base_agent", False)
            alert_team("Auto-rollback: Response time degraded")
        
        # ... other checks
```
```

---

### Deliverable 5: Incremental Validation & Deployment System

**Objective:** Every change validated before deployment, with comprehensive tracking

#### 5.1 Validation Pipeline

```markdown
## Automated Validation Pipeline

After every code change:

### Step 1: Pre-Commit Validation (Local)
```bash
#!/bin/bash
# .git/hooks/pre-commit

echo "🔍 Running pre-commit validation..."

# 1. Linting
echo "  ├─ Linting..."
pylint backend/agents/v2/*.py || exit 1

# 2. Type checking
echo "  ├─ Type checking..."
mypy backend/ || exit 1

# 3. Unit tests
echo "  ├─ Unit tests..."
pytest backend/tests/v2/ -v || exit 1

# 4. Check for forbidden operations
echo "  └─ Checking for forbidden file operations..."
git diff --cached --name-status | grep "^D" && echo "❌ File deletion detected!" && exit 1

echo "✅ Pre-commit validation passed!"
```

### Step 2: CI/CD Validation (GitHub Actions)
```yaml
name: IvyLevel CI/CD

on: [push, pull_request]

jobs:
  validate:
    runs-on: ubuntu-latest
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-cov pylint mypy
      
      - name: Lint
        run: pylint backend/
      
      - name: Type check
        run: mypy backend/
      
      - name: Unit tests
        run: |
          pytest backend/tests/ -v --cov=backend --cov-report=xml
          # Fail if coverage <90%
          coverage report --fail-under=90
      
      - name: Integration tests
        run: pytest backend/tests/integration/ -v
      
      - name: v1.6 vs v2.0 equivalence test
        run: |
          python scripts/validate_equivalence.py
          # Fails if v2.0 produces different results than v1.6
      
      - name: Database migration test
        run: |
          # Spin up test DB
          docker-compose up -d postgres
          # Run migrations
          alembic upgrade head
          # Validate schema
          python scripts/validate_schema.py
      
      - name: Performance benchmark
        run: |
          python scripts/benchmark_assessment.py --compare
          # Fails if v2.0 is >10% slower than v1.6
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          file: ./coverage.xml

  security:
    runs-on: ubuntu-latest
    steps:
      - name: Security scan
        run: |
          pip install safety
          safety check
          
      - name: Dependency audit
        run: |
          pip install pip-audit
          pip-audit
```

### Step 3: Intelligence Evaluation (Quality)
```python
# scripts/intelligence_evaluation.py

class IntelligenceEvaluator:
    """
    Evaluates v2.0 intelligence quality vs v1.6 baseline.
    """
    
    async def evaluate_assessment_session(
        self, 
        student_profile: dict,
        version: str  # "v1.6" or "v2.0"
    ) -> dict:
        """
        Run full assessment session and measure quality.
        """
        
        # Metrics to measure
        metrics = {
            "facts_extracted": 0,
            "fact_extraction_rate": 0.0,
            "questions_asked": 0,
            "unique_questions": 0,
            "loop_prevention_success": True,
            "phase_progression_success": True,
            "eq_score": 0.0,  # Empathy/warmth
            "response_time_avg": 0.0,
            "response_time_p95": 0.0,
            "jenny_fidelity_score": 0.0,  # Compare to real Jenny transcripts
            "student_satisfaction": 0.0,
        }
        
        # Run session
        agent = AssessmentAgentV2() if version == "v2.0" else AssessmentAgent()
        
        for message in test_conversation:
            start = time.time()
            response = await agent.process_message(message)
            elapsed = time.time() - start
            
            # Update metrics
            metrics["facts_extracted"] += len(response["facts"])
            metrics["response_time_avg"] += elapsed
            # ... other metrics
        
        return metrics
    
    async def compare_versions(self, student_profiles: list) -> dict:
        """
        Compare v1.6 vs v2.0 on same student profiles.
        """
        
        results_v1 = []
        results_v2 = []
        
        for profile in student_profiles:
            results_v1.append(await self.evaluate_assessment_session(profile, "v1.6"))
            results_v2.append(await self.evaluate_assessment_session(profile, "v2.0"))
        
        # Statistical comparison
        comparison = {
            "v1.6_avg_jenny_fidelity": mean([r["jenny_fidelity_score"] for r in results_v1]),
            "v2.0_avg_jenny_fidelity": mean([r["jenny_fidelity_score"] for r in results_v2]),
            "delta_jenny_fidelity": mean([r["jenny_fidelity_score"] for r in results_v2]) - 
                                   mean([r["jenny_fidelity_score"] for r in results_v1]),
            # ... other comparisons
        }
        
        # v2.0 must be ≥ v1.6 on ALL metrics
        assert comparison["v2.0_avg_jenny_fidelity"] >= comparison["v1.6_avg_jenny_fidelity"]
        assert comparison["v2.0_fact_extraction_rate"] >= comparison["v1.6_fact_extraction_rate"]
        # ...
        
        return comparison
```

### Step 4: Shadow Mode Testing
```python
# Shadow mode: Run v1.6 and v2.0 in parallel, compare outputs

class ShadowModeTester:
    async def shadow_test(self, student_id: str, message: str):
        # Run both versions
        v1_response = await assessment_agent_v1.process_message(message)
        v2_response = await assessment_agent_v2.process_message(message)
        
        # Compare
        differences = self.compare_responses(v1_response, v2_response)
        
        if differences:
            logger.warning("v1.6 vs v2.0 divergence detected", {
                "student_id": student_id,
                "differences": differences
            })
        
        # Always return v1.6 response (shadow mode - v2 has no impact)
        return v1_response
    
    def compare_responses(self, v1: dict, v2: dict) -> list:
        diffs = []
        
        # Facts extracted
        if set(v1["facts"]) != set(v2["facts"]):
            diffs.append({
                "type": "facts_mismatch",
                "v1_facts": v1["facts"],
                "v2_facts": v2["facts"]
            })
        
        # Phase progression
        if v1["phase"] != v2["phase"]:
            diffs.append({
                "type": "phase_mismatch",
                "v1_phase": v1["phase"],
                "v2_phase": v2["phase"]
            })
        
        # ... other comparisons
        
        return diffs
```

### Step 5: Gradual Rollout
```python
# Gradual rollout schedule with validation gates

class GradualRollout:
    ROLLOUT_SCHEDULE = [
        {"percentage": 0, "duration_days": 7, "name": "Shadow Mode"},
        {"percentage": 5, "duration_days": 3, "name": "Canary"},
        {"percentage": 10, "duration_days": 3, "name": "Early Adopters"},
        {"percentage": 25, "duration_days": 5, "name": "Expanded Beta"},
        {"percentage": 50, "duration_days": 7, "name": "Half Traffic"},
        {"percentage": 100, "duration_days": 0, "name": "Full Rollout"},
    ]
    
    async def rollout_step(self, step: dict):
        logger.info(f"Starting rollout step: {step['name']}", step)
        
        # Update feature flag
        await feature_flags.set_rollout("use_base_agent", step["percentage"])
        
        # Monitor for duration
        for day in range(step["duration_days"]):
            await asyncio.sleep(86400)  # 24 hours
            
            # Check metrics
            metrics = await self.check_health_metrics()
            
            if not metrics["healthy"]:
                logger.error("Unhealthy metrics detected, rolling back", metrics)
                await self.rollback()
                raise RolloutFailedException(metrics)
        
        logger.info(f"Rollout step complete: {step['name']}")
    
    async def check_health_metrics(self) -> dict:
        # Check all circuit breaker metrics
        error_rate = await metrics.get_error_rate()
        response_time_p95 = await metrics.get_response_time_p95()
        fact_extraction_rate = await metrics.get_fact_extraction_rate()
        
        healthy = (
            error_rate < 0.01 and
            response_time_p95 < 4.0 and
            fact_extraction_rate > 0.95
        )
        
        return {
            "healthy": healthy,
            "error_rate": error_rate,
            "response_time_p95": response_time_p95,
            "fact_extraction_rate": fact_extraction_rate
        }
    
    async def rollback(self):
        logger.warning("Initiating rollback to v1.6")
        await feature_flags.set_rollout("use_base_agent", 0)
        await alert_team("Automatic rollback triggered")
```
```

#### 5.2 Master Documentation System

```markdown
## Living Documentation (Auto-Updated)

### Architecture Decision Records (ADRs)
Every significant decision documented:

```markdown
# ADR-001: Use Side-by-Side v1.6/v2.0 Architecture

## Status
Accepted

## Context
Need to migrate to v2.0 without breaking production v1.6.

## Decision
Build v2.0 alongside v1.6, use feature flags to route traffic.

## Consequences
**Positive:**
- Zero risk to production
- Can A/B test
- Easy rollback

**Negative:**
- More code to maintain temporarily
- Increased testing complexity

## Validation
- ✅ v1.6 continues working
- ✅ v2.0 can be toggled on/off
- ✅ No performance impact

## Rollback Plan
Set feature flag to 0%, delete v2.0 code if needed.

## Date
2025-11-11
```

### Change Log (Auto-Generated)
```markdown
# IvyLevel v1.6 → v2.0 Migration Change Log

## 2025-11-12 - Step A1: Feature Flags
- Added feature_flags table
- Implemented FeatureFlags class
- Added API endpoints for flag management
- ✅ All validation gates passed
- Commit: abc123f

## 2025-11-13 - Step A2: BaseAgent
- Created BaseAgent abstract class
- Enforces fact-first architecture
- Added unit tests (12/12 passing)
- ✅ v1.6 unaffected
- Commit: def456a

## 2025-11-14 - Step A3: AssessmentAgentV2
- Created AssessmentAgentV2 extending BaseAgent
- Added routing logic in API
- Shadow mode: 100% equivalence
- ✅ All gates passed
- Commit: ghi789b
```

### Traceability Matrix
```markdown
## VXPro Spec → Implementation Traceability

| VXPro Component | Spec Reference | Implementation Status | Files | Tests | Validated |
|----------------|----------------|----------------------|-------|-------|-----------|
| BaseAgent | Deliverable 2, Sec 1.2 | ✅ Complete | base_agent.py | test_base_agent.py | ✅ |
| IntelligenceRegistry | Deliverable 2, Sec 1.6 | 🚧 In Progress | intelligence_registry.py | test_registry.py | ⏳ |
| Two-Stream Model | Deliverable 2, Sec 2 | ⏸️ Not Started | - | - | - |
| Archetypes | Deliverable 2, Sec 3 | ⏸️ Not Started | - | - | - |
...
```
```

#### 5.3 Git Commit & Versioning Strategy

```markdown
## Git Strategy

### Branch Structure
```
main (v1.6 production)
├── develop (v1.6 + v2.0 in progress)
│   ├── feature/v2-base-agent
│   ├── feature/v2-intelligence-registry
│   └── feature/v2-two-stream-model
└── hotfix/* (v1.6 urgent fixes)
```

### Commit Convention
```
<type>(<scope>): <subject>

<body>

Validation:
- <validation results>

Rollback: <rollback instructions>

Refs: <issue/deliverable references>
```

Example:
```
feat(v2/agents): Add BaseAgent abstract class

Implements fact-first enforcement at primitive level as specified
in VXPro Deliverable 2, Section 1.2.

Changes:
- Created /backend/agents/v2/base_agent.py
- Added abstract methods for fact loading
- Enforced fact-first flow in handleQuery()

Validation:
- ✅ Unit tests: 12/12 passing
- ✅ Type checks: No errors
- ✅ v1.6 unaffected: Integration tests pass
- ✅ Performance: <1ms overhead

Rollback: Delete /backend/agents/v2/ directory

Refs: VXPro-DELIVERABLE-2-1.2, #123
```

### Version Tags
```bash
# After each validated step
git tag -a v2.0.0-step-A1 -m "Feature flags implemented and validated"
git tag -a v2.0.0-step-A2 -m "BaseAgent implemented and validated"
git tag -a v2.0.0-step-A3 -m "AssessmentAgentV2 shadow mode validated"

# After each phase
git tag -a v2.0.0-phase-A -m "Registry infrastructure complete"

# Release candidates
git tag -a v2.0.0-rc1 -m "First release candidate"

# Production
git tag -a v2.0.0 -m "v2.0 VXPro production release"
```
```

---

## 🎯 SUCCESS CRITERIA

### For Each Step:
- [ ] All validation gates passed (6/6 green)
- [ ] v1.6 completely unaffected
- [ ] v2.0 feature toggleable via flag
- [ ] No performance degradation
- [ ] Rollback tested and verified
- [ ] Documentation updated
- [ ] Git committed with validation proof

### For Each Phase:
- [ ] All steps in phase completed
- [ ] Integration tests pass
- [ ] Shadow mode shows equivalence
- [ ] Monitoring dashboards updated
- [ ] Team walkthrough completed
- [ ] Stakeholder demo successful

### For Overall Migration:
- [ ] v2.0 achieves ≥85% Jenny fidelity (vs v1.6 baseline)
- [ ] All 46 intelligence types implemented
- [ ] All 11 archetypes working
- [ ] Framework chip retrieval functional
- [ ] Performance maintained (<3s response time)
- [ ] Zero production incidents
- [ ] v1.6 code preserved (can rollback completely)
- [ ] 90%+ test coverage
- [ ] Complete documentation

---

## 🚨 EMERGENCY PROCEDURES

### If Something Goes Wrong:

1. **Immediate Response (< 1 minute)**
   ```bash
   # Disable v2.0 immediately
   curl -X POST http://localhost:8000/api/feature-flags/toggle \
     -d '{"flag_id": "use_base_agent", "enabled": false}'
   
   # Verify v1.6 handling all traffic
   curl http://localhost:8000/api/health/check
   ```

2. **Assessment (< 5 minutes)**
   - Check monitoring dashboards
   - Review recent commits
   - Identify breaking change

3. **Decision (< 10 minutes)**
   - Can we hotfix quickly? → Do it
   - Too complex? → Full rollback

4. **Rollback (< 30 minutes)**
   ```bash
   # Revert to last known good state
   git revert <bad-commit-hash>
   git push origin develop
   
   # OR full rollback
   git reset --hard v2.0.0-step-A2  # Last good tag
   git push --force origin develop
   
   # Database rollback
   alembic downgrade <previous-revision>
   ```

5. **Communication**
   - Alert team in Slack
   - Update status page
   - Post-mortem scheduled

---

## 📚 DELIVERABLE OUTPUTS

### 1. Forensic Current State Report
**File:** `/docs/v1.6_current_state_report.md`
- Complete inventory of existing system
- Integration points mapped
- Risk areas identified

### 2. Gap & Impact Analysis Report
**File:** `/docs/gap_analysis_with_optimizations.md`
- Component-by-component gaps
- Risk matrix
- Critical path identified
- Smart optimizations proposed

### 3. Baby-Step Implementation Plan
**File:** `/docs/baby_step_migration_plan.md`
- Every step documented
- Validation criteria defined
- Rollback procedures specified
- Time estimates provided

### 4. Claude Code Guardrail System
**File:** `/docs/claude_code_guardrails.md`
- File operation rules
- Validation gates
- Circuit breakers
- Pre-flight checklists

### 5. Validation & Deployment System
**Files:**
- `/scripts/validate_equivalence.py`
- `/scripts/intelligence_evaluation.py`
- `/scripts/gradual_rollout.py`
- `/.github/workflows/ci.yml`
- `/docs/adr/` (Architecture Decision Records)

---

## 🎓 PRINCIPLES TO INTERNALIZE

1. **Preservation > Innovation**
   - Working code is sacred
   - v1.6 took 6 months - don't throw it away
   
2. **Incremental > Big Bang**
   - Baby steps reduce risk
   - Each step is testable and reversible

3. **Evidence > Assumptions**
   - Measure everything
   - Compare v1.6 vs v2.0 empirically
   - Data drives decisions

4. **Defensive > Optimistic**
   - Assume things will break
   - Plan for rollback
   - Multiple validation layers

5. **Documentation > Memory**
   - Write it down
   - Future you will thank present you
   - Team alignment requires shared docs

---

## 🚀 READY TO BEGIN?

Before starting any implementation:

1. **Human Review This Prompt**
   - Siraj reviews and approves approach
   - Questions/concerns addressed
   - Go/no-go decision made

2. **Environment Setup**
   - Development environment ready
   - Feature flags infrastructure built
   - Monitoring dashboards configured

3. **Baseline Captured**
   - v1.6 metrics documented
   - Database schema snapshot taken
   - Performance benchmarks established

4. **Team Aligned**
   - Everyone understands the plan
   - Roles and responsibilities clear
   - Communication channels established

**Only then do we proceed with Deliverable 1 (Forensic Analysis).**

---

END OF ENHANCED MASTER PROMPT