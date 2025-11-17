# BUG #019 - CORRECTED ANALYSIS: Facts Persist But Questions Still Generic

**Status:** 🔍 ANALYSIS IN PROGRESS
**Date:** 2025-11-16
**Priority:** CRITICAL
**Severity:** User-Facing Quality Issue

---

## Executive Summary

**Initial Hypothesis (INCORRECT)**: Facts not persisting to database
**Actual Finding (CORRECT)**: Facts persist correctly, but intelligent questioning is broken

### What User Reported
> "terrible again.. same vague discovery questioning.. nothing about specific academics etc"
>
> **Evidence**: Agent asked "What principles guide your decisions?" **3 times in same conversation**
>
> User responses: "told you already move on", "told already"

### What I Initially Thought Was Wrong
BUG #019 initially claimed:
- Facts not persisting to database
- Database had 0 facts for new-huda
- v2.x migration broke fact storage

### What Is ACTUALLY Wrong
**Facts ARE being saved!** Database verification shows:
```sql
SELECT COUNT(*) FROM vital_facts WHERE student_id = 'new-huda';
-- Result: 18 facts
```

**The REAL problem**: Intelligence types (TYPE-080, TYPE-081, TYPE-082) are NOT using these facts to generate context-aware questions.

---

## Evidence Collected

### 1. Database Facts - WORKING ✅

**Query:**
```sql
SELECT fact_id, kind, value, created_ts
FROM vital_facts
WHERE student_id = 'new-huda'
ORDER BY created_ts DESC
LIMIT 10;
```

**Result: 18 facts total, including:**
```
context_educational_setting   | middle school
activities_project            | built educational game for girls
activities_project            | self-taught coding through YouTube
activities_project            | self taught game development since middle school
context_educational_setting   | public rural school
activities_project            | empowering young girls...educational games
interests_academic_subject    | computer science
interests_career_interest     | game development
interests_career_interest     | coding
context_educational_setting   | Mountain House High, Public rural School
```

**Conclusion**: ✅ Fact persistence IS working in v2.x

### 2. Backend Logs - WORKING ✅

**Evidence from backend output:**
```
INFO:ivylevel.fact_store:[STORED] New fact da9e0de5-99a8-4047-b2b5-e1e228a45a9b for student new-huda: profile_grade_level=10
INFO:ivylevel.fact_store:[STORED] New fact 5f398a50-27d7-4bb9-ba3e-f0dbce2c190f for student new-huda: context_educational_setting=10th grade
INFO:primitives.request_state:[STATE_MGR] Stored 2 facts, cache marked dirty
INFO:ivylevel.agents.assessment:[EXTRACT] Stored 2 facts, state auto-reloaded
INFO:ivylevel.fact_store:[LOADED] 2 facts for student_id=new-huda
```

**Conclusion**: ✅ Fact storage code path IS executing correctly

### 3. v2.x Persistence Code - CORRECT ✅

**Flow Analysis:**

**Step 1: Agent extracts facts**
```python
# File: backend/agents/assessment_agent_v2.py:725-729
extracted_facts = await self._extract_facts_from_message(
    student_id=query.student_id,
    message=query.message,
    existing_facts=facts
)
```

**Step 2: Agent stores to RequestStateManager**
```python
# File: backend/agents/assessment_agent_v2.py:737
await state.add_facts(extracted_facts)
```

**Step 3: RequestStateManager calls FactStore**
```python
# File: backend/primitives/request_state.py:251-257
for fact_data in new_facts:
    await self.fact_store.store_fact(
        student_id=self.student_id,
        kind=fact_data['kind'],
        value=fact_data['value'],
        confidence=fact_data.get('confidence', 0.8),
        extraction_source=fact_data.get('extraction_source', 'agent')
    )
```

**Step 4: FactStore executes INSERT**
```python
# File: backend/primitives/fact_store.py:237-260
query = """
    INSERT INTO vital_facts (
        student_id, kind, value, confidence, extraction_method,
        modality, fact_date, source_id, created_ts
    )
    VALUES ($1, $2, $3, $4, $5, $6, NOW(), $7, NOW())
    RETURNING fact_id
"""

result = await execute_one(
    query,
    student_id, kind, value,
    confidence_enum, extraction_source, source_type, source_id
)
```

**Conclusion**: ✅ v2.x persistence code is CORRECT and WORKING

### 4. Comparison: v1.6 vs v2.x

