# BUG REPORT 004 - Assessment Welcome Message Not Structured

**Date:** 2025-11-10
**Severity:** Medium
**Status:** IDENTIFIED - AWAITING APPROVAL
**Reporter:** User Testing
**Affected Component:** Assessment Agent Welcome Flow

---

## Executive Summary

The Assessment Agent displays a conversational welcome message ("Hi there! I'm Coach Jenny...") instead of the structured 4-phase welcome message that exists in the backend code. Despite the backend having the correct structured welcome message defined, it is never being sent to users.

---

## What User Expected

User expected to see this structured welcome message on first visit to Assessment Agent page:

```
Hi! I'm your IvyLevel Assessment Coach. 👋

Over the next hour, I'll get to know you through a structured conversation with **4 phases**:

**Phase 1 - Discovery (15 min):** Your background, interests, and context
**Phase 2 - Narrative (20 min):** Your unique story and what drives you
**Phase 3 - Strategy (15 min):** Assessing your current profile
**Phase 4 - Action Plan (10 min):** Next steps and your roadmap

We'll collect about **105 key facts** to build your IvyScore and personalized college strategy.

Ready to begin? Let's start with: **What grade are you currently in?**
```

## What User Actually Got

User saw this conversational message instead:

```
Hi there! I'm Coach Jenny, and I'm so excited to work with you today. I'm a college admissions coach who helps students discover their path to the right colleges and universities.

I want you to know right from the start that this is a completely confidential and judgment-free space. Whatever you share with me stays between us, and there are no wrong answers here - I'm just here to get to know you and help you figure out your next steps.

What grade are you in right now?
```

**This happened even after:**
- Resetting conversation state via API: `POST /api/assessment/student/1/reset`
- Refreshing the browser page multiple times
- Clearing browser cache and reloading

---

## Root Cause Analysis

### Investigation Evidence

**1. Backend Code Shows Structured Welcome Exists**

File: `backend/agents/assessment_agent.py`, lines 415-433

```python
async def _generate_welcome_message(self) -> str:
    """Generate welcome message for new session"""
    self.tracer.log('WELCOME', 'Generating welcome message')

    welcome = f"""Hi! I'm your IvyLevel Assessment Coach. 👋

Over the next hour, I'll get to know you through a structured conversation with **4 phases**:

**Phase 1 - Discovery (15 min):** Your background, interests, and context
**Phase 2 - Narrative (20 min):** Your unique story and what drives you
**Phase 3 - Strategy (15 min):** Assessing your current profile
**Phase 4 - Action Plan (10 min):** Next steps and your roadmap

We'll collect about **105 key facts** to build your IvyScore and personalized college strategy.

Ready to begin? Let's start with: **What grade are you currently in?**"""

    self.tracer.log('WELCOME', '✓ Welcome message generated')
    return welcome
```

✅ **The structured message EXISTS in the code.**

**2. Welcome Check Logic Exists**

File: `backend/agents/assessment_agent.py`, lines 331-345

```python
# Check if this is first message (welcome flow)
if not self.state['welcome_sent']:
    self.tracer.log('WELCOME', 'First message detected, generating welcome')
    response = await self._generate_welcome_message()
    self.state['welcome_sent'] = True
    self.state['message_count'] = 1
    self._persist_state()

    return {
        'response': response,
        'facts_extracted': [],
        'phase': self.state['current_phase'],
        'layer': self.state['current_layer'],
        'progress': f'{self.state["facts_collected"]}/105 facts',
        'debug_traces': self.tracer.get_traces()
    }
```

✅ **The welcome check logic EXISTS and should trigger.**

**3. Debug Traces Show Welcome NOT Being Triggered**

Expected traces (should appear):
```
[WELCOME] First message detected, generating welcome
[WELCOME] Generating welcome message
[WELCOME] ✓ Welcome message generated
```

Actual traces (what we see):
```
STATE: Loading conversation state for student 1
STATE: ✓ State loaded from database
STATE: Message count: 3, Welcome sent: True
INTEL: Executing TYPE-002: Fact Extraction
QUESTION: Generating question for Phase 1, Layer 3
```

❌ **NO `[WELCOME]` traces found - the welcome check is being skipped.**

**4. Database State After Reset**

After calling `POST /api/assessment/student/1/reset`:

```sql
SELECT student_id, current_phase, current_layer, facts_collected, message_count, welcome_sent
FROM conversation_state
WHERE student_id = '1';

student_id | current_phase | current_layer | facts_collected | message_count | welcome_sent
-----------|---------------|---------------|-----------------|---------------|-------------
 1         |             1 |             5 |               4 |             5 | t
```

