# ASSESSMENT AGENT SPECIFICATION V3.3.5

**Version:** v3.3.5
**Date:** 2025-11-17
**Status:** ✅ Production Ready
**File:** `backend/agents/assessment_agent_v2.py`

---

## Executive Summary

The Assessment Agent is the **entry point** for all students in the IvyLevel platform. It conducts a comprehensive diagnostic assessment across 27 intelligence layers, organized into 4 phases, extracting facts, calculating IvyScores, identifying gaps, and preparing students for transition to specialized agents (GamePlan, Execution, etc.).

**Core Capabilities:**
- ✅ **4-Phase Assessment Framework** (Introduction → Core → Deep Dive → Synthesis)
- ✅ **27-Layer Intelligence Framework** (progressive questioning)
- ✅ **6 Intelligence Types** (TYPE-080 through TYPE-085, conditionally executed)
- ✅ **Fact Extraction** (104 fact kinds across 27 layers)
- ✅ **Phase Progression with Questions** (v3.3.4 - phases 3 & 4 ask questions)
- ✅ **Citation Cards** (v3.3.5 - 3 intel types display correctly)
- ✅ **Smart Response Bubbles** (v3.3.0 - 3 contextual suggestions)
- ✅ **EQ Enhancement** (94 coaching sessions, 4-5s processing)
- ✅ **Loop Prevention** (SHA-256 hashing, 70% similarity threshold)
- ✅ **Read-Your-Writes Consistency** (RequestStateManager)

---

## Table of Contents

