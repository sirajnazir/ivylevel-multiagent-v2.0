# BUG REPORT #016 - ADDENDUM: v2.5 Intelligence Integration Plan

**Created:** 2025-11-16
**Parent Report:** BUG_REPORT_016_GAP_ANALYSIS_TYPE080_SOURCE_VS_PYTHON.md
**Status:** Future Work (Post TYPE-080 Fix)
**Scope:** Integration of 5 Remaining Intelligence Types into Assessment Agent v2.5

---

## EXECUTIVE SUMMARY

**Objective:** Integrate **TYPE-081 through TYPE-085** into Assessment Agent after TYPE-080 fix is validated

**Prerequisite:** ✅ TYPE-080 fix applied and tested (adaptive questions working correctly)

**Timeline:** v2.5 Release
- **Phase 1:** TYPE-080 fix + validation (v2.4.1)
- **Phase 2:** Add TYPE-081, TYPE-085 (scoring/rubric) (v2.5.0)
- **Phase 3:** Add TYPE-082, TYPE-083 (analysis/indicators) (v2.5.1)
- **Phase 4:** Add TYPE-084 (mode-switching) (v2.5.2)

**Integration Strategy:** **Orchestrated Sequential Execution** - Each intelligence type provides specific output that feeds into agent's multi-dimensional response generation

---

## THE 5 REMAINING INTELLIGENCE TYPES

### Overview Table

| Type ID | Name | Purpose | Triggers When | Output Type |
|---------|------|---------|---------------|-------------|
| **TYPE-081** | IvyScore Calculation | Calculate 9-dimension competitiveness score | Phase 1 complete (≥70% discovery data) | `response` + `insights` |
| **TYPE-082** | Gap Analysis Engine | Identify P0/P1/P2 gaps across 4 categories | IvyScore calculated | `insights` + `recommendations` |
| **TYPE-083** | Potential Indicator Extraction | Detect hidden strengths & untapped opportunities | Mid-assessment (≥25 facts) | `insights` + `recommendations` |
| **TYPE-084** | Mode-Switching Engine | Detect discovery failure, switch to prescriptive | ≥5 consecutive low-quality responses | `response` (confrontational) |
| **TYPE-085** | Rubric Scoring Engine | Calculate 5-dimension rubric scores | Phase 2 complete (narrative data) | `response` + `insights` |

---

## DETAILED INTEGRATION SPECIFICATIONS

### TYPE-081: IvyScore Calculation

#### Source Intelligence
**File:** `data/real-jenny-huda-migration-sources/01-INTELLIGENCE-TYPES/TYPE-081-IvyScoreCalculation.ts`

**Framework:** 9-Dimension Weighted Rubric (0-100 scale)

**Dimensions:**
1. **Academics** (weight: 1.5) - GPA, rigor, test scores
2. **Extracurriculars** (weight: 1.2) - Depth, leadership, impact
3. **Recognition** (weight: 1.3) - Awards, competitions, honors
4. **Leadership** (weight: 1.1) - Roles, influence, responsibility
5. **Community Service** (weight: 0.9) - Service hours, impact, consistency
6. **Personal Initiative** (weight: 1.0) - Self-directed projects, entrepreneurship
7. **Passion/Narrative** (weight: 1.4) - Story coherence, authenticity
8. **Recommendations** (weight: 0.8) - Teacher/counselor quality
9. **Essays** (weight: 1.3) - Writing quality, vulnerability, insight

**Output Structure:**
```typescript
interface IvyScoreCalculationResult {
  student_id: string;
  ivy_score: number; // 0-100 weighted score
  competitiveness_tier: 'Elite' | 'Strong' | 'Competitive' | 'Developing';
  dimension_scores: DimensionScore[];
  top_strengths: Array<{ dimension: string; score: number; rationale: string }>;
  critical_gaps: Array<{ dimension: string; score: number; gap: string }>;
  peer_comparison: {
    vs_ivy_admits: string; // "Above/At/Below average"
    vs_grade_level: string;
  };
  score_trajectory: {
    current: number;
    potential_max: number; // If all gaps filled
    growth_opportunity: number;
  };
  next_actions: string[];
}
```

#### Trigger Conditions
- **When:** Discovery phase ≥70% complete
- **Required Facts:**
  - `grade`, `high_school`, `gpa_unweighted`, `gpa_weighted`
  - `sat_score` or `act_score`
  - `ap_courses_taken`, `activities` (≥3)
  - `awards` (if any)

#### Integration Pattern

