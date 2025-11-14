# Bug Report 003 - Anthropic API Message Format Error (System Role)

**Date:** 2025-11-10
**Severity:** 🔴 **HIGH** - Blocks question generation
**Status:** ✅ **FIXED** (2025-11-10)
**Component:** Assessment Agent (backend/agents/assessment_agent.py)
**Fix:** See BUG_REPORT_003_FIX_IMPLEMENTATION_COMPLETE.md

---

## Summary

TYPE-080 (Adaptive Question Generation) fails with a 400 Bad Request error from Anthropic API because the Assessment Agent is sending system messages with `role: "system"` in the messages array. The Claude Messages API requires system messages to be passed as a top-level `system` parameter, not as a message with role "system".

---

## What User Expected

When sending a message to the Assessment Agent:
1. User sends: "I'm in 11th grade with a 3.9 GPA and I'm interested in computer science"
2. Agent extracts facts using TYPE-002 (✅ WORKS)
3. Agent generates intelligent follow-up question using TYPE-080
4. User receives relevant question about their interests

## What User Got

```json
{
  "response": "I'm having trouble generating a response. Can you tell me more about yourself?",
  "facts_collected": 3,
  "facts_extracted": ["11th grade", "3.9", "computer science"]
}
```

Facts are extracted correctly, but question generation fails with fallback message.

---

## Root Cause Analysis

### Error from Anthropic API

```
Error code: 400 - {
  'type': 'error',
  'error': {
    'type': 'invalid_request_error',
    'message': 'messages: Unexpected role "system". The Messages API accepts a top-level `system` parameter, not "system" as an input message role.'
  },
  'request_id': 'req_011CV1FXH3nProKJbToBibax'
}
```

### Problem Location

**File:** `backend/agents/assessment_agent.py`
**Function:** `_generate_adaptive_question()` (around line 540-570)

### Current Code (WRONG)

```python
def _generate_adaptive_question(self) -> str:
    """Generate adaptive follow-up question using TYPE-080"""

    # Build message history
    messages = [
        {
            "role": "system",  # ❌ WRONG - Cannot use "system" role in messages array
            "content": system_prompt
        },
        *self.conversation_history,
        {
            "role": "user",
            "content": "Generate next question"
        }
    ]

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        messages=messages  # ❌ Contains system role message
    )
```

### Why This is Wrong

**Anthropic Messages API v1 format changed:**

**OLD API (deprecated):**
```python
messages = [
    {"role": "system", "content": "You are..."},  # ✅ Allowed in old API
    {"role": "user", "content": "Hello"}
]
```

**NEW API (current):**
```python
# System prompt is a TOP-LEVEL parameter
response = client.messages.create(
    model="claude-sonnet-4-20250514",
    system="You are...",  # ✅ Correct - top-level parameter
    messages=[
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi there!"},
        {"role": "user", "content": "How are you?"}
    ]
)
```

---

## Impact Assessment

### Severity: HIGH

**Affected Functionality:**
- ✗ Question generation (TYPE-080) - Cannot generate follow-up questions
- ✗ Assessment flow - Agent can only extract facts, not ask intelligent questions
- ✗ User engagement - Falls back to generic "Can you tell me more?"
- ✓ Fact extraction (TYPE-002) - Working perfectly
- ✓ State persistence - Working perfectly

**User Experience:**
- Agent seems "dumb" - just extracts facts but doesn't engage
- No progressive questioning through 27 layers
- Assessment stalls at early layers
- Users must volunteer all information

### Scope

- **Affects:** ALL users using Assessment Agent
- **Environment:** Development AND production (if deployed)
- **Frequency:** 100% of question generation attempts
- **Data Impact:** No data loss, but conversation quality severely degraded

---

## Evidence from Logs

### Successful Fact Extraction (TYPE-002)
```
INFO:agents.assessment_agent:[INTEL] Executing TYPE-002: Fact Extraction
INFO:agents.assessment_agent:[LLM] Calling Claude API for fact extraction
INFO:httpx:HTTP Request: POST https://api.anthropic.com/v1/messages "HTTP/1.1 200 OK"
INFO:agents.assessment_agent:[FACT] Parsed 3 facts from LLM response
INFO:agents.assessment_agent:[INTEL] ✓ TYPE-002 execution complete
```

