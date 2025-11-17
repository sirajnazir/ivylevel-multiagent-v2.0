# BUG #008: Comparative Analysis - Old (Working) vs New (Broken) Fact Storage

**Created:** 2025-11-15
**Bug Report:** BUG_008_ASSESSMENT_LOOP_NO_FACT_STORAGE.md
**Status:** Analysis Complete - Awaiting Fix Approval
**Severity:** CRITICAL (100% of assessments fail)

---

## Executive Summary

This document provides a detailed comparison of the **old working assessment agent** (pre-v2.0 migration) versus the **new broken implementation** (v2.0), specifically focusing on the fact storage flow that causes the infinite loop bug.

**Key Finding:** The old version dynamically created source records on-the-fly, while the new version assumes a hardcoded source_id exists in the database. This causes PostgreSQL foreign key constraint violations and prevents any facts from being stored.

---

## 1. The Working Implementation (Pre-v2.0)

### File Location
```
/backend-archive-20251114_191502/agents/assessment_agent.py.pre_bulletproof_20251111_062513
```

### Architecture Overview

The old assessment agent used a **monolithic synchronous approach** with direct psycopg2 database connections:

```python
class FactExtractorPersister:
    """Combined extraction AND persistence in single class"""

    def __init__(self, db_conn):
        self.db_conn = db_conn  # psycopg2 connection
        self.claude_client = get_claude_client()
```

**Key Design Principle:** Fact extraction and fact persistence were **tightly coupled** in the same class, using the same database connection and transaction.

---

### Complete Fact Storage Flow (OLD - WORKING)

#### Step 1: Extract Facts from Message
```python
# Lines 90-264 in old assessment_agent.py

def extract_and_persist(self, student_id: str, message: str) -> int:
    """Extract facts and immediately persist to database"""

    # 1. Extract using regex
    regex_facts = self._regex_extract(message)

    # 2. Extract using LLM
    llm_facts = self._llm_extract(message)

    # 3. Combine and deduplicate
    all_facts = self._deduplicate(regex_facts + llm_facts)

    # 4. IMMEDIATELY PERSIST (in same method call)
    stored_count = self._persist_to_database(student_id, all_facts)

    return stored_count
```

**Why This Worked:**
- Single atomic operation: Extract → Persist
- No async/await complexity
- Direct transaction control
- Immediate feedback on success/failure

---

#### Step 2: Persist to Database (THE CRITICAL CODE)

```python
# Lines 273-338 in old assessment_agent.py

def _persist_to_database(self, student_id: str, facts: List[ExtractedFact]) -> int:
    """
    ✅ CRITICAL FIX: Actually INSERT facts into database

    This was the main bug - facts were logged but never stored
    """
    if not facts:
        return 0

    stored_count = 0

    try:
        cur = self.db_conn.cursor()  # Direct psycopg2 cursor

        for fact in facts:
            # Convert numeric confidence to enum
            conf_enum = self._confidence_to_enum(fact.confidence)

            # Check if fact already exists
            cur.execute("""
                SELECT fact_id FROM vital_facts
                WHERE student_id = %s AND kind = %s
            """, (student_id, fact.kind))

            existing = cur.fetchone()

            if existing:
                # Update existing fact
                cur.execute("""
                    UPDATE vital_facts
                    SET value = %s,
                        confidence = %s,
                        fact_date = CURRENT_TIMESTAMP
                    WHERE fact_id = %s
                """, (str(fact.value), conf_enum, existing[0]))

                if cur.rowcount > 0:
                    stored_count += 1
            else:
                # ⭐ THE KEY METHOD - Get or create assessment source
                source_id = self._get_or_create_assessment_source(student_id, cur)

                # Insert new fact
                cur.execute("""
                    INSERT INTO vital_facts (
                        student_id, kind, value, confidence,
                        source_id, fact_date
                    ) VALUES (%s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                """, (
                    student_id,
                    fact.kind,
                    str(fact.value),
                    conf_enum,
                    source_id  # ⭐ Dynamically created source_id
                ))
                stored_count += 1

        self.db_conn.commit()  # ✅ Commit transaction
        cur.close()

        return stored_count

    except Exception as e:
        logger.error(f"[FactPersister] Failed to persist: {e}")
        self.db_conn.rollback()  # ✅ Rollback on error
        return 0
```

