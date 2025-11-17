# Auto-Reset Mechanism for new-huda Account

**Date:** 2025-11-15
**Status:** ✅ **ACTIVE AND WORKING**
**Location:** `/backend/api/routes/auth.py` (lines 292-376)

---

## Overview

The `new-huda@ivylevel.com` account has an **automatic reset mechanism** that triggers on every login. This ensures a clean slate for testing the Assessment Agent's progressive fact collection and EQ enhancement.

---

## How It Works

### Trigger
The auto-reset is triggered **automatically** when:
- User logs in with email `new-huda@ivylevel.com`
- Password verification succeeds
- Before JWT tokens are generated

### Reset Process

1. **Detection** (Line 297)
   ```python
   if request.email == "new-huda@ivylevel.com" or user.email == "new-huda@ivylevel.com":
   ```

2. **State Transaction** (Line 313)
   - Uses `state_transaction` context manager for guaranteed commit
   - 5-second timeout for verification
   - Automatic rollback on failure

3. **Tables Cleared** (Lines 315-324)
   The following tables are cleared for `student_id = 'new-huda'`:

   | Table | Purpose | Impact |
   |-------|---------|--------|
   | `question_history` | Question tracking | All previous questions forgotten |
   | `assessment_debug_traces` | Debug logs | All traces cleared |
   | `vital_facts` | Critical facts | All vital facts removed |
   | `student_facts` | Student facts | All collected facts deleted |
   | `assessment_sessions` | Session data | All sessions cleared |
   | `fact_observations` | Fact observations | All observations removed |
   | `eq_enhancement_telemetry` | EQ telemetry | All EQ logs cleared |
   | `eq_calibration_stats` | Celebration tracking | All celebration stats reset |

4. **Conversation State Reset** (Lines 341-352)
   The `conversation_state` table is **reset** (not deleted):
   ```sql
   UPDATE conversation_state
   SET current_phase = 1,
       current_layer = 1,
       facts_collected = 0,
       message_count = 0,
       questions_asked = '[]'::jsonb,
       conversation_history = '[]'::jsonb,
       welcome_sent = FALSE
   WHERE student_id = 'new-huda'
   ```

5. **State Version Update** (Lines 357-359)
   - New state version generated (UUID)
   - Returned in login response as `state_version`
   - Frontend captures for verification

6. **Login Response** (Lines 403-409)
   ```json
   {
     "access_token": "...",
     "refresh_token": "...",
     "expires_in": 1800,
     "state_version": "4dc9d30d-4930-4073-9c46-11970af4e86d",
     "state_cleared": true
   }
   ```

---

## Database State After Reset

### conversation_state
```
student_id | current_phase | current_layer | facts_collected | message_count | welcome_sent
-----------|---------------|---------------|-----------------|---------------|-------------
new-huda   |             1 |             1 |               0 |             0 | false
```

### All Other Tables
```
Table                     | Count
--------------------------|-------
question_history          |     0
assessment_debug_traces   |     0
vital_facts               |     0
student_facts             |     0
assessment_sessions       |     0
fact_observations         |     0
eq_enhancement_telemetry  |     0
eq_calibration_stats      |     0
```

---

## Frontend Integration

### AuthContext Capture (Lines 226-233)
```typescript
// NEW: Capture state_version for verification
if (data.state_version) {
  console.log('[AUTH] State version received:', data.state_version);
  sessionStorage.setItem('expected_state_version', data.state_version);
}

if (data.state_cleared) {
  console.log('[AUTH] State was cleared on login');
}
```

### Login Page (Line 145)
```tsx
<p className="text-yellow-700 font-mono text-xs">
  new-huda@ivylevel.com / test123
</p>
```

---

## Error Handling

### Graceful Degradation
- If a table doesn't exist, the reset continues (logged as warning)
- If state transaction fails, login proceeds anyway
- Individual table failures don't abort the entire reset

### Rollback Strategy (Lines 333-336)
```python
except Exception as e:
    logger.warning(f"[AUTO-RESET] Could not clear {table}: {e}")
    deleted_counts[table] = 0
    db_conn.rollback()  # Rollback failed statement
    cur.close()
    cur = db_conn.cursor()  # Fresh cursor
```

---

## Logging

### Info Logs
```
[AUTO-RESET] Using state_transaction for new-huda reset
[AUTO-RESET] Deleted {total} total records from {count} tables
[AUTO-RESET] Details: {deleted_counts}
[AUTO-RESET] State version: {version}
[AUTO-RESET] new-huda account reset complete - clean slate ready
```

### Warning Logs
```
[AUTO-RESET] Could not clear {table}: {error}
```

### Error Logs
```
[AUTO-RESET] State transaction failed: {error}
[AUTO-RESET] Failed to reset new-huda data: {error}
```

---

## Testing the Auto-Reset