### Failed Question Generation (TYPE-080)
```
INFO:agents.assessment_agent:[INTEL] Executing TYPE-080: Adaptive Question Generation
INFO:agents.assessment_agent:[LLM] Building message history: 1 messages
INFO:agents.assessment_agent:[LLM] Calling Claude API with 2 messages
INFO:httpx:HTTP Request: POST https://api.anthropic.com/v1/messages "HTTP/1.1 400 Bad Request"
INFO:agents.assessment_agent:[INTEL] ✗ TYPE-080 failed: Error code: 400 - {'type': 'error', 'error': {'type': 'invalid_request_error', 'message': 'messages: Unexpected role "system"...'}}
```

---

## Proposed Fix

### Solution: Separate System Prompt from Messages Array

**File:** `backend/agents/assessment_agent.py`

**Function:** `_generate_adaptive_question()` (around line 540-570)

**BEFORE (Wrong):**
```python
def _generate_adaptive_question(self) -> str:
    """Generate adaptive follow-up question using TYPE-080"""

    # Build system prompt
    system_prompt = f"""You are the Assessment Agent for IvyLevel.

Phase: {self.current_phase}
Layer: {self.current_layer}
Facts collected: {self.facts_collected}/105

Generate an intelligent follow-up question."""

    # Build messages with system role
    messages = [
        {
            "role": "system",
            "content": system_prompt
        },
        *self.conversation_history
    ]

    self.tracer.log('LLM', f'Calling Claude API with {len(messages)} messages')

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            messages=messages
        )
        return response.content[0].text
    except Exception as e:
        self.tracer.log('LLM', f'Error: {str(e)}')
        return "I'm having trouble generating a response. Can you tell me more about yourself?"
```

**AFTER (Correct):**
```python
def _generate_adaptive_question(self) -> str:
    """Generate adaptive follow-up question using TYPE-080"""

    # Build system prompt (separate from messages)
    system_prompt = f"""You are the Assessment Agent for IvyLevel.

Phase: {self.current_phase}
Layer: {self.current_layer}
Facts collected: {self.facts_collected}/105

Generate an intelligent follow-up question."""

    # Build messages WITHOUT system role
    messages = list(self.conversation_history)  # Only user/assistant messages

    self.tracer.log('LLM', f'Calling Claude API with {len(messages)} messages')

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            system=system_prompt,  # ✅ System prompt as top-level parameter
            messages=messages       # ✅ Only user/assistant messages
        )
        return response.content[0].text
    except Exception as e:
        self.tracer.log('LLM', f'Error: {str(e)}')
        return "I'm having trouble generating a response. Can you tell me more about yourself?"
```

### Key Changes:

1. **Remove system role from messages array:**
   ```python
   # BEFORE
   messages = [{"role": "system", "content": system_prompt}, *history]

   # AFTER
   messages = list(self.conversation_history)  # No system message
   ```

2. **Add system as top-level parameter:**
   ```python
   # BEFORE
   response = client.messages.create(
       model="...",
       max_tokens=1000,
       messages=messages  # Contains system role
   )

   # AFTER
   response = client.messages.create(
       model="...",
       max_tokens=1000,
       system=system_prompt,  # ✅ Separate parameter
       messages=messages      # ✅ Only user/assistant
   )
   ```

---

## Related Functions to Check

Search for ALL instances of `{"role": "system"` in assessment_agent.py:

```bash
grep -n '"role": "system"' backend/agents/assessment_agent.py
```

**Functions that likely need fixing:**
1. `_generate_adaptive_question()` - Line ~540 (TYPE-080)
2. `_extract_facts()` - Line ~470 (TYPE-002) - Check if this also has the issue
3. Any other LLM calls in the agent

**Priority:** Fix TYPE-080 first since it's blocking question generation

---

