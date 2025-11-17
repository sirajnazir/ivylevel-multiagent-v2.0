# BUG REPORT #006: Assessment Agent v2 Initialization Failure

**Date:** 2025-11-14
**Severity:** CRITICAL
**Status:** IDENTIFIED - Awaiting Fix Approval
**Affected Components:** Assessment Agent v2, BaseAgent, IntelligenceRegistry
**Impact:** Login page stuck/frozen, Assessment Agent completely non-functional

---

## Executive Summary

The Assessment Agent v2 is completely broken after Bug #005 fix implementation. The agent fails to initialize properly, resulting in:
- `self.intelligence_types` attribute not being set
- `self.assessment_flow` remaining `None`
- Login page freezing when trying to load assessment
- 500 Internal Server Error on `/api/agents/v2/chat` endpoint

**Root Cause:** Agent name mismatch between AssessmentAgentV2 (`"Assessment Agent v2"`) and IntelligenceRegistry expected key (`"assessment"`).

---

## Problem Statement

### User-Reported Symptom
```
"on login the page is stuck and i see this in console
Failed to load resource: the server responded with a status of 404 (Not Found)
hot-reloader-client.js:241 [Fast Refresh] rebuilding
hot-reloader-client.js:68 [Fast Refresh] done in 5ms"
```

### Actual Technical Issue
Backend returning 500 Internal Server Error on chat requests due to uninitialized agent state.

---

## Root Cause Analysis

### 1. Agent Name Mismatch

**File:** `backend/agents/v2/assessment_agent_v2.py:69-70`
```python
super().__init__(
    agent_name="Assessment Agent v2",  # ← WRONG: Using full display name
    student_id=student_id
)
```

**File:** `backend/intelligence/registry.py:138-148`
```python
agent_types = {
    'assessment': ['TYPE-080', 'TYPE-081', ...],  # ← CORRECT: Expects lowercase key
    'gameplan': ['TYPE-001', 'TYPE-002', ...],
    'execution': [f'TYPE-{i:03d}' for i in range(49, 64)],
    # ... other agents
}

type_codes = agent_types.get(agent_name, [])  # ← Returns [] for "Assessment Agent v2"
return {code: self.types[code] for code in type_codes if code in self.types}  # ← Returns {}
```

**Result:**
`BaseAgent.__init__` calls `intelligence_registry.get_by_agent("Assessment Agent v2")` which returns an **empty dict `{}`** instead of the TYPE-080 through TYPE-088 intelligence types.

### 2. Missing Intelligence Types Attribute

**File:** `backend/agents/base_agent.py:41`
```python
# Load intelligence types for this agent
self.intelligence_types = intelligence_registry.get_by_agent(agent_name)
```

When `agent_name="Assessment Agent v2"`, this returns `{}`, so:
```python
self.intelligence_types = {}  # Empty dict, not the expected intelligence types
```

### 3. Uninitialized Assessment Flow

**File:** `backend/agents/v2/assessment_agent_v2.py:74`
```python
self.assessment_flow: Optional[TYPE_080_FourPhaseAssessmentFlow] = None
```

The assessment flow is set to `None` and **never initialized** because:
1. Bug #005 fix removed the `initialize()` method (correctly)
2. No code was added to initialize `assessment_flow` in `__init__`
3. The intelligence types dict is empty, so can't retrieve TYPE-080

### 4. AttributeError on Chat

**File:** `backend/agents/v2/assessment_agent_v2.py:116`
```python
# Process through TYPE-080
result = self.assessment_flow.process(query)  # ← AttributeError: None has no attribute 'process'
```

---

## Diagnostic Evidence

### Test Output
```bash
$ python3 -c "from agents.v2.assessment_agent_v2 import AssessmentAgentV2; agent = AssessmentAgentV2('test', 'Test'); print(agent.intelligence_types)"
Traceback (most recent call last):
  ...
AttributeError: 'AssessmentAgentV2' object has no attribute 'intelligence_types'
```