```python
# In assessment_agent_v2.py - generate_response()

# After TYPE-080 execution
type_080_result = await type_080_instance.execute(intel_input)

# Check if Discovery phase is ≥70% complete
discovery_completion = type_080_result.metadata['phase_statuses']['discovery']['completion']

if discovery_completion >= 70:
    # Execute TYPE-081: IvyScore Calculation
    type_081 = await self.registry.get_type("TYPE-081")
    type_081_instance = TYPE081_IvyScoreCalculation(type_081)
    type_081_result = await type_081_instance.execute(intel_input)

    # TYPE-081 returns complete IvyScore analysis
    ivy_score = type_081_result.metadata['ivy_score']  # e.g., 67
    tier = type_081_result.metadata['competitiveness_tier']  # e.g., "Competitive"
    top_strengths = type_081_result.metadata['top_strengths']  # e.g., ["Academics: 8.5", ...]
    critical_gaps = type_081_result.metadata['critical_gaps']  # e.g., ["Recognition: 2.1", ...]

    # Agent can now:
    # 1. Share IvyScore in response (if appropriate timing)
    # 2. Use insights to inform next questions
    # 3. Feed into TYPE-082 (Gap Analysis)
```

#### Response Integration Strategy

**Option A: Proactive IvyScore Reveal (Discovery → Narrative Transition)**
```python
if discovery_completion == 100 and self.current_phase == 1:
    # Transitioning from Discovery to Narrative phase
    # Use TYPE-081 insights to frame transition

    response = f"""
    Based on what you've shared, here's where you stand:

    **Your Current Profile Strength: {ivy_score}/100 ({tier})**

    Top Strengths:
    {format_strengths(top_strengths)}

    Critical Gaps:
    {format_gaps(critical_gaps)}

    {type_080_result.next_questions[0].question}  # First Narrative phase question
    """

    return await self._enhance_with_eq(response, state)
```

**Option B: On-Demand IvyScore (Student Asks)**
```python
# If student message contains: "where do I stand?", "how am I doing?", "what's my score?"
if self._detect_ivyscore_request(query.message) and ivy_score is not None:
    # Generate IvyScore summary response
    response = self._format_ivyscore_summary(type_081_result)
    return await self._enhance_with_eq(response, state)
```

**Recommendation:** Use **Option A** - Proactive reveal at phase transition creates natural coaching moment

---

### TYPE-082: Gap Analysis Engine

#### Source Intelligence
**File:** `data/real-jenny-huda-migration-sources/01-INTELLIGENCE-TYPES/TYPE-082-GapAnalysisEngine.ts`

**Framework:** 4-Category Gap Analysis (Academic, EC, Awards, Narrative)

**Output Structure:**
```typescript
interface GapAnalysisResult {
  student_id: string;
  total_gaps: number;
  p0_gaps: Gap[];  // Critical
  p1_gaps: Gap[];  // High priority
  p2_gaps: Gap[];  // Medium priority
  overall_gap_score: number; // 0-100 (lower = more gaps)
  quick_wins: Gap[]; // High impact, low effort
  long_term_gaps: Gap[]; // High impact, high effort
  next_actions: string[];
}

interface Gap {
  category: 'academic' | 'ec' | 'awards' | 'narrative';
  gap_title: string;
  current_state: string;
  target_state: string;
  gap_size: number; // 0-10
  priority: 'P0' | 'P1' | 'P2' | 'P3';
  closing_actions: string[];
  estimated_weeks: number;
  impact_on_ivyscore: number; // Points boost if closed
}
```

#### Trigger Conditions
- **When:** IvyScore calculated (TYPE-081 executed)
- **Required:** TYPE-081 results available

#### Integration Pattern

```python
# After TYPE-081 execution
if type_081_result is not None:
    # Execute TYPE-082: Gap Analysis
    type_082 = await self.registry.get_type("TYPE-082")
    type_082_instance = TYPE082_GapAnalysisEngine(type_082)

    # TYPE-082 needs TYPE-081 results as input
    intel_input_with_ivyscore = IntelligenceInput(
        student_id=query.student_id,
        message=query.message,
        facts=facts_dict,
        context={
            'ivy_score': type_081_result.metadata['ivy_score'],
            'dimension_scores': type_081_result.metadata['dimension_scores']
        }
    )

    type_082_result = await type_082_instance.execute(intel_input_with_ivyscore)

    # TYPE-082 returns gap analysis
    p0_gaps = type_082_result.metadata['p0_gaps']  # Critical gaps
    quick_wins = type_082_result.metadata['quick_wins']  # High ROI
    long_term_gaps = type_082_result.metadata['long_term_gaps']

    # Use gaps to inform response
    if len(p0_gaps) > 0:
        # Prioritize questions that address P0 gaps
        # Example: If P0 gap is "No leadership roles", TYPE-080 should ask about leadership
```

#### Response Integration Strategy