**Why This Worked:**
1. **Dynamic source_id creation** - Never assumes source exists
2. **Check-then-update pattern** - Handles duplicates gracefully
3. **Explicit transaction control** - commit() on success, rollback() on error
4. **Synchronous execution** - No async complexity
5. **Direct cursor access** - Full control over SQL execution

---

#### Step 3: Get or Create Assessment Source (THE MAGIC METHOD)

```python
# Lines 349-365 in old assessment_agent.py

def _get_or_create_assessment_source(self, student_id: str, cur) -> str:
    """Get or create assessment conversation source"""
    source_id = f"SRC-ASSESSMENT-{student_id}"  # ⭐ DYNAMIC per student

    # Check if exists
    cur.execute("SELECT source_id FROM sources WHERE source_id = %s", (source_id,))
    if cur.fetchone():
        return source_id  # ✅ Use existing

    # Create new source if doesn't exist
    cur.execute("""
        INSERT INTO sources (
            source_id, student_id, source_type, title, created_ts
        ) VALUES (%s, %s, 'other', 'Assessment Conversation', NOW())
    """, (source_id, student_id))

    return source_id  # ✅ Return newly created source_id
```

**Why This Worked:**
1. **Dynamic source_id:** `f"SRC-ASSESSMENT-{student_id}"` - Unique per student
2. **Check-before-insert:** SELECT first, INSERT only if not found
3. **No FK violations:** Source guaranteed to exist before fact insertion
4. **Idempotent:** Can be called multiple times safely
5. **Same transaction:** Uses same cursor as fact insertion

**Example source_ids created:**
- Student `new-huda` → `SRC-ASSESSMENT-new-huda`
- Student `test-001` → `SRC-ASSESSMENT-test-001`
- Student `student-123` → `SRC-ASSESSMENT-student-123`

---

### Transaction Flow Diagram (OLD - WORKING)

```
User Message: "I'm a 10th grader"
        ↓
┌─────────────────────────────────────────────────┐
│  FactExtractorPersister.extract_and_persist()  │
└─────────────────────────────────────────────────┘
        ↓
┌─────────────────────────────────────────────────┐
│  1. Regex Extract                                │
│     - Pattern: r'(\d+)th grade'                  │
│     - Match: "10"                                │
│     - Fact: {kind: "profile_grade_level",        │
│              value: "10", confidence: 0.95}      │
└─────────────────────────────────────────────────┘
        ↓
┌─────────────────────────────────────────────────┐
│  2. LLM Extract (Claude API)                     │
│     - System prompt with 60+ fact kinds          │
│     - Returns: [grade_level fact]                │
└─────────────────────────────────────────────────┘
        ↓
┌─────────────────────────────────────────────────┐
│  3. Deduplicate                                  │
│     - Keep highest confidence version            │
└─────────────────────────────────────────────────┘
        ↓
┌─────────────────────────────────────────────────┐
│  4. _persist_to_database()                       │
│     BEGIN TRANSACTION (psycopg2)                 │
└─────────────────────────────────────────────────┘
        ↓
┌─────────────────────────────────────────────────┐
│  5. _get_or_create_assessment_source()           │
│     ┌─────────────────────────────────────────┐ │
│     │ SELECT source_id FROM sources           │ │
│     │ WHERE source_id = 'SRC-ASSESSMENT-...'  │ │
│     └─────────────────────────────────────────┘ │
│              ↓                                   │
│         Not found?                               │
│              ↓                                   │
│     ┌─────────────────────────────────────────┐ │
│     │ INSERT INTO sources (...)               │ │
│     │ VALUES ('SRC-ASSESSMENT-new-huda', ...) │ │
│     └─────────────────────────────────────────┘ │
│              ↓                                   │
│     Return: 'SRC-ASSESSMENT-new-huda'           │
└─────────────────────────────────────────────────┘
        ↓
┌─────────────────────────────────────────────────┐
│  6. Insert Fact                                  │
│     ┌─────────────────────────────────────────┐ │
│     │ INSERT INTO vital_facts (               │ │
│     │   student_id,                           │ │
│     │   kind,                                 │ │
│     │   value,                                │ │
│     │   confidence,                           │ │
│     │   source_id  ← ✅ Exists!               │ │
│     │ ) VALUES (...)                          │ │
│     └─────────────────────────────────────────┘ │
│              ↓                                   │
│     ✅ SUCCESS - No FK violation                │
└─────────────────────────────────────────────────┘
        ↓
┌─────────────────────────────────────────────────┐
│  7. COMMIT                                       │
│     self.db_conn.commit()                        │
└─────────────────────────────────────────────────┘
        ↓
┌─────────────────────────────────────────────────┐
│  8. Return stored_count = 1                      │
└─────────────────────────────────────────────────┘
        ↓
Agent sees 1 fact → moves to next question ✅
```

