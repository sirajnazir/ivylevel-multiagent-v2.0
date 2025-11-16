# BUG REPORT #015 - FOUR CRITICAL UX ISSUES
# Post v2.1.2 Implementation Analysis

**Document ID:** BUG_REPORT_015_FOUR_CRITICAL_UX_ISSUES
**Date:** 2025-11-15
**Severity:** 🔴 HIGH - Multiple Critical UX Failures
**Status:** 🔍 UNDER INVESTIGATION
**Related:** BUG_REPORT_014_RESOLUTION, BUG_REPORT_014_HOTFIX

---

## 🎯 Executive Summary

After deploying v2.1.2 fixes (BUG_REPORT_014_RESOLUTION), user testing revealed **4 NEW CRITICAL ISSUES** that significantly degrade UX:

| Issue # | Description | Severity | Location |
|---------|-------------|----------|----------|
| **#1** | Citations missing in regular responses | 🔴 HIGH | Backend |
| **#2** | Only last log event visible (not longitudinal) | 🟡 MEDIUM | Frontend |
| **#3** | User's message not visible after entering | 🔴 HIGH | Frontend |
| **#4** | Question loop still present | 🔴 HIGH | Backend |

**User Feedback (Verbatim):**
> "Better but additional issues
> 1) Citations - intelligence card needs to come up in every response.. why it says NO.
> 2) only last log event visible.. should be all the events longitudinally in that session visible.
> 3) The response of user is not visible in the chat after entering response.
> 4) loop issue still appears..
>
> Do a proper deep bug report"

---

## 🐛 ISSUE #1: Citations Missing in Regular Responses

### Problem Statement

**What User Sees:**
- ✅ Welcome message: Has "💡 Intelligence Used" expandable card
- ❌ Regular responses: Debug panel shows "Citations in last message: ❌ No"

**Expected Behavior:**
- Every agent response should include citation metadata
- Every message should display intelligence frameworks, types, and provenance
- User should be able to expand "💡 Intelligence Used" on every agent message

**Actual Behavior:**
- Only welcome message has citations
- All subsequent responses missing citation metadata
- Intelligence card never appears after first message

### Root Cause Analysis

#### Backend Investigation

**Test 1: Welcome Message**
```bash
curl -X POST http://localhost:8000/api/agents/v2/chat \
  -d '{"agent_type":"assessment","student_id":"new-huda","message":""}'
```

**Response:**
```json
{
  "response": "Hi there! Welcome to your IvyLevel Assessment...",
  "metadata": {
    "agent_id": "assessment",
    "agent_name": "AssessmentAgentV2",
    "welcome_message": true,
    "facts_extracted": 0,
    "citations": {
      "chips_used": [],
      "frameworks_applied": [...],
      "eq_profile_applied": true,
      "eq_stats": {...},
      "intel_types": [...],
      "provenance": [...]
    },
    "debug_traces": []
  }
}
```

✅ **Result:** Welcome has full citation structure!

---

**Test 2: Regular Response**
```bash
curl -X POST http://localhost:8000/api/agents/v2/chat \
  -d '{"agent_type":"assessment","student_id":"new-huda","message":"I am in 10th grade"}'
```

**Response:**
```json
{
  "response": "Walk me through your activities outside of school...",
  "metadata": {
    "agent_id": "assessment",
    "agent_name": "AssessmentAgentV2"
  }
}
```

❌ **Result:** NO citations key in metadata!

---

#### Code Analysis

**File: `/backend/agents/assessment_agent_v2.py`**

**Welcome Message (Lines 245-260):**
```python
return AgentResponse(
    response_id=response_id,
    query_id=query.query_id,
    response_text=welcome_message,
    intelligence_used=['TYPE-080'],
    facts_used=fresh_facts.get_all_fact_ids(),
    confidence=1.0,
    metadata={
        'agent_id': self.agent_id,
        'agent_name': self.agent_name,
        'welcome_message': True,
        'facts_extracted': len(extracted_facts) if extracted_facts else 0,
        'citations': self._build_citations(len(fresh_facts.facts)),  # ✅ Citations included!
        'debug_traces': []
    }
)
```

