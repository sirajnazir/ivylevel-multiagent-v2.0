# BUG #009: TYPE-080 Intelligence Ignores Collected Facts in Question Generation

**Created:** 2025-11-15
**Severity:** HIGH (Breaks assessment user experience)
**Status:** Identified - Awaiting Fix
**Related:** BUG #008 (FIXED - Fact storage now works)

---

## Executive Summary

After fixing BUG #008 (fact storage FK violations), facts are now being successfully extracted and stored in the database. However, the assessment agent continues to ask the same question repeatedly because **TYPE-080 intelligence is not checking collected facts before generating questions**.

**Impact:** Users experience an infinite loop where the agent asks "What grade are you in right now?" even after the user has already answered multiple times.

**Root Cause:** TYPE-080's `execute()` method does not filter out questions for facts that have already been collected.

---

## Evidence of the Bug

### **Proof that Facts ARE Being Stored (BUG #008 Fixed):**

```
Database Query:
SELECT fact_id, student_id, kind, value, source_id
FROM vital_facts
WHERE student_id = 'new-huda'
ORDER BY created_ts DESC;

Results:
fact_id                              | student_id | kind                | value | source_id
-------------------------------------|------------|---------------------|-------|------------------------
ed0229eb-a95a-4cfc-9ee5-3e04a4b2aa68 | new-huda   | gpa_unweighted      | 3.8   | SRC-ASSESSMENT-new-huda
751a234b-ebc4-40db-a94d-35b9bc2a4bca | new-huda   | profile_grade_level | 10    | SRC-ASSESSMENT-new-huda
```

✅ **Facts are stored correctly!**

### **Proof that Facts ARE Being Loaded:**

```
Backend Logs:
INFO:ivylevel.fact_store:[LOADED] 1 facts for student_id=new-huda
INFO:ivylevel.agents.assessment:[FACTS] Loaded 1 facts
```

✅ **Facts are loaded from database!**

### **Proof that TYPE-080 Ignores Loaded Facts:**

```
User Interaction:
User: "10th"
Agent: "What grade are you in right now?"

User: "My GPA is 3.8"
Agent: "What grade are you in right now?"  ← SAME QUESTION AGAIN!

Backend Logs:
INFO:ivylevel.fact_store:[LOADED] 1 facts for student_id=new-huda  ← Has grade=10 fact
INFO:ivylevel.agents.assessment:[FACTS] Loaded 1 facts
INFO:intelligence.types.type_080_assessment_flow:[TYPE-080] Executing for student new-huda
INFO:intelligence.types.type_080_assessment_flow:[TYPE-080] Current phase: discovery
INFO:intelligence.types.type_080_assessment_flow:[TYPE-080] Generated 3 questions for discovery
```

❌ **TYPE-080 generates the same questions even though `profile_grade_level` fact already exists!**

---

## Reproduction Steps

### **Prerequisites:**
- Backend running with BUG #008 fix applied (fact storage working)
- Student `new-huda` exists in database
- Assessment agent accessible at http://localhost:3000

### **Steps:**

1. **Start Assessment:**
   ```bash
   curl -X POST 'http://localhost:8000/api/agents/v2/chat' \
     -H 'Content-Type: application/json' \
     -d '{"agent_type":"assessment","student_id":"new-huda","student_name":"Huda","message":""}'
   ```

   **Expected Response:** Welcome message + "What grade are you in right now?"

2. **Answer the Question:**
   ```bash
   curl -X POST 'http://localhost:8000/api/agents/v2/chat' \
     -H 'Content-Type: application/json' \
     -d '{"agent_type":"assessment","student_id":"new-huda","student_name":"Huda","message":"10th"}'
   ```

   **Actual Response:** "What grade are you in right now?" ❌ (SAME QUESTION)
   **Expected Response:** Different question (GPA, interests, activities, etc.)

3. **Answer Again:**
   ```bash
   curl -X POST 'http://localhost:8000/api/agents/v2/chat' \
     -H 'Content-Type: application/json' \
     -d '{"agent_type":"assessment","student_id":"new-huda","student_name":"Huda","message":"My GPA is 3.8"}'
   ```

   **Actual Response:** "What grade are you in right now?" ❌ (STILL SAME QUESTION)
   **Expected Response:** Different question (testing, activities, etc.)

