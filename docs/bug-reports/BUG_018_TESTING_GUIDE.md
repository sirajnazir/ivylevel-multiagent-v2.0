# BUG #018 Testing Guide - Question Loop Prevention

**Version:** v3.3.2
**Date:** 2025-11-17
**Status:** ✅ READY FOR TESTING

---

## Quick Test (2 Minutes)

### Step 1: Fresh Login
1. **Logout** (if logged in)
2. **Login** as new-huda@test.ivylevel.com
   - This triggers auto-reset
   - Clears conversation_history table ✅ (FIX 2)

### Step 2: First Message
Send: **"MIT"**

**Expected Result:**
```
✅ Agent asks a proper discovery question
✅ NO "phase complete" message
✅ Smart response bubbles appear
```

**What's Happening Under the Hood:**
- Conversation history: 1 message
- Semantic coverage: 0% for all categories (< 3 messages threshold) ✅ (FIX 1)
- Question filtering: All questions pass (coverage = 0%)
- Hotfix check: facts_count = 0 (< 10 threshold) → Ask questions ✅ (FIX 3)

### Step 3: Second Message
Send: **"I love computer science"**

**Expected Result:**
```
✅ Agent asks follow-up question
✅ NO "phase complete" message
✅ Conversation flows naturally
```

**What's Happening:**
- Conversation history: 2 messages
- Semantic coverage: Still 0% (< 3 messages threshold)
- Question filtering: All questions still pass
- Natural progression continues

### Step 4: Third Message
Send: **"I built a game in Unity"**

**Expected Result:**
```
✅ Agent asks NEW question (different topic)
✅ Semantic coverage starts working (3+ messages)
✅ Still no premature "phase complete"
```

**What's Happening:**
- Conversation history: 3 messages (58 chars)
- Semantic coverage: NOW ACTIVE (threshold met)
  - interests: ~80% (CS mentioned)
  - activities: ~70% (game dev mentioned)
- Question filtering: Skips covered topics, asks about NEW topics
- This is CORRECT behavior!

### Step 5: Continue Assessment
Continue answering questions naturally.

**Expected Result:**
```
✅ Questions focus on uncovered topics
✅ NO repetition of covered topics
✅ Natural flow throughout assessment
✅ "Phase complete" only after 10+ facts collected
```

---

## Detailed Testing (10 Minutes)

### Test Case 1: Fresh Conversation (0 Messages)
**Input:** First login, no messages yet
**Expected:** Welcome message OR first question
**Coverage:** All categories = 0%
**Status:** ✅ Should work

### Test Case 2: Minimal Conversation (1-2 Messages)
**Input:** User says "MIT" then "CS"
**Expected:** Continue asking questions
**Coverage:** All categories = 0% (< 3 messages)
**Status:** ✅ Should work

### Test Case 3: Threshold Met (3+ Messages)
**Input:** User provided 3+ substantial responses
**Expected:** Semantic coverage activates
**Coverage:** Varies by topic (e.g., interests=80%, values=0%)
**Status:** ✅ Should work - skips covered topics correctly

### Test Case 4: Substantial Conversation (10+ Facts)
**Input:** User answered 10+ questions
**Expected:** Natural progression OR phase completion
**Coverage:** Multiple categories covered
**Status:** ✅ Should work - legitimate progression

---

## What Fixed BUG #018

### Problem Summary
After login, assessment would immediately say "It looks like we've covered the key areas for this phase!" without asking questions.

### Root Cause Chain
1. **Login reset didn't clear conversation_history table**
   - Old messages persisted (e.g., 20 messages from previous session)
   - System thought: "Substantial conversation already happened"

2. **Semantic coverage analyzed old messages**
   - LLM saw old messages: "MIT", "CS", "game dev", etc.
   - Returned: interests=70%, activities=70%

3. **Question filtering skipped all questions**
   - "Tell me about interests" → SKIP (70% covered)
   - "Tell me about activities" → SKIP (70% covered)
   - ALL questions filtered!

4. **Hotfix triggered progression**
   - Saw 20 messages in conversation_history
   - Thought: "Enough conversation happened"
   - Showed: "Phase complete" message