**Result:** Facts stored successfully → Agent progresses through assessment → No infinite loop

---

## 2. The Broken Implementation (v2.0)

### File Location
```
/backend/agents/assessment_agent_v2.py
/backend/primitives/fact_store.py
```

### Architecture Overview

The new v2.0 implementation uses **async/await with separation of concerns**:

```python
class AssessmentAgentV2:
    """Agent with delegated fact storage to FactStore"""

    def __init__(self):
        self.fact_store = FactStore()  # Separate service
        # No direct DB connection
```

**Key Design Principle:** Fact extraction and fact persistence are **decoupled** - agent extracts facts, FactStore persists them independently.

---

### Complete Fact Storage Flow (NEW - BROKEN)

#### Step 1: Extract Facts from Message
```python
# Lines 388-421 in assessment_agent_v2.py

def _extract_facts_from_message(self, student_id: str, message: str) -> List[Dict[str, Any]]:
    """Extract facts using regex patterns"""

    # Regex extraction (same as old version)
    extracted = self._regex_extract(student_id, message)

    self.logger.info(f'[EXTRACT] Found {len(extracted)} facts from message')

    return extracted  # ⚠️ Return facts, don't persist yet
```

**Problem:** Extraction is separate from persistence - creates opportunity for persistence to fail silently.

---

#### Step 2: Store Extracted Facts (ASYNC - DECOUPLED)

```python
# Lines 504-517 in assessment_agent_v2.py

async def _store_extracted_facts(self, student_id: str, facts: List[Dict[str, Any]]):
    """Store extracted facts using FactStore"""
    for fact_data in facts:
        try:
            await self.fact_store.store_fact(  # ⚠️ Delegates to separate service
                student_id=student_id,
                kind=fact_data['kind'],
                value=fact_data['value'],
                confidence=fact_data['confidence'],
                extraction_source=fact_data['extraction_source']
            )
        except Exception as e:
            self.logger.error(f'[STORE] Failed to store fact: {e}')
            # ❌ CRITICAL BUG: Exception caught, execution continues
            # Agent thinks everything is fine, but fact was never stored
```

**Problems:**
1. **Silent failure:** Exception caught but no retry or user notification
2. **Async complexity:** Harder to debug transaction issues
3. **Delegation without validation:** Agent assumes FactStore succeeded
4. **No transactional guarantees:** Each fact stored independently

---

#### Step 3: FactStore.store_fact() - THE BROKEN CODE

```python
# Lines 190-282 in primitives/fact_store.py

async def store_fact(
    self,
    student_id: str,
    kind: str,
    value: str,
    confidence: float,
    extraction_source: str,
    source_type: Optional[str] = None,
    provenance: Optional[Dict] = None
) -> Fact:
    """Store a new fact in the database"""

    # Validate fact before storing
    await self._validate_fact(kind=kind, value=value)

    # Check for duplicate
    existing = await self._find_duplicate(student_id, kind, value)
    if existing:
        return existing

    # Insert into database (using v1.6 schema)
    query = """
        INSERT INTO vital_facts (
            student_id, kind, value, confidence, extraction_method,
            modality, fact_date, source_id, created_ts
        )
        VALUES ($1, $2, $3, $4, $5, $6, NOW(), $7, NOW())
        RETURNING fact_id
    """

    confidence_enum = self._confidence_to_enum(confidence)

    # ❌ CRITICAL BUG: Hardcoded source_id that doesn't exist
    source_id = f'v2-fact-store-{datetime.now().strftime("%Y%m%d")}'
    # Example: 'v2-fact-store-20251114'

    result = await execute_one(
        query,
        student_id,
        kind,
        value,
        confidence_enum,
        extraction_source,
        source_type,
        source_id  # ❌ This source_id was NEVER created in sources table
    )
    # ⚠️ RAISES: foreign key constraint "vital_facts_source_id_fkey" violated
```