### Via API
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"new-huda@ivylevel.com","password":"test123"}'
```

**Expected Response:**
```json
{
  "access_token": "...",
  "refresh_token": "...",
  "token_type": "bearer",
  "expires_in": 1800,
  "state_version": "4dc9d30d-4930-4073-9c46-11970af4e86d",
  "state_cleared": true
}
```

### Via Frontend
1. Navigate to `http://localhost:3000/auth/login`
2. Enter credentials: `new-huda@ivylevel.com` / `test123`
3. Click "Sign In"
4. Check browser console for:
   ```
   [AUTH] State version received: 4dc9d30d-4930-4073-9c46-11970af4e86d
   [AUTH] State was cleared on login
   ```

### Database Verification
```sql
-- Check all tables are clean
SELECT
    'conversation_state' as table_name, COUNT(*) as count
FROM conversation_state WHERE student_id = 'new-huda'
UNION ALL
SELECT 'question_history', COUNT(*) FROM question_history WHERE student_id = 'new-huda'
UNION ALL
SELECT 'student_facts', COUNT(*) FROM student_facts WHERE student_id = 'new-huda'
UNION ALL
SELECT 'eq_enhancement_telemetry', COUNT(*) FROM eq_enhancement_telemetry WHERE student_id = 'new-huda';

-- Verify conversation_state reset
SELECT current_phase, current_layer, facts_collected, message_count, welcome_sent
FROM conversation_state WHERE student_id = 'new-huda';
```

**Expected Results:**
- All tables show 0 records except conversation_state (1 record)
- conversation_state: phase=1, layer=1, facts=0, messages=0, welcome=false

---

## Assessment Agent Progression

After reset, the Assessment Agent will:

1. **Phase 1** (Layers 1-7)
   - Start from scratch
   - Send welcome message
   - Begin collecting basic facts (name, grade, interests)
   - Target: 25+ facts

2. **Phase 2** (Layers 8-15)
   - Transition when 25+ facts collected
   - Deepen understanding
   - Target: 50+ facts

3. **Phase 3** (Layers 16-21)
   - Transition when 50+ facts collected
   - Deep dive into narrative
   - Target: 85+ facts

4. **Phase 4** (Layers 22-27)
   - Transition when 85+ facts collected
   - Synthesis and recommendations

---

## EQ Enhancement Progression

After reset, EQ Enhancement will:

1. **First Response**
   - Celebration rate: 0%
   - Start fresh calibration
   - Apply warmth/specificity cues

2. **Subsequent Responses**
   - Track celebration in `eq_calibration_stats`
   - Calibrate toward 11% target
   - Apply appropriate cues based on context

3. **Telemetry**
   - Each enhancement logged to `eq_enhancement_telemetry`
   - Full metrics tracked (warmth, celebration, specificity, confidence)

---

## Code References

**Backend:**
- Auto-reset logic: `/backend/api/routes/auth.py:292-376`
- State transaction: `/backend/state/manager.py`
- Login endpoint: `/backend/api/routes/auth.py:251-410`

**Frontend:**
- AuthContext: `/frontend/lib/auth/AuthContext.tsx:226-233`
- Login page: `/frontend/app/auth/login/page.tsx:145`

**Database:**
- Tables cleared: 8 total (see table above)
- Conversation state: Reset to initial values

---

## Important Notes

### Why This Exists
- Allows rapid testing of Assessment Agent progression
- No manual database cleanup needed
- Guarantees clean slate every login
- Enables reproducible testing

### What It Preserves
- User account (email, password, profile)
- Student ID (`new-huda`)
- Account metadata (created_ts, etc.)

### What It Resets
- All conversation history
- All collected facts
- All questions asked
- All EQ enhancement data
- Phase/layer progress
- Welcome message state

### Security Note
- **Only works for `new-huda@ivylevel.com`**
- Real student accounts are never auto-reset
- Hard-coded email check prevents accidental resets

---

## Maintenance

### Adding New Tables to Reset
1. Open `/backend/api/routes/auth.py`
2. Find `tables_to_clear` list (line 315)
3. Add new table name to the list
4. Ensure table has `student_id` column
5. Test with login to verify cleanup

### Disabling Auto-Reset (Not Recommended)
Comment out lines 297-376 in `/backend/api/routes/auth.py`

---

## Verification Checklist

After login, verify:
- [x] State version returned in login response
- [x] `state_cleared: true` in response
- [x] conversation_state reset to phase 1, layer 1
- [x] All fact tables show 0 records
- [x] EQ tables show 0 records
- [x] Frontend console shows state cleared message
- [x] Assessment Agent starts from welcome message
- [x] EQ Enhancement begins fresh calibration

---

**Status:** ✅ **FULLY OPERATIONAL**
**Last Updated:** 2025-11-15
**Last Tested:** 2025-11-15 22:50 PST
**Test Result:** All tables cleared, state version returned, login successful