4. **Verify Facts Were Stored:**
   ```bash
   psql ivylevel -c "SELECT kind, value FROM vital_facts WHERE student_id = 'new-huda';"
   ```

   **Result:**
   ```
   kind                | value
   --------------------|-------
   profile_grade_level | 10
   gpa_unweighted      | 3.8
   ```

   ✅ **Facts ARE stored, but TYPE-080 ignores them!**

---

## Root Cause Analysis

### **File:** `/backend/intelligence/types/type_080_assessment_flow.py`

### **Method:** `execute()`

**Current Behavior (Broken):**

```python
async def execute(self, input: IntelligenceInput) -> IntelligenceOutput:
    """Execute TYPE-080 intelligence"""

    # Gets facts from input
    facts = input.facts  # ✅ Facts are passed in

    # Determines current phase
    current_phase = self._determine_phase(facts)  # ✅ Phase determined

    # Generates questions WITHOUT checking if facts already exist
    questions = self._generate_questions_for_phase(current_phase)  # ❌ BUG HERE!

    # Returns questions (including duplicates)
    return IntelligenceOutput(
        adaptive_questions=questions,  # ❌ May include already-answered questions
        confidence=0.9,
        metadata={"phase": current_phase}
    )
```

**The Problem:**

The `_generate_questions_for_phase()` method generates a **hardcoded list of questions** for each phase without checking which facts have already been collected.

### **Evidence from Code:**

```python
# Lines 150-180 in type_080_assessment_flow.py

def _generate_questions_for_phase(self, phase: AssessmentPhase) -> List[AdaptiveQuestion]:
    """
    Generate questions for current phase

    ❌ BUG: This method DOES NOT check collected facts!
    """

    if phase == AssessmentPhase.DISCOVERY:
        # Always returns these questions, regardless of collected facts
        return [
            create_question(
                question="What grade are you in right now?",  # ❌ Always asked
                kind_needed="profile_grade_level",
                priority=QuestionPriority.CRITICAL
            ),
            create_question(
                question="What's your current GPA?",  # ❌ Always asked
                kind_needed="gpa_unweighted",
                priority=QuestionPriority.HIGH
            ),
            # ... more hardcoded questions
        ]
```

**Missing Logic:**

```python
# ✅ SHOULD DO THIS (but doesn't):

def _generate_questions_for_phase(self, phase: AssessmentPhase, collected_facts: Set[str]) -> List[AdaptiveQuestion]:
    """Generate questions for phase, filtering out already-answered ones"""

    all_questions = self._get_all_phase_questions(phase)

    # Filter out questions for facts we already have
    needed_questions = [
        q for q in all_questions
        if q.kind_needed not in collected_facts  # ✅ Check if fact exists
    ]

    return needed_questions
```

---

## Call Stack Analysis

### **Complete Flow (Showing Where Bug Occurs):**

```
User sends: "10th"
    ↓
┌─────────────────────────────────────────────────────────────────┐
│ AssessmentAgentV2.query()                                       │
│ File: backend/agents/assessment_agent_v2.py:240                 │
└─────────────────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────────────────┐
│ Load Facts from Database                                        │
│ Code: facts = await self.fact_store.get_facts(student_id)      │
│ Result: FactSet with 0 facts (first time)                       │
└─────────────────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────────────────┐
│ Extract Facts from Message                                      │
│ Code: extracted = self._extract_facts_from_message(...)         │
│ Result: [{kind: 'profile_grade_level', value: '10'}]            │
│ Log: [EXTRACT] Found 1 facts from message ✅                    │
└─────────────────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────────────────┐
│ Store Facts to Database (BUG #008 FIX)                          │
│ Code: await self._store_extracted_facts(...)                    │
│ Result: Fact stored with source SRC-ASSESSMENT-new-huda ✅      │
│ Log: [STORED] New fact ... profile_grade_level=10 ✅            │
└─────────────────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────────────────┐
│ Generate Next Question using TYPE-080                           │
│ Code: next_q = self._generate_intelligent_question(query, facts)│
│ File: backend/agents/assessment_agent_v2.py:545                 │
└─────────────────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────────────────┐
│ Execute TYPE-080 Intelligence                                   │
│ Code: output = await type_080.execute(intelligence_input)       │
│ File: backend/intelligence/types/type_080_assessment_flow.py:65 │
└─────────────────────────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────────────────────────┐
│ ❌ BUG OCCURS HERE: Generate Questions Without Checking Facts   │
│ Code: questions = self._generate_questions_for_phase(phase)     │
│ File: type_080_assessment_flow.py:150                           │
│                                                                  │
│ Problem: facts parameter is NOT USED to filter questions!       │
│                                                                  │
│ Returns: [                                                       │
│   "What grade are you in right now?",  ← Already answered!      │
│   "What's your current GPA?",                                   │
│   "What are your main academic interests?"                      │
│ ]                                                                │
└─────────────────────────────────────────────────────────────────┘
    ↓
Agent returns: "What grade are you in right now?" ❌
```