### Backend Logs
```
INFO:     127.0.0.1:54829 - "POST /api/agents/v2/chat HTTP/1.1" 500 Internal Server Error
INFO:     127.0.0.1:54827 - "POST /api/agents/v2/chat HTTP/1.1" 500 Internal Server Error
RuntimeWarning: coroutine 'IntelligenceRegistry.get' was never awaited
```

### Frontend Behavior
- Login page loads
- Redirects to dashboard
- Dashboard loads assessment agent
- **Page freezes** - no response from chat endpoint
- Console shows 404 errors (misleading - actual issue is 500 on chat endpoint)

---

## Affected Files

### Primary
1. **backend/agents/v2/assessment_agent_v2.py**
   - Line 69-70: Wrong agent_name passed to BaseAgent
   - Line 74: assessment_flow set to None, never initialized
   - Line 116: Attempts to call .process() on None object

2. **backend/agents/base_agent.py**
   - Line 41: Loads intelligence types using agent_name
   - Design assumes agent_name matches registry keys

3. **backend/intelligence/registry.py**
   - Lines 138-148: Agent type mappings use lowercase short names
   - Line 151: Returns empty dict for unknown agent names

### Secondary
4. **backend/api/v2/routes/agents.py**
   - Lines 141-146: get_agent() instantiates agents
   - Line 149: Calls agent.chat() which fails

---

## Impact Assessment

### Current State
- ❌ Assessment Agent v2: **COMPLETELY BROKEN**
- ❌ Login flow: **FROZEN/STUCK**
- ❌ Chat endpoint: **500 ERRORS**
- ✅ GamePlan Agent v2: Working (uses correct agent_name)
- ❓ Other 5 v2 agents: Unknown (likely same issue)

### User Experience
1. User logs in successfully
2. Redirected to dashboard
3. Assessment page attempts to load
4. **Page freezes indefinitely**
5. No error message shown to user
6. Console shows misleading 404 error

### Data Integrity
- No data corruption (agent fails before any DB writes)
- State persistence not affected (agent never reaches that code)

---

## Cascade Analysis

### Why Bug #005 Fix Created This Issue

**Bug #005 Fix:**
- Removed `async initialize()` method from agents
- Removed `agent.initialize()` call from factory
- **Assumption:** Intelligence types loaded in BaseAgent.__init__ are sufficient

**What Was Missed:**
1. Assessment Agent v2 **requires TYPE-080 instance** to function
2. TYPE-080 must be extracted from `self.intelligence_types` dict
3. `assessment_flow` must be set in `__init__`, not in removed `initialize()`
4. Agent name must match registry keys for types to load

**Bug #005 was correct in principle** (remove unnecessary async initialization) but **incomplete in execution** (didn't ensure all agents could initialize synchronously).

---

## Proposed Fix Options

### Option 1: Fix Agent Name (RECOMMENDED)
**Principle:** Standardize on lowercase short names for all agents

**Changes Required:**
```python
# backend/agents/v2/assessment_agent_v2.py:69
super().__init__(
    agent_name="assessment",  # ← Use registry key
    student_id=student_id
)
```

**Pros:**
- Minimal change
- Aligns with registry design
- Consistent with other agents

**Cons:**
- Need to verify all 7 v2 agents use correct names

---

### Option 2: Add Agent Name Aliases to Registry
**Principle:** Registry supports multiple names per agent

**Changes Required:**
```python
# backend/intelligence/registry.py:138
agent_types = {
    'assessment': [...],
    'Assessment Agent v2': [...],  # Add alias
    # ... other aliases
}
```

**Pros:**
- Backward compatible
- Flexible naming

**Cons:**
- Increases complexity
- Violates single source of truth
- Still doesn't fix assessment_flow initialization

---

### Option 3: Initialize assessment_flow in __init__ (REQUIRED REGARDLESS)
**Principle:** All required attributes must be set in __init__