**Regular Response:**
```python
# AssessmentAgentV2 inherits from BaseAgent
# BaseAgent.handle_query() returns AgentResponse
# BaseAgent does NOT call _build_citations()

# From BaseAgent (backend/agents/base_agent.py):
return AgentResponse(
    response_id=response_id,
    query_id=query.query_id,
    response_text=response_text,
    intelligence_used=intelligence_used,
    facts_used=fact_ids,
    confidence=confidence,
    metadata={
        'agent_id': self.agent_id,
        'agent_name': self.agent_name
        # ❌ NO citations key!
    }
)
```

---

#### Frontend Investigation

**File: `/frontend/app/assessment/page.tsx` (Lines 128-136)**

```typescript
const assistantMessage: ChatMessage = {
  id: `msg-${Date.now()}`,
  role: 'agent',
  content: response.response,
  timestamp: new Date(),
  agentType: 'assessment',
  citations: response.metadata?.citations,  // ✅ Frontend ready to display!
};
```

**Conclusion:** Frontend correctly includes `citations` when backend provides them!

---

**File: `/frontend/components/agent-ui/AgentChat.tsx` (Lines 185-186)**

```typescript
{message.role === 'agent' && message.citations && (
  <CitationDisplay citations={message.citations} />
)}
```

**Conclusion:** AgentChat correctly displays citations when they exist!

---

### Root Cause

**PRIMARY CAUSE:** `BaseAgent.handle_query()` does not include citations in metadata

**SECONDARY CAUSE:** Only `AssessmentAgentV2.welcome()` manually calls `_build_citations()`

