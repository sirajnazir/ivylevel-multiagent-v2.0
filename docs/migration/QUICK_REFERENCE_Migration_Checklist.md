# Quick Reference: IvyLevel v1.6 → v2.0 Migration Checklist

**Purpose:** Handy checklist during actual migration execution  
**Use:** Keep this open while working, check off as you complete  
**Status Tracking:** 🔴 Not Started | 🟡 In Progress | ✅ Complete | ❌ Blocked

---

## 🚦 PRE-FLIGHT CHECKLIST (Before ANY Code Changes)

### Human Decision Gates
- [ ] Siraj reviewed and approved enhanced master prompt
- [ ] Team aligned on side-by-side approach
- [ ] Feature flag strategy understood
- [ ] Rollback procedures clear
- [ ] Timeline expectations set (14 weeks)

### Environment Setup
- [ ] Development environment working
- [ ] Can run v1.6 locally without errors
- [ ] Database accessible (read/write)
- [ ] Git repository up to date
- [ ] Monitoring/logging configured

### Baseline Capture
- [ ] v1.6 metrics documented (save to `baseline_metrics.json`)
  - Fact extraction rate: _____%
  - Avg response time: _____s
  - Error rate: _____%
  - Phase progression success: _____%
- [ ] Database schema snapshot taken
- [ ] Current LOC count: _____ lines
- [ ] Integration test suite passing: _____/_____

---

## 📊 DELIVERABLE 1: Forensic Current State Analysis (Days 1-3)

### Database Audit
- [ ] Query all table schemas
  ```sql
  SELECT table_name, column_name, data_type 
  FROM information_schema.columns 
  WHERE table_schema = 'public';
  ```
- [ ] Document vital_facts table (104 fact kinds)
- [ ] Document conversation_state table
- [ ] Document question_history table
- [ ] List all indexes and their purposes
- [ ] List all foreign key constraints
- [ ] Identify any stored procedures/functions

### Code Inventory
- [ ] List all files in `/backend/agents/`
- [ ] List all files in `/backend/database/`
- [ ] List all files in `/frontend/components/` (assessment-related)
- [ ] Calculate LOC per file
- [ ] Map dependencies (what imports what)
- [ ] Identify "risk zones" (complex/fragile code)

### Integration Points
- [ ] API endpoint contracts documented
  - POST /api/assessment/message: _____
  - GET /api/assessment/student/{id}: _____
- [ ] Frontend component props documented
  - AssessmentChat.tsx: _____
- [ ] LLM prompt structures saved
- [ ] Error handling patterns noted

### Output
- [ ] Create `/docs/v1.6_current_state_report.md`
- [ ] Review with team
- [ ] Identify non-negotiables (MUST preserve)

---

## 🔍 DELIVERABLE 2: Gap & Impact Analysis (Days 4-7)

### Component Analysis (For Each VXPro Component)
- [ ] **BaseAgent Abstract Class**
  - Current state: _____
  - Target state: _____
  - Gap severity: 🔴🟠🟡🟢
  - Impact: _____
  - Smart optimization: _____
- [ ] **IntelligenceRegistry**
  - Current state: _____
  - Target state: _____
  - Gap severity: 🔴🟠🟡🟢
  - Impact: _____
  - Smart optimization: _____
- [ ] **Two-Stream Model**
  - Current state: _____
  - Target state: _____
  - Gap severity: 🔴🟠🟡🟢
  - Impact: _____
  - Smart optimization: _____
- [ ] **Archetype System**
  - Current state: _____
  - Target state: _____
  - Gap severity: 🔴🟠🟡🟢
  - Impact: _____
  - Smart optimization: _____
- [ ] **Framework Chips**
  - Current state: _____
  - Target state: _____
  - Gap severity: 🔴🟠🟡🟢
  - Impact: _____
  - Smart optimization: _____

### Risk Assessment
- [ ] Create risk matrix (impact × probability)
- [ ] Identify critical path components
- [ ] Find components that can be done in parallel
- [ ] List "nice-to-have" vs "must-have"

