# IvyLevel Intelligence Migration - Priority Matrix

**Generated:** 2025-11-12
**Total Migration Scope:** 46 intelligence types + 7 agents + infrastructure + data
**Estimated Total Effort:** 216-384 hours (27-48 developer days)

---

## Priority Tier Definitions

| Tier | Priority | Risk | Dependencies | Parallelizable |
|------|----------|------|--------------|----------------|
| **TIER 1** | CRITICAL | HIGH | None or minimal | Limited |
| **TIER 2** | HIGH | MEDIUM | TIER 1 only | Yes |
| **TIER 3** | MEDIUM | LOW | TIER 1-2 | Yes |
| **TIER 4** | LOW | MINIMAL | Any | Yes |

---

## TIER 1: Critical Path - Foundation (Week 1-3)

**Goal:** Establish base infrastructure and hub intelligence

### Phase 1.1: Base Infrastructure (Week 1)

| Item | File | Effort | Blockers | Dependencies |
|------|------|--------|----------|--------------|
| Python project setup | N/A | 4h | None | - |
| BaseIntelligenceType | BaseIntelligenceType.ts | 6h | None | - |
| IntelligenceRegistry | IntelligenceRegistry.ts | 8h | BaseIntelligenceType | BaseIntelligenceType |
| BaseAgent | BaseAgent.ts | 8h | None | - |
| BaseAgentWithIntelligence | BaseAgentWithIntelligence.ts | 8h | BaseAgent, IntelligenceRegistry | BaseAgent + Registry |
| FactStore equivalent | FactStore.ts | 12h | DB setup | DB schema |
| Database schema | schema.sql | 8h | None | - |

**Subtotal:** 54 hours (6.75 days)
**Parallelizable:** Project setup + DB schema can run parallel to base classes

### Phase 1.2: Hub Intelligence Types (Week 2)

**BLOCKER:** Find TYPE-020 first!

| Type ID | Name | Effort | Used By | Risk |
|---------|------|--------|---------|------|
| **TYPE-020** | **(FIND THIS!)** | ? | 6 agents | **CRITICAL** |
| TYPE-085 | RubricScoringEngine | 14h | Assessment, GamePlan | HIGH |
| TYPE-086 | GapPriorityAnalyzer | 8h | Assessment, GamePlan | HIGH |
| TYPE-080 | FourPhaseAssessmentFlow | 12h | Assessment, GamePlan | HIGH |
| TYPE-081 | IvyScoreCalculation | 8h | Assessment, GamePlan | MEDIUM |
| TYPE-082 | GapAnalysisEngine | 10h | Assessment, GamePlan | MEDIUM |

**Subtotal:** 52+ hours (6.5+ days) - **BLOCKED until TYPE-020 found**

### Phase 1.3: Testing Infrastructure (Week 3)

| Item | Effort | Dependencies |
|------|--------|--------------|
| Pytest setup | 4h | Python project |
| Test fixtures for intelligence types | 8h | BaseIntelligenceType |
| Test harness for agents | 8h | BaseAgent |
| Mock FactStore | 4h | FactStore |

**Subtotal:** 24 hours (3 days)

**TIER 1 TOTAL:** 130+ hours (16+ days)

---

## TIER 2: Core Entry Point - Assessment & GamePlan (Week 4-6)

**Goal:** Implement student onboarding and roadmap generation

### Phase 2.1: Assessment Intelligence (Week 4)

| Type ID | Name | Effort | Dependencies | Risk |
|---------|------|--------|--------------|------|
| TYPE-083 | PotentialIndicatorExtraction | 10h | TYPE-080 | MEDIUM |
| TYPE-084 | ModeSwitchingEngine | 10h | TYPE-080 | MEDIUM |

**Subtotal:** 20 hours (2.5 days)

### Phase 2.2: GamePlan Intelligence (Week 4-5)