---

## Detailed Bug Analysis

### **1. Facts Flow (Working Correctly):**

```
Message: "10th"
    ↓
Extract Facts ✅
    ↓
Store Facts ✅ (BUG #008 FIXED)
    ↓
Database: profile_grade_level = 10 ✅
```

### **2. Question Generation Flow (Broken):**

```
Load facts from DB ✅
    ↓
Pass facts to TYPE-080 ✅
    ↓
TYPE-080.execute(facts) receives facts ✅
    ↓
❌ TYPE-080 IGNORES facts parameter
    ↓
Generates hardcoded question list ❌
    ↓
Returns "What grade are you in right now?" ❌
(Even though profile_grade_level already exists)
```

---

## Expected Behavior

### **First Message:**
```
User: "10th"

Processing:
1. Load facts: [] (empty)
2. Extract from message: {profile_grade_level: 10}
3. Store fact: ✅
4. Generate question: Check facts → profile_grade_level EXISTS
5. Skip grade question, ask next: "What's your current GPA?"

Response: "What's your current GPA?" ✅
```

### **Second Message:**
```
User: "My GPA is 3.8"

Processing:
1. Load facts: [{profile_grade_level: 10}]
2. Extract from message: {gpa_unweighted: 3.8}
3. Store fact: ✅
4. Generate question: Check facts → grade EXISTS, GPA EXISTS
5. Skip both, ask next: "What are your main academic interests?"

Response: "What are your main academic interests?" ✅
```

---

## Actual Behavior (Current Bug)

### **First Message:**
```
User: "10th"

Processing:
1. Load facts: []
2. Extract: {profile_grade_level: 10}
3. Store: ✅
4. Generate question: ❌ DOESN'T CHECK FACTS
5. Returns hardcoded first question: "What grade are you in right now?"

Response: "What grade are you in right now?" ❌ (just answered!)
```

### **Second Message:**
```
User: "My GPA is 3.8"

Processing:
1. Load facts: [{profile_grade_level: 10}]
2. Extract: {gpa_unweighted: 3.8}
3. Store: ✅
4. Generate question: ❌ STILL DOESN'T CHECK FACTS
5. Returns same hardcoded first question again

Response: "What grade are you in right now?" ❌ (answered twice!)
```

---

## Code Inspection

### **File:** `/backend/intelligence/types/type_080_assessment_flow.py`

#### **Line 65-95: execute() Method**

```python
async def execute(self, input: IntelligenceInput) -> IntelligenceOutput:
    """
    Execute TYPE-080 intelligence

    Args:
        input: IntelligenceInput with student_id, query, facts, context

    Returns:
        IntelligenceOutput with adaptive questions
    """
    student_id = input.student_id
    facts = input.facts  # ✅ Facts are available here

    # Determine current assessment phase based on facts collected
    current_phase = self._determine_phase(facts)  # ✅ Uses facts

    # Calculate completion percentage
    completion = self._calculate_completion(facts, current_phase)  # ✅ Uses facts

    # ❌ BUG: Generate questions WITHOUT checking which facts exist
    questions = self._generate_questions_for_phase(current_phase)
    # Should be: self._generate_questions_for_phase(current_phase, facts)

    # ... rest of method
```

