# Assessment Agent - Modification Guide

**Version:** v3.1.0
**Date:** 2025-11-17
**Purpose:** Definitive guide to which files control which aspects of assessment flow

---

## Quick Reference Table

| What You Want to Change | Primary File(s) | Secondary File(s) | Database Changes? |
|------------------------|-----------------|-------------------|-------------------|
| **Question sequence/order** | `type_080_assessment_flow.py` | - | No |
| **Phase progression gates** | `assessment_agent_v2.py` (lines 95-120) | - | No |
| **Required vs optional facts** | `type_080_assessment_flow.py` (lines 109-153) | - | No |
| **Add new fact types** | - | - | ✅ YES (`fact_kinds` table) |
| **Question text/wording** | `type_080_assessment_flow.py` (lines 436-609) | `eq_enhancement_service.py` | No |
| **Missing fact handling** | `type_080_assessment_flow.py` + `assessment_agent_v2.py` | - | No |
| **Wrong fact validation** | `fact_store.py` (lines 227-286) | - | Maybe (`fact_kinds` constraints) |
| **Intelligence type execution conditions** | `assessment_orchestrator.py` + individual type files | - | No |
| **Fact extraction logic** | `assessment_agent_v2.py` (lines 1030-1350) | - | No |
| **Context acknowledgment logic** | `assessment_agent_v2.py` (lines 1795-1853) | `request_state.py` | No |

---

## 1. Changing Question Sequence/Order

### What This Controls:
- Which questions are asked first
- Order of phases (DISCOVERY → NARRATIVE → STRATEGY → TIME)
- Priority of questions within a phase (P0 > P1 > P2)

### Primary File: `backend/intelligence/types/type_080_assessment_flow.py`

#### A. Change Phase Order

**Location:** Lines 156-161

```python
# CURRENT ORDER
self.PHASE_ORDER = [
    AssessmentPhase.DISCOVERY,    # 1st
    AssessmentPhase.NARRATIVE,    # 2nd
    AssessmentPhase.STRATEGY,     # 3rd
    AssessmentPhase.TIME          # 4th
]

# EXAMPLE: Start with strategy first
self.PHASE_ORDER = [
    AssessmentPhase.STRATEGY,     # Ask about goals/colleges FIRST
    AssessmentPhase.DISCOVERY,    # Then learn about student
    AssessmentPhase.NARRATIVE,    # Then get their story
    AssessmentPhase.TIME          # Finally execution plan
]
```

**Impact:** Completely reorders which questions come first

---

#### B. Change Question Priority Within a Phase

**Location:** Lines 436-609 (question bank)

```python
# CURRENT: Grade is P0 (highest priority)
"grade": {
    "question": "What grade are you in right now?",
    "category": "Academic Foundation",
    "priority": "P0",  # ← Change this
    "rationale": "Essential baseline for timeline planning"
}

# CHANGE TO: Grade is P1 (lower priority)
"grade": {
    "question": "What grade are you in right now?",
    "category": "Academic Foundation",
    "priority": "P1",  # ← Now asked AFTER P0 questions
    "rationale": "Essential baseline for timeline planning"
}
```

**Impact:** P0 questions asked first, then P1, then P2

---

#### C. Add New Questions to a Phase

**Location:** Lines 436-609 (inside phase-specific question bank)

```python
AssessmentPhase.DISCOVERY: {
    # ... existing questions ...

    # NEW QUESTION (add here)
    "test_scores": {
        "question": "Have you taken the SAT or ACT? If so, what scores did you get?",
        "category": "Academic Foundation",
        "priority": "P0",  # High priority
        "rationale": "Critical for competitiveness assessment"
    }
}
```

**Also Update:** Lines 109-153 (add to required_data or optional_data)

```python
AssessmentPhase.DISCOVERY: {
    "required_data": [
        "grade", "high_school", "interests", "activities",
        "target_major", "target_colleges",
        "test_scores"  # ← Add here if mandatory
    ],
    "optional_data": [
        "personality_type", "friend_group_size", "career_goals"
        # OR add here if optional
    ],
    "completion_threshold": 0.7
}
```

**Impact:** New question will be asked when field is missing

---

#### D. Remove Questions from a Phase

**Location:** Lines 109-153 (remove from required_data or optional_data)

```python
# BEFORE
"required_data": [
    "grade", "high_school", "interests", "activities",
    "target_major", "target_colleges"  # ← Want to remove this
]

# AFTER
"required_data": [
    "grade", "high_school", "interests", "activities",
    "target_major"  # ← Removed target_colleges
]
```

**Also:** Remove from question bank (lines 436-609)

**Impact:** Question will never be asked, field not required for phase completion

