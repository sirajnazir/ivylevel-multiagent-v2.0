# Testing Guide - Perfect Assessment Agent v2.0

**Date:** November 10, 2025
**Status:** ✅ Ready for Testing

---

## 🎯 Overview

Complete testing guide for the Perfect Assessment Agent v2.0 with auto-reset functionality for the new-huda account.

---

## 🚀 Quick Start

### 1. Start Servers

```bash
# Terminal 1: Backend
cd backend
python3 -m uvicorn api.main:app --reload --port 8000

# Terminal 2: Frontend
cd frontend
npm run dev
```

### 2. Access Application

- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health

---

## 🔐 Test Account Credentials

**Email:** `new-huda@ivylevel.com`
**Password:** `ivylevel123`

### ⚠️ IMPORTANT: Auto-Reset Feature

**EVERY TIME you login with new-huda account, the following data is automatically deleted:**

1. ✅ All conversation state (phases, layers, facts count)
2. ✅ All question history (prevents loops)
3. ✅ All debug traces
4. ✅ All vital facts

This ensures a **clean slate** for testing the progressive assessment flow.

---

## 📝 Testing Checklist

### Phase 1: Login & Auto-Reset

- [ ] Open http://localhost:3000
- [ ] Click "Login" or go to http://localhost:3000/auth/login
- [ ] Enter credentials:
  - Email: `new-huda@ivylevel.com`
  - Password: `ivylevel123`
- [ ] Check backend logs for auto-reset confirmation:
  ```
  [AUTO-RESET] Resetting all data for new-huda account
  [AUTO-RESET] Deleted: X states, X questions, X traces, X facts
  [AUTO-RESET] new-huda account reset complete - clean slate ready
  ```

### Phase 2: Assessment Flow