**Gap-Aware Question Selection:**
```python
# Enhance TYPE-080 adaptive question selection with gap awareness

def select_next_question_with_gaps(
    type_080_questions: List[AdaptiveQuestion],
    type_082_gaps: List[Gap]
) -> AdaptiveQuestion:
    """
    Select TYPE-080 question that addresses highest priority gap
    """

    # Map gaps to question categories
    gap_categories = {gap.category for gap in type_082_gaps if gap.priority in ['P0', 'P1']}

    # Prioritize questions that address gap categories
    for question in type_080_questions:
        if question.category.lower() in gap_categories:
            return question

    # Fallback: return highest priority TYPE-080 question
    return type_080_questions[0]
```

**Gap Summary Response (Phase Transition):**
```python
if self.current_phase == 2 and narrative_completion >= 70:
    # Transitioning from Narrative to Strategy phase
    # Use TYPE-082 to frame strategic priorities

    response = f"""
    Now that I understand your story, let's talk strategy.

    **Critical Gaps to Address (P0):**
    {format_p0_gaps(p0_gaps)}

    **Quick Wins (High Impact, Low Effort):**
    {format_quick_wins(quick_wins)}

    {type_080_result.next_questions[0].question}  # First Strategy phase question
    """

    return await self._enhance_with_eq(response, state)
```

---

### TYPE-083: Potential Indicator Extraction

#### Source Intelligence
**File:** `data/real-jenny-huda-migration-sources/01-INTELLIGENCE-TYPES/TYPE-083-PotentialIndicatorExtraction.ts`

**Framework:** Signal Detection + Pattern Recognition

**Output Structure:**
```typescript
interface PotentialIndicatorResult {
  student_id: string;
  total_indicators: number;
  hidden_strengths: PotentialIndicator[];  // Capabilities mentioned but not showcased
  untapped_opportunities: PotentialIndicator[];  // Natural extensions of activities
  latent_potential_signals: PotentialIndicator[];  // Growth mindset, initiative markers
  highest_potential_activations: PotentialIndicator[];
  potential_ivyscore_boost: number; // If all top indicators activated
  next_actions: string[];
}

interface PotentialIndicator {
  indicator_type: 'hidden_strength' | 'untapped_opportunity' | 'latent_potential';
  title: string;
  evidence: string[];
  activation_potential: number; // 0-10
  activation_actions: string[];
  estimated_weeks_to_activate: number;
}
```

#### Trigger Conditions
- **When:** Mid-assessment (≥25 facts collected)
- **Purpose:** Surface non-obvious potential before student dismisses it

#### Integration Pattern

```python
# Execute TYPE-083 continuously during assessment
facts_count = len(await state.get_facts())

if facts_count >= 25 and not hasattr(self, '_type_083_executed'):
    # Execute TYPE-083: Potential Indicator Extraction
    type_083 = await self.registry.get_type("TYPE-083")
    type_083_instance = TYPE083_PotentialIndicatorExtraction(type_083)
    type_083_result = await type_083_instance.execute(intel_input)

    # TYPE-083 returns potential indicators
    hidden_strengths = type_083_result.metadata['hidden_strengths']
    untapped_opportunities = type_083_result.metadata['untapped_opportunities']

    # Use to generate insight-driven questions
    # Example: If hidden strength detected = "Mentioned coding but not applying it"
    # Generate question: "You mentioned coding - have you built anything with it?"

    self._type_083_executed = True  # Run once per session
```

#### Response Integration Strategy

**Potential-Probing Questions:**
```python
# If TYPE-083 detects hidden strengths, generate probing questions

if len(hidden_strengths) > 0:
    # Select highest activation potential indicator
    top_indicator = hidden_strengths[0]

    # Generate question to surface it
    probing_question = f"""
    I noticed you mentioned {top_indicator.evidence[0]} earlier.
    {top_indicator.activation_actions[0]}
    """

    return await self._enhance_with_eq(probing_question, state)
```

**Activation Recommendations:**
```python
# After Strategy phase, use TYPE-083 to recommend activations

if self.current_phase == 3:
    response = f"""
    Based on our conversation, I see untapped potential:

    **Hidden Strengths:**
    {format_hidden_strengths(hidden_strengths)}

    **Activation Plan:**
    {format_activation_actions(untapped_opportunities)}

    Potential IvyScore Boost: +{potential_ivyscore_boost} points

    {type_080_result.next_questions[0].question}
    """
```

---

### TYPE-084: Mode-Switching Engine

#### Source Intelligence
**File:** `data/real-jenny-huda-migration-sources/01-INTELLIGENCE-TYPES/TYPE-084-ModeSwitchingEngine.ts`

**Framework:** Discovery Mode → Fallback Detection → Prescriptive Mode