---

## 2. Changing Phase Progression Gates

### What This Controls:
- When student advances from Phase 1 → 2 → 3 → 4
- Minimum fact requirements per phase
- Layer progression (27 layers)

### Primary File: `backend/agents/assessment_agent_v2.py`

#### A. Change Minimum Fact Requirements

**Location:** Lines 95-120

```python
# CURRENT GATES
PHASES = {
    1: {
        'name': 'Introduction',
        'goal': 'Build rapport and gather basic profile',
        'layers': [1, 2, 3],
        'min_facts': 10  # ← Advance to Phase 2 when facts >= 10
    },
    2: {
        'name': 'Core Assessment',
        'goal': 'Systematic data collection across all categories',
        'layers': list(range(4, 15)),
        'min_facts': 40  # ← Advance to Phase 3 when facts >= 40
    },
    3: {
        'name': 'Deep Dive',
        'goal': 'Probe for nuance, authenticity, and hidden strengths',
        'layers': list(range(15, 24)),
        'min_facts': 65  # ← Advance to Phase 4 when facts >= 65
    },
    4: {
        'name': 'Synthesis',
        'goal': 'Validate profile, identify gaps, prepare for transition',
        'layers': list(range(24, 28)),
        'min_facts': 75  # ← Complete when facts >= 75
    }
}

# EXAMPLE: Make assessment faster (lower thresholds)
PHASES = {
    1: {
        'name': 'Introduction',
        'layers': [1, 2, 3],
        'min_facts': 5  # ← Only need 5 facts to advance
    },
    2: {
        'name': 'Core Assessment',
        'layers': list(range(4, 15)),
        'min_facts': 20  # ← Reduced from 40
    },
    # ... etc
}

# EXAMPLE: Make assessment more thorough (higher thresholds)
PHASES = {
    1: {
        'min_facts': 15  # ← Need MORE facts before advancing
    },
    2: {
        'min_facts': 60  # ← Much deeper data collection
    },
    # ... etc
}
```

**Impact:** Changes when student progresses through assessment phases

---

#### B. Change Layer Assignments

**Location:** Lines 95-120 (same PHASES dict)

```python
# CURRENT: Phase 2 has layers 4-14 (11 layers)
'layers': list(range(4, 15))  # [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]

# EXAMPLE: Make Phase 2 shorter (fewer layers)
'layers': list(range(4, 10))  # [4, 5, 6, 7, 8, 9] - only 6 layers

# EXAMPLE: Make Phase 2 longer (more layers)
'layers': list(range(4, 20))  # [4, 5, ... 19] - 16 layers
```

**Impact:** Affects how quickly student moves through assessment

---

#### C. Add Logic for Conditional Phase Advancement

**Location:** Lines ~810-820 (in `_check_phase_advancement()` method)

**Current Implementation:**
```python
async def _check_phase_advancement(self):
    """Check if student should advance to next phase"""
    current_phase_config = self.PHASES.get(self.current_phase)

    # Check if ready to advance
    if self.facts_collected >= current_phase_config['min_facts']:
        if self.current_phase < 4:  # Not on last phase
            self.current_phase += 1
            self.current_layer = self.PHASES[self.current_phase]['layers'][0]
            logger.info(f"[PHASE] Advanced to Phase {self.current_phase}")
```

**Example Addition: Require BOTH facts AND specific fact types**
```python
async def _check_phase_advancement(self):
    """Check if student should advance to next phase"""
    current_phase_config = self.PHASES.get(self.current_phase)

    # Check fact count
    has_enough_facts = self.facts_collected >= current_phase_config['min_facts']

    # ✅ NEW: Also check for specific required facts
    if self.current_phase == 1:
        # Phase 1 → 2: Must have grade, school, interests, activities
        has_required = await self._has_required_facts([
            'profile_grade_level',
            'context_educational_setting',
            'interests_academic_subject',
            'activities_project'
        ])
        can_advance = has_enough_facts and has_required
    else:
        can_advance = has_enough_facts

    if can_advance and self.current_phase < 4:
        self.current_phase += 1
        self.current_layer = self.PHASES[self.current_phase]['layers'][0]
        logger.info(f"[PHASE] Advanced to Phase {self.current_phase}")

async def _has_required_facts(self, required_kinds: List[str]) -> bool:
    """Check if all required fact kinds exist"""
    facts = await self.state.get_facts()
    fact_kinds = [f.kind for f in facts.facts]
    return all(kind in fact_kinds for kind in required_kinds)
```

**Impact:** More sophisticated advancement logic (not just count, but specific facts)

---

## 3. Changing Required vs Optional Facts