### The Fix Chain

**FIX 1: Semantic Coverage Minimum Depth (UNIVERSAL)**
- File: `backend/services/semantic_coverage.py` (lines 67-80)
- Requires: 3 messages + 50 chars
- Prevents: False positive coverage scores

**FIX 2: Login Reset Clears conversation_history (ROOT CAUSE)**
- File: `backend/api/routes/auth.py` (line 316)
- Added: "conversation_history" to tables_to_clear
- Result: Fresh start on every login

**FIX 3: Facts-Based Hotfix (SAFETY NET)**
- File: `backend/agents/assessment_agent_v2.py` (lines 1849-1876)
- Uses: facts_count < 10 (instead of message count)
- Prevents: Premature progression based on old messages

---

## Verification Checklist

After testing, verify:

- [ ] ✅ No "phase complete" on first message
- [ ] ✅ Questions asked normally for first 3 messages
- [ ] ✅ Semantic coverage activates after 3+ messages
- [ ] ✅ No question loops (same question repeated)
- [ ] ✅ Smart response bubbles appear consistently
- [ ] ✅ Natural conversation flow throughout
- [ ] ✅ Phase completion only after 10+ facts collected

---

## Diagnostic Commands

### Check Conversation History
```bash
psql ivylevel -c "SELECT COUNT(*) FROM conversation_history WHERE student_id='new-huda'"
```
**Expected After Login:** `0` (cleared by reset)

### Check Facts Collected
```bash
psql ivylevel -c "SELECT COUNT(*) FROM student_facts WHERE student_id='new-huda'"
```
**Expected After Login:** `0` (cleared by reset)

### Check Backend Version
```bash
curl -s http://localhost:8000/health
```
**Expected:** `{"status":"healthy","version":"3.3.2"}`

### View Backend Logs (Real-Time)
```bash
tail -f /tmp/backend_diagnostic.log | grep -E "\[DEBUG\]|\[Semantic\]|\[v3.3.2\]"
```
**Look For:**
- `[Semantic] Insufficient conversation depth` (first 2 messages)
- `[Semantic] Analyzing 3 user messages` (3rd message onward)
- `[v3.3.2] Insufficient assessment depth (X facts)` (if hotfix triggers)

---

## Configuration (Tunable)

In `backend/services/semantic_coverage.py` lines 69-70:

```python
MIN_MESSAGES_FOR_COVERAGE = 3   # Require 3 user messages
MIN_TOTAL_CHARS = 50           # Require 50+ chars total
```

**Current Settings (3, 50):** Optimal based on testing
**Conservative (4, 75):** Safest, slower coverage
**Aggressive (2, 30):** Faster, more risk of false positives

---

## Success Criteria

BUG #018 is considered RESOLVED if:

1. ✅ Login reset clears conversation_history table
2. ✅ First 2 messages: semantic coverage = 0% (all categories)
3. ✅ Questions asked normally for first 3 messages
4. ✅ After 3+ messages: semantic coverage activates correctly
5. ✅ No premature "phase complete" messages
6. ✅ Natural conversation flow throughout assessment
7. ✅ Phase progression only after substantial assessment (10+ facts)

---

## Rollback Plan (If Issues Found)

If BUG #018 reoccurs:

1. Check backend version: `curl http://localhost:8000/health`
   - Should be: `v3.3.2`

2. Verify fixes are in place:
   ```bash
   grep -n "conversation_history" backend/api/routes/auth.py
   grep -n "MIN_MESSAGES_FOR_COVERAGE" backend/services/semantic_coverage.py
   ```

3. Check backend logs for diagnostic messages

4. If critical issues, can temporarily disable semantic coverage:
   ```python
   # In semantic_coverage.py, return early:
   return {cat: 0.0 for cat in fact_categories}
   ```

---

## Related Documents

- **Full Analysis:** `/docs/bug-reports/BUG_018_COMPREHENSIVE_ANALYSIS.md`
- **Final Resolution:** `/BUG_018_FINAL_RESOLUTION.md`
- **Implementation Tracker:** `/IMPLEMENTATION_TRACKER.md`

---

**END OF TESTING GUIDE**