1. [Architecture Overview](#1-architecture-overview)
2. [12-Step Request Flow](#2-12-step-request-flow)
3. [Phase System](#3-phase-system)
4. [Intelligence Types](#4-intelligence-types)
5. [Fact Extraction](#5-fact-extraction)
6. [Question Generation](#6-question-generation)
7. [Citations](#7-citations)
8. [Smart Response Bubbles](#8-smart-response-bubbles)
9. [Loop Prevention](#9-loop-prevention)
10. [State Management](#10-state-management)
11. [Database Schema](#11-database-schema)
12. [API Interface](#12-api-interface)
13. [Error Handling](#13-error-handling)
14. [Performance](#14-performance)
15. [Testing](#15-testing)

---

## 1. Architecture Overview

### 1.1 Class Structure

```python
class AssessmentAgentV2(BaseAgent):
    """
    Assessment Agent v3.3.5

    Responsibilities:
    - Conduct 4-phase diagnostic assessment
    - Extract facts across 27 layers
    - Calculate IvyScore (TYPE-081)
    - Identify gaps (TYPE-082)
    - Generate adaptive questions (TYPE-080)
    - Enhance with EQ (94 coaching sessions)
    - Track conversation state (phase, layer, facts)
    - Prevent question loops (SHA-256 + similarity)
    - Build citations (intel types, frameworks, provenance)
    """

    def __init__(self):
        super().__init__()
        self.agent_id = "assessment"
        self.agent_name = "AssessmentAgentV2"

        # Phase tracking
        self.current_phase = 1
        self.current_layer = 1
        self.facts_collected = 0

        # Question tracking
        self.question_tracker = QuestionTracker()
        self.last_eq_response = None

        # Smart response bubbles
        self.current_question_suggestions = []

        # Intelligence type instance (for citations)
        self.type_080_instance = None

        # Logger
        self.logger = logging.getLogger(__name__)
        self.tracer = DebugTracer()
```

### 1.2 Key Components

```
AssessmentAgentV2
├─ BaseAgent (parent class)
│  ├─ handle_query()
│  ├─ generate_response()
│  └─ generate_welcome_response()
│
├─ PhaseManager (PHASES dict, LAYER_CONFIG)
│  ├─ 4 phases
│  └─ 27 layers
│
├─ IntelligenceOrchestrator
│  ├─ TYPE-080: Questions (always)
│  ├─ TYPE-081: IvyScore (facts >= 15)
│  ├─ TYPE-082: Gaps (facts >= 10)
│  ├─ TYPE-083: Indicators (always)
│  ├─ TYPE-084: Mode Switch (phase >= 3)
│  └─ TYPE-085: Rubric (facts >= 20)
│
├─ FactStore
│  ├─ extract_facts()
│  ├─ store_fact()
│  └─ get_all_facts()
│
├─ RequestStateManager
│  ├─ conversation_context
│  ├─ facts_cache
│  └─ prepare_claude_messages()
│
├─ EQEnhancementService
│  ├─ enhance()
│  └─ 94 coaching sessions
│
├─ QuestionTracker
│  ├─ SHA-256 hashing
│  └─ 70% similarity
│
└─ ConversationMemory
   ├─ conversation_sessions
   ├─ conversation_history
   └─ question_history
```

---

## 2. 12-Step Request Flow

### 2.1 Complete Flow Diagram

```python
async def _generate_next_question(
    self,
    query: AgentQuery,
    state: RequestStateManager
) -> str:
    """
    Generate next question with full hybrid intelligence stack

    12-Step Flow (v3.3.5):
    1.  Load Database State (conversation_state)
    2.  Phase Progression Detection (v3.3.4)
    3.  Escape Hatch Detection (skip/defer/help)
    4.  Extract Facts (Python regex + LLM)
    5.  Orchestrate Intelligence Types (6 types conditionally)
    6.  Select Response (from orchestration results)
    7.  Generate Smart Response Bubbles (v3.3.0)
    8.  Enhance with EQ Service (94 sessions, 4-5s)
    9.  Prepend Phase Transition Message (v3.3.4)
    10. Persist State (conversation_state, conversation_history)
    11. Build Citations (v3.3.5 - 3 intel types, 3-4 frameworks)
    12. Return Response (with metadata)
    """

    # Step 1: Load Database State
    self.tracer.add_trace("HYBRID", "Step 1/6: Loading conversation state from PostgreSQL")
    await self._load_assessment_state(query.student_id)
    self.tracer.add_trace("HYBRID", f"Step 1/6 ✓: Loaded phase={self.current_phase}, layer={self.current_layer}, facts={self.facts_collected}")

    # Step 2: Phase Progression Detection (v3.3.4)
    phase_just_transitioned = False
    phase_progression_keywords = ["next", "continue", "ready", "yes"]
    message_lower = query.message.lower().strip()

    if any(keyword == message_lower or keyword in message_lower
           for keyword in phase_progression_keywords):
        if self.facts_collected >= 10:  # Minimum facts for phase completion
            self.logger.info(f"[v3.3.4] Phase progression requested: '{query.message}'")

            # Advance to next phase
            self.current_phase = min(self.current_phase + 1, 4)
            self.current_layer = self.PHASES[self.current_phase]['layers'][0]
            await self._update_assessment_state(query.student_id)

            phase_just_transitioned = True
            self.logger.info(f"[v3.3.4] Advanced to Phase {self.current_phase}, will generate first question for this phase")

            # ✅ v3.3.4 FIX: DON'T return early - continue to generate question

    # Step 3: Escape Hatch Detection
    escape_hatches = ["skip", "not sure", "help", "come back", "later"]
    if any(escape in message_lower for escape in escape_hatches):
        # Generate escape hatch response
        escape_response = self._generate_escape_hatch_response(query.message)
        return escape_response

    # Step 4: Extract Facts (Python regex + LLM)
    self.tracer.add_trace("HYBRID", "Step 2/6: Extracting facts from message using Python regex + LLM")
    facts_extracted = await self._extract_facts_from_message(
        message=query.message,
        student_id=query.student_id,
        state=state
    )
    self.tracer.add_trace("HYBRID", f"Step 2/6 ✓: Extracted {len(facts_extracted)} new facts")

    # Step 5: Orchestrate Intelligence Types
    self.tracer.add_trace("HYBRID", "Step 3/6: Orchestrating all 6 intelligence types")
    orchestration_results = await self.orchestrator.orchestrate_all_types(
        facts=state.facts_cache.values(),
        query=query.message,
        current_phase=self.current_phase,
        metadata={'student_id': query.student_id}
    )
    self.tracer.add_trace("HYBRID", f"Step 3/6 ✓: Orchestrated {len(orchestration_results)} intelligence types")

    # Step 6: Select Response
    self.tracer.add_trace("HYBRID", "Step 4/6: Selecting response using orchestration results")
    next_question = await self._select_response_from_orchestration(
        orchestration_results=orchestration_results,
        facts=state.facts_cache.values(),
        query=query.message,
        state=state
    )

    # Step 7: Generate Smart Response Bubbles (v3.3.0)
    self.current_question_suggestions = self._generate_smart_response_bubbles(
        question=next_question,
        current_phase=self.current_phase
    )

    # Step 8: Enhance with EQ Service
    self.tracer.add_trace("HYBRID", "Step 5/6: Enhancing question with coaching tone (EQ Service)")
    enhanced_question = await self.eq_service.enhance(
        message=next_question,
        phase=self.current_phase,
        facts=list(state.facts_cache.values()),
        student_name=query.student_id
    )
    self.last_eq_response = enhanced_question
    self.tracer.add_trace("HYBRID", f"Step 5/6 ✓: Question enhanced with coaching tone ({enhanced_question.enhancement_time_ms}ms)")

    # Step 9: Prepend Phase Transition Message (v3.3.4)
    if phase_just_transitioned:
        phase_name = self.PHASES[self.current_phase]['name']
        phase_goal = self.PHASES[self.current_phase]['goal']
        transition_message = (
            f"Excellent! Let's move to **Phase {self.current_phase}: {phase_name}**.\n\n"
            f"{phase_goal}\n\n"
        )
        enhanced_question.enhanced_content = transition_message + enhanced_question.enhanced_content
        self.logger.info(f"[v3.3.4] Prepended phase transition message to question")

    # Step 10: Persist State
    self.tracer.add_trace("HYBRID", "Step 6/6: Persisting updated state to PostgreSQL")
    await self._update_assessment_state(query.student_id)
    self.tracer.add_trace("HYBRID", "Step 6/6 ✓: State persisted successfully")

    # Step 11: Build Citations (v3.3.5)
    # (Done in handle_query() method)

    # Step 12: Return Response
    return enhanced_question.enhanced_content
```

---

## 3. Phase System

### 3.1 4-Phase Framework

```python
PHASES = {
    1: {
        'name': 'Introduction',
        'goal': 'Build rapport and understand basic profile',
        'layers': [1, 2, 3, 4, 5, 6, 7],
        'min_facts': 10,
        'questions': 8
    },
    2: {
        'name': 'Core Assessment',
        'goal': 'Deep dive into academics and activities',
        'layers': [8, 9, 10, 11, 12, 13, 14, 15],
        'min_facts': 25,
        'questions': 12
    },
    3: {
        'name': 'Deep Dive',
        'goal': 'Probe for nuance, authenticity, and hidden strengths',
        'layers': [16, 17, 18, 19, 20, 21],
        'min_facts': 50,
        'questions': 10
    },
    4: {
        'name': 'Synthesis',
        'goal': 'Validate profile, identify gaps, prepare for transition',
        'layers': [22, 23, 24, 25, 26, 27],
        'min_facts': 75,
        'questions': 5
    }
}
```

### 3.2 27-Layer Intelligence Framework

```python
LAYER_CONFIG = {
    # Phase 1: Introduction (Layers 1-7)
    1: {'category': 'demographics', 'priority': 'P0'},
    2: {'category': 'academics_current', 'priority': 'P0'},
    3: {'category': 'interests_exploration', 'priority': 'P1'},
    4: {'category': 'college_goals_initial', 'priority': 'P1'},
    5: {'category': 'activities_overview', 'priority': 'P1'},
    6: {'category': 'values_initial', 'priority': 'P2'},
    7: {'category': 'timeline_awareness', 'priority': 'P2'},

    # Phase 2: Core Assessment (Layers 8-15)
    8: {'category': 'academics_depth', 'priority': 'P0'},
    9: {'category': 'activities_depth', 'priority': 'P0'},
    10: {'category': 'interests_depth', 'priority': 'P1'},
    11: {'category': 'leadership_roles', 'priority': 'P1'},
    12: {'category': 'awards_achievements', 'priority': 'P1'},
    13: {'category': 'challenges_obstacles', 'priority': 'P2'},
    14: {'category': 'college_goals_refined', 'priority': 'P2'},
    15: {'category': 'narrative_themes', 'priority': 'P2'},

    # Phase 3: Deep Dive (Layers 16-21)
    16: {'category': 'authenticity_check', 'priority': 'P0'},
    17: {'category': 'hidden_strengths', 'priority': 'P0'},
    18: {'category': 'narrative_arc', 'priority': 'P1'},
    19: {'category': 'impact_stories', 'priority': 'P1'},
    20: {'category': 'intellectual_vitality', 'priority': 'P2'},
    21: {'category': 'personal_qualities', 'priority': 'P2'},

    # Phase 4: Synthesis (Layers 22-27)
    22: {'category': 'profile_validation', 'priority': 'P0'},
    23: {'category': 'gap_identification', 'priority': 'P0'},
    24: {'category': 'strategic_positioning', 'priority': 'P1'},
    25: {'category': 'timeline_mapping', 'priority': 'P1'},
    26: {'category': 'readiness_assessment', 'priority': 'P2'},
    27: {'category': 'transition_preparation', 'priority': 'P2'}
}
```

### 3.3 Phase Progression Logic (v3.3.4)

```python
async def _handle_phase_progression(self, query: AgentQuery) -> bool:
    """
    Handle phase progression requests

    Keywords: "next", "continue", "ready", "yes"

    Returns:
        bool: True if phase transitioned, False otherwise

    v3.3.4: Does NOT return early - continues to question generation
    """
    phase_progression_keywords = ["next", "continue", "ready", "yes"]
    message_lower = query.message.lower().strip()

    # Check for phase progression keyword
    if not any(keyword == message_lower or keyword in message_lower
               for keyword in phase_progression_keywords):
        return False

    # Check if enough facts collected
    min_facts = self.PHASES[self.current_phase]['min_facts']
    if self.facts_collected < min_facts:
        self.logger.info(f"[PHASE] Not enough facts for progression: {self.facts_collected}/{min_facts}")
        return False

    # Advance phase
    old_phase = self.current_phase
    self.current_phase = min(self.current_phase + 1, 4)
    self.current_layer = self.PHASES[self.current_phase]['layers'][0]

    await self._update_assessment_state(query.student_id)

    self.logger.info(f"[v3.3.4] Phase progression: {old_phase} → {self.current_phase}")

    return True
```

---

## 4. Intelligence Types

### 4.1 TYPE-080: Four-Phase Assessment Flow

**Purpose:** Generate adaptive questions based on phase, layer, and fact gaps

**Execution:** Always (every request)

**Code:**
```python
# intelligence/types/type_080_assessment_flow.py

class TYPE080_FourPhaseAssessmentFlow(IntelligenceTypeBase):
    async def execute(self, input: IntelligenceInput) -> IntelligenceOutput:
        """
        Generate adaptive questions

        Logic:
        1. Determine current phase from facts
        2. Identify fact gaps using LAYER_CONFIG
        3. Generate 2-3 contextual questions
        4. Return questions + insights
        """
        phase = self._determine_phase(input.facts)
        gaps = self._identify_gaps(input.facts, phase)
        questions = self._generate_questions(gaps, phase, input.context)

        return IntelligenceOutput(
            next_questions=questions,
            insights=[],
            recommendations=[],
            confidence=0.85
        )
```

**Usage in Assessment Agent:**
```python
# agents/assessment_agent_v2.py

async def _select_response_from_orchestration(self, orchestration_results, ...):
    """Select response from TYPE-080 adaptive questions"""

    # Get TYPE-080 questions
    if 'TYPE-080' in orchestration_results:
        type_080_output = orchestration_results['TYPE-080']
        if type_080_output.next_questions:
            return type_080_output.next_questions[0]

    # Fallback
    return "Tell me more about your interests."
```

### 4.2 TYPE-081: IvyScore Calculation

**Purpose:** Calculate student's competitiveness for Ivy League schools

**Execution:** When facts >= 15

**Output:**
```json
{
  "ivy_score": 65.2,
  "breakdown": {
    "academics": 75,
    "activities": 60,
    "awards": 50,
    "narrative": 70
  }
}
```

### 4.3 TYPE-082: Gap Analysis Matrix

**Purpose:** Identify profile gaps

**Execution:** When facts >= 10

**v3.3.5 Implementation:**
```python
# intelligence/types/type_082_gap_analysis_matrix.py

def _gap_to_dict(self, gap: Gap) -> Dict[str, Any]:
    """
    Convert Gap dataclass to dictionary

    v2.5.3 FIX: Use correct Gap attributes
    """
    return {
        "dimension": gap.dimension,        # ✅ Correct attribute
        "severity": gap.severity.value,    # ✅ Correct attribute
        "current_state": gap.current_state,
        "target_state": gap.target_state,
        "recommendation": gap.recommendation,
        "confidence": gap.confidence
    }
```

### 4.4 TYPE-083: Potential Indicator Extraction

**Execution:** Always

### 4.5 TYPE-084: Mode Switching Engine

**Execution:** Phase 3+

### 4.6 TYPE-085: Rubric Scoring Engine

**Execution:** When facts >= 20

---

## 5. Fact Extraction

### 5.1 Fact Store Integration

```python
async def _extract_facts_from_message(
    self,
    message: str,
    student_id: str,
    state: RequestStateManager
) -> List[Fact]:
    """
    Extract facts from user message

    Two-step process:
    1. Python regex (grade, GPA, test scores)
    2. Claude API (interests, activities, goals)

    v3.3.3 FIX: Gracefully skip invalid fact kinds
    """
    facts = []

    # Step 1: Regex extraction
    grade_match = re.search(r'\b(9th|10th|11th|12th|freshman|sophomore|junior|senior)\b', message, re.I)
    if grade_match:
        facts.append(Fact(
            kind='demographics_grade',
            value=grade_match.group(1),
            layer=1,
            confidence=0.95
        ))

    # Step 2: LLM extraction
    llm_facts = await self.fact_store.extract_facts(
        student_id=student_id,
        message=message,
        context=state.conversation_context
    )
    facts.extend(llm_facts)

    # Store facts (v3.3.3: gracefully skip invalid kinds)
    for fact in facts:
        try:
            await state.add_facts([fact])
        except FactValidationError as e:
            self.logger.warning(f"[INVALID_FACT_KIND] Skipping invalid fact: {e}")
            continue

    return facts
```

### 5.2 104 Fact Kinds

```python
FACT_KINDS = [
    # Demographics (Layer 1)
    'demographics_grade',
    'demographics_age',
    'demographics_location',
    'demographics_school_type',

    # Academics (Layers 2, 8)
    'academics_gpa',
    'academics_class_rank',
    'academics_ap_courses',
    'academics_honors_courses',
    'academics_test_scores_sat',
    'academics_test_scores_act',

    # Interests (Layers 3, 10)
    'interests_academic_subject',
    'interests_career_interest',
    'interests_passion_project',

    # Activities (Layers 5, 9)
    'activities_extracurricular',
    'activities_sport',
    'activities_club',
    'activities_volunteer',
    'activities_work',

    # Leadership (Layer 11)
    'leadership_role',
    'leadership_initiative',

    # Awards (Layer 12)
    'awards_academic',
    'awards_athletic',
    'awards_service',

    # ... (104 total)
]
```

---

## 6. Question Generation

### 6.1 Adaptive Question Selection

```python
def _generate_questions(
    self,
    gaps: List[Gap],
    phase: int,
    context: Dict[str, Any]
) -> List[str]:
    """
    Generate adaptive questions based on gaps

    Priority:
    1. P0 gaps (critical)
    2. P1 gaps (important)
    3. P2 gaps (nice-to-have)
    """
    questions = []

    # Sort gaps by priority
    p0_gaps = [g for g in gaps if g.priority == 'P0']
    p1_gaps = [g for g in gaps if g.priority == 'P1']
    p2_gaps = [g for g in gaps if g.priority == 'P2']

    # Generate questions for P0 gaps first
    for gap in p0_gaps[:2]:  # Max 2 questions
        question = self._generate_question_for_gap(gap, phase, context)
        questions.append(question)

    # If < 2 questions, add P1
    if len(questions) < 2:
        for gap in p1_gaps[:2 - len(questions)]:
            question = self._generate_question_for_gap(gap, phase, context)
            questions.append(question)

    # If < 2 questions, add P2
    if len(questions) < 2:
        for gap in p2_gaps[:2 - len(questions)]:
            question = self._generate_question_for_gap(gap, phase, context)
            questions.append(question)

    return questions
```

---

## 7. Citations

### 7.1 Citation Structure (v3.3.5)

```python
def _build_citations(self, facts_count: int) -> Dict[str, Any]:
    """
    Build citations for response transparency

    v3.3.5 Structure:
    - intel_types: [3 types]
    - frameworks_applied: [3-4 frameworks]
    - eq_profile_applied: true
    - eq_stats: {warmth, celebration, specificity, confidence}
    - provenance: [2 sources]
    """
    return {
        "chips_used": [],  # Silver bullets (empty for now)
        "frameworks_applied": self._build_frameworks(),
        "eq_profile_applied": True,
        "eq_stats": self._build_eq_stats(),
        "intel_types": self._build_intel_types(facts_count),  # ✅ v3.3.5
        "provenance": self._build_provenance()
    }

def _build_intel_types(self, facts_count: int) -> List[Dict[str, Any]]:
    """
    Build intelligence types list

    v3.3.5 FIX: Use fidelity variable (not metadata['fidelity'])

    Returns 3 intel types:
    1. FACT_EXTRACTION
    2. PHASE_PROGRESSION
    3. INTELLIGENT_QUESTIONING (or TYPE-080 if available)
    """
    intel_types = [
        {
            "type": "FACT_EXTRACTION",
            "description": "Extract structured facts from natural conversation",
            "result": f"Collected {facts_count} facts total",
            "source_code": "backend/primitives/fact_store.py",
            "source_line": "1-200"
        },
        {
            "type": "PHASE_PROGRESSION",
            "description": "Track conversation through 4-phase framework",
            "result": f"Phase {self.current_phase}: {self.PHASES[self.current_phase]['name']}, Layer {self.current_layer}/27",
            "source_code": "backend/agents/assessment_agent_v2.py",
            "source_line": "74-149"
        }
    ]

    # Add TYPE-080 if available
    if hasattr(self, 'type_080_instance') and self.type_080_instance:
        metadata = self.type_080_instance.metadata

        # Extract metadata fields
        name = metadata.name
        description = metadata.description
        fidelity = metadata.fidelity  # ✅ Extract to variable

        intel_types.append({
            "type": "TYPE-080",
            "type_id": "TYPE-080",
            "name": name,
            "description": description,
            "result": f"Generated adaptive questions for Phase {self.current_phase}",
            "fidelity": round(float(fidelity), 2),
            "runtime_values": {
                "current_phase": self.current_phase,
                "facts_available": facts_count,
                "fidelity_score": fidelity  # ✅ v3.3.5 FIX: Use variable
            }
        })
    else:
        # Fallback
        intel_types.append({
            "type": "INTELLIGENT_QUESTIONING",
            "description": "Generate contextually appropriate next questions",
            "result": "Adaptive questioning based on fact gaps and student context"
        })

    return intel_types
```

---

## 8. Smart Response Bubbles

### 8.1 Bubble Generation (v3.3.0)

```python
def _generate_smart_response_bubbles(
    self,
    question: str,
    current_phase: int
) -> List[Dict[str, str]]:
    """
    Generate 3 contextual response suggestions

    v3.3.0: Smart bubbles based on question type

    Returns:
        [
            {"text": "Let me share a specific example...", "value": "example"},
            {"text": "I'm not sure, can you help me think through this?", "value": "help"},
            {"text": "Can we come back to this question?", "value": "skip"}
        ]
    """
    # Default bubbles (always available)
    default_bubbles = [
        {"text": "Let me share a specific example...", "value": "example"},
        {"text": "I'm not sure, can you help me think through this?", "value": "help"},
        {"text": "Can we come back to this question?", "value": "skip"}
    ]

    # Context-aware bubbles (based on question type)
    if "challenge" in question.lower() or "obstacle" in question.lower():
        return [
            {"text": "Academic challenges", "value": "academic"},
            {"text": "Personal challenges", "value": "personal"},
            {"text": "Let me think about this...", "value": "help"}
        ]

    if "activities" in question.lower() or "involvement" in question.lower():
        return [
            {"text": "School activities", "value": "school_activities"},
            {"text": "Community involvement", "value": "community"},
            {"text": "Personal projects", "value": "projects"}
        ]

    return default_bubbles
```

---

## 9. Loop Prevention

### 9.1 QuestionTracker (SHA-256 + Similarity)

```python
# services/question_tracker.py

class QuestionTracker:
    """
    Prevent asking the same question twice

    Two-level prevention:
    1. SHA-256 hash (exact duplicate detection)
    2. 70% similarity threshold (semantic duplicate detection)
    """

    async def is_question_asked(
        self,
        student_id: str,
        question: str
    ) -> bool:
        """
        Check if question already asked

        Returns:
            True if asked before, False otherwise
        """
        # Normalize question
        normalized = self._normalize(question)

        # Generate hash
        question_hash = hashlib.sha256(normalized.encode()).hexdigest()

        # Check exact match (SHA-256)
        query = """
            SELECT question_id
            FROM question_history
            WHERE student_id = $1 AND question_hash = $2
        """
        result = await execute_one(query, student_id, question_hash)

        if result:
            self.logger.info(f"[LOOP_PREVENTION] Exact match found (SHA-256): {question_hash[:8]}")
            return True

        # Check similarity (70% threshold)
        query = """
            SELECT question_text, normalized_text
            FROM question_history
            WHERE student_id = $1
            ORDER BY asked_at DESC
            LIMIT 20
        """
        previous_questions = await execute_query(query, student_id)

        for prev in previous_questions:
            similarity = self._calculate_similarity(normalized, prev['normalized_text'])
            if similarity >= 0.70:
                self.logger.info(f"[LOOP_PREVENTION] Similar question found ({similarity:.0%}): {prev['question_text'][:50]}")
                return True

        return False

    def _normalize(self, question: str) -> str:
        """Normalize question for comparison"""
        # Lowercase
        text = question.lower()

        # Remove punctuation
        text = re.sub(r'[^\w\s]', '', text)

        # Remove extra whitespace
        text = ' '.join(text.split())

        return text

    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity ratio (0.0 to 1.0)"""
        from difflib import SequenceMatcher
        return SequenceMatcher(None, text1, text2).ratio()

    async def add_question(
        self,
        student_id: str,
        question: str,
        phase: int,
        layer: int
    ):
        """Add question to history"""
        normalized = self._normalize(question)
        question_hash = hashlib.sha256(normalized.encode()).hexdigest()

        query = """
            INSERT INTO question_history (student_id, question_text, question_hash, normalized_text, phase, layer)
            VALUES ($1, $2, $3, $4, $5, $6)
            ON CONFLICT (student_id, question_hash) DO NOTHING
        """
        await execute_update(query, student_id, question, question_hash, normalized, phase, layer)
```

---

## 10. State Management

### 10.1 Database State Persistence

```python
async def _load_assessment_state(self, student_id: str):
    """Load assessment state from conversation_state table"""
    query = """
        SELECT
            current_phase,
            current_layer,
            facts_collected,
            questions_asked,
            welcome_sent
        FROM conversation_state
        WHERE student_id = $1
    """

    row = await execute_one(query, student_id)

    if row:
        self.current_phase = row['current_phase']
        self.current_layer = row['current_layer']
        self.facts_collected = row['facts_collected']
        self.welcome_sent = row['welcome_sent']
    else:
        # Initialize new conversation
        await self._initialize_assessment_state(student_id)

async def _update_assessment_state(self, student_id: str):
    """Update assessment state in database"""
    query = """
        UPDATE conversation_state
        SET current_phase = $2,
            current_layer = $3,
            facts_collected = $4,
            updated_at = NOW()
        WHERE student_id = $1
    """

    await execute_update(
        query,
        student_id,
        self.current_phase,
        self.current_layer,
        self.facts_collected
    )
```

---

## 11. Database Schema

### 11.1 Tables Used by Assessment Agent

```sql
-- Conversation State (phase/layer tracking)
CREATE TABLE conversation_state (
    student_id TEXT PRIMARY KEY,
    current_phase INTEGER DEFAULT 1,
    current_layer INTEGER DEFAULT 1,
    facts_collected INTEGER DEFAULT 0,
    questions_asked INTEGER DEFAULT 0,
    welcome_sent BOOLEAN DEFAULT FALSE,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Vital Facts (fact store)
CREATE TABLE vital_facts (
    fact_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id TEXT NOT NULL,
    kind TEXT NOT NULL,
    value TEXT NOT NULL,
    layer INTEGER NOT NULL,
    confidence FLOAT DEFAULT 0.85,
    source TEXT DEFAULT 'assessment',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(student_id, kind)
);

-- Question History (loop prevention)
CREATE TABLE question_history (
    question_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id TEXT NOT NULL,
    question_text TEXT NOT NULL,
    question_hash TEXT NOT NULL,
    normalized_text TEXT NOT NULL,
    phase INTEGER,
    layer INTEGER,
    asked_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(student_id, question_hash)
);

-- Conversation Sessions (v3.0+)
CREATE TABLE conversation_sessions (
    conversation_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id TEXT NOT NULL,
    agent_type TEXT NOT NULL,
    status TEXT DEFAULT 'active',
    started_at TIMESTAMPTZ DEFAULT NOW(),
    last_message_at TIMESTAMPTZ
);

-- Conversation History (v3.0+)
CREATE TABLE conversation_history (
    message_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID REFERENCES conversation_sessions(conversation_id),
    student_id TEXT NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    facts_extracted INTEGER DEFAULT 0,
    intelligence_used TEXT[],
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

---

## 12. API Interface

### 12.1 Request/Response

```typescript
// Request
POST /api/agents/v2/chat
{
  agent_type: "assessment",
  student_id: "new-huda",
  student_name: "Huda",
  message: "I love computer science"
}

// Response
{
  response: "That's wonderful! Tell me more about what specifically draws you to computer science...",
  agent_type: "assessment",
  student_id: "new-huda",
  phase: "2",
  metadata: {
    agent_id: "assessment",
    agent_name: "AssessmentAgentV2",
    citations: {
      intel_types: [3 types],
      frameworks_applied: [3-4 frameworks],
      eq_profile_applied: true,
      eq_stats: {...},
      provenance: [2 sources]
    },
    conversation_stats: {
      conversation_id: "uuid",
      total_messages: 24,
      user_messages: 12,
      assistant_messages: 12,
      total_facts_extracted: 150,
      started_at: "2025-11-17T...",
      last_message_at: "2025-11-17T..."
    },
    suggested_responses: [
      {text: "Let me share a specific example...", value: "example"},
      {text: "I'm not sure, can you help me think through this?", value: "help"},
      {text: "Can we come back to this question?", value: "skip"}
    ],
    debug_traces: [197 events]
  }
}
```

---

## 13. Error Handling

### 13.1 Graceful Degradation

```python
# v3.3.3: Graceful fact kind handling
try:
    await state.add_facts([fact])
except FactValidationError as e:
    self.logger.warning(f"[INVALID_FACT_KIND] Skipping invalid fact: {e}")
    continue  # Don't crash, just skip

# Citation building error handling
try:
    citations = self._build_citations(facts_count)
except Exception as e:
    self.logger.error(f"[CITATIONS] Error building citations: {e}")
    citations = {
        'intel_types': [],
        'frameworks_applied': [],
        'eq_profile_applied': False,
        'eq_stats': {},
        'provenance': []
    }
```

---

## 14. Performance

### 14.1 Latency Breakdown

```
Total Request: 6-8 seconds

Step 1: Load State          ~10ms
Step 2: Phase Progression   ~1ms
Step 3: Escape Hatch        ~1ms
Step 4: Extract Facts       ~2-3 seconds (LLM)
Step 5: Orchestrate Types   ~1ms (Python)
Step 6: Select Response     ~1ms
Step 7: Generate Bubbles    ~1ms
Step 8: EQ Enhancement      ~4-5 seconds (LLM)
Step 9: Prepend Transition  ~0ms
Step 10: Persist State      ~15ms
Step 11: Build Citations    ~5ms
Step 12: Return Response    ~1ms
```

---

## 15. Testing

### 15.1 Manual Test Checklist

```
✅ Welcome message displays
✅ User can send message
✅ Facts extracted correctly
✅ Phase progression works ("next" command)
✅ Phases 3 & 4 ask questions (v3.3.4)
✅ Citation cards display 3 intel types (v3.3.5)
✅ Smart bubbles display 3 suggestions (v3.3.0)
✅ EQ enhancement applied
✅ Question loop prevention works
✅ Conversation stats update
✅ Debug traces generated
```

---

**END OF DOCUMENT**