### Output
- [ ] Create `/docs/gap_analysis_with_optimizations.md`
- [ ] Go/No-Go recommendation: _____
- [ ] Approval from Siraj: _____

---

## 🪜 DELIVERABLE 3: Baby-Step Implementation Plan (Days 8-10)

### Phase Breakdown
- [ ] **Phase A: Infrastructure (Week 1-2)**
  - [ ] Step A1: Feature Flag System
  - [ ] Step A2: BaseAgent Class
  - [ ] Step A3: AssessmentAgentV2
- [ ] **Phase B: Registries (Week 3-4)**
  - [ ] Step B1: Registry Tables
  - [ ] Step B2: IntelligenceRegistry Class
  - [ ] Step B3: Data Migration
- [ ] **Phase C: Intelligence Types (Week 5-6)**
  - [ ] Step C1: Universal Types (7)
  - [ ] Step C2: Assessment Types (6)
- [ ] **Phase D: Two-Stream Model (Week 7-8)**
  - [ ] Step D1: Content Stream
  - [ ] Step D2: EQ Stream
- [ ] **Phase E: Archetypes (Week 9-10)**
  - [ ] Step E1: Archetype Definitions (11)
  - [ ] Step E2: Classification System
- [ ] **Phase F: Framework Chips (Week 11-12)**
  - [ ] Step F1: Chip Registry
  - [ ] Step F2: RAG Integration

### For Each Step (Template)
```
Step X: [Name]
- [ ] Purpose clear
- [ ] Actions defined
- [ ] DO/DO NOT rules specified
- [ ] Validation criteria set
- [ ] Rollback procedure documented
- [ ] Exit criteria defined
- [ ] Time estimate: _____ hours/days
- [ ] Risk level: 🔴🟠🟡🟢
```

### Output
- [ ] Create `/docs/baby_step_migration_plan.md`
- [ ] ~50-100 atomic steps defined
- [ ] Dependencies mapped
- [ ] Timeline estimated: _____ weeks

---

## 🛡️ DELIVERABLE 4: Claude Code Guardrails (Day 11)

### Pre-Execution Rules
- [ ] Pre-flight checklist created
- [ ] Mandatory questions defined:
  - [ ] What is exact goal?
  - [ ] Which files modified?
  - [ ] What are dependencies?
  - [ ] What's rollback plan?
  - [ ] What's validation strategy?

### File Operation Rules
- [ ] ✅ ALLOWED operations documented
  - [ ] Create new files in `/v2/`
  - [ ] Add new tables (via migrations)
  - [ ] Add new API routes (with flags)
- [ ] ❌ FORBIDDEN operations documented
  - [ ] Delete ANY v1.6 files
  - [ ] Modify database schemas (non-additive)
  - [ ] Break API contracts
  - [ ] Change core logic without flags
- [ ] ⚠️ CONDITIONAL operations documented
  - [ ] Modify existing files (requires justification)
  - [ ] Add columns (must be nullable)
  - [ ] Refactor code (requires 100% test coverage)

### Git Workflow
- [ ] Commit format defined (conventional commits)
- [ ] Validation proof required in commit message
- [ ] Tag strategy defined (per step, per phase)
- [ ] Branch structure clarified

### Circuit Breakers
- [ ] Auto-rollback triggers defined:
  - [ ] Error rate >1%
  - [ ] Response time >4s
  - [ ] Fact extraction <95%
  - [ ] Database errors >5 in 5min

### Output
- [ ] Create `/docs/claude_code_guardrails.md`
- [ ] Share with team
- [ ] Configure monitoring for circuit breakers

---

## ✅ DELIVERABLE 5: Validation & Deployment System (Days 12-14)

### CI/CD Pipeline
- [ ] Pre-commit hooks configured
  - [ ] Linting (pylint, mypy)
  - [ ] Unit tests
  - [ ] Forbidden operation checker
- [ ] GitHub Actions workflow created
  - [ ] All tests (unit + integration)
  - [ ] Coverage check (≥90%)
  - [ ] v1.6 vs v2.0 equivalence tests
  - [ ] Database migration tests
  - [ ] Performance benchmarks