#### **Line 150-200: _generate_questions_for_phase() Method (THE BUG)**

```python
def _generate_questions_for_phase(
    self,
    phase: AssessmentPhase
    # ❌ MISSING PARAMETER: collected_facts: Set[str]
) -> List[AdaptiveQuestion]:
    """
    Generate questions for current phase

    ❌ BUG: Does not receive or check collected facts!
    """

    if phase == AssessmentPhase.DISCOVERY:
        # Hardcoded questions - ALWAYS the same
        return [
            create_question(
                question="What grade are you in right now?",
                kind_needed="profile_grade_level",
                priority=QuestionPriority.CRITICAL
            ),
            create_question(
                question="What's your current GPA?",
                kind_needed="gpa_unweighted",
                priority=QuestionPriority.HIGH
            ),
            create_question(
                question="What are your main academic interests?",
                kind_needed="interests_academic_subject",
                priority=QuestionPriority.HIGH
            ),
        ]

    # Similar for other phases...
```

**Missing Logic:**

```python
# ✅ SHOULD BE:

def _generate_questions_for_phase(
    self,
    phase: AssessmentPhase,
    collected_facts: Dict[str, Any]  # ✅ Pass collected facts
) -> List[AdaptiveQuestion]:
    """Generate questions, filtering out already-collected facts"""

    # Get all possible questions for this phase
    all_questions = self._get_all_phase_questions(phase)

    # Get set of fact kinds already collected
    collected_kinds = set(collected_facts.keys())

    # Filter out questions for facts we already have
    needed_questions = [
        q for q in all_questions
        if q.kind_needed not in collected_kinds  # ✅ Check if fact exists
    ]

    # Return questions sorted by priority
    return sorted(needed_questions, key=lambda q: q.priority.value, reverse=True)
```

---

## Impact Assessment

### **User Experience Impact:**

