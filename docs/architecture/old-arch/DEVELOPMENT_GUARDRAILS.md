# 🛡️ DEVELOPMENT GUARDRAILS - IvyLevel v2.0
## Protecting Clean Architecture from Future Mess

**Version:** 1.0.0
**Date:** 2025-11-15
**Status:** 🔴 MANDATORY - All developers MUST follow
**Authority:** Platform Architecture Team

---

## 🎯 Purpose

This document defines **IRONCLAD RULES** that prevent the v2.0 architecture from becoming messy again. These are NOT suggestions - they are REQUIREMENTS.

**If you break these rules, your code will be REJECTED.**

---

## 🚫 ABSOLUTE PROHIBITIONS

### **NEVER Do These Things:**

#### **1. NEVER Bypass RequestStateManager**

```python
# ❌ FORBIDDEN - Direct FactStore access in agents
class MyAgent(BaseAgent):
    async def generate_response(self, query, facts):
        facts = await self.fact_store.get_facts(query.student_id)  # ❌ WRONG!
```

```python
# ✅ REQUIRED - Use RequestStateManager
class MyAgent(BaseAgent):
    async def generate_response(self, query, state: RequestStateManager):
        facts = await state.get_facts()  # ✅ CORRECT
```

**Rationale:** RequestStateManager ensures read-your-writes consistency.

---

#### **2. NEVER Cache Facts in Agent Instance Variables**

```python
# ❌ FORBIDDEN
class MyAgent(BaseAgent):
    def __init__(self):
        self.cached_facts = None  # ❌ WRONG!

    async def generate_response(self, query):
        if self.cached_facts is None:
            self.cached_facts = await load_facts()
```

```python
# ✅ REQUIRED - State is request-scoped
class MyAgent(BaseAgent):
    async def generate_response(self, query, state: RequestStateManager):
        facts = await state.get_facts()  # ✅ Fresh every time
```

**Rationale:** Agent instances are cached across requests. Instance variables create stale data.

---

#### **3. NEVER Mutate FactSet Objects Directly**

```python
# ❌ FORBIDDEN
facts = await state.get_facts()
facts.facts.append(new_fact)  # ❌ WRONG!
```

```python
# ✅ REQUIRED
await state.add_facts([new_fact])  # ✅ CORRECT
fresh_facts = await state.get_facts()  # ✅ Reload
```

---

#### **4. NEVER Create Multiple State Managers Per Request**

```python
# ❌ FORBIDDEN
async def handle_query(query):
    state1 = RequestStateManager(student_id, fact_store)
    state2 = RequestStateManager(student_id, fact_store)  # ❌ WRONG!
```

```python
# ✅ REQUIRED
async def handle_query(query):
    state = RequestStateManager(student_id, fact_store)
    # Use same state throughout request
```

---

#### **5. NEVER Mix Async and Sync Database Operations**

```python
# ❌ FORBIDDEN
def load_facts_sync(student_id):
    conn = psycopg2.connect(...)  # ❌ WRONG!
```

```python
# ✅ REQUIRED
async def load_facts(student_id):
    return await execute_query(...)  # ✅ CORRECT
```

---

## ✅ REQUIRED PATTERNS

### **1. Agent Structure**

```python
from primitives.base_agent import BaseAgent
from primitives.request_state import RequestStateManager

class NewAgentV2(BaseAgent):
    """CRITICAL: Must use RequestStateManager"""

    async def generate_response(
        self,
        query: AgentQuery,
        state: RequestStateManager  # ✅ REQUIRED
    ) -> str:
        # 1. Get current facts
        facts = await state.get_facts()

        # 2. Extract new facts
        new_facts = self._extract_facts(query.message)

        # 3. Store facts (auto-reloads)
        if new_facts:
            await state.add_facts(new_facts)

        # 4. Get fresh facts
        fresh_facts = await state.get_facts()

        # 5. Execute intelligence
        result = await self._execute_intelligence(query, fresh_facts)

        return result
```

---

### **2. Database Operations**

```python
from primitives.database import execute_query, execute_one, execute_update

# ✅ SELECT multiple rows
async def load_facts(student_id: str):
    return await execute_query(
        "SELECT * FROM vital_facts WHERE student_id = $1",
        student_id
    )

# ✅ SELECT single row
async def load_student(student_id: str):
    return await execute_one(
        "SELECT * FROM students WHERE student_id = $1",
        student_id
    )

# ✅ INSERT/UPDATE/DELETE
async def store_fact(student_id: str, kind: str, value: str):
    await execute_update(
        "INSERT INTO vital_facts (student_id, kind, value) VALUES ($1, $2, $3)",
        student_id, kind, value
    )
```

---

## 📝 CODE REVIEW CHECKLIST

Before submitting ANY code:

### **State Management:**
- [ ] Uses RequestStateManager (not direct FactStore)
- [ ] Creates ONE manager per request
- [ ] Uses get_facts() for reads
- [ ] Uses add_facts() for writes
- [ ] No instance variable caching

### **Async/Await:**
- [ ] All database operations are async
- [ ] Uses await for all async calls
- [ ] No sync database connections
- [ ] Uses asyncpg via execute_query/execute_one

### **Type Safety:**
- [ ] All functions have type hints
- [ ] Uses AgentQuery, FactSet types
- [ ] No `Any` unless necessary

---

## 🚨 EMERGENCY PROCEDURES

### **If You Find Yourself Writing a Band-Aid Fix:**

1. **STOP** immediately
2. Ask: "Why am I bypassing the architecture?"
3. If RequestStateManager doesn't support X:
   - **DO:** Extend RequestStateManager
   - **DON'T:** Bypass it

---

## 📚 REFERENCE ARCHITECTURE

### **Request Lifecycle:**

```
REQUEST → Create StateManager → Load Facts → Extract Facts →
Store Facts (auto-reload) → Get Fresh Facts → Execute Intelligence →
Return Response
```

---

## 🎓 TRAINING CHECKLIST

- [ ] Read this entire document
- [ ] Read FOUNDATIONAL_ARCHITECTURE_ANALYSIS.md
- [ ] Understand RequestStateManager pattern
- [ ] Understand read-your-writes guarantee
- [ ] Review AssessmentAgentV2 implementation

---

## ⚖️ ENFORCEMENT

- **ALL** agent code reviewed by architecture team
- **ALL** violations will be rejected
- **REPEATED** violations → loss of commit access

---

## 📋 SUMMARY

**GOLDEN RULE:**
> **If you're bypassing RequestStateManager, you're doing it wrong.**

**REMEMBER:**
1. ✅ ONE RequestStateManager per request
2. ✅ get_facts() for reads
3. ✅ add_facts() for writes
4. ✅ Never cache facts in instance variables
5. ✅ Never bypass architectural patterns

---

**END OF GUARDRAILS**