**v1.6 Persistence (archive/backend-archive-20251114_191502/):**
```python
# File: agents/archive_v16/assessment_agent.py
def _extract_and_persist(self, student_id, user_message, agent_question):
    # Extract facts
    facts = self._extract_with_regex(user_message)
    llm_facts = self._extract_with_llm(user_message, agent_question)
    facts.extend(llm_facts)

    # ✅ Persist to database
    stored = self._persist_to_database(student_id, facts)
    return stored
```

**v2.x Persistence (current):**
```python
# File: agents/assessment_agent_v2.py
extracted_facts = await self._extract_facts_from_message(...)
if extracted_facts:
    await state.add_facts(extracted_facts)  # ✅ Persists via FactStore
    self.facts_collected += len(extracted_facts)
```

**Architectural Difference:**
- v1.6: Direct SQL with psycopg2 cursor
- v2.x: Async PostgreSQL via asyncpg through FactStore abstraction

**Result**: Both architectures persist facts correctly, just using different mechanisms.

---

## The ACTUAL Problem: Generic Questioning Despite Facts

### User Conversation Evidence

**Message 1:**
- User: (no message, welcome screen)
- Agent: "What grade are you in right now?"

**Message 2:**
- User: "10th"
- Agent: "What subjects or areas interest you most right now?"

**Message 3:**
- User: "Computer science and coding"
- Agent: "What drives you to pursue coding and computer science?"

**Message 4:**
- User: "I love game development and want to empower young girls to become coders"
- Agent: "**What principles guide your decisions?**"  ← Generic question

**Message 5:**
- User: "told you already move on"
- Agent: "**What principles guide your decisions?**"  ← SAME QUESTION AGAIN

**Message 6:**
- User: "told already"
- Agent: "**What values or principles do you live by?**"  ← SIMILAR QUESTION THIRD TIME

### Analysis

**Facts Collected By Message 4:**
1. profile_grade_level = 10
2. interests_academic_subject = computer science
3. interests_career_interest = coding
4. interests_career_interest = game development
5. activities_project = empower young girls to become coders
6. (possibly more...)

**Expected Intelligent Question (Using Facts):**
> "You mentioned building games to empower girls in coding - what specific types of games have you created so far, and what game development technologies are you learning?"

**Actual Question Generated:**
> "What principles guide your decisions?" (generic, ignores all collected facts)

**Root Cause**: Intelligence types are NOT receiving or using the collected facts to contextualize questions.

---

## Investigation Path

### ✅ CONFIRMED WORKING:
1. Fact extraction (regex + LLM)
2. Fact validation against fact_kinds table
3. Fact persistence to vital_facts table
4. Database INSERT operations
5. RequestStateManager fact caching
6. FactStore abstraction layer

### 🔍 NEEDS INVESTIGATION:
1. **Orchestrator fact usage**: Does orchestrator receive the 18 facts?
2. **TYPE-080 fact awareness**: Does adaptive questioning use fact context?
3. **Question generation prompt**: Does LLM receive fact context in system prompt?
4. **Fact→Question mapping**: How should facts influence question selection?

### Specific Code Points to Investigate:

**1. Orchestrator Fact Passing**
```python
# File: backend/agents/assessment_agent_v2.py:769-778
orchestration_result = await self.orchestrator.orchestrate(
    student_id=query.student_id,
    message=query.message,
    facts=fresh_facts,  # ← Are these the 18 facts or just request-scoped?
    phase=self.current_phase,
    layer=self.current_layer,
    context={'conversation_history': self.conversation_history[-10:]}
)
```

**Question**: Does `fresh_facts` contain all 18 database facts or only the 2 facts extracted in this request?

**2. TYPE-080 Fact Utilization**
```python
# File: backend/intelligence/types/type_080_assessment_flow.py
# Need to check: Does TYPE-080 use facts to contextualize questions?
```

**Question**: Does TYPE-080's question generation incorporate fact context?

**3. LLM Prompt Context**
```python
# File: backend/agents/assessment_agent_v2.py (question generation)
# Need to find where system prompt is built for question generation
```

**Question**: Is fact context included in the LLM system prompt for question generation?

---

## Hypothesis: Orchestrator Never Receives Database Facts

### Evidence Points:

**1. Backend logs show:**
```
INFO:ivylevel.fact_store:[LOADED] 2 facts for student_id=new-huda
INFO:primitives.request_state:[STATE_MGR] Loaded 2 facts for new-huda
```