- [ ] Navigate to Assessment page (http://localhost:3000/assessment)
- [ ] **First Message:** Should receive welcome message
  - Expected: "Hi! I'm your IvyLevel Assessment Coach..."
  - Verify: Phase 1, Layer 1, 0 facts collected

- [ ] **Second Message:** Ask about interests
  - Example: "I'm interested in computer science and want to apply to top universities"
  - Verify: Agent asks follow-up questions
  - Check: Facts are being extracted

- [ ] **Third Message:** Provide more details
  - Example: "I have a 3.9 GPA and I'm captain of the robotics team"
  - Verify: Facts count increases
  - Check: No question loops (different questions each time)

### Phase 3: State Persistence

- [ ] Send 5-10 messages in the conversation
- [ ] Note current state (phase, layer, facts count)
- [ ] **Refresh the page** (F5 or Cmd+R)
- [ ] Verify conversation continues from where you left off
- [ ] State should persist:
  - Same phase and layer
  - Same facts count
  - Previous messages visible

### Phase 4: Debug Traces

- [ ] Check debug traces endpoint:
  ```bash
  curl http://localhost:8000/api/assessment/student/new-huda/traces?limit=10
  ```
- [ ] Verify traces are being recorded
- [ ] Categories should include:
  - `[STATE]` - State management
  - `[MESSAGE]` - Message processing
  - `[WELCOME]` - Welcome message
  - `[FACT]` - Fact extraction
  - `[QUESTION]` - Question generation

### Phase 5: Status Endpoint

- [ ] Check current status:
  ```bash
  curl http://localhost:8000/api/assessment/status/new-huda
  ```
- [ ] Verify returns current state:
  - `current_phase`
  - `current_layer`
  - `facts_collected`
  - `welcome_sent`

### Phase 6: Loop Prevention

- [ ] Try to make agent ask same question twice
- [ ] Send a response, then refresh page
- [ ] Verify agent doesn't repeat questions
- [ ] Check question_history table:
  ```bash
  psql ivylevel -c "SELECT question_text FROM question_history WHERE student_id='new-huda' LIMIT 10"
  ```

### Phase 7: Reset & Repeat

- [ ] **Logout** from application
- [ ] **Login again** with new-huda credentials
- [ ] Verify auto-reset in backend logs
- [ ] Start assessment again - should be clean slate
- [ ] First message should be welcome message again
- [ ] Facts count should start at 0

---

## 🧪 Manual API Testing

### Test Welcome Message

```bash
curl -X POST http://localhost:8000/api/assessment/message \
  -H "Content-Type: application/json" \
  -d '{"student_id":"new-huda","message":"Hi"}'
```

**Expected Response:**
```json
{
  "response": "Hi! I'm your IvyLevel Assessment Coach...",
  "phase": 1,
  "layer": 1,
  "facts_collected": 0,
  "progress": "0/105 facts, Layer 1/27"
}
```

### Test State Persistence

```bash
# Message 1
curl -X POST http://localhost:8000/api/assessment/message \
  -H "Content-Type: application/json" \
  -d '{"student_id":"new-huda","message":"I want to study engineering"}'

# Message 2
curl -X POST http://localhost:8000/api/assessment/message \
  -H "Content-Type: application/json" \
  -d '{"student_id":"new-huda","message":"I have a 3.8 GPA"}'

# Check status
curl http://localhost:8000/api/assessment/status/new-huda
```

### Test Auto-Reset on Login

```bash
# Login (triggers auto-reset)
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"new-huda@ivylevel.com","password":"ivylevel123"}'

# Check backend logs
tail -f backend_logs.log | grep "AUTO-RESET"

# Verify state is clean
curl http://localhost:8000/api/assessment/status/new-huda
# Should return "not_started"
```

---

## 📊 What to Observe

### Backend Logs

Watch for these key events:

```
[API] Assessment message from student new-huda
[STATE] Agent initialized for student new-huda
[STATE] Phase: 1, Layer: 1, Facts: 0
[WELCOME] Sending welcome message
[MESSAGE] Processing message from new-huda
[FACT] Extracted 2 facts from response
[QUESTION] Generated follow-up question
[STATE] Persisting state to database
[DB] State saved successfully
```

### Database Changes

Monitor these tables:

```bash
# Conversation state
psql ivylevel -c "SELECT current_phase, current_layer, facts_collected FROM conversation_state WHERE student_id='new-huda'"

# Question history
psql ivylevel -c "SELECT COUNT(*) FROM question_history WHERE student_id='new-huda'"

# Debug traces
psql ivylevel -c "SELECT COUNT(*), trace_category FROM assessment_debug_traces WHERE student_id='new-huda' GROUP BY trace_category"

# Vital facts
psql ivylevel -c "SELECT COUNT(*) FROM vital_facts WHERE student_id='new-huda'"
```

---

## 🐛 Troubleshooting

### Issue: "No welcome message"

**Check:**
```bash
psql ivylevel -c "SELECT welcome_sent FROM conversation_state WHERE student_id='new-huda'"
```

**Fix:**
```bash
# Reset state
curl -X POST http://localhost:8000/api/assessment/student/new-huda/reset
```

### Issue: "Questions repeating"

**Check:**
```bash
psql ivylevel -c "SELECT question_text, COUNT(*) FROM question_history WHERE student_id='new-huda' GROUP BY question_text HAVING COUNT(*) > 1"
```

**Expected:** 0 rows (no duplicates)

### Issue: "State not persisting"

**Check:**
```bash
# Send message
curl -X POST http://localhost:8000/api/assessment/message -d '...'

# Immediately check database
psql ivylevel -c "SELECT updated_at FROM conversation_state WHERE student_id='new-huda'"
```

**Verify:** `updated_at` timestamp should be recent (within last few seconds)

### Issue: "Auto-reset not working"

**Check backend logs:**
```bash
grep "AUTO-RESET" /tmp/backend_test.log
```

**Expected output:**
```
[AUTO-RESET] Resetting all data for new-huda account
[AUTO-RESET] Deleted: X states, X questions, X traces, X facts
[AUTO-RESET] new-huda account reset complete
```

---

## 📈 Success Criteria

### Minimum Requirements

- ✅ Welcome message sent on first interaction
- ✅ State persists across page refreshes
- ✅ No question loops (same question asked twice)
- ✅ Facts collected increases over time
- ✅ Phase/layer progression follows 27-layer framework
- ✅ Debug traces recorded for all operations
- ✅ Auto-reset works on new-huda login

### Ideal Performance

- Response time < 2 seconds per message
- State persistence < 100ms
- No database errors in logs
- All endpoints return valid responses
- Frontend displays data correctly

---

## 🎓 Testing Scenarios

### Scenario 1: First-Time User

1. Login with new-huda (auto-reset)
2. Start assessment (welcome message)
3. Answer 5-10 questions progressively
4. Verify facts accumulate
5. Check phase progression

### Scenario 2: Returning User

1. Login with new-huda (auto-reset)
2. Start assessment
3. Send 3 messages
4. Refresh browser
5. Verify conversation continues
6. Send 3 more messages
7. Check state consistency

### Scenario 3: Loop Prevention

1. Login with new-huda (auto-reset)
2. Send message about interests
3. Note the follow-up question
4. Answer the question
5. Verify next question is different
6. Check question_history table

### Scenario 4: Full Reset

1. Complete 10-15 message conversation
2. Note final state (phase, layer, facts)
3. Logout
4. Login again
5. Verify ALL data is cleared
6. Start fresh assessment

---

## 📝 Documentation

- **Implementation:** `IMPLEMENTATION_COMPLETE_V1_2.md`
- **Bug Report:** `BUG_REPORT_001_assessment_agent_state_management.md`
- **Development Rules:** `CLAUDE.md` (Assessment Agent Guardrails section)
- **E2E Test Script:** `test_assessment_e2e.sh`

---

## ✅ Final Checklist

Before declaring testing complete:

- [ ] All 7 testing phases completed
- [ ] Auto-reset verified working on every login
- [ ] State persistence confirmed across refreshes
- [ ] Loop prevention validated (no repeated questions)
- [ ] Debug traces captured for all operations
- [ ] Database tables populated correctly
- [ ] No errors in backend logs
- [ ] Frontend displays data properly
- [ ] Performance meets criteria (< 2s response time)
- [ ] Documentation updated with findings

---

**Status:** ✅ Ready for User Testing

Both servers running:
- Backend: http://localhost:8000 (PID in logs)
- Frontend: http://localhost:3000 (PID in logs)

**Next Steps:**
1. Open browser to http://localhost:3000
2. Login with new-huda@ivylevel.com / ivylevel123
3. Navigate to Assessment page
4. Start testing!

---