**Changes Required:**
```python
# backend/agents/v2/assessment_agent_v2.py (after fixing agent_name)
def __init__(self, student_id: str, student_name: str = "there"):
    super().__init__(
        agent_name="assessment",  # Fixed name
        student_id=student_id
    )

    self.student_name = student_name
    self.claude_client = get_claude_client()
    self.registry = IntelligenceRegistry()

    # Initialize assessment flow from loaded intelligence types
    if 'TYPE-080' not in self.intelligence_types:
        raise ValueError(
            f"TYPE-080 not found. Available types: {list(self.intelligence_types.keys())}"
        )

    self.assessment_flow: TYPE_080_FourPhaseAssessmentFlow = \
        self.intelligence_types['TYPE-080']

    # Initialize assessment state
    self.current_phase = 'foundation'
    self.questions_asked = 0
```

**Pros:**
- Ensures agent is fully initialized after __init__
- Provides clear error if TYPE-080 missing
- No async needed

**Cons:**
- Assumes TYPE-080 is already instantiated (need to verify)
- May need similar fix in all 7 agents

---

## Recommended Solution

**Combination of Option 1 + Option 3:**

### Step 1: Fix Agent Name
Change `agent_name="Assessment Agent v2"` → `agent_name="assessment"` in AssessmentAgentV2

### Step 2: Initialize assessment_flow
Add TYPE-080 extraction and assignment in `__init__`

### Step 3: Verify Other Agents
Check all 7 v2 agents for correct agent_name usage:
- AssessmentAgentV2 → `"assessment"`
- GamePlanAgentV2 → `"gameplan"`
- ExecutionAgentV2 → `"execution"`
- AwardsAgentV2 → `"awards"`
- ExtracurricularsAgentV2 → `"ecs"` (NOT "extracurriculars"!)
- ProgramsAgentV2 → `"programs"`
- ScholarshipsAgentV2 → `"scholarships"`

### Step 4: Add Validation
Add assertion in BaseAgent.__init__:
```python
assert len(self.intelligence_types) > 0, \
    f"No intelligence types loaded for agent '{agent_name}'. " \
    f"Valid names: {list(intelligence_registry.agent_types.keys())}"
```

---

## Testing Requirements

### Unit Tests
1. Test AssessmentAgentV2 instantiation succeeds
2. Test `self.intelligence_types` is populated
3. Test `self.assessment_flow` is not None
4. Test `agent.chat("")` returns welcome message
5. Test `agent.chat("message")` processes through TYPE-080

### Integration Tests
1. Test `/api/agents/v2/chat` endpoint returns 200
2. Test login → dashboard → assessment flow works
3. Test all 7 agents can be instantiated
4. Test agent factory caching works

### Regression Tests
1. Verify Bug #005 fix still valid (no async initialization)
2. Verify agents work immediately after instantiation
3. Verify no initialization step required

---

## Related Issues

- **Bug #005:** Agent initialization complexity (FIXED, but created this bug)
- **Potential Bug #007:** Other v2 agents may have same agent_name issue

---

## Prevention Measures

1. **Add agent name validation** in BaseAgent.__init__
2. **Create agent initialization test suite** that validates all agents
3. **Document agent naming convention** in CLAUDE.md
4. **Add CI check** that validates agent names match registry keys

---

## Questions for Review

1. **Should we standardize all agent names to lowercase short forms?**
   - Current: Mixed (some full names, some short names)
   - Proposed: All lowercase short names matching registry keys

2. **Should assessment_flow be initialized in __init__ or lazily on first use?**
   - __init__: Fail fast, clear errors
   - Lazy: More flexible, but hides errors

3. **Should we add agent name aliases to registry for backward compatibility?**
   - Pro: Supports existing code
   - Con: Increases complexity

4. **What is the correct pattern for v2 agents that need specific intelligence types?**
   - Extract from self.intelligence_types in __init__
   - Store as instance attribute
   - Or different pattern?

---

## Next Steps

Awaiting decision on:
1. Which fix option to implement
2. Whether to check all 7 agents or just assessment
3. Whether to add validation/assertions
4. Testing requirements before committing fix

---

**END OF BUG REPORT**
