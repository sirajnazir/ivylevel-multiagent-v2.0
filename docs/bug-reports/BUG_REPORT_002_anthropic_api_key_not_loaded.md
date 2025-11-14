# Bug Report 002 - Anthropic API Key Not Loaded from .env

**Date:** 2025-11-10
**Severity:** 🔴 **CRITICAL** - Blocks all LLM functionality
**Status:** 🔴 Open
**Component:** Assessment Agent (backend/agents/assessment_agent.py)

---

## Summary

The Assessment Agent fails to make Claude API calls because the `ANTHROPIC_API_KEY` environment variable is not being loaded from `backend/.env`. The Anthropic client is initialized with `None`, causing authentication errors.

---

## What User Expected

When sending a message to the Assessment Agent:
1. User sends: "11" (their grade)
2. Agent extracts facts using Claude (TYPE-002: Fact Extraction)
3. Agent generates follow-up question using Claude (TYPE-080: Question Generation)
4. User receives intelligent response

## What User Got

```
Error: "Could not resolve authentication method. Expected either api_key or auth_token to be set. Or for one of the `X-Api-Key` or `Authorization` headers to be explicitly omitted"
```

Agent returns fallback message:
```
"I'm having trouble generating a response. Can you tell me more about yourself?"
```

---

## Root Cause Analysis

### Problem Location

**File:** `backend/agents/assessment_agent.py`
**Lines:** 16-29

```python
import json
import re
import logging
import os
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from anthropic import Anthropic

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Initialize Anthropic client
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
```

### Root Cause

1. **Missing dotenv import:** The file does NOT import `python-dotenv` or call `load_dotenv()`
2. **Environment not loaded:** When the module is imported, `os.getenv("ANTHROPIC_API_KEY")` returns `None`
3. **Client initialized with None:** `Anthropic(api_key=None)` creates a client that cannot authenticate
4. **Silent failure:** No error at initialization time - only fails when making API calls

### Evidence from Logs

```
2025-11-10 17:08:08,042 - agents.assessment_agent - INFO - [LLM] Calling Claude API for fact extraction
2025-11-10 17:08:08,067 - agents.assessment_agent - INFO - [INTEL] ✗ TYPE-002 failed: "Could not resolve authentication method..."
2025-11-10 17:08:08,073 - agents.assessment_agent - INFO - [LLM] Calling Claude API with 2 messages
2025-11-10 17:08:08,075 - agents.assessment_agent - INFO - [INTEL] ✗ TYPE-080 failed: "Could not resolve authentication method..."
```

Both TYPE-002 (Fact Extraction) and TYPE-080 (Question Generation) fail with the same authentication error.

---

## Impact Assessment

### Severity: CRITICAL

**Affected Functionality:**
- ✗ Fact extraction (TYPE-002) - Cannot extract facts from user messages
- ✗ Question generation (TYPE-080) - Cannot generate intelligent follow-up questions
- ✗ Assessment conversation - Agent can only send fallback messages
- ✗ Profile building - No facts collected, IvyScore cannot be calculated
- ✗ All intelligence types - Any feature requiring Claude API fails

**User Experience:**
- Assessment conversation is non-functional
- Agent appears "broken" with generic error messages
- No progress toward 105-fact goal
- Zero value provided to user

### Scope

- **Affects:** ALL users using Assessment Agent
- **Environment:** Development AND production (if deployed)
- **Frequency:** 100% of messages sent to Assessment Agent
- **Data Loss:** No data loss (state persists), but no progress made

---

## Proposed Fix

### Solution 1: Load dotenv in assessment_agent.py (RECOMMENDED)

**File:** `backend/agents/assessment_agent.py`

**Change:**
```python
# BEFORE (lines 16-29)
import json
import re
import logging
import os
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from anthropic import Anthropic

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Initialize Anthropic client
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# AFTER
import json
import re
import logging
import os
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from anthropic import Anthropic
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Initialize Anthropic client
api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
    raise ValueError("ANTHROPIC_API_KEY not found in environment variables. Check backend/.env file.")
client = Anthropic(api_key=api_key)
```

**Pros:**
- Self-contained fix within the agent file
- Explicit error message if API key missing
- No dependencies on other files loading dotenv first

**Cons:**
- dotenv loaded multiple times if multiple agents import it (minor performance impact)

### Solution 2: Load dotenv in main.py

**File:** `backend/api/main.py`

Add at the very top of main.py:
```python
from dotenv import load_dotenv
load_dotenv()
```

**Pros:**
- Centralized environment loading
- Loaded once at application startup

**Cons:**
- Agent file depends on main.py being run first
- Harder to test agent in isolation
- Less explicit error handling

### RECOMMENDED APPROACH

Use **Solution 1** because:
1. Agent is self-contained and testable
2. Explicit error if API key missing
3. Follows "fail fast" principle
4. No hidden dependencies

---

## Testing Recommendations

### Test 1: Verify API Key Loaded

```python
# Test that API key is loaded
import os
from dotenv import load_dotenv
load_dotenv()

api_key = os.getenv("ANTHROPIC_API_KEY")
print(f"API Key loaded: {api_key[:10]}... (length: {len(api_key)})")
# Expected: "sk-ant-api... (length: 108)"
```

### Test 2: Verify Anthropic Client Works

```python
from anthropic import Anthropic
import os
from dotenv import load_dotenv
load_dotenv()

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
response = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=100,
    messages=[{"role": "user", "content": "Say 'test'"}]
)
print(response.content[0].text)
# Expected: "test" or similar response
```

### Test 3: End-to-End Assessment Flow

```bash
# Terminal 1: Restart backend
cd backend
python3 -m uvicorn api.main:app --reload --port 8000

# Terminal 2: Send test message
curl -X POST http://localhost:8000/api/assessment/message \
  -H "Content-Type: application/json" \
  -d '{"student_id":"new-huda","message":"I am in 11th grade"}'

# Expected: Intelligent response about grade, facts extracted
# NOT: "I'm having trouble generating a response"
```

---

## Additional Notes

### Why This Wasn't Caught Earlier

1. **No startup validation:** API key not verified when server starts
2. **Fallback message hides error:** Agent returns generic message instead of crashing
3. **Testing focused on state management:** Recent tests verified database persistence but not LLM calls

### Prevention

Add startup validation in `backend/api/main.py`:

```python
@app.on_event("startup")
async def startup_validation():
    """Validate critical environment variables on startup"""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY not set. Server cannot start.")
    if not api_key.startswith("sk-ant-"):
        raise RuntimeError("ANTHROPIC_API_KEY has invalid format.")
    logger.info("✓ Anthropic API key validated")
```

---

## Related Files

- `backend/agents/assessment_agent.py` (line 29) - Anthropic client initialization
- `backend/.env` (line 25) - ANTHROPIC_API_KEY value
- `backend/api/main.py` - Application startup (should validate env vars)

---

## Next Steps

1. ✅ **Bug Report Created** - This document
2. ⏳ **Team Review** - Wait for approval to implement fix
3. ⏳ **Implement Solution 1** - Add dotenv to assessment_agent.py
4. ⏳ **Test Fix** - Verify end-to-end flow works
5. ⏳ **Add Startup Validation** - Prevent similar issues in future
6. ⏳ **Update Documentation** - Add to CLAUDE.md rules

---

**DO NOT implement fix without team approval.**