### What This Controls:
- Which facts MUST be collected for phase completion
- Which facts are nice-to-have but not blocking
- Completion thresholds (70% vs 75% vs 100%)

### Primary File: `backend/intelligence/types/type_080_assessment_flow.py`

#### A. Make Optional Fact Required (or vice versa)

**Location:** Lines 109-153

```python
# CURRENT: career_goals is OPTIONAL
AssessmentPhase.DISCOVERY: {
    "required_data": [
        "grade", "high_school", "interests", "activities",
        "target_major", "target_colleges"
    ],
    "optional_data": [
        "personality_type", "friend_group_size", "career_goals"  # ← Optional
    ],
    "completion_threshold": 0.7
}

# CHANGE: Make career_goals REQUIRED
AssessmentPhase.DISCOVERY: {
    "required_data": [
        "grade", "high_school", "interests", "activities",
        "target_major", "target_colleges",
        "career_goals"  # ← Moved to required
    ],
    "optional_data": [
        "personality_type", "friend_group_size"
    ],
    "completion_threshold": 0.7
}
```

**Impact:** Phase won't complete until career_goals is collected

---

#### B. Change Completion Threshold

**Location:** Lines 109-153 (same place, different field)

```python
# CURRENT: DISCOVERY requires 70% of required fields
AssessmentPhase.DISCOVERY: {
    "required_data": [
        "grade", "high_school", "interests", "activities",
        "target_major", "target_colleges"  # 6 total
    ],
    "completion_threshold": 0.7  # Need 4.2 → rounds to 5 of 6
}

# EXAMPLE: Make DISCOVERY stricter (need ALL required fields)
AssessmentPhase.DISCOVERY: {
    "required_data": [ ... ],  # 6 total
    "completion_threshold": 1.0  # Need 6 of 6 (100%)
}

# EXAMPLE: Make DISCOVERY more lenient (need only half)
AssessmentPhase.DISCOVERY: {
    "required_data": [ ... ],  # 6 total
    "completion_threshold": 0.5  # Need 3 of 6 (50%)
}
```

**Impact:** Changes how "complete" a phase needs to be before advancing

---

#### C. Add New Required Field

**Steps:**

1. **Add to required_data** (type_080_assessment_flow.py, lines 109-153)
```python
"required_data": [
    "grade", "high_school", "interests", "activities",
    "gpa",  # ← NEW REQUIRED FIELD
    "test_scores"  # ← NEW REQUIRED FIELD
]
```

2. **Add question to question bank** (type_080_assessment_flow.py, lines 436-609)
```python
"gpa": {
    "question": "What's your current GPA?",
    "category": "Academic Foundation",
    "priority": "P0",
    "rationale": "Essential for competitiveness assessment"
}
```

3. **Add semantic mapping** (type_080_assessment_flow.py, lines 311-322)
```python
mappings = {
    "activities": [...],
    "interests": [...],
    "gpa": ["gpa", "gpa_unweighted", "gpa_weighted", "profile_gpa"],  # ← NEW
    "test_scores": ["sat_total", "act_composite", "sat_total_score"]  # ← NEW
}
```

**Impact:** These fields must be collected before phase completes

---

## 4. Adding New Fact Types

### What This Controls:
- Creating entirely new fact categories
- Enabling storage of new data points
- Validation rules for new facts

### Files to Modify:

#### A. Database Migration (REQUIRED)

**File:** Create new migration file `backend/migrations/XXX_add_new_fact_kinds.sql`

```sql
-- Add new fact kinds to fact_kinds table
INSERT INTO fact_kinds (kind, description) VALUES
('test_prep_hours', 'Hours spent on test preparation per week'),
('parent_education_level', 'Highest education level of parents'),
('family_income_bracket', 'Family income bracket for financial aid');

-- Example with constraints
INSERT INTO fact_kinds (kind, description) VALUES
('legacy_status', 'Whether student has legacy connections');

-- Add validation constraint (optional)
ALTER TABLE vital_facts
ADD CONSTRAINT check_legacy_status
CHECK (kind != 'legacy_status' OR value IN ('yes', 'no', 'unknown'));
```

**Run Migration:**
```bash
psql ivylevel < backend/migrations/XXX_add_new_fact_kinds.sql
```

---

#### B. Update TYPE-080 Question Bank

**File:** `backend/intelligence/types/type_080_assessment_flow.py`

**Add to required_data/optional_data** (lines 109-153):
```python
AssessmentPhase.STRATEGY: {
    "required_data": [
        # ... existing ...
        "legacy_status"  # ← NEW FIELD
    ]
}
```

