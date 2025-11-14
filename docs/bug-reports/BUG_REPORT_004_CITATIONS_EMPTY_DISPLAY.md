# BUG REPORT #004: Citations Display Empty + Database Schema Error

**Date:** 2025-01-10
**Reporter:** Claude Code (AI Assistant)
**Severity:** High
**Status:** Identified - Ready to Fix
**Version:** v1.5 (Intelligence Citations Implementation)

---

## Executive Summary

Intelligence citations are being generated correctly by the backend but appear as **empty bubbles** in the frontend UI. Additionally, there is a **database schema mismatch** causing warning logs.

---

## Problem Description

### User Report
> "there is an extra bubble in the chat but empty"

### What User Expected
- Intelligence citations displayed below agent messages in a purple expandable card
- Shows frameworks, EQ profile, and intelligence types used
- Example: "3 Intelligence Sources" with expandable details

### What User Actually Got
- Empty citation bubble appearing below agent messages
- No content visible inside the citation display
- Database warning: `column "created_at" does not exist`

---

## Root Cause Analysis

### Issue #1: Database Schema Mismatch (Backend Warning)

**Location:** `/backend/api/routers/assessment.py:59-73`

**Error:**
```
WARNING:api.routers.assessment:Could not fetch traces: column "created_at" does not exist
```

**Code:**
```python
cur.execute("""
    SELECT trace_category, message, metadata, created_at  # ❌ Column doesn't exist
    FROM assessment_debug_traces
    WHERE student_id = %s
    ORDER BY created_at DESC
    LIMIT 5
""", (request.student_id,))
```

**Actual Schema:**
The `assessment_debug_traces` table has `timestamp` not `created_at`.

**Impact:**
- `intelligence_traces` in API response is always empty `[]`
- Frontend may be trying to display this empty array

---

### Issue #2: Frontend Display Logic (Suspected)

**Location:** `/frontend/components/assessment/CitationDisplay.tsx:64-67`

**Code:**
```typescript
// Don't show if no citations
if (totalCitations === 0) {
  return null;  // ✅ Should hide empty citations
}
```

**Verification Needed:**
Despite this check, an empty bubble is appearing. Possible causes:
1. Frontend is receiving malformed citations data
2. TypeScript type mismatch causing rendering issues
3. React component lifecycle issue

---

## Evidence

### Backend API Response (Confirmed Working)
```json
{
  "citations": {
    "chips_used": [],
    "frameworks_applied": [
      {
        "name": "passion_discovery",
        "description": "Initial assessment, student uncertain about interests"
      },
      {
        "name": "gap_identification",
        "description": "After assessing current activities, need to find gaps"
      }
    ],
    "eq_profile_applied": true,
    "eq_stats": {
      "warmth_freq": 0.274,
      "celebration_freq": 0.109,
      "specificity_freq": 0.861
    },
    "provenance": [],
    "intel_types": [
      {
        "type": "INTEL_INTEGRATION",
        "description": "Prompt enhancement with Jenny's coaching intelligence",
        "result": "Enhanced 780 char prompt to 3505 chars"
      }
    ]
  }
}
```

**Total Citations:** 4 (2 frameworks + 1 EQ profile + 1 intel type)
**Expected Display:** "4 Intelligence Sources" expandable card

---

## Impact Assessment

### Severity: High
- **User Experience:** Confusing empty UI element
- **Value Proposition:** Intelligence transparency not visible to users
- **Trust:** Users can't see what intelligence powers the responses

### Affected Components
1. ✅ **Backend Agent** - Working correctly (generates citations)
2. ✅ **Backend API Router** - Working correctly (returns citations)
3. ❌ **Frontend CitationDisplay** - Empty bubble rendering
4. ❌ **Database Schema** - Column name mismatch

---

## Proposed Fix

### Fix #1: Database Schema Column Name (Backend)

**File:** `/backend/api/routers/assessment.py`

**Change:**
```python
# BEFORE (line 59-73)
cur.execute("""
    SELECT trace_category, message, metadata, created_at
    FROM assessment_debug_traces
    WHERE student_id = %s
    ORDER BY created_at DESC
    LIMIT 5
""", (request.student_id,))

# AFTER
cur.execute("""
    SELECT trace_category, message, metadata, timestamp
    FROM assessment_debug_traces
    WHERE student_id = %s
    ORDER BY timestamp DESC
    LIMIT 5
""", (request.student_id,))
```

**Lines to Change:** 59, 63
**Estimated Time:** 2 minutes

---

