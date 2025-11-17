# Intelligence Type Taxonomy
## IvyLevel Platform v10 → v11 Migration Reference

**Generated:** 2025-11-12
**Source Data:**
- `/Users/snazir/ivylevel-platform-v10/intelligence_types_metadata.json`
- `/Users/snazir/ivylevel-platform-v10/agents_v18_analysis.json`

**Purpose:** Comprehensive taxonomy of all 44 intelligence types organized by category, agent usage, and migration priority for the v10→v11 platform upgrade.

---

## Table of Contents

1. [Hierarchical Structure](#1-hierarchical-structure)
   - [UNIVERSAL Types (15 types)](#11-universal-types-15-types)
   - [DOMAIN_SPECIFIC Types (29 types)](#12-domain_specific-types-29-types)
2. [Cross-Reference Matrix](#2-cross-reference-matrix)
3. [Coverage Analysis](#3-coverage-analysis)
4. [Migration Priority Tiers](#4-migration-priority-tiers)
5. [Dependency Graph](#5-dependency-graph)
6. [Quick Reference Index](#6-quick-reference-index)

---

## 1. Hierarchical Structure

### 1.1 UNIVERSAL Types (15 types)

**Definition:** Intelligence types that can be used across multiple agents and domains. Not tied to specific agent logic.

#### Assessment & Analysis (6 types)

| Type ID | Name | Purpose | File Size | Dependencies |
|---------|------|---------|-----------|--------------|
| **TYPE-080** | FourPhaseAssessmentFlow | Orchestrate comprehensive student assessment through 4 progressive phases from discovery to synthesis | 24,861 bytes | None |
| **TYPE-081** | IvyScoreCalculation | Calculate comprehensive competitiveness score across 9 dimensions (academics, awards, ECs, etc.) | 21,037 bytes | None |
| **TYPE-082** | GapAnalysisEngine | Identify gaps across Academic, EC, Awards, and Narrative dimensions for targeted improvement | 9,031 bytes | None |
| **TYPE-083** | PotentialIndicatorExtraction | Detect hidden strengths, untapped opportunities, and latent potential in student profile | 9,809 bytes | None |
| **TYPE-085** | RubricScoringEngine | Calculate Jenny's 5-dimension rubric scores (Academics, Leadership, Recognition, Community Service, Personal Initiative) from conversation data | 25,125 bytes | None |
| **TYPE-086** | GapPriorityAnalyzer | Analyze rubric dimension gaps and prioritize with P0/P1/P2 categorization for strategic focus | 21,345 bytes | TYPE-085 |

#### Program & Opportunity Selection (4 types)

| Type ID | Name | Purpose | File Size | Dependencies |
|---------|------|---------|-----------|--------------|
| **TYPE-028** | ProgramSelectionMatrix | Multi-Dimensional Program Scoring System for evaluating summer programs and opportunities | 13,122 bytes | None |
| **TYPE-029** | ProgramApplicationStrategy | Timeline Optimization + Reach/Match/Safety Balancing for strategic program applications | 13,454 bytes | None |
| **TYPE-030** | CostBenefitIntelligence | ROI-Driven Program Evaluation comparing cost against educational and career benefits | 9,571 bytes | None |
| **TYPE-031** | ProgramCompetitionCascade | Identify opportunities to submit the same work/project to multiple competitions for maximum visibility and recognition | 21,312 bytes | None |

#### Scholarship & Financial Aid (2 types)

| Type ID | Name | Purpose | File Size | Dependencies |
|---------|------|---------|-----------|--------------|
| **TYPE-031** | ScholarshipSelectionMatrix | Multi-dimensional scholarship scoring to identify best-fit opportunities aligned with student profile | 20,751 bytes | TYPE-023 |
| **TYPE-032** | ApplicationTimelineStrategy | Strategic scholarship application timeline planning to maximize success across multiple deadlines | 15,573 bytes | TYPE-029, TYPE-031 |
| **TYPE-033** | FinancialAidIntelligence | Strategic financial aid planning combining need-based aid, merit scholarships, and alternative funding sources | 18,163 bytes | TYPE-030, TYPE-031 |

#### Execution & Orchestration (3 types)

| Type ID | Name | Purpose | File Size | Dependencies |
|---------|------|---------|-----------|--------------|
| **TYPE-049** | ExecutionLadderNavigation | Tracks student position on 9-rung execution ladder from Assessment through Acceptance and guides progression | 20,396 bytes | None |
| **TYPE-050** | OutcomeEngineering | Translates GamePlan into Outcomes (strategic deliverables) with priority levels and success metrics | 14,743 bytes | None |
| **TYPE-061** | MultiAgentDelegation | Routes queries to specialist agents and synthesizes responses into unified execution summary | 17,719 bytes | TYPE-063, TYPE-053, TYPE-049, TYPE-050, TYPE-051, TYPE-052 |
| **TYPE-063** | ProgressVelocity | Track completion velocity and momentum to identify acceleration/deceleration patterns and adjust tempo | 18,587 bytes | TYPE-052, TYPE-053 |
| **TYPE-084** | ModeSwitchingEngine | Detect when discovery mode is failing and switch to prescriptive mode with direct recommendations | 10,007 bytes | None |

**UNIVERSAL Types Total:** 15 types, **254,681 bytes** (~249 KB)

---

### 1.2 DOMAIN_SPECIFIC Types (29 types)

**Definition:** Intelligence types tied to specific agent domains and specialized workflows.

#### 1.2.1 GamePlanAgent (6 types)

| Type ID | Name | Purpose | File Size | Dependencies |
|---------|------|---------|-----------|--------------|
| **TYPE-001** | GamePlanSynthesis | Synthesize assessment data → personalized 2-year college admissions roadmap using Target Profile Synthesis + Multi-Path Convergence | 19,918 bytes | None |
| **TYPE-002** | WeakSpotPrioritization | Identify and sequence gap-closing actions based on Rubric Gap Analysis + P0/P1/P2 Prioritization | 18,575 bytes | None |
| **TYPE-003** | TimelineArchitecture | Map Jenny's validated 93-week roadmap structure to student context using 93-Week Framework + Quarterly Decomposition | 18,973 bytes | None |
| **TYPE-004** | MultiPathConvergence | Handle undecided students with multiple potential paths through Parallel Planning + Convergence Milestone Technique | 23,086 bytes | None |
| **TYPE-006** | QuarterlyAdaptation | Respond to student progress and setbacks with dynamic replanning using Milestone Achievement/Miss Tactics + Context Change Pivot | 17,500 bytes | None |
| **TYPE-007** | TimeMathematician | Calculate realistic hour allocations across all student commitments using 168-Hour Weekly Framework + ROI-per-hour optimization | 27,163 bytes | None |

**Subtotal:** 6 types, **125,215 bytes** (~122 KB)

#### 1.2.2 ExtracurricularsAgent (5 types)

| Type ID | Name | Purpose | File Size | Dependencies |
|---------|------|---------|-----------|--------------|
| **TYPE-013** | ECPortfolioOptimization | Execute 10-slot Common App strategy for extracurricular portfolio construction using Tier Classification + Portfolio Operating Cadence | 31,049 bytes | None |
| **TYPE-014** | NarrativeSynthesis | Unify scattered activities under a single coherent identity using Web Metaphor + Identity Fusion Framework + Cookie-Cutter Detection | 31,631 bytes | None |
| **TYPE-015** | ImpactEngineering | Escalate evidence ladder for extracurricular activities from M0 (Built) through M4 (Media) using Evidence Ladder + Metric Hierarchy | 24,982 bytes | None |
| **TYPE-016** | TimeMathematics | Validate realistic hour claims using 168-Hour Weekly Architecture to ensure activities fit within actual weekly availability | 17,624 bytes | None |
| **TYPE-019** | FormalizationLadder | Progress activities through formalization stages from informal projects to official organizations with structured governance | 24,553 bytes | None |

**Subtotal:** 5 types, **129,839 bytes** (~127 KB)

#### 1.2.3 AwardsAgent (5 types)

| Type ID | Name | Purpose | File Size | Dependencies |
|---------|------|---------|-----------|--------------|
| **TYPE-022** | AwardStrategyOrchestration | Multi-month campaign planning for high-value T1 national awards with coordination and timing optimization | 11,084 bytes | None |
| **TYPE-024** | AwardTierClassification | Objective classification system for award quality/prestige based on scope, competitiveness, and recognition value | 14,590 bytes | None |
| **TYPE-025** | ContentRecyclingMatrix | Maximize ROI per hour of writing by recycling core narratives and essays across multiple award applications | 13,645 bytes | None |
| **TYPE-026** | SeventyTwentyTenRule | Risk-balanced award portfolio strategy (70% reach, 20% target, 10% moonshot) to prevent demoralization while pursuing prestige | 16,321 bytes | None |
| **TYPE-023** | *[Referenced but not in metadata]* | Unknown - referenced by TYPE-031 | N/A | N/A |
| **TYPE-027** | *[Referenced but not in metadata]* | Unknown - used by AwardsAgent | N/A | N/A |

**Subtotal:** 5 types (3 documented), **55,640 bytes** (~54 KB)

#### 1.2.4 ExecutionAgent (12 types)

| Type ID | Name | Purpose | File Size | Dependencies |
|---------|------|---------|-----------|--------------|
| **TYPE-051** | TaskDecomposition | Break outcomes into 3-level execution hierarchy (Outcome → ExecutionItem → Task) for weekly sprint planning | 20,938 bytes | None |
| **TYPE-052** | PortfolioOperatingCadence | Enforce Monday→Sunday weekly operating rhythm for consistent execution across portfolio activities | 18,101 bytes | TYPE-051, TYPE-049, TYPE-063, TYPE-056, TYPE-055 |
| **TYPE-053** | TimeArchitecture | Map 168-Hour Weekly Framework to student schedule with fixed/discretionary hour allocation | 11,475 bytes | None |
| **TYPE-054** | MetricLadder | M0→M4 Milestone Tracking from ideation through external validation and media coverage | 18,037 bytes | None |
| **TYPE-055** | BlockingDetection | Detect 2-Cycle Stalls and trigger intervention when execution momentum slows | 17,902 bytes | None |
| **TYPE-056** | LoREngineering | 4-Touch Recommendation Letter Sequencing from initial selection through final submission | 19,123 bytes | None |
| **TYPE-057** | ProofEngineering | Proofpack Assembly implementing 'Proof Before Pitch' principle with evidence artifacts | 24,943 bytes | None |
| **TYPE-058** | ApplicationMasteryRail | 5-Lane Throughput Model for parallel college application essay drafting and submission | 24,890 bytes | None |
| **TYPE-059** | NarrativeHarmonization | Thread Weave - Ensure consistent narrative themes across essays, applications, and interviews | 17,710 bytes | None |
| **TYPE-060** | SeasonalEnergyAllocation | Balance Exploration→Exploitation Ratio adjusting based on phase and student progress | 16,286 bytes | None |
| **TYPE-062** | QualitativeTransformation | Internal Growth Measurement beyond external metrics using transformation narratives | 21,331 bytes | None |
| **TYPE-020** | *[Referenced but not in metadata]* | Unknown - used across multiple agents | N/A | N/A |

**Subtotal:** 12 types (11 documented), **210,736 bytes** (~206 KB)

#### 1.2.5 Multi-Domain Types (1 type)

| Type ID | Name | Purpose | File Size | Domain |
|---------|------|---------|-----------|--------|
| **TYPE-017** | TaskMultiplication | Maximize ROI of every activity by ensuring each task serves 5+ strategic purposes simultaneously | 11,036 bytes | Awards/ECs/Execution |

**Subtotal:** 1 type, **11,036 bytes** (~11 KB)

**DOMAIN_SPECIFIC Types Total:** 29 types, **532,466 bytes** (~520 KB)

---

## 2. Cross-Reference Matrix

### 2.1 Agent → Intelligence Type Usage

| Agent | Intelligence Types Used | Type Count | Agent Size | Avg Type Size |
|-------|-------------------------|------------|------------|---------------|
| **AssessmentAgent** | TYPE-080, TYPE-081, TYPE-082, TYPE-083, TYPE-085, TYPE-086 | 6 | 127,806 bytes | 18,518 bytes |
| **GamePlanAgent** | TYPE-001, TYPE-002, TYPE-003, TYPE-004, TYPE-006, TYPE-007, TYPE-085, TYPE-086, TYPE-020 | 9 | 38,673 bytes | 13,908 bytes |
| **ExecutionAgent** | TYPE-049, TYPE-050, TYPE-051, TYPE-052, TYPE-053, TYPE-054, TYPE-055, TYPE-056, TYPE-057, TYPE-058, TYPE-059, TYPE-060, TYPE-061, TYPE-062, TYPE-063, TYPE-020 | 16 | 33,430 bytes | 13,195 bytes |
| **ExtracurricularsAgent** | TYPE-013, TYPE-014, TYPE-015, TYPE-016, TYPE-017, TYPE-019, TYPE-020 | 7 | 32,806 bytes | 25,968 bytes |
| **AwardsAgent** | TYPE-017, TYPE-022, TYPE-023, TYPE-024, TYPE-025, TYPE-026, TYPE-027, TYPE-020 | 8 | 11,087 bytes | 13,928 bytes |
| **ScholarshipsAgent** | TYPE-031, TYPE-032, TYPE-033, TYPE-020 | 4 | 14,158 bytes | 18,164 bytes |
| **SummerProgramsAgent** | TYPE-028, TYPE-029, TYPE-030, TYPE-020 | 4 | 16,005 bytes | 12,382 bytes |

### 2.2 Intelligence Type → Agent Reverse Mapping

#### Hub Types (Used by Multiple Agents)

| Type ID | Name | Used By Agents | Usage Count | Category |
|---------|------|----------------|-------------|----------|
| **TYPE-020** | *[Unknown - not in metadata]* | GamePlanAgent, ExecutionAgent, ExtracurricularsAgent, AwardsAgent, ScholarshipsAgent, SummerProgramsAgent | 6 agents | **CRITICAL HUB** |
| **TYPE-085** | RubricScoringEngine | AssessmentAgent, GamePlanAgent | 2 agents | UNIVERSAL |
| **TYPE-086** | GapPriorityAnalyzer | AssessmentAgent, GamePlanAgent | 2 agents | UNIVERSAL |
| **TYPE-017** | TaskMultiplication | ExtracurricularsAgent, AwardsAgent | 2 agents | DOMAIN_SPECIFIC |

#### Single-Agent Types (Agent-Specific)

**AssessmentAgent-Only (4 types):**
- TYPE-080 (FourPhaseAssessmentFlow)
- TYPE-081 (IvyScoreCalculation)
- TYPE-082 (GapAnalysisEngine)
- TYPE-083 (PotentialIndicatorExtraction)

**GamePlanAgent-Only (6 types):**
- TYPE-001 (GamePlanSynthesis)
- TYPE-002 (WeakSpotPrioritization)
- TYPE-003 (TimelineArchitecture)
- TYPE-004 (MultiPathConvergence)
- TYPE-006 (QuarterlyAdaptation)
- TYPE-007 (TimeMathematician)

**ExecutionAgent-Only (11 types):**
- TYPE-049 (ExecutionLadderNavigation)
- TYPE-050 (OutcomeEngineering)
- TYPE-051 (TaskDecomposition)
- TYPE-052 (PortfolioOperatingCadence)
- TYPE-053 (TimeArchitecture)
- TYPE-054 (MetricLadder)
- TYPE-055 (BlockingDetection)
- TYPE-056 (LoREngineering)
- TYPE-057 (ProofEngineering)
- TYPE-058 (ApplicationMasteryRail)
- TYPE-059 (NarrativeHarmonization)
- TYPE-060 (SeasonalEnergyAllocation)
- TYPE-061 (MultiAgentDelegation)
- TYPE-062 (QualitativeTransformation)
- TYPE-063 (ProgressVelocity)

**ExtracurricularsAgent-Only (5 types):**
- TYPE-013 (ECPortfolioOptimization)
- TYPE-014 (NarrativeSynthesis)
- TYPE-015 (ImpactEngineering)
- TYPE-016 (TimeMathematics)
- TYPE-019 (FormalizationLadder)

**AwardsAgent-Only (6 types):**
- TYPE-022 (AwardStrategyOrchestration)
- TYPE-023 *[Missing from metadata]*
- TYPE-024 (AwardTierClassification)
- TYPE-025 (ContentRecyclingMatrix)
- TYPE-026 (SeventyTwentyTenRule)
- TYPE-027 *[Missing from metadata]*

**ScholarshipsAgent-Only (3 types):**
- TYPE-031 (ScholarshipSelectionMatrix)
- TYPE-032 (ApplicationTimelineStrategy)
- TYPE-033 (FinancialAidIntelligence)

**SummerProgramsAgent-Only (4 types):**
- TYPE-028 (ProgramSelectionMatrix)
- TYPE-029 (ProgramApplicationStrategy)
- TYPE-030 (CostBenefitIntelligence)
- TYPE-031 (ProgramCompetitionCascade)

---

## 3. Coverage Analysis

### 3.1 Intelligence Type Distribution

| Category | Type Count | Total Size (bytes) | Total Size (KB) | Avg Size (bytes) |
|----------|------------|-------------------|----------------|------------------|
| **UNIVERSAL** | 15 | 254,681 | 249 KB | 16,979 |
| **DOMAIN_SPECIFIC** | 29 | 532,466 | 520 KB | 18,361 |
| **TOTAL** | **44** | **787,147** | **769 KB** | **17,889** |

### 3.2 Agent Intelligence Density

| Agent | Type Count | Agent Size (bytes) | Types-to-Code Ratio | Intelligence Density |
|-------|------------|-------------------|---------------------|---------------------|
| ExecutionAgent | 16 | 33,430 | 1 type per 2,089 bytes | **Highest** |
| AwardsAgent | 8 | 11,087 | 1 type per 1,386 bytes | **Highest** |
| GamePlanAgent | 9 | 38,673 | 1 type per 4,297 bytes | High |
| ExtracurricularsAgent | 7 | 32,806 | 1 type per 4,687 bytes | High |
| AssessmentAgent | 6 | 127,806 | 1 type per 21,301 bytes | Medium |
| ScholarshipsAgent | 4 | 14,158 | 1 type per 3,540 bytes | High |
| SummerProgramsAgent | 4 | 16,005 | 1 type per 4,001 bytes | High |

**Interpretation:**
- **ExecutionAgent** and **AwardsAgent** have the highest intelligence density (most types per byte of code)
- **AssessmentAgent** has the lowest density but largest codebase (127KB) - contains significant EQ/conversation logic beyond intelligence types
- **GamePlanAgent** acts as orchestrator, delegating to specialists

### 3.3 Complexity Metrics

#### By File Size (Largest Intelligence Types)

| Rank | Type ID | Name | Size (bytes) | Domain |
|------|---------|------|--------------|--------|
| 1 | TYPE-014 | NarrativeSynthesis | 31,631 | ExtracurricularsAgent |
| 2 | TYPE-013 | ECPortfolioOptimization | 31,049 | ExtracurricularsAgent |
| 3 | TYPE-007 | TimeMathematician | 27,163 | GamePlanAgent |
| 4 | TYPE-085 | RubricScoringEngine | 25,125 | UNIVERSAL |
| 5 | TYPE-015 | ImpactEngineering | 24,982 | ExtracurricularsAgent |
| 6 | TYPE-057 | ProofEngineering | 24,943 | ExecutionAgent |
| 7 | TYPE-058 | ApplicationMasteryRail | 24,890 | ExecutionAgent |
| 8 | TYPE-080 | FourPhaseAssessmentFlow | 24,861 | UNIVERSAL |
| 9 | TYPE-019 | FormalizationLadder | 24,553 | ExtracurricularsAgent |
| 10 | TYPE-004 | MultiPathConvergence | 23,086 | GamePlanAgent |

**Average size of top 10:** 26,228 bytes (~25.6 KB)

#### By Dependency Complexity (Most Dependencies)

| Type ID | Name | Dependency Count | Dependencies | Category |
|---------|------|------------------|--------------|----------|
| **TYPE-061** | MultiAgentDelegation | 6 | TYPE-063, TYPE-053, TYPE-049, TYPE-050, TYPE-051, TYPE-052 | UNIVERSAL |
| **TYPE-052** | PortfolioOperatingCadence | 5 | TYPE-051, TYPE-049, TYPE-063, TYPE-056, TYPE-055 | ExecutionAgent |
| **TYPE-033** | FinancialAidIntelligence | 2 | TYPE-030, TYPE-031 | UNIVERSAL |
| **TYPE-063** | ProgressVelocity | 2 | TYPE-052, TYPE-053 | UNIVERSAL |
| **TYPE-032** | ApplicationTimelineStrategy | 2 | TYPE-029, TYPE-031 | UNIVERSAL |
| **TYPE-086** | GapPriorityAnalyzer | 1 | TYPE-085 | UNIVERSAL |
| **TYPE-031** | ScholarshipSelectionMatrix | 1 | TYPE-023 | UNIVERSAL |

**Note:** 37 out of 44 types (84%) have **zero dependencies** - highly modular architecture.

### 3.4 Missing Intelligence Types

**Types Referenced But Not in Metadata:**

| Type ID | Referenced By | Usage Context |
|---------|---------------|---------------|
| **TYPE-020** | All agents except AssessmentAgent | **CRITICAL MISSING TYPE** - Used by 6 agents |
| **TYPE-023** | TYPE-031 (ScholarshipSelectionMatrix) | Dependency for scholarship scoring |
| **TYPE-027** | AwardsAgent | Unknown - awards domain |

**Impact:** 3 missing types represent ~7% of total type space. TYPE-020 is critical hub type.

---

## 4. Migration Priority Tiers

### TIER 1 (CRITICAL): Core Hub Types + Multi-Agent Dependencies
**Priority:** Migrate first - blocking dependencies for multiple agents
**Risk:** HIGH - delays cascade across all agents
**Estimated Complexity:** High

| Type ID | Name | Reason | Used By | Size | Dependencies |
|---------|------|--------|---------|------|--------------|
| **TYPE-020** | *[Unknown]* | **CRITICAL HUB** - Used by 6 agents | GamePlan, Execution, ECs, Awards, Scholarships, SummerPrograms | N/A | Unknown |
| **TYPE-085** | RubricScoringEngine | Assessment→GamePlan handover | AssessmentAgent, GamePlanAgent | 25,125 | None |
| **TYPE-086** | GapPriorityAnalyzer | Assessment→GamePlan handover | AssessmentAgent, GamePlanAgent | 21,345 | TYPE-085 |
| **TYPE-061** | MultiAgentDelegation | Orchestrates agent interactions | ExecutionAgent | 17,719 | 6 types |
| **TYPE-049** | ExecutionLadderNavigation | Core execution tracking | ExecutionAgent | 20,396 | None |
| **TYPE-050** | OutcomeEngineering | Core execution planning | ExecutionAgent | 14,743 | None |
| **TYPE-063** | ProgressVelocity | Velocity tracking hub | ExecutionAgent (via TYPE-061) | 18,587 | TYPE-052, TYPE-053 |

**Subtotal:** 7 types, **117,915 bytes** (~115 KB)

---

### TIER 2 (HIGH): Assessment + GamePlan Foundation
**Priority:** Early migration - foundational for student journey
**Risk:** MEDIUM-HIGH - blocks initial student onboarding
**Estimated Complexity:** High (large files, complex logic)

#### Assessment Types (4 types)

| Type ID | Name | Size | Dependencies | Migration Notes |
|---------|------|------|--------------|-----------------|
| TYPE-080 | FourPhaseAssessmentFlow | 24,861 | None | 4-phase conversation flow |
| TYPE-081 | IvyScoreCalculation | 21,037 | None | 9-dimension scoring |
| TYPE-082 | GapAnalysisEngine | 9,031 | None | Gap detection |
| TYPE-083 | PotentialIndicatorExtraction | 9,809 | None | Strengths extraction |

**Subtotal:** 4 types, **64,738 bytes**

#### GamePlan Types (6 types)

| Type ID | Name | Size | Dependencies | Migration Notes |
|---------|------|------|--------------|-----------------|
| TYPE-001 | GamePlanSynthesis | 19,918 | None | Core roadmap generation |
| TYPE-002 | WeakSpotPrioritization | 18,575 | None | Gap prioritization |
| TYPE-003 | TimelineArchitecture | 18,973 | None | 93-week framework |
| TYPE-004 | MultiPathConvergence | 23,086 | None | Undecided student handling |
| TYPE-006 | QuarterlyAdaptation | 17,500 | None | Dynamic replanning |
| TYPE-007 | TimeMathematician | 27,163 | None | 168-hour framework |

**Subtotal:** 6 types, **125,215 bytes**

**TIER 2 Total:** 10 types, **189,953 bytes** (~185 KB)

---

### TIER 3 (MEDIUM): Execution + Specialist Agents
**Priority:** Mid-migration - weekly operations
**Risk:** MEDIUM - delays execution features
**Estimated Complexity:** Medium-High

#### Execution Types (11 types)

| Type ID | Name | Size | Dependencies | Migration Notes |
|---------|------|------|--------------|-----------------|
| TYPE-051 | TaskDecomposition | 20,938 | None | 3-level task hierarchy |
| TYPE-052 | PortfolioOperatingCadence | 18,101 | 5 types | Weekly rhythm - complex deps |
| TYPE-053 | TimeArchitecture | 11,475 | None | 168-hour mapping |
| TYPE-054 | MetricLadder | 18,037 | None | M0→M4 tracking |
| TYPE-055 | BlockingDetection | 17,902 | None | Stall detection |
| TYPE-056 | LoREngineering | 19,123 | None | 4-touch LoR sequence |
| TYPE-057 | ProofEngineering | 24,943 | None | Proofpack assembly |
| TYPE-058 | ApplicationMasteryRail | 24,890 | None | 5-lane throughput |
| TYPE-059 | NarrativeHarmonization | 17,710 | None | Thread weave |
| TYPE-060 | SeasonalEnergyAllocation | 16,286 | None | Explore/exploit balance |
| TYPE-062 | QualitativeTransformation | 21,331 | None | Growth measurement |

**Subtotal:** 11 types, **210,736 bytes**

#### Extracurriculars Types (5 types)

| Type ID | Name | Size | Dependencies | Migration Notes |
|---------|------|------|--------------|-----------------|
| TYPE-013 | ECPortfolioOptimization | 31,049 | None | 10-slot strategy |
| TYPE-014 | NarrativeSynthesis | 31,631 | None | Identity fusion - LARGEST TYPE |
| TYPE-015 | ImpactEngineering | 24,982 | None | M0→M4 evidence ladder |
| TYPE-016 | TimeMathematics | 17,624 | None | Hour validation |
| TYPE-019 | FormalizationLadder | 24,553 | None | Org formalization stages |

**Subtotal:** 5 types, **129,839 bytes**

#### Awards Types (5 types)

| Type ID | Name | Size | Dependencies | Migration Notes |
|---------|------|------|--------------|-----------------|
| TYPE-022 | AwardStrategyOrchestration | 11,084 | None | Multi-month campaigns |
| TYPE-024 | AwardTierClassification | 14,590 | None | T1-T4 classification |
| TYPE-025 | ContentRecyclingMatrix | 13,645 | None | Essay reuse strategy |
| TYPE-026 | SeventyTwentyTenRule | 16,321 | None | 70/20/10 portfolio rule |
| TYPE-017 | TaskMultiplication | 11,036 | None | 5X ROI formula |

**Subtotal:** 5 types, **66,676 bytes**

**TIER 3 Total:** 21 types, **407,251 bytes** (~398 KB)

---

### TIER 4 (LOW): Scholarships + Programs + Utility Types
**Priority:** Late migration - optional enhancements
**Risk:** LOW - standalone features
**Estimated Complexity:** Low-Medium

#### Scholarships Types (3 types)

| Type ID | Name | Size | Dependencies | Migration Notes |
|---------|------|------|--------------|-----------------|
| TYPE-031 | ScholarshipSelectionMatrix | 20,751 | TYPE-023 | 4D scoring matrix |
| TYPE-032 | ApplicationTimelineStrategy | 15,573 | TYPE-029, TYPE-031 | Timeline batching |
| TYPE-033 | FinancialAidIntelligence | 18,163 | TYPE-030, TYPE-031 | Financial aid planning |

**Subtotal:** 3 types, **54,487 bytes**

#### Summer Programs Types (4 types)

| Type ID | Name | Size | Dependencies | Migration Notes |
|---------|------|------|--------------|-----------------|
| TYPE-028 | ProgramSelectionMatrix | 13,122 | None | Multi-D scoring |
| TYPE-029 | ProgramApplicationStrategy | 13,454 | None | Reach/match/safety |
| TYPE-030 | CostBenefitIntelligence | 9,571 | None | ROI analysis |
| TYPE-031 | ProgramCompetitionCascade | 21,312 | None | Multi-submission strategy |

**Subtotal:** 4 types, **57,459 bytes**

#### Utility Types (1 type)

| Type ID | Name | Size | Dependencies | Migration Notes |
|---------|------|------|--------------|-----------------|
| TYPE-084 | ModeSwitchingEngine | 10,007 | None | Discovery→Prescriptive mode switch |

**Subtotal:** 1 type, **10,007 bytes**

**TIER 4 Total:** 8 types, **121,953 bytes** (~119 KB)

---

### Migration Priority Summary

| Tier | Focus | Type Count | Total Size | Complexity | Risk | Dependencies |
|------|-------|------------|------------|------------|------|--------------|
| **TIER 1** | Hub types + multi-agent orchestration | 7 | 115 KB | High | HIGH | Complex |
| **TIER 2** | Assessment + GamePlan foundation | 10 | 185 KB | High | MEDIUM-HIGH | Low |
| **TIER 3** | Execution + specialist agents | 21 | 398 KB | Medium-High | MEDIUM | Medium |
| **TIER 4** | Scholarships + programs + utilities | 8 | 119 KB | Low-Medium | LOW | Low |
| **TOTAL** | All intelligence types | **46** | **817 KB** | - | - | - |

**Note:** Total is 46 types (44 documented + 2 missing TYPE-020/TYPE-023/TYPE-027)

---

## 5. Dependency Graph

### 5.1 Direct Dependencies

```
TYPE-061 (MultiAgentDelegation)
├── TYPE-063 (ProgressVelocity)
│   ├── TYPE-052 (PortfolioOperatingCadence)
│   │   ├── TYPE-051 (TaskDecomposition)
│   │   ├── TYPE-049 (ExecutionLadderNavigation)
│   │   ├── TYPE-063 (ProgressVelocity) [CIRCULAR]
│   │   ├── TYPE-056 (LoREngineering)
│   │   └── TYPE-055 (BlockingDetection)
│   └── TYPE-053 (TimeArchitecture)
├── TYPE-053 (TimeArchitecture)
├── TYPE-049 (ExecutionLadderNavigation)
├── TYPE-050 (OutcomeEngineering)
├── TYPE-051 (TaskDecomposition)
└── TYPE-052 (PortfolioOperatingCadence) [See above]

TYPE-086 (GapPriorityAnalyzer)
└── TYPE-085 (RubricScoringEngine)

TYPE-033 (FinancialAidIntelligence)
├── TYPE-030 (CostBenefitIntelligence)
└── TYPE-031 (ScholarshipSelectionMatrix)
    └── TYPE-023 [MISSING FROM METADATA]

TYPE-032 (ApplicationTimelineStrategy)
├── TYPE-029 (ProgramApplicationStrategy)
└── TYPE-031 (ScholarshipSelectionMatrix)
    └── TYPE-023 [MISSING FROM METADATA]
```

### 5.2 Circular Dependencies

**⚠️ DETECTED CIRCULAR DEPENDENCY:**

```
TYPE-052 (PortfolioOperatingCadence)
└── TYPE-063 (ProgressVelocity)
    └── TYPE-052 (PortfolioOperatingCadence) [CIRCULAR]
```

**Impact:** Migration must handle this circular reference carefully. Both types must be migrated together.

### 5.3 Dependency Chains (Longest Paths)

**Longest Dependency Chain (4 levels):**

```
TYPE-061 → TYPE-052 → TYPE-063 → TYPE-052 (circular)
```

**Critical Path (3 levels):**

```
TYPE-032 → TYPE-031 → TYPE-023 [MISSING]
TYPE-033 → TYPE-031 → TYPE-023 [MISSING]
```

### 5.4 Independent Types (No Dependencies)

**37 types with zero dependencies** (84% of codebase):

- Assessment: TYPE-080, TYPE-081, TYPE-082, TYPE-083, TYPE-085
- GamePlan: TYPE-001, TYPE-002, TYPE-003, TYPE-004, TYPE-006, TYPE-007
- Execution: TYPE-049, TYPE-050, TYPE-051, TYPE-053, TYPE-054, TYPE-055, TYPE-056, TYPE-057, TYPE-058, TYPE-059, TYPE-060, TYPE-062
- Extracurriculars: TYPE-013, TYPE-014, TYPE-015, TYPE-016, TYPE-019
- Awards: TYPE-017, TYPE-022, TYPE-024, TYPE-025, TYPE-026
- Programs: TYPE-028, TYPE-029, TYPE-030, TYPE-031 (ProgramCompetitionCascade)
- Utilities: TYPE-084

**Migration Advantage:** These types can be migrated in any order without blocking issues.

---

## 6. Quick Reference Index

### 6.1 By Type ID (Alphabetical)

| Type ID | Name | Category | Agent(s) | Size | Tier |
|---------|------|----------|----------|------|------|
| TYPE-001 | GamePlanSynthesis | DOMAIN_SPECIFIC | GamePlan | 19,918 | 2 |
| TYPE-002 | WeakSpotPrioritization | DOMAIN_SPECIFIC | GamePlan | 18,575 | 2 |
| TYPE-003 | TimelineArchitecture | DOMAIN_SPECIFIC | GamePlan | 18,973 | 2 |
| TYPE-004 | MultiPathConvergence | DOMAIN_SPECIFIC | GamePlan | 23,086 | 2 |
| TYPE-006 | QuarterlyAdaptation | DOMAIN_SPECIFIC | GamePlan | 17,500 | 2 |
| TYPE-007 | TimeMathematician | DOMAIN_SPECIFIC | GamePlan | 27,163 | 2 |
| TYPE-013 | ECPortfolioOptimization | DOMAIN_SPECIFIC | Extracurriculars | 31,049 | 3 |
| TYPE-014 | NarrativeSynthesis | DOMAIN_SPECIFIC | Extracurriculars | 31,631 | 3 |
| TYPE-015 | ImpactEngineering | DOMAIN_SPECIFIC | Extracurriculars | 24,982 | 3 |
| TYPE-016 | TimeMathematics | DOMAIN_SPECIFIC | Extracurriculars | 17,624 | 3 |
| TYPE-017 | TaskMultiplication | DOMAIN_SPECIFIC | Awards, ECs | 11,036 | 3 |
| TYPE-019 | FormalizationLadder | DOMAIN_SPECIFIC | Extracurriculars | 24,553 | 3 |
| TYPE-020 | *[MISSING]* | *Unknown* | 6 agents | N/A | 1 |
| TYPE-022 | AwardStrategyOrchestration | DOMAIN_SPECIFIC | Awards | 11,084 | 3 |
| TYPE-023 | *[MISSING]* | *Unknown* | Awards (ref) | N/A | 1 |
| TYPE-024 | AwardTierClassification | DOMAIN_SPECIFIC | Awards | 14,590 | 3 |
| TYPE-025 | ContentRecyclingMatrix | DOMAIN_SPECIFIC | Awards | 13,645 | 3 |
| TYPE-026 | SeventyTwentyTenRule | DOMAIN_SPECIFIC | Awards | 16,321 | 3 |
| TYPE-027 | *[MISSING]* | *Unknown* | Awards | N/A | - |
| TYPE-028 | ProgramSelectionMatrix | UNIVERSAL | SummerPrograms | 13,122 | 4 |
| TYPE-029 | ProgramApplicationStrategy | UNIVERSAL | SummerPrograms | 13,454 | 4 |
| TYPE-030 | CostBenefitIntelligence | UNIVERSAL | SummerPrograms | 9,571 | 4 |
| TYPE-031 | ScholarshipSelectionMatrix | UNIVERSAL | Scholarships | 20,751 | 4 |
| TYPE-031 | ProgramCompetitionCascade | UNIVERSAL | SummerPrograms | 21,312 | 4 |
| TYPE-032 | ApplicationTimelineStrategy | UNIVERSAL | Scholarships | 15,573 | 4 |
| TYPE-033 | FinancialAidIntelligence | UNIVERSAL | Scholarships | 18,163 | 4 |
| TYPE-049 | ExecutionLadderNavigation | UNIVERSAL | Execution | 20,396 | 1 |
| TYPE-050 | OutcomeEngineering | UNIVERSAL | Execution | 14,743 | 1 |
| TYPE-051 | TaskDecomposition | DOMAIN_SPECIFIC | Execution | 20,938 | 3 |
| TYPE-052 | PortfolioOperatingCadence | DOMAIN_SPECIFIC | Execution | 18,101 | 3 |
| TYPE-053 | TimeArchitecture | DOMAIN_SPECIFIC | Execution | 11,475 | 3 |
| TYPE-054 | MetricLadder | DOMAIN_SPECIFIC | Execution | 18,037 | 3 |
| TYPE-055 | BlockingDetection | DOMAIN_SPECIFIC | Execution | 17,902 | 3 |
| TYPE-056 | LoREngineering | DOMAIN_SPECIFIC | Execution | 19,123 | 3 |
| TYPE-057 | ProofEngineering | DOMAIN_SPECIFIC | Execution | 24,943 | 3 |
| TYPE-058 | ApplicationMasteryRail | DOMAIN_SPECIFIC | Execution | 24,890 | 3 |
| TYPE-059 | NarrativeHarmonization | DOMAIN_SPECIFIC | Execution | 17,710 | 3 |
| TYPE-060 | SeasonalEnergyAllocation | DOMAIN_SPECIFIC | Execution | 16,286 | 3 |
| TYPE-061 | MultiAgentDelegation | UNIVERSAL | Execution | 17,719 | 1 |
| TYPE-062 | QualitativeTransformation | DOMAIN_SPECIFIC | Execution | 21,331 | 3 |
| TYPE-063 | ProgressVelocity | UNIVERSAL | Execution | 18,587 | 1 |
| TYPE-080 | FourPhaseAssessmentFlow | UNIVERSAL | Assessment | 24,861 | 2 |
| TYPE-081 | IvyScoreCalculation | UNIVERSAL | Assessment | 21,037 | 2 |
| TYPE-082 | GapAnalysisEngine | UNIVERSAL | Assessment | 9,031 | 2 |
| TYPE-083 | PotentialIndicatorExtraction | UNIVERSAL | Assessment | 9,809 | 2 |
| TYPE-084 | ModeSwitchingEngine | UNIVERSAL | Assessment | 10,007 | 4 |
| TYPE-085 | RubricScoringEngine | UNIVERSAL | Assessment, GamePlan | 25,125 | 1 |
| TYPE-086 | GapPriorityAnalyzer | UNIVERSAL | Assessment, GamePlan | 21,345 | 1 |

### 6.2 By Agent Domain

**AssessmentAgent (6 types):**
TYPE-080, TYPE-081, TYPE-082, TYPE-083, TYPE-085, TYPE-086

**GamePlanAgent (9 types):**
TYPE-001, TYPE-002, TYPE-003, TYPE-004, TYPE-006, TYPE-007, TYPE-020, TYPE-085, TYPE-086

**ExecutionAgent (16 types):**
TYPE-020, TYPE-049, TYPE-050, TYPE-051, TYPE-052, TYPE-053, TYPE-054, TYPE-055, TYPE-056, TYPE-057, TYPE-058, TYPE-059, TYPE-060, TYPE-061, TYPE-062, TYPE-063

**ExtracurricularsAgent (7 types):**
TYPE-013, TYPE-014, TYPE-015, TYPE-016, TYPE-017, TYPE-019, TYPE-020

**AwardsAgent (8 types):**
TYPE-017, TYPE-020, TYPE-022, TYPE-023, TYPE-024, TYPE-025, TYPE-026, TYPE-027

**ScholarshipsAgent (4 types):**
TYPE-020, TYPE-031, TYPE-032, TYPE-033

**SummerProgramsAgent (4 types):**
TYPE-020, TYPE-028, TYPE-029, TYPE-030, TYPE-031

### 6.3 By Size (Largest First)

1. TYPE-014 (NarrativeSynthesis) - 31,631 bytes
2. TYPE-013 (ECPortfolioOptimization) - 31,049 bytes
3. TYPE-007 (TimeMathematician) - 27,163 bytes
4. TYPE-085 (RubricScoringEngine) - 25,125 bytes
5. TYPE-015 (ImpactEngineering) - 24,982 bytes
6. TYPE-057 (ProofEngineering) - 24,943 bytes
7. TYPE-058 (ApplicationMasteryRail) - 24,890 bytes
8. TYPE-080 (FourPhaseAssessmentFlow) - 24,861 bytes
9. TYPE-019 (FormalizationLadder) - 24,553 bytes
10. TYPE-004 (MultiPathConvergence) - 23,086 bytes

### 6.4 By Migration Tier

**TIER 1 (7 types):** TYPE-020, TYPE-049, TYPE-050, TYPE-061, TYPE-063, TYPE-085, TYPE-086
**TIER 2 (10 types):** TYPE-001, TYPE-002, TYPE-003, TYPE-004, TYPE-006, TYPE-007, TYPE-080, TYPE-081, TYPE-082, TYPE-083
**TIER 3 (21 types):** TYPE-013, TYPE-014, TYPE-015, TYPE-016, TYPE-017, TYPE-019, TYPE-022, TYPE-024, TYPE-025, TYPE-026, TYPE-051, TYPE-052, TYPE-053, TYPE-054, TYPE-055, TYPE-056, TYPE-057, TYPE-058, TYPE-059, TYPE-060, TYPE-062
**TIER 4 (8 types):** TYPE-028, TYPE-029, TYPE-030, TYPE-031 (both), TYPE-032, TYPE-033, TYPE-084

---

## 7. Critical Observations

### 7.1 Missing Intelligence Types

**⚠️ CRITICAL GAPS IDENTIFIED:**

1. **TYPE-020** - Used by 6 agents, completely missing from metadata
2. **TYPE-023** - Referenced by TYPE-031 (ScholarshipSelectionMatrix)
3. **TYPE-027** - Referenced by AwardsAgent

**Impact:** These missing types likely exist in codebase but were not extracted to metadata JSON. **Action required** before migration.

### 7.2 Duplicate TYPE-031

**⚠️ DUPLICATE TYPE ID:**

- TYPE-031 appears **twice** in metadata:
  1. ScholarshipSelectionMatrix (20,751 bytes)
  2. ProgramCompetitionCascade (21,312 bytes)

**Impact:** Renumbering required before migration. Recommend renumbering ProgramCompetitionCascade to TYPE-034.

### 7.3 Architecture Quality Insights

**Strengths:**
- ✅ **84% of types have zero dependencies** - highly modular
- ✅ **Clear category separation** (UNIVERSAL vs DOMAIN_SPECIFIC)
- ✅ **Agent specialization** - clear ownership boundaries
- ✅ **Reasonable file sizes** - average 17.9 KB per type

**Weaknesses:**
- ⚠️ **One circular dependency** (TYPE-052 ↔ TYPE-063)
- ⚠️ **Missing hub type TYPE-020** - critical for 6 agents
- ⚠️ **Duplicate TYPE-031** - numbering conflict
- ⚠️ **Large monolithic types** - 10 types >20KB (refactor candidates)

### 7.4 Migration Complexity Estimate

| Tier | Type Count | Est. Hours per Type | Total Hours | Notes |
|------|------------|---------------------|-------------|-------|
| TIER 1 | 7 | 8-12 hours | 56-84 hours | Complex dependencies, hub types |
| TIER 2 | 10 | 6-10 hours | 60-100 hours | Large files, foundational logic |
| TIER 3 | 21 | 4-8 hours | 84-168 hours | Moderate complexity, parallel work |
| TIER 4 | 8 | 2-4 hours | 16-32 hours | Standalone, minimal dependencies |
| **TOTAL** | **46** | - | **216-384 hours** | **27-48 dev days** |

**Assumptions:**
- 1 developer working full-time
- Includes testing, documentation, validation
- Assumes no major refactoring needed
- **Does NOT include fixing missing TYPE-020/023/027**

---

## 8. Recommended Migration Sequence

### Phase 1: Foundation (Weeks 1-2)
1. **Resolve missing types** (TYPE-020, TYPE-023, TYPE-027)
2. **Renumber TYPE-031 duplicate** (ProgramCompetitionCascade → TYPE-034)
3. **Migrate TIER 1** hub types (TYPE-085, TYPE-086, TYPE-049, TYPE-050, TYPE-063)
4. **Handle circular dependency** (TYPE-052 ↔ TYPE-063)

### Phase 2: Assessment + GamePlan (Weeks 3-4)
1. **Migrate TIER 2** Assessment types (TYPE-080, TYPE-081, TYPE-082, TYPE-083)
2. **Migrate TIER 2** GamePlan types (TYPE-001 through TYPE-007)
3. **Validate Assessment→GamePlan handover** (TYPE-085/086)

### Phase 3: Execution + Specialists (Weeks 5-7)
1. **Migrate TIER 3** Execution types (TYPE-051 through TYPE-062)
2. **Migrate TIER 3** Extracurriculars types (TYPE-013 through TYPE-019)
3. **Migrate TIER 3** Awards types (TYPE-022 through TYPE-026)
4. **Validate multi-agent delegation** (TYPE-061)

### Phase 4: Opportunities (Week 8)
1. **Migrate TIER 4** Scholarships types (TYPE-031, TYPE-032, TYPE-033)
2. **Migrate TIER 4** Summer Programs types (TYPE-028, TYPE-029, TYPE-030, TYPE-034)
3. **Migrate TIER 4** Utilities (TYPE-084)

### Phase 5: Integration Testing (Week 9)
1. End-to-end agent workflow testing
2. Cross-agent delegation validation
3. Performance benchmarking
4. Documentation updates

**Total Timeline: 9 weeks (45 business days)**

---

## Appendix A: File Path Reference

All intelligence type files located at:
```
/Users/snazir/ivylevel-platform-v10/services/agent-framework/src/intelligence/types/
```

Filename format: `TYPE-{ID}-{ClassName}.ts`

Example:
```
TYPE-001-GamePlanSynthesis.ts
TYPE-080-FourPhaseAssessmentFlow.ts
TYPE-085-RubricScoringEngine.ts
```

---

## Appendix B: Agent File Paths

| Agent | Version | File Path | Size |
|-------|---------|-----------|------|
| AssessmentAgent | v18/v29.8 | /services/agent-framework/src/agents/v18/AssessmentAgentV3ConversationalRealtime.ts | 127,806 bytes |
| GamePlanAgent | v18/v29.4 | /services/agent-framework/src/agents/v18/GamePlanAgentV3.ts | 38,673 bytes |
| ExecutionAgent | v18/v29.8 | /services/agent-framework/src/agents/v18/ExecutionAgent.ts | 33,430 bytes |
| ExtracurricularsAgent | v18/v29.7 | /services/agent-framework/src/agents/v18/ExtracurricularsAgentRefactored.ts | 32,806 bytes |
| AwardsAgent | v18/v18.1 | /services/agent-framework/src/agents/v18/AwardsAgentRefactored.ts | 11,087 bytes |
| ScholarshipsAgent | v18/v30.1 | /services/agent-framework/src/agents/v18/ScholarshipsAgent.ts | 14,158 bytes |
| SummerProgramsAgent | v18/v30.1 | /services/agent-framework/src/agents/v18/SummerProgramsAgentRefactored.ts | 16,005 bytes |

**Total Agent Codebase:** 273,965 bytes (~267 KB)
**Total Intelligence Types:** 787,147 bytes (~769 KB)
**Combined Total:** 1,061,112 bytes (~1.01 MB)

---

**End of Document**

---

## Document Metadata

- **Created:** 2025-11-12
- **Author:** Claude Code (Sonnet 4.5)
- **Source Files:** 2 JSON analysis files
- **Intelligence Types Documented:** 44 (41 complete, 3 missing)
- **Agents Analyzed:** 7
- **Total Codebase Size:** ~1 MB
- **Migration Estimate:** 27-48 dev days
- **Priority Tiers:** 4 (CRITICAL → LOW)