**Add to question bank** (lines 436-609):
```python
AssessmentPhase.STRATEGY: {
    # ... existing questions ...

    "legacy_status": {
        "question": "Do you have any legacy connections at your target schools? (Parents, siblings who attended)",
        "category": "Strategic Positioning",
        "priority": "P1",
        "rationale": "Legacy status affects admission strategy"
    }
}
```

**Add semantic mapping** (lines 311-322):
```python
mappings = {
    # ... existing mappings ...
    "legacy_status": ["legacy_status", "legacy_connections", "family_alumni"]
}
```

---

#### C. Update Fact Extraction Logic (Optional)

**File:** `backend/agents/assessment_agent_v2.py`

**Add regex pattern** (lines 1066-1165):
```python
def _regex_extract(self, student_id: str, message: str) -> List[Dict[str, Any]]:
    """Extract facts using regex patterns"""
    facts = []
    message_lower = message.lower()

    # ... existing patterns ...

    # ✅ NEW: Legacy status pattern
    if any(word in message_lower for word in ['legacy', 'parent attended', 'sibling attended']):
        facts.append({
            'student_id': student_id,
            'kind': 'legacy_status',
            'value': 'yes',
            'confidence': 0.8,
            'extraction_source': 'regex'
        })

    return facts
```

**Add LLM extraction hint** (lines 1167-1350):
```python
async def _llm_extract(self, student_id: str, message: str, existing_facts: FactSet) -> List[Dict[str, Any]]:
    """Extract facts using LLM"""

    system_prompt = f"""...

    Available fact types:
    - profile_grade_level
    - gpa_unweighted
    - legacy_status  ← ADD NEW TYPE HERE
    - ... (all 104 types)

    ..."""
```

---

## 5. Changing Question Text/Wording

### What This Controls:
- Exact wording of questions
- Tone and style of questions
- EQ enhancement patterns

### Files to Modify:

#### A. Base Question Text

**File:** `backend/intelligence/types/type_080_assessment_flow.py`

**Location:** Lines 436-609 (question bank)

```python
# CURRENT WORDING
"interests": {
    "question": "What subjects make you lose track of time? What topics do you find yourself researching outside of class?",
    # ...
}

# CHANGE WORDING
"interests": {
    "question": "Tell me about your academic passions. What gets you excited to learn?",
    # ...
}
```

**Impact:** Changes base question before EQ enhancement

---

#### B. EQ Enhancement Patterns

**File:** `backend/services/eq/eq_enhancement_service.py`

**Location:** Lines ~150-250 (prompt templates)

```python
# CURRENT EQ ENHANCEMENT PROMPT
enhancement_prompt = f"""You are Jenny, a warm college admissions coach.

Enhance this question to be more conversational and empathetic:
"{raw_question}"

Guidelines:
- Add warmth and encouragement
- Make it feel like a conversation, not an interrogation
- Show genuine curiosity about the student
"""

# EXAMPLE: Change tone to be more direct
enhancement_prompt = f"""You are a direct, no-nonsense college advisor.

Make this question clear and concise:
"{raw_question}"

Guidelines:
- Be direct and efficient
- Remove unnecessary pleasantries
- Get to the point quickly
"""
```

**Impact:** Changes how ALL questions are enhanced (global tone shift)

---

#### C. Question-Specific EQ Overrides

**File:** `backend/services/eq/eq_enhancement_service.py`

**Add method to override specific questions:**

```python
async def enhance_question(self, question: str, student_id: str) -> str:
    """Enhance question with coaching tone"""

    # ✅ NEW: Question-specific overrides
    overrides = {
        "What grade are you in?": "I'd love to know where you are in your academic journey - what grade are you currently in?",
        "What school do you attend?": "To give you the best guidance, I need to understand your environment - what school do you currently attend?"
    }

    # Check for override
    if question in overrides:
        return overrides[question]

    # Otherwise, use LLM enhancement
    return await self._enhance_with_llm(question, student_id)
```

**Impact:** Specific questions get custom wording, others use LLM

---

## 6. Handling Missing Required Facts

### What This Controls:
- What happens when user doesn't answer a question
- How many times to retry same question
- When to skip vs when to insist

### Files to Modify:

#### A. Question Repetition Logic

**File:** `backend/agents/assessment_agent_v2.py`

**Location:** Lines ~1400-1460 (in `_select_response_from_orchestration`)

**Current Behavior:** Asks same question until answered

```python
# TYPE-080 returns questions for missing data
adaptive_questions = orchestration_result.adaptive_questions

if adaptive_questions:
    # Select highest priority question
    selected_question = await self._select_priority_question(
        adaptive_questions
    )
    # ← This will keep asking same question
```

**Example Change: Give up after 3 attempts**