### Validation Scripts
- [ ] `scripts/validate_equivalence.py`
  - Tests v1.6 vs v2.0 produce same outputs
- [ ] `scripts/intelligence_evaluation.py`
  - Measures Jenny fidelity score
  - Compares v1.6 vs v2.0 quality
- [ ] `scripts/gradual_rollout.py`
  - Implements 0% → 10% → 25% → 50% → 100%
  - Health checks at each stage
- [ ] `scripts/shadow_mode_tester.py`
  - Runs v1.6 and v2.0 in parallel
  - Compares outputs, logs divergence

### Monitoring
- [ ] Dashboards configured
  - [ ] Response time (P50, P95, P99)
  - [ ] Error rate
  - [ ] Fact extraction rate
  - [ ] Feature flag hit rate
- [ ] Alerting configured
  - [ ] Circuit breaker triggers
  - [ ] Performance degradation
  - [ ] Error spikes

### Documentation System
- [ ] ADR (Architecture Decision Records) folder created
- [ ] Changelog auto-generation configured
- [ ] Traceability matrix started
  - [ ] VXPro spec → Implementation mapping

### Output
- [ ] All scripts created and tested
- [ ] CI/CD pipeline working
- [ ] Monitoring dashboards live
- [ ] Documentation system in place

---

## 🚀 IMPLEMENTATION PHASE (Weeks 3-14)

### Week 1-2: Phase A - Infrastructure

#### Step A1: Feature Flags (Day 1) 🔴
- [ ] Create `/backend/utils/feature_flags.py`
- [ ] Create `feature_flags` table
- [ ] Add API endpoints
- [ ] **Validation:**
  - [ ] Can toggle flag on/off
  - [ ] v1.6 works with flags OFF
  - [ ] No performance impact
- [ ] **Git:** Commit + tag `v2.0-step-A1-complete`

#### Step A2: BaseAgent (Days 2-3) 🔴
- [ ] Create `/backend/agents/v2/base_agent.py`
- [ ] Implement abstract methods
- [ ] Add unit tests (≥90% coverage)
- [ ] **Validation:**
  - [ ] BaseAgent can be imported
  - [ ] Tests pass: _____/_____
  - [ ] v1.6 unaffected
- [ ] **Git:** Commit + tag `v2.0-step-A2-complete`

#### Step A3: AssessmentAgentV2 (Days 4-5) 🔴
- [ ] Create `/backend/agents/v2/assessment_agent_v2.py`
- [ ] Extend BaseAgent
- [ ] Add routing logic in API
- [ ] **Validation:**
  - [ ] Flag OFF → v1.6 handles traffic
  - [ ] Flag ON → v2.0 handles traffic
  - [ ] Shadow mode: 100% equivalence
- [ ] **Git:** Commit + tag `v2.0-step-A3-complete`
- [ ] **Milestone:** Phase A complete ✅

---

### Week 3-4: Phase B - Registry Infrastructure

#### Step B1: Registry Tables (Day 1) 🔴
- [ ] Migration: `002_create_registry_tables.sql`
- [ ] Create `intelligence_type_registry`
- [ ] Create `framework_chip_registry`
- [ ] Create `archetype_registry`
- [ ] **Validation:**
  - [ ] Tables created successfully
  - [ ] Existing tables unchanged
  - [ ] Can INSERT/SELECT from new tables
- [ ] **Git:** Commit + tag `v2.0-step-B1-complete`

#### Step B2: IntelligenceRegistry Class (Days 2-3) 🔴
- [ ] Create `/backend/intelligence/registry.py`
- [ ] Implement register/get methods
- [ ] Add caching (Redis)
- [ ] **Validation:**
  - [ ] Can register intelligence types
  - [ ] O(1) lookups working
  - [ ] Cache hits logged
- [ ] **Git:** Commit + tag `v2.0-step-B2-complete`

#### Step B3: Data Migration (Days 4-5) 🟡
- [ ] Migrate 7 universal types to registry
- [ ] Migrate 6 assessment types to registry
- [ ] Update AssessmentAgentV2 to use registry
- [ ] **Validation:**
  - [ ] All types accessible via registry
  - [ ] v2.0 uses registry, v1.6 unchanged
  - [ ] No performance degradation