**Real Example:** Student 7 (Aarnav) - "Cookie-Cutter Case"
> "After 15+ minutes of discovery yielded only 'not really' responses, Jenny explicitly switched: 'You're cookie cutter. I'm going to be direct.'"

**Output Structure:**
```typescript
interface ModeSwitchingResult {
  current_mode: 'discovery' | 'prescriptive';
  should_switch: boolean;
  switch_reason?: string;
  discovery_failure?: DiscoveryFailure;
  prescriptive_paths?: PrescriptivePath[];
  confrontation_message?: string; // e.g., "You're cookie cutter right now"
}

interface DiscoveryFailure {
  consecutive_low_quality_responses: number;
  generic_responses_count: number; // "I don't know", "not really", "maybe"
  passive_agreement_count: number; // "sure", "okay", "sounds good"
  no_authentic_passion_detected: boolean;
  threshold_reached: boolean;
}

interface PrescriptivePath {
  path_id: string;
  path_title: string;
  rationale: string;
  narrative_formula: string; // e.g., "CS + Debate + Algorithmic Justice"
  confidence: number;
  exploration_period_weeks: number;
}
```

#### Trigger Conditions
- **When:** ≥5 consecutive low-quality responses detected
- **Low-Quality Signals:**
  - "I don't know", "not really", "maybe", "sure", "okay"
  - Responses <10 words
  - Passive agreement without elaboration
  - No authentic passion detected after 10+ questions

#### Integration Pattern

```python
# Execute TYPE-084 after every student message

type_084 = await self.registry.get_type("TYPE-084")
type_084_instance = TYPE084_ModeSwitchingEngine(type_084)

# TYPE-084 needs conversation history
intel_input_with_history = IntelligenceInput(
    student_id=query.student_id,
    message=query.message,
    facts=facts_dict,
    context={
        'conversation_history': self.conversation_history,
        'current_mode': self.current_mode  # 'discovery' or 'prescriptive'
    }
)

type_084_result = await type_084_instance.execute(intel_input_with_history)

# Check if mode switch required
if type_084_result.metadata['should_switch']:
    # Switch to prescriptive mode
    self.current_mode = 'prescriptive'

    # Use confrontation message
    confrontation = type_084_result.metadata['confrontation_message']
    prescriptive_paths = type_084_result.metadata['prescriptive_paths']

    response = f"""
    {confrontation}

    Here's what I'm seeing based on your profile:

    **Suggested Path:**
    {format_prescriptive_path(prescriptive_paths[0])}

    Let's explore this for the next {prescriptive_paths[0].exploration_period_weeks} weeks.

    {generate_prescriptive_question(prescriptive_paths[0])}
    """

    return await self._enhance_with_eq(response, state)
```

#### Response Integration Strategy

**Mode-Aware Question Generation:**
```python
# In generate_response()

if self.current_mode == 'discovery':
    # Use TYPE-080 adaptive questions (open-ended discovery)
    question = type_080_result.next_questions[0].question

elif self.current_mode == 'prescriptive':
    # Use TYPE-084 prescriptive paths (directive guidance)
    path = type_084_result.metadata['prescriptive_paths'][0]

    question = f"""
    I'm going to be direct: {path.rationale}

    Let's test this path: {path.narrative_formula}

    Here's what we'll do...
    {path.activation_actions[0]}
    """

return await self._enhance_with_eq(question, state)
```

**Critical Design Note:**
- TYPE-084 is **NOT** always active
- Only triggers when discovery is failing
- Prevents wasting time on students who lack clarity/passion
- Mirrors Jenny's real coaching behavior (direct confrontation when needed)

---

### TYPE-085: Rubric Scoring Engine

#### Source Intelligence
**File:** `data/real-jenny-huda-migration-sources/01-INTELLIGENCE-TYPES/TYPE-085-RubricScoringEngine.ts`