```python
async def _select_response_from_orchestration(self, ...):
    # Get question from TYPE-080
    selected_question = await self._select_priority_question(
        orchestration_result.adaptive_questions
    )

    # ✅ NEW: Check if question asked too many times
    question_count = await self._get_question_ask_count(selected_question)

    if question_count >= 3:
        # Asked 3 times already, move to next priority
        logger.warning(f"[QUESTION] Asked '{selected_question}' 3 times, skipping")

        # Mark this question as "skipped" and get next one
        next_question = await self._get_next_priority_question(
            orchestration_result.adaptive_questions,
            skip=[selected_question]
        )

        if next_question:
            selected_question = next_question
        else:
            # No more questions, generate encouragement
            return "I sense you might not be ready to share some details yet, and that's okay. Let's focus on what you're comfortable discussing."

    return selected_question

async def _get_question_ask_count(self, question: str) -> int:
    """Count how many times this question was asked"""
    query = """
        SELECT COUNT(*) as count
        FROM question_history
        WHERE student_id = $1
          AND normalized_question = $2
    """
    result = await execute_one(query, self.student_id, normalize_question(question))
    return result['count'] if result else 0
```

**Impact:** Prevents infinite loop on same question

---

#### B. Alternative Phrasing After Failed Attempt

**File:** `backend/intelligence/types/type_080_assessment_flow.py`

**Add alternative phrasings to question bank:**

```python
"core_values": {
    "question": "What principles guide your decisions? What do you stand for?",
    "category": "Core Values",
    "priority": "P0",
    "rationale": "Essential for narrative coherence",

    # ✅ NEW: Alternative phrasings
    "alternatives": [
        "What matters most to you when making important decisions?",
        "If you had to describe your personal values in a few words, what would they be?",
        "What causes or beliefs are you passionate about?"
    ]
}
```

**Update selection logic in assessment_agent_v2.py:**

```python
async def _select_priority_question(self, questions):
    """Select question with alternative phrasing if asked before"""

    selected = questions[0]  # Highest priority

    # Check if asked before
    question_count = await self._get_question_ask_count(selected.question)

    if question_count > 0:
        # Use alternative phrasing
        alternatives = selected.metadata.get('alternatives', [])
        if alternatives and question_count <= len(alternatives):
            # Use alternative based on attempt count
            selected.question = alternatives[question_count - 1]
            logger.info(f"[QUESTION] Using alternative phrasing (attempt #{question_count + 1})")

    return selected
```

**Impact:** Same question asked differently each time

---

#### C. Graceful Skipping

**File:** `backend/agents/assessment_agent_v2.py`

**Add method to mark field as "user_declined":**

```python
async def _handle_declined_question(self, data_key: str):
    """Mark a field as declined by user"""

    # Store a special fact indicating user declined
    await self.state.add_facts([{
        'kind': 'context_user_declined',
        'value': data_key,
        'confidence': 1.0,
        'extraction_source': 'system'
    }])

    logger.info(f"[QUESTION] User declined to answer: {data_key}")
```

**Update TYPE-080 to skip declined fields:**

```python
def _calculate_phase_status(self, phase, facts):
    """Calculate status for a single phase"""

    # Get declined fields
    declined_fields = [
        f.value for f in facts.facts
        if f.kind == 'context_user_declined'
    ]

    # Filter out declined from required
    required_data = [
        field for field in self.PHASE_REQUIREMENTS[phase]['required_data']
        if field not in declined_fields
    ]

    # Calculate completion ignoring declined fields
    # ...
```

**Impact:** User can permanently skip certain questions

---

## 7. Handling Wrong/Invalid Facts

### What This Controls:
- Validation of fact values
- What happens when student gives impossible data
- How to correct mistakes

### Files to Modify:

#### A. Fact Validation Rules

**File:** `backend/primitives/fact_store.py`

**Location:** Lines ~290-350 (in `_validate_fact` method)

**Current Implementation:**
```python
async def _validate_fact(self, kind: str, value: str):
    """Validate fact before storing"""

    # Check kind exists
    query = "SELECT kind FROM fact_kinds WHERE kind = $1"
    result = await execute_one(query, kind)

    if not result:
        raise FactValidationError(f"Unknown fact kind: {kind}")

    # Basic validation
    if not value or not value.strip():
        raise FactValidationError(f"Empty value for {kind}")
```

**Example Addition: Value Range Validation**

