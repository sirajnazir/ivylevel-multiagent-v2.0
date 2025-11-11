# Bug Report #001: API Validation Failures

**Date**: November 9, 2025
**Severity**: CRITICAL
**Status**: Discovered during validation testing
**Affected**: All agent APIs

---

## Summary

API validation testing revealed that **18 of 21 tests failed** due to student ID format mismatch between the test script and database schema.

## Test Results

```
Total Tests:  21
Passed:       2 (9.5%)
Failed:       18 (85.7%)
Skipped:      1 (4.8%)
```

---

## Root Cause

### Issue 1: Student ID Format Mismatch

**Error Message**:
```
{"detail":"invalid input for query argument $1: 'new-huda'
(invalid UUID 'new-huda': length must be between 32..36 characters, got 8)"}
```

**Analysis**:
- Test script uses: `student_id="new-huda"` (string)
- Database expects: UUID format (32-36 characters)
- All agents fail when trying to query database with string ID

**Impact**: All agent POST endpoints failing (18 endpoints)

---

### Issue 2: Missing GET Endpoints

**Affected Endpoint**: `GET /api/execution/{student_id}/schedule`

**Error**: 404 Not Found

**Analysis**: Router may not have this endpoint registered

---

## Affected Endpoints

### Failing (500 errors):
1. `POST /api/assessment/message`
2. `POST /api/gameplan/create`
3. `GET /api/gameplan/{student_id}`
4. `GET /api/gameplan/{student_id}/status` - **Wait, this one passed!**
5. `POST /api/execution/plan-week`
6. `POST /api/awards/discover`
7. `GET /api/awards/{student_id}`
8. `GET /api/awards/{student_id}/status`
9. `POST /api/ecs/recommend`
10. `GET /api/ecs/{student_id}`
11. `GET /api/ecs/{student_id}/current`
12. `GET /api/ecs/{student_id}/status`
13. `POST /api/programs/recommend`
14. `GET /api/programs/{student_id}`
15. `GET /api/programs/{student_id}/status`
16. `POST /api/scholarships/discover`
17. `GET /api/scholarships/{student_id}`
18. `GET /api/scholarships/{student_id}/status`

### Passing (200 OK):
1. `GET /health`
2. `GET /api/execution/{student_id}/status`

### Missing (404):
1. `GET /api/execution/{student_id}/schedule`

---

## Observations

### Why Did 2 Endpoints Pass?

**Passing endpoints**:
- `GET /health` - No student_id parameter
- `GET /api/execution/{student_id}/status` - Interesting! This worked

**Question**: Why did `/api/execution/{student_id}/status` work but others failed?

**Hypothesis**: This endpoint might not actually query the database, or it has different error handling.

---

## Required Fixes

### Fix 1: Identify Correct Student ID Format

**Need to determine**:
1. What is the actual student ID in the database?
2. Is it UUID or string-based?
3. What format should tests use?

**Investigation steps**:
```bash
# Check database schema
psql ivylevel -c "\d students"

# Get actual student records
psql ivylevel -c "SELECT id, email FROM students LIMIT 5"
```

---

### Fix 2: Update Test Script

Once we know the correct format, update:

**File**: `backend/scripts/test_all_agents.sh`

```bash
# Current (WRONG):
STUDENT_ID="new-huda"

# Should be (depending on discovery):
# Option A: UUID from database
STUDENT_ID="550e8400-e29b-41d4-a716-446655440000"

# Option B: Create test student first
# create_test_student.sh
# STUDENT_ID=$(get_student_id)
```

---

### Fix 3: Fix Missing Endpoint

**File**: `backend/api/routers/execution.py`

Add missing endpoint:
```python
@router.get("/{student_id}/schedule")
async def get_schedule(student_id: str):
    """Get current weekly schedule"""
    # Implementation needed
```

---

### Fix 4: Investigate Why Status Endpoint Passed

**File**: `backend/api/routers/execution.py:217`

Check implementation - why does this work when others fail?

---

## Impact Assessment

### Severity: CRITICAL

**User Impact**:
- No agents currently work with real student IDs
- Platform cannot be used end-to-end
- All recommendations fail

**Development Impact**:
- Cannot validate any agent functionality
- Integration testing blocked
- Frontend development cannot proceed without working APIs

---

## Recommended Action Plan

### Immediate (Today - 2 hours):

1. **Investigate database schema**
   ```bash
   cd backend
   psql $DATABASE_URL -c "\d students"
   psql $DATABASE_URL -c "SELECT id, email FROM students LIMIT 1"
   ```

2. **Determine ID format**
   - Is it UUID?
   - Is it email-based?
   - Is it custom string?

3. **Create test student if none exists**
   ```bash
   cd backend
   python scripts/create_test_student.py
   ```

4. **Update test script with correct ID**

5. **Re-run validation**

### Short-term (Tomorrow - 1 day):

6. **Fix ID handling in agents**
   - If database uses UUID, update agents to accept UUID
   - Or update database to accept string IDs

7. **Add missing endpoints**

8. **Write proper error handling**
   - Return 404 for missing students
   - Don't return 500 for invalid format

---

## Prevention

### For Future:

1. **Run validation before claiming "complete"**
   - Always test APIs before documenting as done
   - Automated tests should run on every commit

2. **Consistent ID format across codebase**
   - Document ID format in CLAUDE.md
   - Use type hints: `student_id: UUID` vs `student_id: str`

3. **Integration tests in CI/CD**
   - Run these tests automatically
   - Block merges if tests fail

---

## Next Steps

**Immediate**: Run database investigation commands
**Then**: Update test script with actual student ID
**Finally**: Re-run validation and fix any remaining issues

---

**Reported By**: API Validation Test Suite
**Priority**: P0 (Launch Blocker)
**Assigned To**: Development Team
**Status**: OPEN - Needs Investigation