- [ ] **Git:** Commit + tag `v2.0-step-B3-complete`
- [ ] **Milestone:** Phase B complete ✅

---

### Week 5-6: Phase C - Intelligence Types

#### Step C1: Universal Types (Days 1-3) 🟠
- [ ] TYPE-005: 3R Rejection Protocol
- [ ] TYPE-010: Permission Field
- [ ] TYPE-011: Celebration Science
- [ ] TYPE-012: Rejection Alchemy
- [ ] TYPE-018: Strategic Pivot Protocol
- [ ] TYPE-020: Opportunity Pipeline
- [ ] TYPE-021: Parent Navigation Matrix
- [ ] **Validation:**
  - [ ] All types implemented
  - [ ] Unit tests pass: _____/_____
  - [ ] Integration with BaseAgent working

#### Step C2: Assessment Types (Days 4-5) 🟠
- [ ] TYPE-080: Diagnostic Profile Assessment
- [ ] TYPE-081: Identity Fusion Synthesis
- [ ] TYPE-082: Gap Analysis Matrix
- [ ] TYPE-083: Archetype Classification
- [ ] TYPE-084: Reality Calibration
- [ ] TYPE-085: Narrative Coherence Audit
- [ ] **Validation:**
  - [ ] All types implemented
  - [ ] AssessmentAgentV2 uses them
  - [ ] Quality metrics: Jenny fidelity ≥_____% (baseline)

#### Gradual Rollout (Days 6-10) 🟡
- [ ] Day 6-7: 10% rollout
  - [ ] Monitor metrics
  - [ ] No issues detected
- [ ] Day 8-9: 25% rollout
  - [ ] Monitor metrics
  - [ ] No issues detected
- [ ] Day 10: 50% rollout (if approved)
- [ ] **Milestone:** Phase C complete ✅

---

### Week 7-8: Phase D - Two-Stream Model

#### Step D1: Content Stream (Days 1-3) 🟡
- [ ] Separate WHAT intelligence (content)
- [ ] Create content registry
- [ ] Update intelligence types
- [ ] **Validation:**
  - [ ] Content types isolated
  - [ ] Can be reused across agents

#### Step D2: EQ Stream (Days 4-5) 🟡
- [ ] Separate HOW intelligence (EQ)
- [ ] Create EQ profile system
- [ ] Integrate with AssessmentAgentV2
- [ ] **Validation:**
  - [ ] EQ regulation working
  - [ ] Tone matches Jenny's style
  - [ ] Student satisfaction maintained
- [ ] **Milestone:** Phase D complete ✅

---

### Week 9-10: Phase E - Archetypes

#### Step E1: Archetype Definitions (Days 1-3) 🟡
- [ ] Define 11 archetypes
  - [ ] STEM Spike
  - [ ] Humanities Leader
  - [ ] Business/Entrepreneurship
  - [ ] Arts/Creative
  - [ ] Service/Impact
  - [ ] Multi-Passionate
  - [ ] Academic Grinder
  - [ ] Athlete Scholar
  - [ ] Late Bloomer
  - [ ] First-Gen/Low-Income
  - [ ] International/Expat
- [ ] Create archetype registry

#### Step E2: Classification System (Days 4-5) 🟡
- [ ] Implement archetype classifier
- [ ] Train/validate on student data
- [ ] Integrate with AssessmentAgentV2
- [ ] **Validation:**
  - [ ] Classification accuracy: _____%
  - [ ] Adaptive coaching working
- [ ] **Milestone:** Phase E complete ✅

---

### Week 11-12: Phase F - Framework Chips

#### Step F1: Chip Registry (Days 1-2) 🟢
- [ ] Create framework chip registry
- [ ] Codify 20+ existing frameworks
- [ ] Tag with metadata (domain, archetype, etc.)