```python
async def _validate_fact(self, kind: str, value: str):
    """Validate fact before storing"""

    # Check kind exists
    query = "SELECT kind FROM fact_kinds WHERE kind = $1"
    result = await execute_one(query, kind)

    if not result:
        raise FactValidationError(f"Unknown fact kind: {kind}")

    # ✅ NEW: Value range validation
    validation_rules = {
        'profile_grade_level': {
            'type': 'int',
            'min': 9,
            'max': 12,
            'error': "Grade must be between 9 and 12"
        },
        'gpa_unweighted': {
            'type': 'float',
            'min': 0.0,
            'max': 4.0,
            'error': "Unweighted GPA must be between 0.0 and 4.0"
        },
        'sat_total_score': {
            'type': 'int',
            'min': 400,
            'max': 1600,
            'error': "SAT score must be between 400 and 1600"
        },
        'act_composite': {
            'type': 'int',
            'min': 1,
            'max': 36,
            'error': "ACT score must be between 1 and 36"
        }
    }

    if kind in validation_rules:
        rule = validation_rules[kind]

        try:
            if rule['type'] == 'int':
                value_num = int(value)
            elif rule['type'] == 'float':
                value_num = float(value)

            if value_num < rule['min'] or value_num > rule['max']:
                raise FactValidationError(rule['error'])

        except ValueError:
            raise FactValidationError(f"{kind} must be a {rule['type']}")

    # Basic validation
    if not value or not value.strip():
        raise FactValidationError(f"Empty value for {kind}")
```

**Impact:** Invalid facts rejected during storage

---

#### B. Database Constraints

**File:** Create migration `backend/migrations/XXX_add_fact_constraints.sql`

```sql
-- Add CHECK constraints to vital_facts table

-- Grade level must be 9-12
ALTER TABLE vital_facts
ADD CONSTRAINT check_grade_level
CHECK (
    kind != 'profile_grade_level'
    OR (value::int >= 9 AND value::int <= 12)
);

-- GPA must be 0.0-4.0 for unweighted
ALTER TABLE vital_facts
ADD CONSTRAINT check_gpa_unweighted
CHECK (
    kind != 'gpa_unweighted'
    OR (value::numeric >= 0.0 AND value::numeric <= 4.0)
);

-- SAT must be 400-1600
ALTER TABLE vital_facts
ADD CONSTRAINT check_sat_total
CHECK (
    kind != 'sat_total_score'
    OR (value::int >= 400 AND value::int <= 1600)
);

-- ACT must be 1-36
ALTER TABLE vital_facts
ADD CONSTRAINT check_act_composite
CHECK (
    kind != 'act_composite'
    OR (value::int >= 1 AND value::int <= 36)
);
```

**Impact:** Database enforces validation at storage level

---

#### C. Fact Correction Flow

**File:** `backend/agents/assessment_agent_v2.py`

**Add method to correct wrong facts:**

```python
async def _handle_fact_correction(
    self,
    student_message: str,
    state: 'RequestStateManager'
):
    """Detect and handle fact corrections"""

    # Detect correction phrases
    correction_phrases = [
        "actually", "i meant", "correction", "sorry i said",
        "wrong", "mistake", "i misspoke"
    ]

    is_correction = any(phrase in student_message.lower() for phrase in correction_phrases)

    if is_correction:
        logger.info("[CORRECTION] Detected fact correction attempt")

        # Extract what fact is being corrected
        # Example: "Actually, my GPA is 3.8, not 3.6"

        # Use LLM to identify which fact + new value
        correction_prompt = f"""Student said: "{student_message}"

This appears to be a correction of previous information. Identify:
1. Which fact kind is being corrected
2. What the new value should be

Return JSON: {{"fact_kind": "...", "new_value": "...", "confidence": 0.0-1.0}}"""

        result = await self.claude_client.chat(
            system=correction_prompt,
            messages=[{"role": "user", "content": student_message}]
        )

        # Parse result and update fact
        correction_data = json.loads(result.text)

        if correction_data['confidence'] > 0.7:
            # Delete old fact
            await self._delete_fact(
                student_id=state.student_id,
                kind=correction_data['fact_kind']
            )

            # Store corrected fact
            await state.add_facts([{
                'kind': correction_data['fact_kind'],
                'value': correction_data['new_value'],
                'confidence': correction_data['confidence'],
                'extraction_source': 'correction'
            }])

            logger.info(f"[CORRECTION] Updated {correction_data['fact_kind']} to {correction_data['new_value']}")

            return True

    return False

async def _delete_fact(self, student_id: str, kind: str):
    """Delete a fact (for corrections)"""
    query = """
        DELETE FROM vital_facts
        WHERE student_id = $1 AND kind = $2
    """
    await execute_update(query, student_id, kind)
```

**Impact:** User can correct mistakes naturally

---

## 8. Changing Intelligence Type Execution Conditions

### What This Controls:
- When TYPE-081, TYPE-082, etc. execute
- Minimum requirements for each intelligence type
- Execution order/priority