**Root Cause:**
- Line 247: `source_id = f'v2-fact-store-{datetime.now().strftime("%Y%m%d")}'`
- Hardcoded source_id: `'v2-fact-store-20251114'`
- This source_id **does not exist** in the `sources` table
- PostgreSQL FK constraint prevents insertion
- Exception bubbles up to `assessment_agent_v2.py:516` where it's caught and logged

**What's Missing:**
```python
# ❌ NO equivalent to _get_or_create_assessment_source()
# ❌ NO check if source_id exists
# ❌ NO dynamic creation of source record
# ❌ Assumes source_id magically exists
```

---

### Transaction Flow Diagram (NEW - BROKEN)

```
User Message: "I'm a 10th grader"
        ↓
┌─────────────────────────────────────────────────┐
│  AssessmentAgentV2.query()                       │
└─────────────────────────────────────────────────┘
        ↓
┌─────────────────────────────────────────────────┐
│  1. _extract_facts_from_message()                │
│     - Pattern: r'(\d+)th grade'                  │
│     - Match: "10"                                │
│     - Fact: {kind: "profile_grade_level",        │
│              value: "10", confidence: 0.95}      │
└─────────────────────────────────────────────────┘
        ↓
┌─────────────────────────────────────────────────┐
│  2. _store_extracted_facts() [ASYNC]             │
│     for each fact:                               │
│       await self.fact_store.store_fact(...)      │
└─────────────────────────────────────────────────┘
        ↓
┌─────────────────────────────────────────────────┐
│  3. FactStore.store_fact() [ASYNC]               │
│     - Validate fact kind                         │
│     - Check for duplicates                       │
│     - Prepare INSERT query                       │
└─────────────────────────────────────────────────┘
        ↓
┌─────────────────────────────────────────────────┐
│  4. Generate source_id                           │
│     source_id = 'v2-fact-store-20251114'         │
│     ❌ HARDCODED - NEVER CREATED                 │
└─────────────────────────────────────────────────┘
        ↓
┌─────────────────────────────────────────────────┐
│  5. Execute INSERT INTO vital_facts              │
│     ┌─────────────────────────────────────────┐ │
│     │ INSERT INTO vital_facts (               │ │
│     │   student_id,                           │ │
│     │   kind,                                 │ │
│     │   value,                                │ │
│     │   confidence,                           │ │
│     │   source_id  ← 'v2-fact-store-20251114' │ │
│     │ ) VALUES (...)                          │ │
│     └─────────────────────────────────────────┘ │
│              ↓                                   │
│     ❌ POSTGRESQL ERROR:                         │
│     insert or update on table "vital_facts"     │
│     violates foreign key constraint             │
│     "vital_facts_source_id_fkey"                │
│     DETAIL: Key (source_id)=(v2-fact-store-...  │
│     is not present in table "sources"           │
└─────────────────────────────────────────────────┘
        ↓
┌─────────────────────────────────────────────────┐
│  6. Exception Raised                             │
│     asyncpg.exceptions.ForeignKeyViolationError  │
└─────────────────────────────────────────────────┘
        ↓
┌─────────────────────────────────────────────────┐
│  7. Exception Caught in assessment_agent_v2.py   │
│     except Exception as e:                       │
│       self.logger.error(f'[STORE] Failed: {e}')  │
│     # ❌ Silent failure - no retry, no alert     │
└─────────────────────────────────────────────────┘
        ↓
┌─────────────────────────────────────────────────┐
│  8. Agent continues execution                    │
│     - Thinks fact was stored                     │
│     - Actually: 0 facts in database              │
│     - facts_collected = 0                        │
└─────────────────────────────────────────────────┘
        ↓
┌─────────────────────────────────────────────────┐
│  9. Generate next question                       │
│     - TYPE-080 sees 0 facts                      │
│     - Phase 1, Layer 1 (no progress)             │
│     - Returns: "What grade are you in?"          │
└─────────────────────────────────────────────────┘
        ↓
┌─────────────────────────────────────────────────┐
│  10. Infinite Loop                               │
│      User: "10"                                  │
│      Agent: "What grade are you in?"             │
│      [Repeats forever]                           │
└─────────────────────────────────────────────────┘
```