❌ **Problem: After reset, `welcome_sent = true` and `message_count = 5`**

This means the reset endpoint is NOT actually resetting the conversation state properly.

### Root Cause

**The `/api/assessment/student/{id}/reset` endpoint is NOT actually deleting the conversation state from the database.**

**Evidence:**

1. **Reset endpoint code** (`backend/api/routers/assessment.py`, lines 228-237):
```python
cur.execute("DELETE FROM conversation_state WHERE student_id = %s", (student_id,))
cur.execute("DELETE FROM question_history WHERE student_id = %s", (student_id,))
cur.execute("DELETE FROM assessment_debug_traces WHERE student_id = %s", (student_id,))
db.commit()
```

The code LOOKS correct - it should delete the rows.

2. **But database still has old data after reset:**
```sql
-- After calling POST /api/assessment/student/1/reset (returned 200 OK)
SELECT student_id, message_count, welcome_sent, LENGTH(conversation_history::text)
FROM conversation_state WHERE student_id = '1';

student_id | message_count | welcome_sent | history_length
-----------|---------------|--------------|---------------
 1         |             5 | t            |           2714

-- Row STILL EXISTS with old conversation!
```

3. **Manual DELETE works immediately:**
```sql
DELETE FROM conversation_state WHERE student_id = '1';
-- DELETE 1 ← Row actually deleted
```

**Root Cause Analysis:**

The reset endpoint returns 200 OK and claims success, but the DELETE statement is NOT actually removing the database row. Possible causes:

1. **Database transaction not committing** - `db.commit()` may not be working
2. **Wrong database connection** - Using different DB connection than queries
3. **Permissions issue** - User lacks DELETE permissions (unlikely - would throw error)
4. **Multiple database instances** - Reset deletes from one DB, queries check another
5. **Cached connection** - psycopg2 connection not actually committing

**Most likely:** Database connection / transaction issue in the FastAPI dependency `Depends(get_sync_db)`.

Result: Frontend triggers welcome fetch → Backend loads OLD state showing `welcome_sent = true` → Welcome check is skipped → LLM generates conversational message instead of returning structured welcome.

---

## Impact Assessment

**Severity:** Medium

**User Impact:**
- ❌ Users never see the structured 4-phase assessment framework
- ❌ Users don't understand what to expect from the assessment
- ❌ Missing key information about time commitment (60 minutes)
- ❌ Missing information about data collection (105 facts)
- ❌ Poor first impression - looks like generic chatbot

**Business Impact:**
- Brand inconsistency (structured approach is core value prop)
- Reduced user confidence in the assessment process
- Increased support questions ("How long will this take?")

**Technical Impact:**
- Documented feature (in spec) not working as designed
- Reset functionality broken
- State management inconsistency

---

## Affected Code Locations

### Primary Files

1. **`backend/api/routers/assessment.py`** - Reset endpoint implementation
   - Likely line ~80-120 (reset endpoint)
   - Problem: Does not properly reset `welcome_sent` flag

2. **`backend/agents/assessment_agent.py`** - Welcome check logic
   - Lines 331-345: Welcome check (WORKS)
   - Lines 415-433: Structured welcome message (EXISTS but never used)

3. **`backend/database/migrations/001_assessment_state_management.py`**
   - Database schema for `conversation_state` table
   - Possible default value issue for `welcome_sent`

### Secondary Files

4. **`frontend/app/assessment/page.tsx`** - Frontend lazy-loading
   - Lines 49-108: Conversation loading logic (CORRECT)
   - Not the source of the bug, but relies on backend behavior

---

## Reproduction Steps

1. Start backend: `cd backend && python3 -m uvicorn api.main:app --reload --port 8000`
2. Start frontend: `cd frontend && npm run dev`
3. Reset conversation: `curl -X POST http://localhost:8000/api/assessment/student/1/reset`
4. Check database state: `psql ivylevel -c "SELECT * FROM conversation_state WHERE student_id = '1';"`
   - **Expected:** `welcome_sent = false`, `message_count = 0`, `conversation_history = []`
   - **Actual:** `welcome_sent = true`, `message_count = 5`, `conversation_history = [...]`
5. Navigate to: `http://localhost:3000/assessment`
6. Observe conversational message instead of structured 4-phase welcome

**Reproduction Rate:** 100%

---

## Proposed Fix (High-Level Only - DO NOT IMPLEMENT)