### File: `backend/core/assessment_orchestrator.py`

**Location:** Lines ~200-350 (in `orchestrate()` method)

**Current Logic:**
```python
async def orchestrate(self, student_id, message, facts, phase, layer, context):
    """Execute all intelligence types conditionally"""

    # TYPE-080: ALWAYS executes
    type_080_result = await self._execute_type('TYPE-080', input_data)

    # TYPE-081: Execute if has core academic facts
    if self._should_execute_type_081(facts):
        type_081_result = await self._execute_type('TYPE-081', input_data)

    # TYPE-082: Execute if TYPE-081 ran and ivyscore < 90
    if type_081_result and type_081_result.metadata.get('ivyscore', 0) < 90:
        type_082_result = await self._execute_type('TYPE-082', input_data)

    # ... etc
```

**Example Change: Execute TYPE-081 earlier (with fewer facts)**

```python
def _should_execute_type_081(self, facts: Dict) -> bool:
    """Determine if TYPE-081 should execute"""

    # CURRENT: Need 25+ facts AND core academic
    fact_count = len(facts.get('all_facts', []))
    has_gpa = 'gpa_unweighted' in facts or 'gpa_weighted' in facts
    has_test_scores = 'sat_total_score' in facts or 'act_composite' in facts

    return fact_count >= 25 and has_gpa and has_test_scores

# CHANGE TO: Execute with only 15 facts
def _should_execute_type_081(self, facts: Dict) -> bool:
    """Determine if TYPE-081 should execute"""

    fact_count = len(facts.get('all_facts', []))
    has_gpa = 'gpa_unweighted' in facts or 'gpa_weighted' in facts
    has_test_scores = 'sat_total_score' in facts or 'act_composite' in facts or 'test_not_taken' in facts

    # ✅ CHANGED: Lower threshold from 25 → 15
    return fact_count >= 15 and has_gpa and has_test_scores
```

**Impact:** IvyScore calculated earlier in assessment

---

## 9. Changing Fact Extraction Logic

### What This Controls:
- How student messages are parsed for facts
- Regex patterns for quick extraction
- LLM extraction for complex facts

### File: `backend/agents/assessment_agent_v2.py`

**Locations:**
- Lines 1066-1165: Regex extraction (`_regex_extract`)
- Lines 1167-1350: LLM extraction (`_llm_extract`)

#### A. Add New Regex Pattern

**Location:** Lines 1066-1165

```python
def _regex_extract(self, student_id: str, message: str) -> List[Dict[str, Any]]:
    """Extract facts using regex patterns"""
    facts = []
    message_lower = message.lower()

    # ... existing patterns ...

    # ✅ NEW PATTERN: Class rank
    rank_patterns = [
        r'rank.*?(\d+)\s*out of\s*(\d+)',  # "rank 5 out of 400"
        r'top\s*(\d+)%',  # "top 5%"
        r'(\d+)(?:st|nd|rd|th)\s*in my class'  # "5th in my class"
    ]

    for pattern in rank_patterns:
        match = re.search(pattern, message_lower)
        if match:
            if len(match.groups()) == 2:  # "5 out of 400"
                rank_num, total = match.groups()
                percentile = (int(rank_num) / int(total)) * 100
                facts.append({
                    'student_id': student_id,
                    'kind': 'class_rank_percentile',
                    'value': f"Top {percentile:.1f}%",
                    'confidence': 0.9,
                    'extraction_source': 'regex'
                })
            elif 'top' in pattern:  # "top 5%"
                percentile = match.group(1)
                facts.append({
                    'student_id': student_id,
                    'kind': 'class_rank_percentile',
                    'value': f"Top {percentile}%",
                    'confidence': 0.9,
                    'extraction_source': 'regex'
                })
            break

    return facts
```

**Impact:** Faster extraction for common patterns

---

#### B. Modify LLM Extraction Prompt

**Location:** Lines 1167-1350

```python
async def _llm_extract(self, student_id: str, message: str, existing_facts: FactSet):
    """Extract facts using LLM"""

    # Build fact taxonomy for LLM
    fact_taxonomy = """
    Available fact types (104 total):

    PROFILE:
    - profile_grade_level: Student's current grade (9-12)
    - profile_gender: Student's gender
    - gpa_unweighted: Unweighted GPA (0.0-4.0)
    - gpa_weighted: Weighted GPA

    ... (all 104 types)
    """

    # ✅ CURRENT PROMPT
    system_prompt = f"""Extract structured facts from student message.

{fact_taxonomy}

Rules:
- Only extract facts that are explicitly stated
- Use exact fact kinds from taxonomy
- Confidence: 0.0-1.0 based on certainty
"""

    # ✅ EXAMPLE: Make extraction more aggressive
    system_prompt = f"""Extract structured facts from student message.

{fact_taxonomy}

Rules:
- Extract both explicit AND implicit facts
- Infer reasonable facts from context
- Use exact fact kinds from taxonomy
- Confidence: 0.8+ for explicit, 0.5-0.7 for inferred
- Better to extract questionable facts (low confidence) than miss them
"""
```