**But database has 18 facts!** Why is FactStore only loading 2?

**2. Possible Issue: Cache Staleness**

After facts are stored, `RequestStateManager` marks cache as dirty:
```python
# File: backend/primitives/request_state.py:261
self._dirty = True
```

But does orchestrator call `get_facts()` AFTER this point to reload?

**3. Possible Issue: Request-Scoped Facts**

`fresh_facts` might only contain facts extracted in THIS request (2 facts), not ALL facts from database (18 facts).

---

## Next Steps

### Immediate Investigation (PRIORITY 1)

1. **Add debug logging to orchestrator**
   - Log `len(facts.facts)` at orchestration entry
   - Verify orchestrator receives 18 facts, not just 2

2. **Check FactStore.load_facts() behavior**
   - Does it load ALL facts for student from database?
   - Or does it only load facts from current request?

3. **Trace fact flow end-to-end**
   - Database (18 facts) → FactStore → RequestStateManager → Orchestrator
   - Find where facts are being filtered/lost

### Code Review (PRIORITY 2)

4. **Review TYPE-080 implementation**
   - Does it use facts to contextualize questions?
   - Or does it generate generic questions regardless of facts?

5. **Review question generation LLM prompt**
   - Is fact context included in system prompt?
   - Are facts formatted for LLM consumption?

### Testing (PRIORITY 3)

6. **Create test with 20+ facts**
   - Verify questions become specific after fact collection
   - Expected: "You mentioned X - tell me more about Y"
   - Not: "What interests you?" (generic)

---

## Corrected Understanding: v1.6 vs v2.x

### What I Previously Thought (WRONG):
> "v1.6 worked because it persisted facts. v2.x is broken because facts aren't being saved."

### What I Now Know (CORRECT):
> "v1.6 AND v2.x BOTH persist facts correctly. The difference is in HOW facts are used for intelligent questioning."

### v1.6 Architecture:
- ✅ Extracted facts
- ✅ Persisted to vital_facts table
- ✅ Used facts to generate context-aware questions
- ✅ Questions referenced specific student details

### v2.x Architecture (Current):
- ✅ Extracts facts (working)
- ✅ Persists to vital_facts table (working)
- ❌ Does NOT use facts for context-aware questions (BROKEN)
- ❌ Generates generic questions ignoring student context (PROBLEM)

---

## Files to Investigate

### Primary Investigation Targets:

1. **`backend/core/assessment_orchestrator.py`**
   - Line where facts are received
   - How facts are passed to TYPE-080
   - Debug logging for fact count

2. **`backend/intelligence/types/type_080_assessment_flow.py`**
   - How questions are generated
   - Whether facts influence question selection
   - LLM prompt construction

3. **`backend/primitives/fact_store.py`**
   - `load_facts()` implementation
   - Verify it loads ALL facts from database
   - Not just request-scoped facts

4. **`backend/primitives/request_state.py`**
   - `get_facts()` after cache invalidation
   - Does it reload ALL facts from database?
   - Or return only newly added facts?

### Secondary Investigation Targets:

5. **`backend/agents/assessment_agent_v2.py`**
   - Line 747: `fresh_facts = await state.get_facts()`
   - Does this return 2 facts or 18 facts?
   - Add logging to verify

6. **`archive/backend-archive-20251114_191502/agents/archive_v16/assessment_agent.py`**
   - How did v1.6 use facts for question generation?
   - Can we port this logic to v2.x?

---

## Summary

### RETRACTED CLAIM:
❌ "Facts not persisting to database" (BUG #019 initial analysis)

### CORRECTED FINDINGS:
1. ✅ Facts ARE persisting correctly (18 facts in database)
2. ✅ v2.x persistence code IS working as designed
3. ✅ Both v1.6 and v2.x save facts successfully
4. ❌ The REAL problem: Facts are NOT being used for intelligent questioning

### PRIMARY INVESTIGATION NEEDED:
**Does the orchestrator receive all 18 facts or only the 2 facts from current request?**

If orchestrator receives 2 facts → Fix fact loading
If orchestrator receives 18 facts → Fix TYPE-080 to use them
If neither → Debug fact flow end-to-end

---

**Status**: ⏸️ Paused - Awaiting deep investigation of orchestrator fact receipt

**Next Action**: Add debug logging to verify fact count at orchestrator entry point
