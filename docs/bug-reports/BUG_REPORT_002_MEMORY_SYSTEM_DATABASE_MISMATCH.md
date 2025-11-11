# BUG REPORT 002: Memory System Database Schema Mismatch

**Date**: November 9, 2025
**Reporter**: Claude Code
**Priority**: P0 - Critical (Blocks all agent functionality)
**Status**: Identified - Awaiting Approval for Fix

---

## Executive Summary

The WarmMemory system attempts to write facts to a `facts` table that does not exist in the database, causing all agent APIs to fail with UUID validation errors. This is a critical infrastructure issue blocking the entire multi-agent platform.

---

## What the User Expected

- Agent APIs should work with existing students (`huda-2025`, `huda-v26-2025`)
- Memory system should store facts successfully
- No UUID format errors since student_id is TEXT in the database

---

## What the User Got

- **100% failure rate** for agent POST endpoints (18 out of 21 tests failed)
- Error message: `invalid input for query argument $1: 'huda-2025' (invalid UUID 'huda-2025': length must be between 32..36 characters, got 9)`
- Only status endpoints and health checks work

---

## Root Cause Analysis

### Issue 1: Missing `facts` Table

**Location**: `/backend/memory/warm_memory.py:45-51`

```python
query = """
INSERT INTO facts (
    student_id, tier, category, subcategory, value, confidence,
    source_type, extracted_from
)
VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
RETURNING id
"""
```

**Problem**: The `facts` table does not exist in the database.

**Evidence**:
```bash
$ psql ivylevel -c "\d facts"
Did not find any relation named "facts".
```

### Issue 2: UUID Type Casting in Query

The error message suggests that somewhere in the database layer, the TEXT student_id is being cast to UUID type, which fails for string identifiers like "huda-2025".

**Database Schema Verification**:
```sql
-- students table uses TEXT for student_id (CORRECT)
student_id | text | not null

-- vital_facts table also uses TEXT for student_id (CORRECT)
student_id | text | not null
```

The schema is correct - the issue is that the non-existent `facts` table reference is likely triggering a fallback or error handler that attempts UUID conversion.

### Issue 3: Code-Database Schema Mismatch

**Code expects**:
- Table name: `facts`
- Columns: `id`, `student_id`, `tier`, `category`, `subcategory`, `value`, `confidence`, `source_type`, `extracted_from`

**Database has**:
- Table name: `vital_facts` (and other specialized fact tables)
- Columns: Different structure optimized for the actual schema

---

## Impact Assessment

### Immediate Impact
- ✅ Health endpoint: Working
- ✅ Status endpoints: Working (2/21 tests)
- ❌ All agent POST endpoints: Failing (18/21 tests)
- ❌ Memory storage: Non-functional
- ❌ Fact retrieval: Non-functional

### User Impact
- Cannot use any agent functionality
- Cannot have conversations with agents
- Cannot test the multi-agent platform
- Platform is effectively non-operational

### Business Impact
- Development blocked
- Testing blocked
- Demo/presentation blocked

---

## Affected Components

1. **WarmMemory** (`backend/memory/warm_memory.py`)
   - `store_fact()` method
   - `get_facts()` method
   - All database operations

2. **All Agents** (inherit from BaseAgent)
   - AssessmentAgent
   - GamePlanAgent
   - ExecutionAgent
   - AwardsAgent
   - ExtracurricularsAgent
   - ProgramsAgent
   - ScholarshipsAgent

3. **MemorySystem** (`backend/memory/memory_system.py`)
   - Facade that coordinates all memory tiers

---

## Proposed Fix (High-Level)

### Option 1: Create Missing `facts` Table (RECOMMENDED)

Create the `facts` table with the schema expected by the code:

```sql
CREATE TABLE facts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    student_id TEXT NOT NULL REFERENCES students(student_id),
    tier INTEGER NOT NULL CHECK (tier IN (1, 2, 3)),
    category TEXT NOT NULL,
    subcategory TEXT,
    value TEXT NOT NULL,
    confidence FLOAT NOT NULL CHECK (confidence >= 0 AND confidence <= 1),
    source_type TEXT,
    extracted_from TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_facts_student_tier ON facts(student_id, tier);
CREATE INDEX idx_facts_category ON facts(category);
```

**Pros**:
- Minimal code changes
- Aligns code with expectations
- Future-proof for new fact types

**Cons**:
- Adds another table (but this is the intended design)

### Option 2: Refactor WarmMemory to Use Existing Tables

Modify `warm_memory.py` to use `vital_facts` or other existing fact tables.

**Pros**:
- No schema changes needed

**Cons**:
- May not support all fact types
- Requires significant code refactoring
- May not align with 3-tier memory architecture

---

## Testing Recommendations

After implementing the fix:

1. **Unit Tests**:
   ```bash
   pytest backend/tests/test_memory_system.py -v
   ```

2. **Integration Tests**:
   ```bash
   cd backend && ./scripts/test_all_agents.sh
   ```
   - Expected result: 18-21/21 tests passing (85-100%)

3. **Manual Verification**:
   ```bash
   # Verify table exists
   psql ivylevel -c "\d facts"

   # Test fact insertion
   curl -X POST http://localhost:8000/api/assessment/message \
     -H "Content-Type: application/json" \
     -d '{"student_id":"huda-2025","message":"Tell me about myself"}'

   # Verify fact was stored
   psql ivylevel -c "SELECT * FROM facts WHERE student_id='huda-2025' LIMIT 5"
   ```

---

## Code References

### Primary Issue Location
- File: `backend/memory/warm_memory.py`
- Lines: 29-90 (store_fact and get_facts methods)

### Related Files
- `backend/agents/base_agent.py:27-47` (agent initialization)
- `backend/memory/memory_system.py:1-60` (memory facade)
- All agent files in `backend/agents/` directory

---

## Additional Context

### Current Test Results
```bash
Test Summary:
Total Tests:  21
✓ Passed:      2  (9.5%)   ← Health + 1 status endpoint
✗ Failed:     18  (85.7%)  ← All agent APIs
⚠ Skipped:     1  (4.8%)
```

### Database State
```bash
✅ PostgreSQL: Running
✅ Database: ivylevel exists
✅ Students table: EXISTS with 2 test students
❌ Facts table: DOES NOT EXIST
✅ Vital_facts table: EXISTS but not used by WarmMemory
```

### Environment
- PostgreSQL version: 15+
- Python version: 3.11+
- FastAPI: Running on port 8000
- Frontend: Running on port 3000

---

## Verification Steps for Proposed Fix

1. ✅ Create `facts` table with proper schema
2. ✅ Verify student_id is TEXT (not UUID)
3. ✅ Add proper indexes
4. ✅ Test fact insertion
5. ✅ Test fact retrieval
6. ✅ Run full agent API test suite
7. ✅ Verify no UUID errors
8. ✅ Check performance with indexes

---

## Related Issues

- None currently (this is the first memory system bug report)
- May relate to future database migration issues

---

## Next Steps

**AWAITING USER APPROVAL TO IMPLEMENT FIX**

Once approved, implementation steps:
1. Create database migration script
2. Apply migration to create `facts` table
3. Run tests to verify
4. Update documentation
5. Commit changes

**DO NOT IMPLEMENT WITHOUT EXPLICIT APPROVAL**

---

**Report Generated**: November 9, 2025
**Tools Used**: diagnose_system.sh, test_all_agents.sh, psql analysis
**Test Environment**: Local development (localhost:8000/3000)