**Result:** Facts never stored → Agent sees 0 facts every time → Infinite loop ❌

---

## 3. Side-by-Side Code Comparison

### Source ID Generation

| Aspect | Old (Working) | New (Broken) |
|--------|---------------|--------------|
| **Source ID** | `f"SRC-ASSESSMENT-{student_id}"` | `f'v2-fact-store-{datetime.now().strftime("%Y%m%d")}'` |
| **Example** | `SRC-ASSESSMENT-new-huda` | `v2-fact-store-20251114` |
| **Dynamic?** | ✅ Yes - unique per student | ❌ No - same for all students on same day |
| **Created?** | ✅ Yes - on-the-fly | ❌ No - assumes it exists |
| **FK Safe?** | ✅ Yes - guaranteed to exist | ❌ No - causes FK violation |

### Source Creation Logic

**Old (Working):**
```python
def _get_or_create_assessment_source(self, student_id: str, cur) -> str:
    source_id = f"SRC-ASSESSMENT-{student_id}"

    # Check if exists
    cur.execute("SELECT source_id FROM sources WHERE source_id = %s", (source_id,))
    if cur.fetchone():
        return source_id  # ✅ Use existing

    # Create if doesn't exist
    cur.execute("""
        INSERT INTO sources (
            source_id, student_id, source_type, title, created_ts
        ) VALUES (%s, %s, 'other', 'Assessment Conversation', NOW())
    """, (source_id, student_id))

    return source_id  # ✅ Guaranteed to exist
```

**New (Broken):**
```python
# ❌ NO METHOD TO CREATE SOURCE
# Just hardcodes source_id and hopes it exists:
source_id = f'v2-fact-store-{datetime.now().strftime("%Y%m%d")}'
```

### Database Connection Pattern

| Aspect | Old (Working) | New (Broken) |
|--------|---------------|--------------|
| **Library** | psycopg2 (sync) | asyncpg (async) |
| **Connection** | Direct connection | Connection pool via execute_one() |
| **Cursor** | Explicit cursor control | No cursor - query builder |
| **Transaction** | Explicit commit/rollback | Implicit (auto-commit) |
| **Error Handling** | Rollback on error | Exception caught, logged, ignored |

### Fact Persistence Flow

**Old (Working):**
```python
# Single atomic operation
def extract_and_persist(self, student_id: str, message: str) -> int:
    facts = self._extract(message)
    stored_count = self._persist_to_database(student_id, facts)  # ✅ Immediate
    return stored_count  # ✅ Know if it worked
```

**New (Broken):**
```python
# Two separate async operations
def _extract_facts_from_message(self, student_id: str, message: str):
    facts = self._regex_extract(student_id, message)
    return facts  # ⚠️ Not stored yet

async def _store_extracted_facts(self, student_id: str, facts: List):
    for fact in facts:
        try:
            await self.fact_store.store_fact(...)  # ❌ May fail silently
        except:
            logger.error("Failed")  # ❌ No retry, no alert
```

### Error Handling

**Old (Working):**
```python
try:
    # ... store facts ...
    self.db_conn.commit()  # ✅ Commit on success
    return stored_count    # ✅ Return success count
except Exception as e:
    logger.error(f"Failed: {e}")
    self.db_conn.rollback()  # ✅ Rollback on error
    return 0  # ✅ Caller knows it failed
```

**New (Broken):**
```python
try:
    await self.fact_store.store_fact(...)
except Exception as e:
    self.logger.error(f'Failed: {e}')  # ❌ Log and continue
    # ❌ No rollback (different transaction)
    # ❌ No return value (caller assumes success)
    # ❌ Agent thinks fact was stored
```

---

## 4. Why the Old Version Worked

### Reason 1: Dynamic Source Creation

The old version **never assumed sources existed**. Every time it needed to store a fact, it:

1. Generated a student-specific source_id
2. Checked if that source existed
3. Created it if it didn't exist
4. Used it for fact insertion

**This guaranteed zero FK violations.**

### Reason 2: Same Transaction, Same Cursor

The old version used the **same psycopg2 cursor** for:
- Checking if source exists
- Creating source if needed
- Inserting fact

All operations were in the **same transaction**, so if any step failed, the entire operation rolled back atomically.

### Reason 3: Explicit Transaction Control

```python
try:
    # ... all database operations ...
    self.db_conn.commit()  # Explicit commit
except:
    self.db_conn.rollback()  # Explicit rollback
```

No ambiguity about transaction boundaries.

### Reason 4: Synchronous Execution

No async/await complexity. Simple procedural flow:
1. Extract facts
2. Store facts
3. Return success/failure

Easy to debug, easy to understand.

### Reason 5: Tight Coupling (Beneficial Here)

Fact extraction and persistence were **intentionally coupled** to ensure atomic operations. If extraction succeeded but persistence failed, the caller knew immediately.

---

## 5. Why the New Version Breaks

### Reason 1: Hardcoded Source ID

```python
source_id = f'v2-fact-store-{datetime.now().strftime("%Y%m%d")}'
```

This assumes:
- A source with this exact ID exists in the `sources` table
- Someone manually created it
- It exists for all students

**Reality:** Nobody created it → FK violation → 100% failure rate

### Reason 2: No Source Creation Logic

The new version has **zero code** to create sources. It just assumes they exist.

Compare to old version's 16-line `_get_or_create_assessment_source()` method.

### Reason 3: Silent Failure

```python
except Exception as e:
    self.logger.error(f'[STORE] Failed to store fact: {e}')
    # ❌ Exception caught, execution continues
    # Agent has no idea the fact wasn't stored
```

The agent sees:
- `[EXTRACT] Found 1 facts from message` ✅
- `[STORE] Failed to store fact: ...` ❌
- `[FACTS] Loaded 0 facts` ⚠️

But continues as if everything is fine.

### Reason 4: Decoupled Extraction and Persistence

```python
# Extract (synchronous)
facts = self._extract_facts_from_message(student_id, message)

# Later... maybe... if we remember...
await self._store_extracted_facts(student_id, facts)
```

Two separate operations, different transaction boundaries, no atomic guarantees.

### Reason 5: Async Complexity

```python
await execute_one(query, student_id, kind, value, ...)
```

Hidden complexity:
- Connection pool management
- Transaction boundaries unclear
- Error handling delegated to connection pool
- Harder to debug

---

## 6. Database State Evidence

### Query to Check Sources Table

```sql
SELECT source_id, student_id, source_type, title
FROM sources
WHERE source_id LIKE 'v2-fact-store-%'
   OR source_id LIKE 'SRC-ASSESSMENT-%';
```

**Expected Result (Old Version):**
```
source_id                | student_id  | source_type | title
------------------------|-------------|-------------|----------------------
SRC-ASSESSMENT-new-huda | new-huda    | other       | Assessment Conversation
SRC-ASSESSMENT-test-001 | test-001    | other       | Assessment Conversation
```

**Actual Result (New Version):**
```
(0 rows)  # ❌ No sources created
```

### Query to Check Fact Storage Attempts

```sql
-- This will FAIL because no source exists
INSERT INTO vital_facts (
    student_id, kind, value, confidence,
    source_id, fact_date
) VALUES (
    'new-huda',
    'profile_grade_level',
    '10',
    'high',
    'v2-fact-store-20251114',  -- ❌ Doesn't exist
    NOW()
);
```

**Result:**
```
ERROR:  insert or update on table "vital_facts" violates foreign key constraint "vital_facts_source_id_fkey"
DETAIL:  Key (source_id)=(v2-fact-store-20251114) is not present in table "sources".
```

---

## 7. Architectural Lessons

### What We Learned from the Old Version

1. **Dynamic resource creation is safer than assumptions**
   - Don't assume database records exist
   - Create them on-the-fly with check-before-insert

2. **Tight coupling can be beneficial for critical paths**
   - Fact extraction + persistence = atomic operation
   - Reduces failure points