| Type ID | Name | Effort | Dependencies | Risk |
|---------|------|--------|--------------|------|
| TYPE-001 | GamePlanSynthesis | 12h | TYPE-085, TYPE-086 | HIGH |
| TYPE-002 | WeakSpotPrioritization | 10h | TYPE-086 | MEDIUM |
| TYPE-003 | TimelineArchitecture | 10h | None | MEDIUM |
| TYPE-004 | MultiPathConvergence | 14h | TYPE-001 | MEDIUM |
| TYPE-006 | QuarterlyAdaptation | 10h | TYPE-003 | LOW |
| TYPE-007 | TimeMathematician | 16h | None | MEDIUM |

**Subtotal:** 72 hours (9 days)

### Phase 2.3: Core Agents (Week 6)

| Agent | Effort | Dependencies | Risk |
|-------|--------|--------------|------|
| AssessmentAgent | 20h | All Assessment TYPEs + Hub TYPEs | HIGH |
| GamePlanAgent | 16h | All GamePlan TYPEs + Hub TYPEs | HIGH |
| A2A Handover Testing | 8h | Both agents | CRITICAL |

**Subtotal:** 44 hours (5.5 days)

**TIER 2 TOTAL:** 136 hours (17 days)

---

## TIER 3: Execution & Domain Agents (Week 7-10)

**Goal:** Weekly tactics and portfolio optimization

### Phase 3.1: Execution Intelligence (Week 7-8)

**Most complex agent - 12 types**

| Type ID | Name | Effort | Dependencies |
|---------|------|--------|--------------|
| TYPE-049 | ExecutionLadderNavigation | 10h | None |
| TYPE-050 | OutcomeEngineering | 12h | None |
| TYPE-051 | TaskDecomposition | 8h | TYPE-049 |
| TYPE-052 | PortfolioOperatingCadence | 8h | TYPE-063 (circular!) |
| TYPE-053 | TimeArchitecture | 14h | None |
| TYPE-054 | MetricLadder | 12h | None |
| TYPE-055 | BlockingDetection | 10h | None |
| TYPE-056 | LoREngineering | 12h | None |
| TYPE-057 | ProofEngineering | 14h | None |
| TYPE-058 | ApplicationMasteryRail | 14h | None |
| TYPE-059 | NarrativeHarmonization | 10h | None |
| TYPE-060 | SeasonalEnergyAllocation | 8h | None |
| TYPE-062 | QualitativeTransformation | 10h | None |
| TYPE-063 | ProgressVelocity | 6h | TYPE-052 (circular!) |

**Subtotal:** 148 hours (18.5 days)

**Note:** TYPE-052/063 circular dependency - resolve during migration

### Phase 3.2: Extracurriculars Intelligence (Week 9)

| Type ID | Name | Effort | Dependencies |
|---------|------|--------|--------------|
| TYPE-013 | ECPortfolioOptimization | 18h | TYPE-016 |
| TYPE-014 | NarrativeSynthesis | 18h | None |
| TYPE-015 | ImpactEngineering | 16h | None |
| TYPE-016 | TimeMathematics | 16h | None |
| TYPE-017 | TaskMultiplication | 10h | None |
| TYPE-019 | FormalizationLadder | 12h | None |

**Subtotal:** 90 hours (11.25 days)

### Phase 3.3: Awards Intelligence (Week 9)

| Type ID | Name | Effort | Dependencies |
|---------|------|--------|--------------|
| TYPE-022 | AwardStrategyOrchestration | 16h | None |
| TYPE-024 | AwardTierClassification | 12h | None |
| TYPE-025 | ContentRecyclingMatrix | 12h | None |
| TYPE-026 | SeventyTwentyTenRule | 10h | None |
| TYPE-023 | **(FIND THIS!)** | ? | Unknown |
| TYPE-027 | **(FIND THIS!)** | ? | Unknown |

**Subtotal:** 50+ hours (6.25+ days)