### Option 1: Fix Reset Endpoint (RECOMMENDED)

Update `/api/assessment/student/{id}/reset` endpoint to properly reset ALL state:

```python
# backend/api/routers/assessment.py (pseudocode)

@router.post("/student/{student_id}/reset")
async def reset_assessment(student_id: str, db: Session = Depends(get_db)):
    # Delete or reset conversation_state
    db.execute("""
        UPDATE conversation_state
        SET
            current_phase = 1,
            current_layer = 1,
            facts_collected = 0,
            conversation_history = '[]'::jsonb,
            questions_asked = '[]'::jsonb,
            welcome_sent = false,  # ← FIX: Explicitly set to false
            message_count = 0,     # ← FIX: Reset to 0
            session_start = NOW(),
            last_activity = NOW()
        WHERE student_id = %s
    """, (student_id,))

    # Also clear question_history and assessment_debug_traces
    db.execute("DELETE FROM question_history WHERE student_id = %s", (student_id,))
    db.execute("DELETE FROM assessment_debug_traces WHERE student_id = %s", (student_id,))

    db.commit()

    return {"status": "reset", "message": "Assessment state fully reset"}
```

### Option 2: Fix Default Value in Database Schema

If the issue is schema defaults, update migration:

```sql
-- backend/database/migrations/001_assessment_state_management.py

CREATE TABLE conversation_state (
    ...
    welcome_sent BOOLEAN DEFAULT FALSE,  -- Ensure default is FALSE
    message_count INTEGER DEFAULT 0,     -- Ensure default is 0
    ...
);
```

### Option 3: Add Explicit Check in AssessmentAgent Constructor

Add defensive check when loading state:

```python
# backend/agents/assessment_agent.py

def __init__(self, student_id: str, db_connection):
    # ... load state from DB ...

    # Defensive: If conversation_history is empty, reset welcome flag
    if len(self.state['conversation_history']) == 0:
        self.state['welcome_sent'] = False
        self.state['message_count'] = 0
```

---

## Testing Requirements

After implementing the fix:

### 1. Unit Tests
- Test reset endpoint sets `welcome_sent = false`
- Test reset endpoint clears `conversation_history`
- Test reset endpoint resets `message_count = 0`

### 2. Integration Tests
- Reset conversation → Navigate to assessment page → Verify structured welcome appears
- New student (never seen before) → Verify structured welcome appears
- Existing conversation → Refresh page → Verify conversation history loads (NOT welcome)

### 3. Debug Trace Validation
After reset, first message should show:
```
[WELCOME] First message detected, generating welcome
[WELCOME] Generating welcome message
[WELCOME] ✓ Welcome message generated
```

### 4. Database Validation
After reset:
```sql
SELECT welcome_sent, message_count, conversation_history
FROM conversation_state
WHERE student_id = '1';

-- Expected:
-- welcome_sent = false
-- message_count = 0
-- conversation_history = []
```

---

## Workaround (Temporary)

Until fix is implemented, manually reset state in database:

```sql
UPDATE conversation_state
SET
    welcome_sent = false,
    message_count = 0,
    conversation_history = '[]'::jsonb,
    questions_asked = '[]'::jsonb,
    current_phase = 1,
    current_layer = 1,
    facts_collected = 0
WHERE student_id = '1';

DELETE FROM question_history WHERE student_id = '1';
DELETE FROM assessment_debug_traces WHERE student_id = '1';
```

Then refresh assessment page.

---

## Related Issues

- BUG_REPORT_003: Anthropic API message format (FIXED - not related)
- Frontend/Backend message sync (FIXED - not the root cause)

---

## Documentation Updates Required

After fix:
1. Update `docs/specifications/IVYLEVEL_V1.2_SPECIFICATION.md` - Document reset endpoint behavior
2. Update `TESTING_GUIDE.md` - Add test cases for reset functionality
3. Update `CLAUDE.md` - Add rule about ensuring welcome flags reset properly

---

## Priority Justification

**Medium Priority** because:
- ✅ Core feature (structured assessment) not working
- ✅ Affects all new users
- ✅ Poor user experience
- ❌ Has workaround (manual SQL reset)
- ❌ System still functional (just wrong message)
- ❌ Not blocking other development

Recommend fixing before v1.2.2 release.

---

## Approval Required

**This bug report is complete and ready for review.**

❌ **DO NOT IMPLEMENT without explicit approval from user.**

Please review and approve one of the proposed fixes before proceeding with implementation.

---

**End of Bug Report**