**Framework:** 5-Dimension Rubric (Jenny's Real Model from W001-W093)

**Dimensions:**
1. **Academics** (0-10) - GPA, AP/IB rigor, test scores
2. **Leadership** (0-10) - Formal titles, influence scope, depth
3. **Service** (0-10) - Hours, impact, consistency
4. **Artifacts** (0-10) - Tangible outputs, complexity, validation
5. **Recognition** (0-10) - Awards, competitions, prestige

**Baseline Example (Huda W001):** 14/50
- Academics: 5/10 (GPA 4.3, 11/18 APs)
- Leadership: 2/10 (P0 gap - largest upside)
- Service: 2/10
- Artifacts: 4/10
- Recognition: 1/10 (P0 gap - largest upside)

**Output Structure:**
```typescript
interface RubricScoringResult {
  student_id: string;
  total_score: number; // 0-50 (sum of 5 dimensions)
  dimension_scores: DimensionScore[];
  data_completeness: number; // 0-1 (% of data collected)
  scoring_confidence: number; // 0-1 (confidence in scores)
  timestamp: Date;
}
```

#### Trigger Conditions
- **When:** Narrative phase ≥70% complete
- **Required Facts:**
  - Academic data (GPA, rigor, tests)
  - Leadership roles
  - Service hours
  - Artifacts/projects
  - Awards/recognition

#### Integration Pattern

```python
# After Narrative phase
narrative_completion = type_080_result.metadata['phase_statuses']['narrative']['completion']

if narrative_completion >= 70:
    # Execute TYPE-085: Rubric Scoring
    type_085 = await self.registry.get_type("TYPE-085")
    type_085_instance = TYPE085_RubricScoringEngine(type_085)
    type_085_result = await type_085_instance.execute(intel_input)

    # TYPE-085 returns 5-dimension scores
    total_score = type_085_result.metadata['total_score']  # e.g., 14/50
    dimension_scores = type_085_result.metadata['dimension_scores']

    # Identify largest upside dimensions
    sorted_by_gap = sorted(dimension_scores, key=lambda d: d.raw_score)
    largest_upside = sorted_by_gap[:2]  # Bottom 2 dimensions

    # Use in response
    response = f"""
    Your current rubric score: {total_score}/50

    Largest upside opportunities:
    - {largest_upside[0].dimension}: {largest_upside[0].raw_score}/10
    - {largest_upside[1].dimension}: {largest_upside[1].raw_score}/10

    {type_080_result.next_questions[0].question}
    """
```

#### Relationship with TYPE-081

**TYPE-081 (IvyScore)** vs **TYPE-085 (Rubric Scoring):**
- **TYPE-081:** 9-dimension weighted score (0-100) - comprehensive competitiveness
- **TYPE-085:** 5-dimension unweighted score (0-50) - Jenny's baseline assessment

**When to Use Each:**
- **TYPE-081:** Discovery → Narrative transition (holistic view)
- **TYPE-085:** Narrative → Strategy transition (dimension-specific gaps)

**Integration:**
```python
# Use both together for complete picture

if discovery_complete and narrative_complete:
    # Execute both TYPE-081 and TYPE-085
    ivy_score = type_081_result.metadata['ivy_score']  # e.g., 67/100
    rubric_score = type_085_result.metadata['total_score']  # e.g., 14/50

    response = f"""
    **Overall Competitiveness: {ivy_score}/100 ({tier})**
    **Baseline Rubric: {rubric_score}/50**

    The gap between these shows your growth potential.

    {type_080_result.next_questions[0].question}
    """
```

---

## ORCHESTRATED EXECUTION FLOW (v2.5)

### Complete Intelligence Orchestration

```python
async def generate_response(self, query: AgentQuery, state: RequestStateManager) -> str:
    """
    v2.5 Complete Intelligence Orchestration

    Execution Order:
    1. TYPE-080: Four-Phase Assessment Flow (always)
    2. TYPE-084: Mode-Switching Engine (always - checks if switch needed)
    3. TYPE-081: IvyScore Calculation (if discovery ≥70%)
    4. TYPE-085: Rubric Scoring (if narrative ≥70%)
    5. TYPE-082: Gap Analysis (if IvyScore calculated)
    6. TYPE-083: Potential Indicators (if facts ≥25)
    7. Synthesize outputs → Generate response
    8. EQ Enhancement
    """

    # STEP 1: Load state
    await self._load_assessment_state(query.student_id)

    # STEP 2: Extract facts
    extracted_facts = await self._extract_facts_from_message(query.message, state)
    facts = await state.get_facts()
    facts_dict = self._facts_to_dict(facts)
    facts_count = len(facts.facts)

    # STEP 3: Execute TYPE-080 (Four-Phase Assessment Flow)
    type_080 = await self.registry.get_type("TYPE-080")
    type_080_instance = TYPE080_FourPhaseAssessmentFlow(type_080)

    intel_input = IntelligenceInput(
        student_id=query.student_id,
        message=query.message,
        facts=facts_dict,
        context={'phase': self.current_phase, 'layer': self.current_layer}
    )

    type_080_result = await type_080_instance.execute(intel_input)

    # STEP 4: Execute TYPE-084 (Mode-Switching Engine)
    type_084 = await self.registry.get_type("TYPE-084")
    type_084_instance = TYPE084_ModeSwitchingEngine(type_084)

    intel_input_with_history = IntelligenceInput(
        student_id=query.student_id,
        message=query.message,
        facts=facts_dict,
        context={
            'conversation_history': self.conversation_history,
            'current_mode': self.current_mode
        }
    )

    type_084_result = await type_084_instance.execute(intel_input_with_history)

    # Check mode switch
    if type_084_result.metadata['should_switch']:
        # Mode switch to prescriptive
        return await self._handle_mode_switch(type_084_result, state)

    # STEP 5: Execute TYPE-081 (IvyScore) if ready
    type_081_result = None
    discovery_completion = type_080_result.metadata['phase_statuses']['discovery']['completion']

    if discovery_completion >= 70:
        type_081 = await self.registry.get_type("TYPE-081")
        type_081_instance = TYPE081_IvyScoreCalculation(type_081)
        type_081_result = await type_081_instance.execute(intel_input)

    # STEP 6: Execute TYPE-085 (Rubric Scoring) if ready
    type_085_result = None
    narrative_completion = type_080_result.metadata['phase_statuses']['narrative']['completion']

    if narrative_completion >= 70:
        type_085 = await self.registry.get_type("TYPE-085")
        type_085_instance = TYPE085_RubricScoringEngine(type_085)
        type_085_result = await type_085_instance.execute(intel_input)

    # STEP 7: Execute TYPE-082 (Gap Analysis) if IvyScore available
    type_082_result = None
    if type_081_result is not None:
        type_082 = await self.registry.get_type("TYPE-082")
        type_082_instance = TYPE082_GapAnalysisEngine(type_082)

        intel_input_with_ivyscore = IntelligenceInput(
            student_id=query.student_id,
            message=query.message,
            facts=facts_dict,
            context={
                'ivy_score': type_081_result.metadata['ivy_score'],
                'dimension_scores': type_081_result.metadata['dimension_scores']
            }
        )

        type_082_result = await type_082_instance.execute(intel_input_with_ivyscore)

    # STEP 8: Execute TYPE-083 (Potential Indicators) if enough facts
    type_083_result = None
    if facts_count >= 25 and not hasattr(self, '_type_083_executed'):
        type_083 = await self.registry.get_type("TYPE-083")
        type_083_instance = TYPE083_PotentialIndicatorExtraction(type_083)
        type_083_result = await type_083_instance.execute(intel_input)
        self._type_083_executed = True

    # STEP 9: Synthesize all intelligence outputs
    response = await self._synthesize_intelligence_outputs(
        type_080_result=type_080_result,
        type_081_result=type_081_result,
        type_082_result=type_082_result,
        type_083_result=type_083_result,
        type_084_result=type_084_result,
        type_085_result=type_085_result,
        query=query,
        state=state
    )

    # STEP 10: EQ Enhancement
    enhanced_response = await self._enhance_with_eq(response, state)

    # STEP 11: Save state
    await self._save_assessment_state(query.student_id)

    return enhanced_response
```

---

### Intelligence Synthesis Logic

```python
async def _synthesize_intelligence_outputs(
    self,
    type_080_result,
    type_081_result,
    type_082_result,
    type_083_result,
    type_084_result,
    type_085_result,
    query,
    state
) -> str:
    """
    Synthesize outputs from all intelligence types into coherent response

    Priority:
    1. MODE-SWITCH (TYPE-084) - overrides everything if triggered
    2. PHASE TRANSITION - use scoring/gaps to frame transition
    3. ADAPTIVE QUESTION - TYPE-080 primary driver
    4. INSIGHTS - weave in from TYPE-082, TYPE-083, TYPE-085
    """

    # Priority 1: Mode switch
    if type_084_result.metadata['should_switch']:
        return self._format_mode_switch_response(type_084_result)

    # Priority 2: Phase transition with scoring
    if self._is_phase_transition(type_080_result):
        return self._format_phase_transition_response(
            type_080_result,
            type_081_result,  # IvyScore at Discovery → Narrative
            type_085_result,  # Rubric at Narrative → Strategy
            type_082_result   # Gaps at any transition
        )

    # Priority 3: Adaptive question with insights
    # Select TYPE-080 question
    if type_080_result.next_questions:
        # Gap-aware question selection
        if type_082_result and type_082_result.metadata['p0_gaps']:
            question = self._select_gap_aware_question(
                type_080_result.next_questions,
                type_082_result.metadata['p0_gaps']
            )
        else:
            question = type_080_result.next_questions[0].question

        # Weave in insights from TYPE-083
        if type_083_result and type_083_result.metadata['hidden_strengths']:
            insight = self._format_potential_insight(
                type_083_result.metadata['hidden_strengths'][0]
            )
            response = f"{insight}\n\n{question}"
        else:
            response = question

        return response

    # Fallback: LLM generation
    return await self._generate_intelligent_question(query, state)
```

---

## CITATION ENHANCEMENT (v2.5)

### Multi-Intelligence Citations

```python
# In _build_citations() method

def _build_citations(
    self,
    type_080_result,
    type_081_result,
    type_082_result,
    type_083_result,
    type_084_result,
    type_085_result
) -> Dict[str, Any]:
    """
    Build citations showing all intelligence types used
    """

    citations = {
        'intel_types': [],
        'frameworks_applied': [],
        'insights': [],
        'recommendations': []
    }

    # TYPE-080 citation
    if type_080_result:
        citations['intel_types'].append({
            'type': 'TYPE-080',
            'name': '4-Phase Assessment Flow',
            'fidelity': 0.90,
            'current_phase': type_080_result.metadata['current_phase'],
            'completion': type_080_result.metadata['overall_completion']
        })

    # TYPE-081 citation (if executed)
    if type_081_result:
        citations['intel_types'].append({
            'type': 'TYPE-081',
            'name': 'IvyScore Calculation',
            'fidelity': 0.85,
            'ivy_score': type_081_result.metadata['ivy_score'],
            'tier': type_081_result.metadata['competitiveness_tier']
        })

        citations['insights'].extend(type_081_result.insights)

    # TYPE-082 citation (if executed)
    if type_082_result:
        citations['intel_types'].append({
            'type': 'TYPE-082',
            'name': 'Gap Analysis Engine',
            'fidelity': 0.88,
            'p0_gaps_count': len(type_082_result.metadata['p0_gaps']),
            'quick_wins_count': len(type_082_result.metadata['quick_wins'])
        })

        citations['recommendations'].extend(type_082_result.recommendations)

    # TYPE-083 citation (if executed)
    if type_083_result:
        citations['intel_types'].append({
            'type': 'TYPE-083',
            'name': 'Potential Indicator Extraction',
            'fidelity': 0.82,
            'hidden_strengths_count': len(type_083_result.metadata['hidden_strengths']),
            'untapped_opportunities_count': len(type_083_result.metadata['untapped_opportunities'])
        })

        citations['insights'].extend(type_083_result.insights)

    # TYPE-084 citation (always executed, but only shows if triggered)
    if type_084_result and type_084_result.metadata['should_switch']:
        citations['intel_types'].append({
            'type': 'TYPE-084',
            'name': 'Mode-Switching Engine',
            'fidelity': 0.95,
            'mode': type_084_result.metadata['current_mode'],
            'switch_reason': type_084_result.metadata.get('switch_reason')
        })

    # TYPE-085 citation (if executed)
    if type_085_result:
        citations['intel_types'].append({
            'type': 'TYPE-085',
            'name': 'Rubric Scoring Engine',
            'fidelity': 0.90,
            'total_score': f"{type_085_result.metadata['total_score']}/50",
            'confidence': type_085_result.metadata['scoring_confidence']
        })

    return citations
```

---

## MIGRATION CHECKLIST (v2.4 → v2.5)

### Phase 1: TYPE-080 Fix (v2.4.1)
- [x] Apply TYPE-080 fix (use adaptive questions)
- [ ] Test with new-huda (all academic questions asked)
- [ ] Validate citations show TYPE-080 provenance
- [ ] Confirm no question loops
- [ ] Deploy to production

### Phase 2: Add Scoring Intelligence (v2.5.0)
- [ ] Migrate TYPE-081 (IvyScore Calculation) from TypeScript
- [ ] Migrate TYPE-085 (Rubric Scoring Engine) from TypeScript
- [ ] Implement `_synthesize_intelligence_outputs()` method
- [ ] Add phase transition responses with scoring
- [ ] Test Discovery → Narrative transition shows IvyScore
- [ ] Test Narrative → Strategy transition shows Rubric
- [ ] Update citations to show TYPE-081, TYPE-085

### Phase 3: Add Analysis Intelligence (v2.5.1)
- [ ] Migrate TYPE-082 (Gap Analysis Engine) from TypeScript
- [ ] Migrate TYPE-083 (Potential Indicator Extraction) from TypeScript
- [ ] Implement gap-aware question selection
- [ ] Implement potential-probing questions
- [ ] Test P0 gap questions prioritized
- [ ] Test hidden strengths surfaced
- [ ] Update citations to show TYPE-082, TYPE-083

### Phase 4: Add Mode-Switching (v2.5.2)
- [ ] Migrate TYPE-084 (Mode-Switching Engine) from TypeScript
- [ ] Implement discovery failure detection
- [ ] Implement prescriptive mode responses
- [ ] Test with "cookie-cutter" student (low-quality responses)
- [ ] Validate confrontation messaging
- [ ] Update citations to show TYPE-084

### Phase 5: Frontend Enhancements (v2.5.3)
- [ ] Update CitationDisplay to show all 6 intelligence types
- [ ] Add IvyScore visualization (gauge chart 0-100)
- [ ] Add Rubric visualization (5-dimension radar chart)
- [ ] Add Gap analysis panel (P0/P1/P2 categorized)
- [ ] Add Potential indicators panel
- [ ] Add Mode indicator (Discovery vs Prescriptive badge)

---

## EXPECTED USER EXPERIENCE (v2.5)

### Example Conversation Flow

**Message #1 (Welcome)**
- TYPE-080: Phase 1 (Discovery), 0% complete
- Question: "What grade are you in right now?"

**Message #2 (After "10th grade")**
- TYPE-080: Phase 1 (Discovery), 17% complete
- Question: "What school do you currently attend?"

**Message #3-8 (Discovery Phase)**
- TYPE-080: Systematically collects grade, school, interests, activities, target_major, target_colleges
- TYPE-083: Runs after 25 facts collected, detects hidden strengths

**Message #9 (Discovery → Narrative Transition)**
- TYPE-080: Phase 1 complete (100%)
- TYPE-081: Calculates IvyScore = 45/100 (Developing tier)
- Response: **"Your current profile strength: 45/100 (Developing). Top strengths: Academics (7.2), Passion/Narrative (6.8). Critical gaps: Recognition (1.5), Leadership (2.3). Let's dive deeper into your story - what experiences have shaped who you are?"**

**Message #10-15 (Narrative Phase)**
- TYPE-080: Collects unique_experiences, core_values, challenges_overcome, defining_moments
- TYPE-083: Detects untapped opportunities

**Message #16 (Narrative → Strategy Transition)**
- TYPE-080: Phase 2 complete (100%)
- TYPE-085: Calculates Rubric Score = 18/50
- TYPE-082: Identifies P0 gaps (Leadership: 2/10, Recognition: 1/10)
- Response: **"Your baseline rubric: 18/50. Largest upside: Leadership (2/10), Recognition (1/10). Quick wins: Start leadership role in coding club (est. 8 weeks, +3 points). Let's talk strategy - what schools excite you?"**

**Message #17-20 (Strategy Phase)**
- TYPE-080: Collects target_schools, academic_gaps, ec_gaps, competitive_positioning
- TYPE-082: Generates gap-closing action plan

**Message #21 (If Discovery Failing - TYPE-084 Trigger)**
- TYPE-084: Detects 5 consecutive "I don't know" responses
- Response: **"I'm going to be direct with you - right now you're cookie cutter. No clear passions, no standout activities. Here's what I suggest: CS + Debate + Algorithmic Justice. Let's test this path for 4 weeks. What do you think?"**

---

## VALIDATION CRITERIA (v2.5)

### Success Metrics

1. **TYPE-080 Integration**
   - ✅ All academic questions asked (grade, school, GPA, SAT, etc.)
   - ✅ No question loops
   - ✅ Phase progression gradual (1→2→3→4)

2. **TYPE-081 Integration**
   - ✅ IvyScore calculated at Discovery → Narrative transition
   - ✅ 9 dimensions scored correctly
   - ✅ Top strengths and critical gaps identified
   - ✅ Citations show TYPE-081 provenance

3. **TYPE-082 Integration**
   - ✅ P0/P1/P2 gaps identified
   - ✅ Gap-aware question selection (questions target gaps)
   - ✅ Quick wins vs long-term gaps categorized

4. **TYPE-083 Integration**
   - ✅ Hidden strengths detected (≥25 facts)
   - ✅ Untapped opportunities surfaced
   - ✅ Activation actions recommended

5. **TYPE-084 Integration**
   - ✅ Discovery failure detected (5+ low-quality responses)
   - ✅ Mode switch to prescriptive
   - ✅ Confrontation messaging delivered
   - ✅ Prescriptive paths proposed

6. **TYPE-085 Integration**
   - ✅ 5-dimension rubric calculated at Narrative → Strategy transition
   - ✅ Largest upside dimensions identified
   - ✅ Dimension scores match TYPE-081 dimensions

---

## RECOMMENDATION

**Proceed with v2.5 ONLY after:**
1. ✅ TYPE-080 fix validated
2. ✅ 59-message test passes (academic questions asked, no loops)
3. ✅ Citations show TYPE-080 provenance correctly
4. ✅ Production deployment successful

**Estimated Timeline:**
- v2.4.1 (TYPE-080 fix): 1 day development + 2 days testing = **3 days**
- v2.5.0 (TYPE-081, TYPE-085): 3 days development + 2 days testing = **5 days**
- v2.5.1 (TYPE-082, TYPE-083): 3 days development + 2 days testing = **5 days**
- v2.5.2 (TYPE-084): 2 days development + 2 days testing = **4 days**
- v2.5.3 (Frontend): 3 days development + 1 day testing = **4 days**

**Total: ~21 days (3 weeks) for complete v2.5 rollout**

---

**END OF INTEGRATION PLAN**