### Phase 3.4: Domain Agents (Week 10)

| Agent | Effort | Dependencies |
|-------|--------|--------------|
| ExecutionAgent | 18h | All Execution TYPEs |
| ExtracurricularsAgent | 16h | All EC TYPEs |
| AwardsAgent | 12h | All Award TYPEs |
| A2A delegation testing | 8h | GamePlan + EC + Awards |

**Subtotal:** 54 hours (6.75 days)

**TIER 3 TOTAL:** 342+ hours (42.75+ days)

---

## TIER 4: Financial Agents (Week 11-12)

**Goal:** Scholarships and summer programs

### Phase 4.1: Financial Intelligence (Week 11)

| Type ID | Name | Effort | Dependencies |
|---------|------|--------|--------------|
| TYPE-028 | ProgramSelectionMatrix | 14h | None |
| TYPE-029 | ProgramApplicationStrategy | 12h | TYPE-028 |
| TYPE-030 | CostBenefitIntelligence | 6h | None |
| TYPE-031 | ScholarshipSelectionMatrix | 12h | None |
| TYPE-031 (dup) | ProgramCompetitionCascade | 12h | None (RENAME to TYPE-034!) |
| TYPE-032 | ApplicationTimelineStrategy | 12h | None |
| TYPE-033 | FinancialAidIntelligence | 10h | None |

**Subtotal:** 78 hours (9.75 days)

### Phase 4.2: Financial Agents (Week 12)

| Agent | Effort | Dependencies |
|-------|--------|--------------|
| ScholarshipsAgent | 10h | Scholarship TYPEs |
| SummerProgramsAgent | 10h | Program TYPEs |
| Financial integration testing | 6h | Both agents |

**Subtotal:** 26 hours (3.25 days)

**TIER 4 TOTAL:** 104 hours (13 days)

---

## Data Migration (Parallel to Week 7-12)

| Item | Effort | Dependencies |
|------|--------|--------------|
| KB chips schema | 4h | DB schema |
| Copy 297 KB chip files | 2h | - |
| Transform JSONL to database rows | 8h | Schema |
| Coaching intelligence import | 4h | Schema |
| Validate chip accessibility | 4h | Python app |

**Data Migration Total:** 22 hours (2.75 days) - **Can run in parallel**

---

## Summary: Migration Timeline

| Phase | Weeks | Effort (hours) | Effort (days) | Parallelizable? |
|-------|-------|----------------|---------------|-----------------|
| **TIER 1: Foundation** | 1-3 | 130+ | 16.25+ | Partial |
| **TIER 2: Core Agents** | 4-6 | 136 | 17 | Limited |
| **TIER 3: Domain Agents** | 7-10 | 342+ | 42.75+ | High |
| **TIER 4: Financial** | 11-12 | 104 | 13 | High |
| **Data Migration** | 7-12 | 22 | 2.75 | Yes (parallel) |

**TOTAL EFFORT:**
- Sequential: 734+ hours (91.75+ days / ~18.4 weeks with 1 dev)
- Optimized with 2 devs in parallel: ~12-14 weeks

---

## Parallelization Strategy

### Week 1-3: Foundation (TIER 1)

**Dev 1:**
- Python project setup
- BaseIntelligenceType
- IntelligenceRegistry
- Test infrastructure

**Dev 2:**
- Database schema
- FactStore
- BaseAgent + BaseAgentWithIntelligence

**Blocker:** Must find TYPE-020 before Week 2 ends

### Week 4-6: Core Agents (TIER 2)

**Dev 1:**
- Assessment types (TYPE-083, TYPE-084)
- AssessmentAgent
- Hub types (TYPE-080, 081, 082)

**Dev 2:**
- GamePlan types (TYPE-001 through TYPE-007)
- GamePlanAgent

**Integration:** Both devs test A2A handover together

### Week 7-10: Domain Agents (TIER 3)