**Impact:** Changes how aggressively LLM extracts facts

---

## 10. Changing Context Acknowledgment Logic (v3.1)

### What This Controls:
- When context-aware acknowledgments are generated
- How agent references prior conversation
- Threshold for substantial input

### File: `backend/agents/assessment_agent_v2.py`

**Location:** Lines 1412-1438 (context validation) + Lines 1795-1853 (acknowledgment generation)

#### A. Change Substantial Input Threshold

**Location:** Lines 1418-1419

```python
# CURRENT: User message must be > 10 chars
if len(user_message) > 10 and context_messages:
    # Generate context-aware acknowledgment

# CHANGE: Lower threshold to 5 chars
if len(user_message) > 5 and context_messages:
    # Generate acknowledgment for shorter inputs

# CHANGE: Add word count requirement
words = user_message.split()
if len(words) >= 3 and context_messages:
    # Require at least 3 words, not just characters
```

**Impact:** Changes when context acknowledgments trigger

---

#### B. Modify Acknowledgment Generation Prompt

**Location:** Lines 1795-1853 (in `_generate_context_acknowledgment`)

```python
# CURRENT PROMPT
system_prompt = f"""You are an expert college admissions counselor conducting an assessment.

The student just shared: "{user_message}"

Your task:
1. Briefly acknowledge what they shared (1-2 sentences) - show you heard them
2. Naturally transition to the next question: "{next_question}"

Be warm, specific, and make the flow feel conversational."""

# EXAMPLE: Make acknowledgments more concise
system_prompt = f"""You are a college admissions counselor.

The student just shared: "{user_message}"

Your task:
1. Acknowledge in ONE sentence (be brief)
2. Ask the next question: "{next_question}"

Be direct and efficient."""

# EXAMPLE: Make acknowledgments deeper
system_prompt = f"""You are Jenny, a warm college admissions coach.

The student just shared: "{user_message}"

Your task:
1. Acknowledge what they shared (2-3 sentences)
2. Reflect back what you heard
3. Connect to their earlier statements if relevant
4. Naturally transition to: "{next_question}"

Be warm, specific, and show deep listening."""
```

**Impact:** Changes style of context acknowledgments

---

## Summary Matrix

| Change Goal | Primary File | Lines | Database? | Complexity |
|-------------|-------------|-------|-----------|-----------|
| Question order | type_080_assessment_flow.py | 156-161 | No | Low |
| Question priority | type_080_assessment_flow.py | 436-609 | No | Low |
| Add questions | type_080_assessment_flow.py | 109-153, 436-609 | No | Medium |
| Phase gates | assessment_agent_v2.py | 95-120 | No | Low |
| Required fields | type_080_assessment_flow.py | 109-153 | No | Low |
| Completion threshold | type_080_assessment_flow.py | 109-153 | No | Low |
| New fact types | Multiple | Multiple | ✅ YES | High |
| Question wording | type_080_assessment_flow.py | 436-609 | No | Low |
| EQ tone | eq_enhancement_service.py | 150-250 | No | Medium |
| Missing fact handling | assessment_agent_v2.py | 1400-1460 | Maybe | High |
| Fact validation | fact_store.py | 290-350 | Maybe | Medium |
| Fact correction | assessment_agent_v2.py | New method | No | High |
| Intelligence conditions | assessment_orchestrator.py | 200-350 | No | Medium |
| Regex extraction | assessment_agent_v2.py | 1066-1165 | No | Low |
| LLM extraction | assessment_agent_v2.py | 1167-1350 | No | Medium |
| Context acknowledgment | assessment_agent_v2.py | 1795-1853 | No | Medium |

---

## Best Practices

1. **Always test changes with real student flow** - Don't just test in isolation
2. **Update documentation** - Keep this guide and architecture doc in sync
3. **Consider backwards compatibility** - Will existing students break?
4. **Check database migrations** - Required for new fact types or constraints
5. **Monitor logs** - Add debug traces for new logic
6. **Test edge cases** - What if user gives invalid input? Empty input? Long input?

---

**Version:** v3.1.0
**Last Updated:** 2025-11-17
**Status:** ✅ COMPLETE MODIFICATION GUIDE