3. **Explicit transaction control is clearer**
   - commit() and rollback() make intentions obvious
   - Easier to debug than implicit transactions

4. **Synchronous code is easier to reason about**
   - Especially for critical data operations
   - async/await adds complexity without clear benefit here

5. **Error handling should propagate failures**
   - Caller needs to know if operation failed
   - Logging errors isn't enough

### What Went Wrong in the New Version

1. **Over-abstraction**
   - FactStore separation created failure point
   - Agent assumes FactStore succeeded (incorrect assumption)

2. **Hardcoded magic values**
   - `'v2-fact-store-20251114'` is a time bomb
   - Should be dynamic like old version

3. **Silent error handling**
   - Catching exceptions without retry or notification
   - Agent thinks facts were stored when they weren't

4. **Missing migration code**
   - Migrated from psycopg2 to asyncpg
   - Forgot to migrate `_get_or_create_assessment_source()` method

5. **Incomplete testing**
   - Tests likely used mocked FactStore
   - Never hit the actual database to discover FK violation

---

## 8. Recommended Fix Strategy

### Option A: Port Old Logic (Safest)

Port `_get_or_create_assessment_source()` from old version to FactStore:

```python
# In primitives/fact_store.py

async def _get_or_create_assessment_source(self, student_id: str) -> str:
    """Get or create assessment conversation source"""
    source_id = f"SRC-ASSESSMENT-{student_id}"

    # Check if exists
    query_check = "SELECT source_id FROM sources WHERE source_id = $1"
    existing = await execute_one(query_check, source_id)

    if existing:
        return source_id

    # Create new source
    query_insert = """
        INSERT INTO sources (
            source_id, student_id, source_type, title, created_ts
        ) VALUES ($1, $2, 'other', 'Assessment Conversation', NOW())
    """
    await execute_update(query_insert, source_id, student_id)

    return source_id

async def store_fact(self, student_id: str, ...):
    # ...

    # Replace line 247 with:
    source_id = await self._get_or_create_assessment_source(student_id)

    # ... rest of method
```

**Pros:**
- Proven to work (from old version)
- Dynamic per-student source creation
- Zero FK violations
- Backward compatible

**Cons:**
- Two database queries per new source (SELECT + INSERT)
- But sources are cached after first creation

### Option B: Database Migration (Risky)

Create migration to seed the hardcoded source:

```sql
-- Migration: Create v2 fact store source
INSERT INTO sources (
    source_id,
    student_id,
    source_type,
    title,
    created_ts
) VALUES (
    'v2-fact-store-20251114',
    'system',  -- System-level source
    'other',
    'V2.0 Fact Store',
    NOW()
) ON CONFLICT (source_id) DO NOTHING;
```

**Pros:**
- Minimal code changes
- One-time fix

**Cons:**
- Requires migration deployment
- Still uses bad pattern (hardcoded source_id)
- All students share same source (loses granularity)
- Date-based ID requires new migration every day
- Not a long-term solution

### Option C: Hybrid (Recommended)

1. Use Option A (port old logic) for dynamic creation
2. Add migration to create fallback source
3. Update FactStore to prefer student-specific sources

**Pros:**
- Best of both worlds
- Backward compatible with any existing hardcoded sources
- Forward compatible with dynamic sources
- Robust and future-proof

**Cons:**
- More code changes
- Requires testing both paths

---

## 9. Testing Requirements

Before marking bug as fixed, verify:

### Test 1: New Student First Fact
```python
# Test that source is created automatically
student_id = 'test-new-student-001'

# Verify no source exists yet
query = "SELECT * FROM sources WHERE source_id = $1"
result = await execute_one(query, f'SRC-ASSESSMENT-{student_id}')
assert result is None  # ✅ No source yet

# Store first fact
fact = await fact_store.store_fact(
    student_id=student_id,
    kind='profile_grade_level',
    value='10',
    confidence=0.95,
    extraction_source='regex'
)

# Verify source was created
result = await execute_one(query, f'SRC-ASSESSMENT-{student_id}')
assert result is not None  # ✅ Source auto-created
assert result['student_id'] == student_id
```