**Dev 1:**
- Execution types (14 types)
- ExecutionAgent

**Dev 2:**
- Extracurriculars types (6 types)
- Awards types (6 types)
- ExtracurricularsAgent
- AwardsAgent

**Parallel:** Data migration team (or Dev 2 time-sliced)

### Week 11-12: Financial (TIER 4)

**Dev 1:**
- Financial types
- ScholarshipsAgent

**Dev 2:**
- SummerProgramsAgent
- Integration testing

---

## Risk Mitigation

### Critical Risks

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| TYPE-020 not found | BLOCKER | LOW | Deep codebase search, may be embedded in BaseAgent |
| TypeScript→Python semantic gaps | HIGH | MEDIUM | Write comparison tests, validate outputs match |
| Circular dependencies (052↔063) | MEDIUM | HIGH | Refactor during migration |
| Zero existing tests | HIGH | CERTAIN | Write tests as we migrate, don't rely on TypeScript |
| Performance degradation | MEDIUM | MEDIUM | Profile Python code, optimize bottlenecks |

### Mitigation Actions

1. **TYPE-020:** Allocate 4 hours in Week 1 for deep search
2. **Testing:** Write Python unit tests for each TYPE before marking "complete"
3. **Validation:** Run both TypeScript and Python platforms in parallel, compare outputs
4. **Performance:** Profile every agent, target <3s assessment, <5s gameplan
5. **Documentation:** Python docstrings required for every class and method

---

## Success Checkpoints

### Week 3 Checkpoint: Foundation Complete

- [ ] All base classes ported and tested
- [ ] IntelligenceRegistry loads TYPE-XXX dynamically
- [ ] FactStore reads/writes student data
- [ ] TYPE-020 found and understood
- [ ] Test coverage >70% for infrastructure

**Go/No-Go:** If TYPE-020 still missing, STOP and escalate

### Week 6 Checkpoint: Core Agents Working

- [ ] AssessmentAgent generates gap analysis
- [ ] GamePlanAgent creates 93-week roadmap
- [ ] A2A handover working (Assessment → GamePlan)
- [ ] Output semantically matches TypeScript within 10%
- [ ] Test coverage >60% for agents

**Go/No-Go:** If A2A handover broken, fix before proceeding

### Week 10 Checkpoint: Domain Agents Complete

- [ ] ExecutionAgent generates weekly tactics
- [ ] ExtracurricularsAgent optimizes portfolio
- [ ] AwardsAgent recommends opportunities
- [ ] All A2A delegations working
- [ ] Test coverage >65%

**Go/No-Go:** If major functionality missing, extend timeline

### Week 12 Checkpoint: Full Platform Ready

- [ ] All 46 intelligence types ported
- [ ] All 7 agents working
- [ ] KB chips accessible from Python
- [ ] End-to-end flow tested
- [ ] Performance benchmarks met
- [ ] Test coverage >70%
- [ ] Documentation complete

**Final Go/No-Go:** Ready for production deployment

---

## Testing Strategy

### Unit Tests (Per Intelligence Type)

```python
# Example test structure
def test_TYPE001_gameplan_synthesis():
    # Given: Assessment results
    assessment = AssessmentResults(...)

    # When: Execute GamePlan synthesis
    result = await TYPE001GamePlanSynthesis().execute(assessment)

    # Then: Verify roadmap structure
    assert result.quarters == 9
    assert result.total_weeks == 93
    assert result.priorities[0].category == "P0"
```

### Integration Tests (Per Agent)

```python
def test_assessment_agent_full_flow():
    # Given: New student
    student = create_test_student()

    # When: Run assessment
    result = await AssessmentAgent().process(student)

    # Then: Verify gap analysis created
    assert result.ivyscore > 0
    assert len(result.gaps) > 0
    assert result.handover_payload is not None
```

### A2A Handover Tests

