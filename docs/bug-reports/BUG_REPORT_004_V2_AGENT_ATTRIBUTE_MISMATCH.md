# Bug Report #004: V2 Agent Attribute Mismatch

**Date:** 2025-11-14
**Severity:** Critical
**Status:** Identified
**Reporter:** Claude Code

---

## Summary

The v2.0 universal agent API (`/api/agents/v2/chat`) returns 500 Internal Server Error due to an attribute mismatch. The router expects `agent.intelligence_type_ids` (list) but the BaseAgent class provides `agent.intelligence_types` (dict).

---

## Error Message

```
AttributeError: 'AssessmentAgentV2' object has no attribute 'intelligence_type_ids'
```

**API Response:**
```json
{
  "detail": "Chat error: 'AssessmentAgentV2' object has no attribute 'intelligence_type_ids'"
}
```

---

## Steps to Reproduce

1. Start backend server: `cd backend && uvicorn api.main:app --reload --port 8000`
2. Navigate to: `http://localhost:3000/assessment`
3. Page loads successfully (metadata and status endpoints work)
4. Click to send a message or trigger welcome message
5. Frontend calls: `POST /api/agents/v2/chat` with:
   ```json
   {
     "agent_type": "assessment",
     "student_id": "new-huda",
     "student_name": "Huda",
     "message": ""
   }
   ```
6. Backend returns: `500 Internal Server Error`

---

## Root Cause Analysis

### Issue Location

**File:** `backend/api/v2/routes/agents.py:153`

**Problematic Code:**
```python
# Line 151-155
metadata = {
    "intelligence_types": len(agent.intelligence_type_ids),  # ❌ WRONG ATTRIBUTE
    "facts_extracted": len(agent.intelligence_tracer.facts) if hasattr(agent, 'intelligence_tracer') else 0
}
```

### Expected vs Actual

**Router Expectation:**
- Attribute: `intelligence_type_ids`
- Type: `List[str]` (e.g., `["TYPE-001", "TYPE-002"]`)
- Usage: `len(agent.intelligence_type_ids)`

**BaseAgent Reality:**
- Attribute: `intelligence_types`
- Type: `Dict[str, IntelligenceType]` (e.g., `{"TYPE-001": <obj>, "TYPE-002": <obj>}`)
- Usage: `len(agent.intelligence_types)`

### Why This Happened

The v2 agents inherit from `BaseAgent` which was designed for the original agent architecture. The router was written expecting a different attribute name, likely copied from v1.6 code or assumed incorrectly.

---

## Affected Files

### 1. **Primary Issue: Router**
**File:** `backend/api/v2/routes/agents.py`
**Lines:** 151-155
**Function:** `chat_with_agent()`

```python
# CURRENT (BROKEN):
metadata = {
    "intelligence_types": len(agent.intelligence_type_ids),  # ❌
    "facts_extracted": len(agent.intelligence_tracer.facts) if hasattr(agent, 'intelligence_tracer') else 0
}

# SHOULD BE:
metadata = {
    "intelligence_types": len(agent.intelligence_types) if hasattr(agent, 'intelligence_types') else 0,
    "facts_extracted": len(agent.intelligence_tracer.facts) if hasattr(agent, 'intelligence_tracer') else 0
}
```

### 2. **Base Agent Definition**
**File:** `backend/agents/base_agent.py`
**Lines:** 40-43
**Attribute:** `self.intelligence_types`

```python
# Line 40-43
# Load intelligence types for this agent
self.intelligence_types = intelligence_registry.get_by_agent(agent_name)

print(f"[{agent_name}] Initialized with {len(self.intelligence_types)} intelligence types for student '{self.student_id}'")
```

**Type:** Dictionary mapping type codes to intelligence objects
**Example:**
```python
{
    "TYPE-001": <BaseIntelligence object>,
    "TYPE-002": <BaseIntelligence object>,
    # ...
}
```

### 3. **All V2 Agents (Inherit from BaseAgent)**
**Files:**
- `backend/agents/v2/assessment_agent_v2.py` (Line 39: `class AssessmentAgentV2(BaseAgent)`)
- `backend/agents/v2/gameplan_agent_v2.py`
- `backend/agents/v2/execution_agent_v2.py`
- `backend/agents/v2/awards_agent_v2.py`
- `backend/agents/v2/extracurriculars_agent_v2.py`
- `backend/agents/v2/programs_agent_v2.py`
- `backend/agents/v2/scholarships_agent_v2.py`

**All inherit:** `intelligence_types` (dict) from BaseAgent

### 4. **Frontend (Works - Not Affected)**
**File:** `frontend/app/assessment/page.tsx`
**Lines:** 39-68
**Status:** ✅ Correctly calls v2 API, handles errors gracefully

The frontend properly catches the error but shows generic error message:
```typescript
} catch (error) {
    console.error('[Assessment] Failed to load agent:', error);
}
```