### Fix #2: Verify Frontend Citation Rendering (Frontend)

**Files to Check:**
1. `/frontend/components/assessment/CitationDisplay.tsx`
2. `/frontend/components/agent-ui/AgentChat.tsx`
3. `/frontend/app/assessment/page.tsx`

**Debug Steps:**
1. Add `console.log('Citations received:', citations)` to CitationDisplay
2. Verify `totalCitations` calculation
3. Check if empty arrays are causing `totalCitations = 0` incorrectly
4. Verify React component is receiving data correctly

**Expected Issue:**
CitationDisplay might be counting empty arrays incorrectly:
```typescript
const totalCitations =
  citations.chips_used.length +           // 0
  citations.frameworks_applied.length +   // 2
  (citations.eq_profile_applied ? 1 : 0) + // 1
  citations.provenance.length +            // 0
  citations.intel_types.length;            // 1
// Total should be 4, not 0
```

**Potential Bug:**
If `citations` is undefined or null, all length checks fail → empty bubble renders

---

## Testing Plan

### Test Case 1: Backend API Response
**Steps:**
```bash
curl -X POST http://localhost:8000/api/assessment/message \
  -H "Content-Type: application/json" \
  -d '{"student_id": "new-huda", "message": "I love math"}'
```

**Expected:**
- Response contains `citations` object
- `frameworks_applied` has 2 items
- `eq_profile_applied` is `true`
- `intel_types` has 1 item

**Status:** ✅ PASSING

---

### Test Case 2: Frontend Display
**Steps:**
1. Login as new-huda
2. Go to Assessment Agent
3. Send message: "I love math"
4. Observe citation display

**Expected:**
- Purple card below agent message
- Header: "4 Intelligence Sources"
- Expandable to show frameworks and EQ profile

**Current Status:** ❌ FAILING (empty bubble)

---

### Test Case 3: Database Trace Fetching
**Steps:**
```sql
SELECT trace_category, message, metadata, timestamp
FROM assessment_debug_traces
WHERE student_id = 'new-huda'
ORDER BY timestamp DESC
LIMIT 5;
```

**Expected:**
- Returns recent traces
- No column errors

**Current Status:** ❌ FAILING (column name mismatch)

---

## Implementation Checklist

- [ ] Fix database column name in `/backend/api/routers/assessment.py` (line 59, 63)
- [ ] Add console.log debugging to CitationDisplay component
- [ ] Verify citations data flow: API → Assessment Page → AgentChat → CitationDisplay
- [ ] Test with real assessment conversation
- [ ] Verify empty bubble no longer appears
- [ ] Verify citations display correctly when present
- [ ] Remove console.log debugging code
- [ ] Test in production-like environment

---

## Related Files

### Backend
- `/backend/api/routers/assessment.py` (lines 59-73)
- `/backend/agents/assessment_agent.py` (citations generation)
- `/backend/agents/intelligence_integration.py` (framework tracking)

### Frontend
- `/frontend/components/assessment/CitationDisplay.tsx`
- `/frontend/components/agent-ui/AgentChat.tsx` (line 185-186)
- `/frontend/app/assessment/page.tsx` (line 94, 210)

### Database
- Table: `assessment_debug_traces` (schema: `timestamp` not `created_at`)

---

## Additional Context

### Timeline of Changes (v1.5)
1. ✅ Enhanced `DebugTracer` with 5 new trace categories
2. ✅ Added `reset_response_intelligence()` at start of `process_message()`
3. ✅ Added `citations` field to `MessageResponse` model
4. ✅ Backend returning citations in API response
5. ❌ Frontend not displaying citations correctly

### Related Bug Reports
- None (first v1.5 citation implementation issue)

---

## Success Criteria

**This bug is fixed when:**
1. ✅ No database warnings in backend logs
2. ✅ API response includes complete citations data
3. ✅ Frontend displays purple "4 Intelligence Sources" card
4. ✅ Card expands to show:
   - 📖 2 Coaching Frameworks
   - ❤️ EQ Profile with statistics
   - ⚡ 1 Intelligence Type
5. ✅ No empty bubbles appear in UI

---

## Notes

- Backend intelligence tracking is working perfectly
- Issue is purely in database schema + frontend display
- Citations data is rich and complete (2 frameworks, EQ profile, intel type)
- Frontend components exist and are properly wired
- Likely a data type or null-check issue in React component

---

**Priority:** Fix database schema first (2 min), then debug frontend display

**Estimated Total Fix Time:** 15-30 minutes