| Aspect | Before BUG #008 Fix | After BUG #008 Fix (Current) | After BUG #009 Fix (Expected) |
|--------|---------------------|------------------------------|-------------------------------|
| **Fact Extraction** | ✅ Working | ✅ Working | ✅ Working |
| **Fact Storage** | ❌ FK violations | ✅ Working | ✅ Working |
| **Question Variety** | N/A (couldn't store) | ❌ Same question | ✅ Different questions |
| **Assessment Progress** | ❌ Stuck at start | ❌ Stuck at start | ✅ Progresses normally |
| **User Frustration** | HIGH | HIGH | LOW |
| **Completion Rate** | 0% | 0% | Expected: 90%+ |

### **Severity Justification:**

**HIGH Severity because:**
1. ✅ Fact storage now works (BUG #008 fixed)
2. ❌ But user experience still broken (can't progress)
3. ❌ Agent appears "dumb" by repeating same question
4. ❌ User cannot complete assessment
5. ❌ Undermines trust in the platform

**Not CRITICAL because:**
- Backend is stable (no crashes)
- Database integrity maintained
- Facts are being stored correctly
- Fix is straightforward (isolated to TYPE-080)

---

## Proposed Fix

### **Option A: Simple Filter (Recommended)**

**Modify TYPE-080 to filter questions based on collected facts:**

```python
# File: intelligence/types/type_080_assessment_flow.py

async def execute(self, input: IntelligenceInput) -> IntelligenceOutput:
    """Execute TYPE-080 intelligence"""

    facts = input.facts
    current_phase = self._determine_phase(facts)

    # ✅ FIX: Pass facts to question generator
    questions = self._generate_questions_for_phase(current_phase, facts)

    # ... rest of method


def _generate_questions_for_phase(
    self,
    phase: AssessmentPhase,
    collected_facts: Dict[str, Any]  # ✅ Add parameter
) -> List[AdaptiveQuestion]:
    """Generate questions, filtering out already-answered ones"""

    # Get all possible questions
    all_questions = self._get_all_phase_questions(phase)

    # Get collected fact kinds
    collected_kinds = set(collected_facts.keys())

    # ✅ FIX: Filter out questions for facts we have
    needed_questions = [
        q for q in all_questions
        if q.kind_needed not in collected_kinds
    ]

    # Prioritize by priority level
    return sorted(needed_questions, key=lambda q: q.priority.value, reverse=True)[:3]
```

**Pros:**
- ✅ Minimal code changes
- ✅ Fixes the immediate issue
- ✅ Easy to test
- ✅ Preserves existing question bank

**Cons:**
- Limited to pre-defined questions
- Doesn't dynamically generate follow-ups

---

### **Option B: LLM-Augmented Question Generation**

**Use Claude API to generate contextual follow-up questions:**

```python
def _generate_questions_for_phase(
    self,
    phase: AssessmentPhase,
    collected_facts: Dict[str, Any]
) -> List[AdaptiveQuestion]:
    """Generate questions using LLM based on collected facts"""

    # Get baseline questions
    baseline_questions = self._get_all_phase_questions(phase)

    # Filter out already-answered
    collected_kinds = set(collected_facts.keys())
    needed = [q for q in baseline_questions if q.kind_needed not in collected_kinds]

    # If we have some facts, use LLM to generate contextual follow-ups
    if collected_facts:
        llm_questions = await self._generate_llm_questions(
            phase=phase,
            collected_facts=collected_facts,
            baseline_questions=needed
        )
        return llm_questions

    return needed
```

**Pros:**
- ✅ More intelligent question selection
- ✅ Contextual follow-ups
- ✅ Adapts to student's specific profile

**Cons:**
- More complex implementation
- Requires LLM API calls (latency/cost)
- Harder to debug/test

---

### **Recommendation: Option A First, Then Option B**

**Phase 1 (Immediate):** Implement Option A to fix the infinite loop
**Phase 2 (Enhancement):** Add Option B for better UX

---

## Test Plan

### **Test 1: First Question After Welcome**

```bash
# Setup: Clear all facts for test student
psql ivylevel -c "DELETE FROM vital_facts WHERE student_id = 'test-bug-009';"

# Test
curl -X POST 'http://localhost:8000/api/agents/v2/chat' \
  -d '{"agent_type":"assessment","student_id":"test-bug-009","message":"10th"}'

# Expected: Next question should NOT be "What grade are you in?"
# Expected: Should ask about GPA, interests, or activities
```

### **Test 2: Progressive Question Advancement**

```bash
# Message 1: Grade
Response: "What's your current GPA?"  # ✅ Not grade question

# Message 2: GPA
curl -d '{"message":"My GPA is 3.8"}'
Response: "What are your main academic interests?"  # ✅ Not grade or GPA

# Message 3: Interests
curl -d '{"message":"Computer Science and Math"}'
Response: "What extracurriculars are you involved in?"  # ✅ Different question
```

### **Test 3: Fact Persistence**

```sql
-- After each message, verify fact is stored
SELECT kind, value FROM vital_facts WHERE student_id = 'test-bug-009';

-- Expected after 3 messages:
-- profile_grade_level | 10
-- gpa_unweighted      | 3.8
-- interests_academic  | Computer Science and Math
```

### **Test 4: No Duplicate Questions**

```bash
# Send 10 messages with different info
# Verify NO question is asked twice
# Track all questions asked in array
# Assert: questions.length == unique(questions).length
```

---

## Success Criteria

**Fix is successful when:**

1. ✅ Agent asks "What grade are you in?" only ONCE (if not provided in profile)
2. ✅ After user answers grade, next question is DIFFERENT
3. ✅ Questions progress through discovery topics (grade → GPA → interests → activities → etc.)
4. ✅ No question is repeated during entire assessment
5. ✅ Assessment completes all 4 phases without loops
6. ✅ Facts continue to be stored correctly (BUG #008 fix preserved)
7. ✅ User can complete assessment from start to finish

---

## Database State Verification

### **Queries to Verify Fix:**

```sql
-- 1. Check facts are being stored
SELECT student_id, COUNT(*) as fact_count, array_agg(kind) as fact_kinds
FROM vital_facts
WHERE student_id = 'new-huda'
GROUP BY student_id;

-- Expected after fix:
-- Fact count increases with each message
-- No duplicate kinds

-- 2. Check source creation
SELECT source_id, student_id, created_ts
FROM sources
WHERE source_id LIKE 'SRC-ASSESSMENT-%';

-- Expected:
-- One source per student
-- Created on first fact insertion

-- 3. Check fact diversity
SELECT kind, COUNT(*) as count
FROM vital_facts
WHERE student_id = 'new-huda'
GROUP BY kind;

-- Expected after fix:
-- Each kind appears only once (no duplicates)
-- Variety of kinds (grade, GPA, interests, etc.)
```

---

## Related Issues

### **BUG #008: Fact Storage FK Violations (FIXED)**
- **Status:** ✅ RESOLVED
- **Fix Applied:** Dynamic source creation in `fact_store.py`
- **Verification:** Facts successfully stored with correct source IDs
- **This bug enabled BUG #009 to be discovered**

### **BUG #009: TYPE-080 Ignores Facts (THIS BUG)**
- **Status:** ⚠️ IDENTIFIED - Awaiting Fix
- **Blocked By:** Nothing (BUG #008 is fixed)
- **Blocks:** Assessment agent usability

---

## Logs Evidence

### **Successful Fact Storage (BUG #008 Fixed):**

```
INFO:ivylevel.agents.assessment:[EXTRACT] Found 1 facts from message
INFO:ivylevel.fact_store:[FACT_KINDS] Loaded 104 fact kinds
INFO:ivylevel.fact_store:[STORED] New fact 751a234b-ebc4-40db-a94d-35b9bc2a4bca for student new-huda: profile_grade_level=10
INFO:ivylevel.fact_store:[SOURCE] Created new source: SRC-ASSESSMENT-new-huda
```

✅ **Fact storage working!**

### **TYPE-080 Not Using Facts (BUG #009 - This Bug):**

```
INFO:ivylevel.fact_store:[LOADED] 1 facts for student_id=new-huda
INFO:ivylevel.agents.assessment:[FACTS] Loaded 1 facts
INFO:intelligence.types.type_080_assessment_flow:[TYPE-080] Executing for student new-huda
INFO:intelligence.types.type_080_assessment_flow:[TYPE-080] Current phase: discovery
INFO:intelligence.types.type_080_assessment_flow:[TYPE-080] Generated 3 questions for discovery
```

❌ **TYPE-080 generates same 3 questions even with facts loaded!**

---

## Timeline

| Date | Event |
|------|-------|
| 2025-11-14 | BUG #008 identified (FK violations in fact storage) |
| 2025-11-15 | BUG #008 fixed (dynamic source creation implemented) |
| 2025-11-15 | BUG #009 discovered (facts stored but questions repeated) |
| 2025-11-15 | BUG #009 documented (this report) |

---

## Next Steps

1. **Review this bug report**
2. **Choose fix approach** (Option A recommended for immediate fix)
3. **Implement fix** in `type_080_assessment_flow.py`
4. **Test with real student data**
5. **Deploy to production**
6. **Monitor for 24 hours**

---

## Appendix: Code References

### **Files Involved:**

1. `/backend/intelligence/types/type_080_assessment_flow.py`
   - Line 65-95: `execute()` method
   - Line 150-200: `_generate_questions_for_phase()` method (THE BUG)

2. `/backend/agents/assessment_agent_v2.py`
   - Line 545-600: `_generate_intelligent_question()` method
   - Calls TYPE-080 but receives repeated questions

3. `/backend/primitives/fact_store.py`
   - Line 190-282: `store_fact()` method (FIXED in BUG #008)
   - Line 468-502: `_get_or_create_assessment_source()` method (ADDED in BUG #008 fix)

---

## Contact

**For questions about this bug:**
- See comparative analysis: `BUG_008_OLD_VS_NEW_FACT_STORAGE_COMPARISON.md`
- See fix verification: `BUG_008_FIX_APPLIED_VERIFICATION.md`

---

**END OF BUG REPORT #009**

**Summary:** Facts are stored correctly (BUG #008 fixed), but TYPE-080 doesn't use them when generating questions, causing infinite loops.

**Priority:** HIGH - Implement Option A fix immediately to unblock assessment agent.