## Testing Recommendations

### Test 1: Verify Message Format

```python
# Check the messages array doesn't contain system role
import json

messages = [
    {"role": "user", "content": "I'm in 11th grade"},
    {"role": "assistant", "content": "Great! What's your GPA?"}
]

# Should NOT contain any message with role="system"
for msg in messages:
    assert msg["role"] in ["user", "assistant"], f"Invalid role: {msg['role']}"

print("✓ Message format valid")
```

### Test 2: End-to-End Question Generation

```bash
# Send message that should trigger question generation
curl -X POST http://localhost:8000/api/assessment/message \
  -H "Content-Type: application/json" \
  -d '{"student_id":"new-huda","message":"I have a 3.9 GPA"}'

# Expected: Intelligent follow-up question like "What subjects do you excel in?"
# NOT: "I'm having trouble generating a response..."
```

### Test 3: Check Logs for 200 OK

```bash
# After fix, should see:
tail -f /tmp/backend_test.log | grep "TYPE-080"

# Expected:
# [INTEL] Executing TYPE-080: Adaptive Question Generation
# HTTP Request: POST https://api.anthropic.com/v1/messages "HTTP/1.1 200 OK"
# [INTEL] ✓ TYPE-080 execution complete
```

---

## Additional Notes

### Why TYPE-002 Works but TYPE-080 Fails

Looking at the logs, TYPE-002 (Fact Extraction) returns 200 OK. This suggests:

1. **Possibility 1:** TYPE-002 is using correct format (system as top-level parameter)
2. **Possibility 2:** TYPE-002 uses a different LLM call pattern

Need to check `_extract_facts()` function to see if it also has this issue.

### Anthropic API Documentation

From Anthropic docs (https://docs.anthropic.com/claude/reference/messages_post):

```json
{
  "model": "claude-sonnet-4-20250514",
  "system": "You are a helpful assistant",  // ✅ Top-level parameter
  "messages": [
    {"role": "user", "content": "Hello"},
    {"role": "assistant", "content": "Hi!"}
  ]
}
```

**System messages are NOT part of the messages array in API v1.**

### Migration Pattern

If you have OLD code with system in messages:
```python
# OLD
messages = [
    {"role": "system", "content": system_text},
    {"role": "user", "content": user_text}
]
client.messages.create(messages=messages)

# NEW
messages = [
    {"role": "user", "content": user_text}
]
client.messages.create(
    system=system_text,
    messages=messages
)
```

---

## Related Files

- `backend/agents/assessment_agent.py` - Line ~540 (_generate_adaptive_question)
- `backend/agents/assessment_agent.py` - Line ~470 (_extract_facts) - Verify this works
- Any other agents that make Claude API calls

---

## Next Steps

1. ✅ **Bug Report Created** - This document
2. ⏳ **Search for all system role usage** - `grep -n '"role": "system"' backend/agents/*.py`
3. ⏳ **Fix _generate_adaptive_question()** - Remove system from messages, add as parameter
4. ⏳ **Test TYPE-080 works** - Should return 200 OK, not 400
5. ⏳ **Verify question quality** - Agent asks intelligent follow-ups
6. ⏳ **Check other agents** - Ensure they also use correct format
7. ⏳ **Update CLAUDE.md** - Add rule about Anthropic message format

---

## Prevention: Add to CLAUDE.md

```markdown
### Anthropic API Rules

**CRITICAL:** When calling Claude Messages API:

✅ **CORRECT:**
```python
response = client.messages.create(
    model="claude-sonnet-4-20250514",
    system="You are...",  # Top-level parameter
    messages=[
        {"role": "user", "content": "..."},
        {"role": "assistant", "content": "..."}
    ]
)
```

❌ **WRONG:**
```python
messages = [
    {"role": "system", "content": "You are..."},  # ❌ Not allowed
    {"role": "user", "content": "..."}
]
response = client.messages.create(messages=messages)
```

**Error if wrong:** `400 Bad Request - Unexpected role "system"`
```

---

**DO NOT implement fix without team approval.**