#### Step F2: RAG Integration (Days 3-5) 🟢
- [ ] Integrate Pinecone for chip retrieval
- [ ] Implement semantic search
- [ ] Add to AssessmentAgentV2
- [ ] **Validation:**
  - [ ] Relevant chips retrieved
  - [ ] Coaching quality improved
  - [ ] Jenny fidelity score: _____%

#### Final Rollout (Days 6-10) 🟢
- [ ] Day 6-7: 75% rollout
- [ ] Day 8-9: 100% rollout
- [ ] **Validation:**
  - [ ] All metrics ≥ baseline
  - [ ] No circuit breaker triggers
  - [ ] Zero production incidents
- [ ] **Milestone:** Phase F complete ✅
- [ ] **🎉 v2.0 PRODUCTION LAUNCH 🎉**

---

## 🎯 FINAL VALIDATION (Week 14)

### Comprehensive Testing
- [ ] All unit tests passing: _____/_____
- [ ] All integration tests passing: _____/_____
- [ ] Coverage: ____% (≥90%)
- [ ] Performance benchmarks:
  - [ ] Response time: _____s (≤3s)
  - [ ] Error rate: ____% (≤1%)
  - [ ] Fact extraction: ____% (≥100%)

### Quality Metrics
- [ ] Jenny fidelity score: ____% (≥85%)
- [ ] Student satisfaction: _____ (≥4.5)
- [ ] Phase progression success: ____% (100%)
- [ ] Intelligence types working: _____/46

### Documentation
- [ ] All ADRs written
- [ ] Changelog complete
- [ ] Traceability matrix updated
- [ ] API documentation updated
- [ ] Deployment guide written

### Stakeholder Sign-Off
- [ ] Engineering team approval
- [ ] Siraj approval
- [ ] QA sign-off
- [ ] Ready for production ✅

---

## 🚨 EMERGENCY ROLLBACK PROCEDURE

If anything goes wrong:

### Immediate (< 1 min)
```bash
# Disable v2.0 immediately
curl -X POST http://localhost:8000/api/feature-flags/toggle \
  -d '{"flag_id": "use_base_agent", "enabled": false}'

# Verify v1.6 handling traffic
curl http://localhost:8000/api/health/check
```

### Assessment (< 5 min)
- [ ] Check monitoring dashboards
- [ ] Review recent commits
- [ ] Identify breaking change

### Decision (< 10 min)
- [ ] Can hotfix quickly? → Do it
- [ ] Too complex? → Full rollback

### Rollback (< 30 min)
```bash
# Option 1: Revert specific commit
git revert <bad-commit-hash>

# Option 2: Reset to last known good
git reset --hard v2.0-step-X-complete

# Database rollback
alembic downgrade <previous-revision>
```

### Communication
- [ ] Alert team in Slack
- [ ] Update status page
- [ ] Schedule post-mortem

---

## 📊 SUCCESS METRICS TRACKING

| Metric | v1.6 Baseline | v2.0 Target | v2.0 Actual | Status |
|--------|---------------|-------------|-------------|--------|
| Fact extraction rate | 100% | ≥100% | ___% | 🔴🟡✅ |
| Response time (P95) | <3s | ≤3s | ___s | 🔴🟡✅ |
| Error rate | 0% | ≤1% | ___% | 🔴🟡✅ |
| Phase progression | 100% | 100% | ___% | 🔴🟡✅ |
| Jenny fidelity | N/A | ≥85% | ___% | 🔴🟡✅ |
| Student satisfaction | 4.5 | ≥4.5 | ___ | 🔴🟡✅ |
| Intelligence types | 15 | 46 | ___ | 🔴🟡✅ |
| Test coverage | N/A | ≥90% | ___% | 🔴🟡✅ |

---

## 🎓 LESSONS LEARNED (Post-Migration)

### What Went Well
1. _____
2. _____
3. _____

### What Didn't Go Well
1. _____
2. _____
3. _____

### What We'd Do Differently
1. _____
2. _____
3. _____

### Key Takeaways
1. _____
2. _____
3. _____

---

**END OF QUICK REFERENCE CHECKLIST**

**Print this.** Keep it handy. Check boxes as you go. 🚀