### Test 2: Multiple Facts, Same Student
```python
# Store 3 facts for same student
facts = [
    {'kind': 'profile_grade_level', 'value': '10'},
    {'kind': 'gpa_unweighted', 'value': '3.8'},
    {'kind': 'sat_total', 'value': '1480'},
]

for fact_data in facts:
    await fact_store.store_fact(student_id='test-student-002', **fact_data)

# Verify all 3 facts stored with same source_id
query = """
    SELECT DISTINCT source_id FROM vital_facts
    WHERE student_id = $1
"""
result = await execute_query(query, 'test-student-002')
assert len(result) == 1  # ✅ All facts use same source
assert result[0]['source_id'] == 'SRC-ASSESSMENT-test-student-002'
```

### Test 3: Assessment Agent End-to-End
```python
# Simulate real assessment conversation
agent = AssessmentAgentV2(student_id='test-e2e-001')

# User says they're in 10th grade
response1 = await agent.query("I'm in 10th grade")

# Verify fact was stored
facts = await fact_store.get_facts(student_id='test-e2e-001')
assert len(facts.facts) == 1  # ✅ Fact stored
assert facts.facts[0].kind == 'profile_grade_level'
assert facts.facts[0].value == '10'

# User provides GPA
response2 = await agent.query("My GPA is 3.9")

# Verify second fact stored
facts = await fact_store.get_facts(student_id='test-e2e-001')
assert len(facts.facts) == 2  # ✅ Both facts stored
```

### Test 4: No Infinite Loop
```python
# The ultimate test - replicate user's bug report
agent = AssessmentAgentV2(student_id='test-loop-001')

# First question should ask for grade
response1 = await agent.query("")  # Welcome message
assert "grade" in response1.lower()

# User provides grade
response2 = await agent.query("10")

# Second question should be DIFFERENT
response3 = await agent.query("")  # Next question
assert "grade" not in response3.lower()  # ✅ Moved on from grade question
```

---

## 10. Conclusion

### Root Cause Summary

The new v2.0 implementation **forgot to migrate the source creation logic** from the old version. Specifically:

1. **Old version:** Dynamic per-student source creation via `_get_or_create_assessment_source()`
2. **New version:** Hardcoded source_id with no creation logic

This causes 100% FK constraint violations → 0% fact storage → infinite loop.

### Why It Worked Before

The old version's `_get_or_create_assessment_source()` method:
- Checked if source existed
- Created it if it didn't
- Guaranteed zero FK violations
- Worked 100% of the time

### The Fix

Port the old `_get_or_create_assessment_source()` logic to FactStore with async/await, replacing the hardcoded source_id on line 247.

**Estimated effort:** 30 minutes to implement + 1 hour to test

---

## Appendix: Quick Reference

### Old Working Code Location
```
/backend-archive-20251114_191502/agents/assessment_agent.py.pre_bulletproof_20251111_062513
Lines 349-365: _get_or_create_assessment_source()
Lines 273-338: _persist_to_database()
```

### New Broken Code Location
```
/backend/primitives/fact_store.py
Line 247: source_id = f'v2-fact-store-{datetime.now().strftime("%Y%m%d")}'
Lines 190-282: store_fact()

/backend/agents/assessment_agent_v2.py
Lines 504-517: _store_extracted_facts()
```

### Database Tables
```sql
-- Sources table (must have entry BEFORE inserting fact)
CREATE TABLE sources (
    source_id VARCHAR PRIMARY KEY,
    student_id VARCHAR,
    source_type VARCHAR,
    title VARCHAR,
    created_ts TIMESTAMP
);

-- Facts table (references sources.source_id)
CREATE TABLE vital_facts (
    fact_id SERIAL PRIMARY KEY,
    student_id VARCHAR,
    kind VARCHAR,
    value VARCHAR,
    confidence VARCHAR,  -- 'high', 'medium', 'low'
    source_id VARCHAR REFERENCES sources(source_id),  -- ⚠️ FK constraint
    fact_date TIMESTAMP
);
```

### Error Message
```
ERROR:  insert or update on table "vital_facts" violates foreign key constraint "vital_facts_source_id_fkey"
DETAIL:  Key (source_id)=(v2-fact-store-20251114) is not present in table "sources".
```

---

**End of Comparative Analysis**