---

## Impact Analysis

### Broken Functionality
- ❌ All 7 v2.0 agent chat endpoints return 500 error
- ❌ Assessment Agent unusable
- ❌ GamePlan Agent unusable
- ❌ Execution Agent unusable
- ❌ Awards Agent unusable
- ❌ Extracurriculars Agent unusable
- ❌ Programs Agent unusable
- ❌ Scholarships Agent unusable

### Working Functionality
- ✅ Metadata endpoint: `GET /api/agents/v2/{agent_type}/metadata`
- ✅ Status endpoint: `GET /api/agents/v2/{agent_type}/status/{student_id}`
- ✅ Health endpoint: `GET /health`
- ✅ Auth endpoints: `POST /auth/login`, `GET /auth/me`
- ✅ Student endpoints: `GET /api/students/{student_id}`

### User Experience
1. User can access entry portal ✅
2. User can login ✅
3. User can navigate to any agent page ✅
4. User sees agent metadata and status ✅
5. User tries to send message ❌ **FAILS HERE**
6. User sees generic error: "I apologize, but I encountered an error. Please try again."

---

## Proposed Fix

### Option 1: Update Router (Recommended)
**File:** `backend/api/v2/routes/agents.py:153`

```python
# Change from:
"intelligence_types": len(agent.intelligence_type_ids),

# To:
"intelligence_types": len(agent.intelligence_types) if hasattr(agent, 'intelligence_types') else 0,
```

**Pros:**
- Minimal change (1 line)
- Matches actual BaseAgent implementation
- Uses safe `hasattr()` check
- Works for all 7 agents immediately

**Cons:**
- None

### Option 2: Add Property to BaseAgent
**File:** `backend/agents/base_agent.py`

```python
@property
def intelligence_type_ids(self) -> List[str]:
    """Return list of intelligence type IDs"""
    return list(self.intelligence_types.keys())
```

**Pros:**
- Provides both interfaces
- More explicit API

**Cons:**
- Adds unnecessary abstraction
- Requires BaseAgent modification
- More complex

---

## Testing Plan

### 1. Manual Testing
```bash
# Test metadata (should work)
curl http://localhost:8000/api/agents/v2/assessment/metadata

# Test status (should work)
curl http://localhost:8000/api/agents/v2/assessment/status/new-huda

# Test chat (currently fails, should work after fix)
curl -X POST http://localhost:8000/api/agents/v2/chat \
  -H "Content-Type: application/json" \
  -d '{"agent_type":"assessment","student_id":"new-huda","student_name":"Huda","message":"hello"}'
```

### 2. Frontend Testing
1. Navigate to: `http://localhost:3000/assessment`
2. Verify welcome message loads
3. Send test message: "Hello"
4. Verify agent responds
5. Check console for errors (should be none)

### 3. All Agents Testing
Test each agent page:
- `/assessment` ✓
- `/gameplan` ✓
- `/execution` ✓
- `/awards` ✓
- `/extracurriculars` ✓
- `/programs` ✓
- `/scholarships` ✓

---

## Related Issues

### Similar Patterns to Check

Search for other potential `intelligence_type_ids` references:
```bash
grep -r "intelligence_type_ids" backend/api/v2/
```

**Result:** Only one occurrence at line 153 in agents.py

---

## Verification

### Before Fix
```bash
$ curl -X POST http://localhost:8000/api/agents/v2/chat \
  -H "Content-Type: application/json" \
  -d '{"agent_type":"assessment","student_id":"new-huda","message":"test"}'

{"detail":"Chat error: 'AssessmentAgentV2' object has no attribute 'intelligence_type_ids'"}
```

### After Fix (Expected)
```bash
$ curl -X POST http://localhost:8000/api/agents/v2/chat \
  -H "Content-Type: application/json" \
  -d '{"agent_type":"assessment","student_id":"new-huda","message":"test"}'

{
  "response": "Hello! I'm your Assessment Agent...",
  "agent_type": "assessment",
  "student_id": "new-huda",
  "phase": "foundation",
  "metadata": {
    "intelligence_types": 13,
    "facts_extracted": 0
  }
}
```

---

## Timeline

**Discovered:** 2025-11-14 23:35 UTC
**Root Cause Identified:** 2025-11-14 23:37 UTC
**Bug Report Created:** 2025-11-14 23:40 UTC
**Fix Ready:** Awaiting approval

---

## Approval Required

This bug report is complete. Awaiting explicit user approval to apply the fix.

**Recommended Action:** Apply Option 1 (Update Router)

**Fix Command:**
```bash
# Edit backend/api/v2/routes/agents.py line 153
# Change: len(agent.intelligence_type_ids)
# To: len(agent.intelligence_types) if hasattr(agent, 'intelligence_types') else 0
```

---

**End of Bug Report #004**