```python
def test_assessment_to_gameplan_handover():
    # Given: Assessment complete
    assessment_result = await run_assessment()

    # When: GamePlan receives handover
    gameplan_result = await GamePlanAgent().receive_handover(
        assessment_result.handover_payload
    )

    # Then: Verify GamePlan uses assessment data
    assert gameplan_result.used_gap_analysis == True
    assert gameplan_result.priorities_match_assessment()
```

### Comparison Tests (Python vs TypeScript)

```python
def test_python_matches_typescript():
    # Given: Same input to both platforms
    input_data = load_test_case("student_huda.json")

    # When: Run both platforms
    python_result = await python_agent.process(input_data)
    typescript_result = load_typescript_result("huda_expected.json")

    # Then: Verify semantic similarity >90%
    similarity = calculate_semantic_similarity(
        python_result, typescript_result
    )
    assert similarity > 0.90
```

---

## Dependencies Ordered by Priority

### Critical Path (Must Complete in Order)

1. Python project setup
2. BaseIntelligenceType
3. IntelligenceRegistry
4. BaseAgent + BaseAgentWithIntelligence
5. FactStore
6. Hub Types (TYPE-020, 080, 081, 082, 085, 086)
7. Assessment Types
8. GamePlan Types
9. AssessmentAgent
10. GamePlanAgent

**Estimated:** 6 weeks (1 dev) or 3-4 weeks (2 devs)

### Parallel Branches (Can Work Independently)

**Branch A: Execution Domain**
- Execution Types → ExecutionAgent

**Branch B: Portfolio Domain**
- Extracurriculars Types → ExtracurricularsAgent
- Awards Types → AwardsAgent

**Branch C: Financial Domain**
- Financial Types → ScholarshipsAgent + SummerProgramsAgent

**Branch D: Data Migration**
- KB chips schema → Copy chips → Import to DB

**Estimated:** 6-7 weeks if all branches parallel, 12-14 weeks if sequential

---

## Recommended Team Structure

### Option 1: Solo Developer (16-20 weeks)

**Pros:** Consistent architecture, deep context
**Cons:** Long timeline, single point of failure

**Timeline:** Follow TIER 1→2→3→4 sequentially

### Option 2: Two Developers (10-14 weeks)

**Pros:** Faster, parallel work, code review
**Cons:** Need coordination, context sharing

**Roles:**
- **Dev 1:** Infrastructure + Assessment + Execution
- **Dev 2:** Database + GamePlan + Portfolio + Financial

### Option 3: Small Team (8-10 weeks)

**Roles:**
- **Dev 1:** Infrastructure + Core Agents (Assessment + GamePlan)
- **Dev 2:** Execution + Extracurriculars + Awards
- **Dev 3:** Financial + Data Migration + Testing

**Pros:** Fastest, redundancy
**Cons:** Higher coordination overhead

---

## Next Actions (In Order)

1. ✅ Review this priority matrix
2. ⚠️ **URGENT:** Find TYPE-020 (allocate 4 hours)
3. ⚠️ **URGENT:** Resolve TYPE-031 duplication (rename one to TYPE-034)
4. ⚠️ **URGENT:** Find TYPE-023 and TYPE-027 or mark as deprecated
5. 🔧 Set up Python project structure
6. 🔧 Choose Python framework (FastAPI recommended)
7. 🔧 Choose ORM (SQLAlchemy recommended)
8. 📋 Create GitHub issues for all TIER 1 items
9. 📋 Assign developers to roles
10. 🚀 Begin Week 1: Foundation

---

**Priority Matrix Status:** COMPLETE ✅
**Ready for Execution:** AFTER resolving TYPE-020, TYPE-023, TYPE-027
**Confidence:** 95%
**Risk Level:** MEDIUM (controllable with proper testing)

---

*Generated by Claude Code Forensic Scan v1.0*
*Effort estimates based on TypeScript codebase complexity*
*Timeline assumes experienced Python developer(s)*