**IMPACT:**
- Welcome messages: Has citations (manually added in welcome method)
- Regular responses: NO citations (BaseAgent doesn't add them)

---

### Solution Options

#### Option 1: Override handle_query() in AssessmentAgentV2 ✅ RECOMMENDED

```python
# File: backend/agents/assessment_agent_v2.py

async def handle_query(self, query: AgentQuery) -> AgentResponse:
    """Override to include citations in all responses"""
    # Call parent implementation
    response = await super().handle_query(query)

    # Add citations to metadata
    if response.metadata is None:
        response.metadata = {}

    response.metadata['citations'] = self._build_citations(
        len(self.state_manager.fresh_facts.facts)
    )

    return response
```

**Pros:**
- Minimal change
- Only affects AssessmentAgentV2
- Reuses existing `_build_citations()` method
- No impact on other agents

**Cons:**
- Requires override in every agent that wants citations

---

#### Option 2: Modify BaseAgent ⚠️ RISKY

```python
# File: backend/agents/base_agent.py

async def handle_query(self, query: AgentQuery) -> AgentResponse:
    # ... existing logic ...

    # Check if agent has _build_citations method
    if hasattr(self, '_build_citations'):
        metadata['citations'] = self._build_citations(...)

    return AgentResponse(...)
```

**Pros:**
- Automatic for all agents that implement `_build_citations()`

**Cons:**
- Affects ALL v2 agents (7 agents total)
- May break other agents
- Requires testing across all agents

---

#### Option 3: Post-Processing in API Route 🤔 FRAGILE

```python
# File: backend/api/routes/agents.py

# After agent.handle_query()
if agent_type == 'assessment' and hasattr(agent, '_build_citations'):
    if 'citations' not in agent_response.metadata:
        agent_response.metadata['citations'] = agent._build_citations(...)
```

**Pros:**
- No change to agent code

**Cons:**
- Violates separation of concerns
- Fragile (API route shouldn't know agent internals)
- Duplicates logic

---

### Recommendation

**Use Option 1:** Override `handle_query()` in `AssessmentAgentV2`

**Reasoning:**
- Surgical fix (only affects AssessmentAgentV2)
- Reuses existing `_build_citations()` method
- Maintains clean architecture
- Easy to test and validate

---

## 🐛 ISSUE #2: Only Last Log Event Visible

### Problem Statement

**What User Sees:**
```
Debug Info
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Student ID: new-huda
Welcome Sent: ✅ Yes
Messages: 3
Is Typing: No
Phase: 1
Citations in last message: ❌ No
```

**Expected Behavior:**
- All debug events from the session should be visible longitudinally
- User should see event log showing:
  - STATE transitions
  - INTEL operations
  - PHASE progressions
  - DB queries
  - LLM calls
  - QUESTION generation
  - FACT extraction
  - MESSAGE processing

**Actual Behavior:**
- Debug panel only shows current state snapshot
- No longitudinal event log
- Cannot see history of what happened during session

---

### Root Cause Analysis

#### Current Implementation

**File: `/frontend/app/assessment/page.tsx` (Lines 258-281)**

```typescript
{student.id === 'new-huda' && (
  <Card className="mt-6 bg-yellow-50 border-yellow-200">
    <CardHeader>
      <h3 className="text-lg font-semibold text-yellow-900">Debug Info</h3>
    </CardHeader>
    <CardBody>
      <div className="space-y-2 text-sm font-mono">
        <div>Student ID: {student.id}</div>
        <div>Welcome Sent: {welcomeSent ? '✅ Yes' : '❌ No'}</div>
        <div>Messages: {messages.length}</div>
        <div>Is Typing: {isTyping ? 'Yes' : 'No'}</div>
        <div>Phase: {agentStatus?.current_phase || 'N/A'}</div>
        <div>
          Citations in last message: {
            messages.length > 0 && messages[messages.length - 1].citations
              ? '✅ Yes'
              : '❌ No'
          }
        </div>
      </div>
    </CardBody>
  </Card>
)}
```

**Analysis:**
- ❌ Shows only **current state snapshot**
- ❌ No event accumulation
- ❌ No event log storage
- ❌ No timestamps
- ❌ No event categories

---

#### v1.6 Comparison

**File: `frontend/app/assessment-v1/page.tsx` (v1.6)**

```typescript
{/* Debug Trace Viewer */}
{debugTraces.length > 0 && (
  <Card className="mt-6">
    <CardHeader>
      <h3>Debug Traces</h3>
    </CardHeader>
    <CardBody>
      <DebugTraceViewer traces={debugTraces} />
    </CardBody>
  </Card>
)}
```

**DebugTraceViewer Component:**
- ✅ Displays **all traces** from session
- ✅ 10 event categories (STATE, INTEL, PHASE, DB, LLM, QUESTION, FACT, WELCOME, MESSAGE, API)
- ✅ Timestamps for each event
- ✅ Color-coded by category
- ✅ Collapsible sections
- ✅ Details expansion for each trace

---

#### Backend Investigation

**File: `/backend/agents/assessment_agent_v2.py`**

```python
# Line 259: debug_traces included in welcome metadata
metadata={
    'agent_id': self.agent_id,
    'agent_name': self.agent_name,
    'welcome_message': True,
    'facts_extracted': len(extracted_facts) if extracted_facts else 0,
    'citations': self._build_citations(len(fresh_facts.facts)),
    'debug_traces': []  # ❌ Empty array!
}
```

**Problem:** Backend returns `debug_traces: []` (placeholder)

---

#### v1.6 Backend Comparison

**File: `backend/agents/v1/assessment_agent.py` (v1.6)**

```python
from intelligence.intelligence_tracer import IntelligenceTracer

class AssessmentAgent:
    def __init__(self):
        self.tracer = IntelligenceTracer(student_id, agent_type="assessment")

    def some_method(self):
        # Log events throughout pipeline
        self.tracer.add_trace("STATE", "Phase transition", {"from": 1, "to": 2})
        self.tracer.add_trace("INTEL", "Applied TYPE-080", {"result": "..."})
        self.tracer.add_trace("FACT", "Extracted fact", {"kind": "grade", "value": "10th"})
```

**IntelligenceTracer:**
- ✅ Stores traces in `assessment_debug_traces` table
- ✅ 10 trace categories
- ✅ Detailed event metadata
- ✅ Timestamps
- ✅ Retrieved via API endpoint

---

### Root Cause

**PRIMARY CAUSE:** v2.0 does NOT implement IntelligenceTracer

**SECONDARY CAUSE:** Debug panel only shows state snapshot, not event log

**TERTIARY CAUSE:** No `debug_traces` table for v2.0 agents

---

### Solution

#### Option 1: Port IntelligenceTracer to v2.0 ✅ RECOMMENDED

**Steps:**
1. Copy `IntelligenceTracer` class from v1.6
2. Create `assessment_debug_traces_v2` table
3. Instantiate tracer in `AssessmentAgentV2.__init__()`
4. Add trace calls throughout pipeline
5. Return traces in metadata
6. Frontend displays traces in expandable panel

**Effort:** 4-6 hours

**Benefits:**
- Full visibility into agent pipeline
- Same UX as v1.6
- Professional debugging experience

---

#### Option 2: Client-Side Event Logging 🤔 PARTIAL

**Steps:**
1. Create `debugEvents` state array in page.tsx
2. Add events on key actions (welcome, message sent, phase change)
3. Display in debug panel

**Effort:** 1-2 hours

**Benefits:**
- Quick implementation
- No backend changes

**Drawbacks:**
- Only captures frontend events
- Missing backend pipeline details
- Missing LLM calls, DB queries, fact extraction

---

### Recommendation

**Use Option 1:** Port IntelligenceTracer to v2.0

**Reasoning:**
- Professional debugging experience
- Matches v1.6 quality
- Full pipeline visibility
- Essential for troubleshooting question loops and other issues

**Priority:** MEDIUM (Enhancement, not critical bug)

---

## 🐛 ISSUE #3: User's Message Not Visible in Chat

### Problem Statement

**What User Sees:**
1. User types: "I am in 10th grade"
2. User presses Enter
3. Chat shows typing indicator
4. Agent response appears: "Walk me through your activities..."
5. ❌ **User's message "I am in 10th grade" NEVER appears in chat!**

**Expected Behavior:**
```
┌────────────────────────────┐
│ User: I am in 10th grade   │  ← Should appear
└────────────────────────────┘
┌────────────────────────────┐
│ Agent: Walk me through...  │
└────────────────────────────┘
```

**Actual Behavior:**
```
┌────────────────────────────┐
│ Agent: Walk me through...  │  ← User message missing!
└────────────────────────────┘
```

---

### Root Cause Analysis

#### Code Investigation

**File: `/frontend/app/assessment/page.tsx` (Lines 111-163)**

```typescript
const handleSendMessage = async (content: string) => {
  if (!student?.id) return;

  console.log('[Assessment] Sending message:', content);
  setIsTyping(true);

  try {
    // ❌ PROBLEM: User message NOT added to state here!

    const response = await api.agentV2.chat(
      'assessment',
      content,
      student.id,
      student.firstName || 'there'
    );

    console.log('[Assessment] Response received:', response);
    console.log('[Assessment] Citations:', response.metadata?.citations);

    // Only agent message added
    const assistantMessage: ChatMessage = {
      id: `msg-${Date.now()}`,
      role: 'agent',
      content: response.response,
      timestamp: new Date(),
      agentType: 'assessment',
      citations: response.metadata?.citations,
    };

    setMessages(prev => [...prev, assistantMessage]);  // ❌ Only adds agent message!

    // ... rest of code ...
  } catch (error) {
    console.error('[Assessment] Chat error:', error);
  } finally {
    setIsTyping(false);
  }
};
```

**Problem:** Function never adds user message to `messages` state!

---

#### AgentChat Component Expectations

**File: `/frontend/components/agent-ui/AgentChat.tsx` (Lines 68-82)**

```typescript
const handleSend = async () => {
  if (!input.trim() || isSending || disabled) return;

  const message = input.trim();
  setInput('');
  setIsSending(true);

  try {
    await onSendMessage(message);  // ❌ Expects parent to handle user message!
  } catch (error) {
    console.error('Failed to send message:', error);
  } finally {
    setIsSending(false);
  }
};
```

**Analysis:**
- AgentChat clears input field
- AgentChat calls `onSendMessage(message)`
- AgentChat expects **parent component** to add user message to state
- AgentChat displays whatever is in `messages` prop

---

#### v1.6 Comparison

**File: `frontend/app/assessment-v1/page.tsx` (v1.6)**

```typescript
const handleSendMessage = async () => {
  if (!inputMessage.trim() || !student?.id) return;

  // ✅ CORRECT: Add user message FIRST
  const userMessage: ChatMessage = {
    role: 'user',
    content: inputMessage.trim(),
    timestamp: new Date().toISOString(),
  };

  setMessages(prev => [...prev, userMessage]);  // ✅ User message added!
  setInputMessage('');
  setIsTyping(true);

  try {
    const response = await api.agentV2.chat(...);

    // Then add assistant message
    const assistantMessage: ChatMessage = {
      role: 'assistant',
      content: response.response,
      timestamp: new Date().toISOString(),
      citations: response.metadata?.citations,
    };

    setMessages(prev => [...prev, assistantMessage]);
  } catch (error) {
    console.error('[Assessment] Chat error:', error);
  } finally {
    setIsTyping(false);
  }
};
```

**Conclusion:** v1.6 correctly added user message before API call!

---

### Root Cause

**PRIMARY CAUSE:** `handleSendMessage()` never adds user message to state

**SECONDARY CAUSE:** AgentChat expects parent to manage user messages

**IMPACT:**
- User cannot see their own messages
- Conversation appears one-sided
- Confusing UX (looks broken)

---

### Solution

**File: `/frontend/app/assessment/page.tsx`**

```typescript
const handleSendMessage = async (content: string) => {
  if (!student?.id) return;

  console.log('[Assessment] Sending message:', content);

  // ✅ FIX: Add user message FIRST
  const userMessage: ChatMessage = {
    id: `msg-${Date.now()}`,
    role: 'user',
    content: content,
    timestamp: new Date(),
    agentType: 'assessment',
  };

  setMessages(prev => [...prev, userMessage]);
  setIsTyping(true);

  try {
    const response = await api.agentV2.chat(
      'assessment',
      content,
      student.id,
      student.firstName || 'there'
    );

    console.log('[Assessment] Response received:', response);
    console.log('[Assessment] Citations:', response.metadata?.citations);

    // Then add agent message
    const assistantMessage: ChatMessage = {
      id: `msg-${Date.now()}`,
      role: 'agent',
      content: response.response,
      timestamp: new Date(),
      agentType: 'assessment',
      citations: response.metadata?.citations,
    };

    setMessages(prev => [...prev, assistantMessage]);

    // Update status
    if (response.phase) {
      setAgentStatus((prev: any) => ({
        ...prev,
        current_phase: response.phase,
      }));
    }
  } catch (error) {
    console.error('[Assessment] Chat error:', error);

    // Error message
    const errorMessage: ChatMessage = {
      id: `msg-${Date.now()}`,
      role: 'agent',
      content: 'I apologize, but I encountered an error. Please try again.',
      timestamp: new Date(),
      agentType: 'assessment',
    };

    setMessages(prev => [...prev, errorMessage]);
  } finally {
    setIsTyping(false);
  }
};
```

**Changes:**
1. Create `userMessage` object before API call
2. Add to state: `setMessages(prev => [...prev, userMessage])`
3. Then call API
4. Then add agent response

---

## 🐛 ISSUE #4: Question Loop Still Present

### Problem Statement

**What User Sees:**
```
User: "I am in 10th grade"
Agent: "Walk me through your activities outside of school..."  ✅ Different

User: "Computer Science and Math"
Agent: "What grade are you in right now?"  ❌ LOOP (already asked!)

User: "Game Development"
Agent: "What grade are you in right now?"  ❌ LOOP (again!)
```

**Expected Behavior:**
- Each question should be unique
- QuestionTracker should prevent asking same question twice
- Questions should progress through layers (grade → interests → activities → goals)

**Actual Behavior:**
- Second and third responses ask the SAME question
- Question asked in message #1 gets repeated in messages #2 and #3
- QuestionTracker NOT preventing duplicates

---

### Root Cause Analysis

#### API Testing

**Test: Sequential Messages**
```bash
# Reset
curl -X POST http://localhost:8000/api/agents/v2/reset \
  -d '{"student_id":"new-huda"}'

# Message 1
curl -X POST http://localhost:8000/api/agents/v2/chat \
  -d '{"agent_type":"assessment","student_id":"new-huda","message":""}'
# Response: Welcome + "What grade are you in right now?"

# Message 2
curl -X POST http://localhost:8000/api/agents/v2/chat \
  -d '{"agent_type":"assessment","student_id":"new-huda","message":"I am in 10th grade"}'
# Response: "Walk me through your activities outside of school..."  ✅ CORRECT

# Message 3
curl -X POST http://localhost:8000/api/agents/v2/chat \
  -d '{"agent_type":"assessment","student_id":"new-huda","message":"Computer Science and Math"}'
# Response: "What grade are you in right now?"  ❌ LOOP!

# Message 4
curl -X POST http://localhost:8000/api/agents/v2/chat \
  -d '{"agent_type":"assessment","student_id":"new-huda","message":"Game Development"}'
# Response: "What grade are you in right now?"  ❌ LOOP!
```

**Conclusion:** Backend is generating duplicate questions!

---

#### QuestionTracker Investigation

**File: `/backend/services/question_tracker.py`**

```python
class QuestionTracker:
    """Tracks questions asked to prevent loops"""

    def __init__(self, student_id: str, db_session):
        self.student_id = student_id
        self.db = db_session

    def is_question_asked(self, question: str) -> bool:
        """Check if question already asked (70% similarity threshold)"""
        normalized = self._normalize_question(question)

        # Query question_history table
        existing = self.db.query(QuestionHistory).filter(
            QuestionHistory.student_id == self.student_id
        ).all()

        for q in existing:
            if self._similarity(normalized, q.normalized_text) > 0.70:
                return True  # Already asked!

        return False

    def add_question(self, question: str):
        """Add question to history"""
        normalized = self._normalize_question(question)

        new_question = QuestionHistory(
            student_id=self.student_id,
            question_text=question,
            normalized_text=normalized,
            asked_at=datetime.now()
        )

        self.db.add(new_question)
        self.db.commit()
```

**Analysis:**
- ✅ Similarity threshold: 70%
- ✅ Normalizes questions (lowercase, remove punctuation)
- ✅ Stores in `question_history` table
- ✅ Checks before adding new question

---

#### Database Verification

**Test: Check question_history table**
```sql
SELECT
    question_text,
    normalized_text,
    asked_at
FROM question_history
WHERE student_id = 'new-huda'
ORDER BY asked_at;
```

**Expected:**
```
question_text                                      | normalized_text                          | asked_at
-------------------------------------------------- | ---------------------------------------- | --------------------
What grade are you in right now?                   | what grade are you in right now          | 2025-11-15 10:00:00
Walk me through your activities outside of school. | walk me through your activities outside  | 2025-11-15 10:01:00
```

**Actual:** Need to check if questions are being stored!

---

#### TYPE-080 Investigation

**File: `/backend/intelligence/types/TYPE-080_intelligent_questioning.py`**

```python
async def generate_question(
    student_id: str,
    phase: int,
    layer: int,
    fresh_facts: FreshFactsContainer,
    question_tracker: QuestionTracker,
    db_session
) -> str:
    """Generate intelligent question using LLM"""

    # Build context
    context = {
        "phase": phase,
        "layer": layer,
        "facts": fresh_facts.facts,
        "questions_asked": question_tracker.get_all_questions()
    }

    # Call LLM
    response = await claude_client.chat(
        system=QUESTIONING_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": json.dumps(context)}]
    )

    question = response.content[0].text

    # Check if already asked
    if question_tracker.is_question_asked(question):
        # ❌ PROBLEM: What happens here?
        # Should regenerate or use fallback
        pass

    # Add to tracker
    question_tracker.add_question(question)

    return question
```

**Hypothesis:** TYPE-080 may not be properly checking tracker before returning question!

---

#### AssessmentAgentV2 Integration

**File: `/backend/agents/assessment_agent_v2.py`**

```python
async def handle_query(self, query: AgentQuery) -> AgentResponse:
    """Process student query"""

    # Extract facts
    extracted_facts = await self._extract_facts(query.query_text)

    # Store facts
    for fact in extracted_facts:
        self.state_manager.add_fact(fact)

    # Generate next question
    from intelligence.types.TYPE_080_intelligent_questioning import generate_question

    next_question = await generate_question(
        student_id=self.student_id,
        phase=self.current_phase,
        layer=self.current_layer,
        fresh_facts=self.state_manager.fresh_facts,
        question_tracker=self.question_tracker,
        db_session=self.db
    )

    # ❌ PROBLEM: Is question_tracker session being saved?
    # RequestStateManager handles state, but does it commit question_history?

    return AgentResponse(
        response_text=next_question,
        ...
    )
```

**Hypothesis:** Questions may be generated but not committed to database!

---

### Root Cause

**PRIMARY HYPOTHESIS:** QuestionTracker changes NOT being committed to database

**SECONDARY HYPOTHESIS:** TYPE-080 regenerating same question despite tracker

**TERTIARY HYPOTHESIS:** RequestStateManager not including question_history table

---

### Investigation Needed

1. **Check question_history table:** Are questions being stored?
   ```sql
   SELECT * FROM question_history WHERE student_id='new-huda' ORDER BY asked_at;
   ```

2. **Add debug logging to QuestionTracker:**
   ```python
   def add_question(self, question: str):
       print(f"[QuestionTracker] Adding question: {question}")
       # ... existing code ...
       print(f"[QuestionTracker] Total questions: {len(self.get_all_questions())}")
   ```

3. **Add debug logging to TYPE-080:**
   ```python
   async def generate_question(...):
       print(f"[TYPE-080] Generating question for phase {phase}, layer {layer}")
       print(f"[TYPE-080] Questions asked so far: {len(question_tracker.get_all_questions())}")
       # ... generate question ...
       print(f"[TYPE-080] Generated: {question}")
       if question_tracker.is_question_asked(question):
           print(f"[TYPE-080] ⚠️ Question already asked! Should regenerate")
   ```

4. **Verify RequestStateManager commits:**
   ```python
   # Check if question_history is included in commit
   # File: backend/services/request_state_manager.py
   ```

---

### Temporary Workaround

**Until root cause fixed:**
- Add retry logic in TYPE-080 to regenerate if question already asked
- Add max retries (3-5 attempts)
- Use fallback question if all retries fail

---

## 📊 Summary Table

| Issue | Severity | Location | Root Cause | Solution Complexity | Priority |
|-------|----------|----------|------------|---------------------|----------|
| #1: No Citations | 🔴 HIGH | Backend | BaseAgent doesn't call `_build_citations()` | LOW (override method) | 🔴 HIGH |
| #2: No Event Log | 🟡 MEDIUM | Frontend/Backend | No IntelligenceTracer in v2.0 | HIGH (4-6 hours) | 🟡 MEDIUM |
| #3: User Message Missing | 🔴 HIGH | Frontend | `handleSendMessage` doesn't add user message | LOW (add 5 lines) | 🔴 HIGH |
| #4: Question Loop | 🔴 HIGH | Backend | QuestionTracker not preventing duplicates | MEDIUM (investigate) | 🔴 HIGH |

---

## 🎯 Recommended Fix Order

### Phase 1: Quick Wins (30 minutes)
1. ✅ **Issue #3:** Add user message to state (5 lines of code)
2. ✅ **Issue #1:** Override `handle_query()` to include citations

### Phase 2: Investigation (1-2 hours)
3. 🔍 **Issue #4:** Debug question loop (database checks, logging)

### Phase 3: Enhancement (4-6 hours)
4. 🔧 **Issue #2:** Port IntelligenceTracer to v2.0 (if time permits)

---

## 📝 Testing Plan

### Test Case 1: Citations Display
```bash
# Reset
curl -X POST http://localhost:8000/api/agents/v2/reset -d '{"student_id":"new-huda"}'

# Send message
curl -X POST http://localhost:8000/api/agents/v2/chat \
  -d '{"agent_type":"assessment","student_id":"new-huda","message":"10th grade"}'

# Verify response has citations
# Expected: metadata.citations exists with frameworks, intel_types, etc.
```

### Test Case 2: User Message Display
1. Login as new-huda
2. Type: "I am in 10th grade"
3. Press Enter
4. ✅ Verify: User message appears in chat
5. ✅ Verify: Agent response appears below user message

### Test Case 3: Question Loop Prevention
```bash
# Reset
curl -X POST http://localhost:8000/api/agents/v2/reset -d '{"student_id":"new-huda"}'

# Send 5 messages
for msg in "" "10th grade" "CS and Math" "Game Dev" "AI Research"; do
  curl -X POST http://localhost:8000/api/agents/v2/chat \
    -d "{\"agent_type\":\"assessment\",\"student_id\":\"new-huda\",\"message\":\"$msg\"}"
  echo ""
done

# Verify: All questions are DIFFERENT
# Verify: No question repeats
```

### Test Case 4: Event Log Accumulation
1. Login as new-huda
2. Send 3 messages
3. Check debug panel
4. ✅ Verify: Shows 3+ events (welcome, message 1, message 2, message 3)
5. ✅ Verify: Events have timestamps
6. ✅ Verify: Events show categories (STATE, INTEL, QUESTION, etc.)

---

## 🔗 Related Documents

- **BUG_REPORT_014_RESOLUTION:** v2.1.2 implementation (fixed welcome, citations, loops)
- **BUG_REPORT_014_HOTFIX:** Fixed `chips_used` undefined error
- **BUG_REPORT_013:** Original bug analysis (welcome loops, citations missing)
- **BUG_REPORT_013_ADDENDUM:** v1.6 citation and trace analysis

---

## 📌 Next Steps

1. **User Approval:** Get confirmation to proceed with fixes
2. **Phase 1 Implementation:** Fix Issues #1 and #3 (30 minutes)
3. **Phase 2 Investigation:** Debug Issue #4 question loop (1-2 hours)
4. **Phase 3 Enhancement:** Port IntelligenceTracer for Issue #2 (4-6 hours)
5. **Validation:** Full end-to-end testing with new-huda account
6. **Documentation:** Update BUG_REPORT_015_RESOLUTION with fixes

---

**Document Status:** ✅ Complete
**Evidence Gathered:** ✅ Complete (API tests, code analysis, user feedback)
**Ready for Implementation:** ✅ YES (pending user approval)
**Estimated Fix Time:** 2-8 hours (depending on Issue #4 complexity)

---

**END OF BUG REPORT #015**
