# BUG REPORT #016 - ADDENDUM V3: Hybrid Architecture Implementation Break

**Date:** 2025-11-15 23:30 PST
**Investigation:** Analysis of actual vs intended hybrid architecture implementation
**Requested By:** User verification of hybrid flow (Data + Intelligence + LLM + EQ)

---

## Executive Summary

The hybrid architecture (Option C) **WAS implemented correctly** in the codebase, but **AssessmentAgentV2 is using the wrong registry**.

**Critical Bug:** Line 33-35 of `assessment_agent_v2.py` imports the **standalone Python registry** instead of the **database-backed primitives registry**.

---

## The Intended Hybrid Architecture (Option C)

**Design:** Data (Database) + Intelligence (Python) + LLM (Claude) + EQ Enhancement

```
Intelligence Data (Database)      Intelligence Code (Python)
      ↓                                    ↓
  Framework/Tactics/Techniques        BaseIntelligenceType class
      ↓                                    ↓
         ↘                              ↙
           IntelligenceRegistry (Hybrid)
                     ↓
              Agent uses registry
                     ↓
          LLM augments with natural language
                     ↓
          EQ Enhancement adds coaching quality
                     ↓
                  Result
```

---

## Infrastructure EXISTS and is CORRECT

### ✅ 1. Database Intelligence Registry (primitives/intelligence_registry.py)

**Purpose:** Load intelligence types from database with 3-tier caching

**Features:**
```python
class IntelligenceRegistry:
    """Database-backed registry with caching"""

    async def get(self, type_id: str) -> IntelligenceType:
        """Load from database, cache in memory"""

    async def get_by_domain(self, domain: str) -> List[IntelligenceType]:
        """Get all assessment/gameplan/etc types"""

    async def preload_all(self):
        """Cache all 49 types at startup"""
```

**Lines 109-131:** Queries `intelligence_type_registry` table
**Lines 176-209:** Loads by domain
**Lines 297-307:** Preload functionality

✅ **Status:** Fully implemented, queries database

---

### ✅ 2. Database Intelligence Type Model (primitives/intelligence_type.py)

**Purpose:** Pydantic model matching database schema

**5-Level Hierarchy:**
```python
class IntelligenceType(BaseModel):
    # Level 1: Identity
    type_id: str
    name: str
    category: IntelligenceCategory

    # Levels 2-5: Complete Hierarchy
    components: IntelligenceComponents  # Framework, tactics, techniques, chips

    # Provenance
    source_data: List[str]              # W001-W093 coaching sessions
    coaching_fidelity_score: float      # 0.85-0.92
```

**Lines 176-206:** `from_db_row()` deserializes JSONB from database

✅ **Status:** Fully implemented, maps to database schema

---

### ✅ 3. Python Intelligence Types (intelligence/types/type_080_*.py)

**Purpose:** Executable Python classes with coaching logic

**Example Structure:**
```python
class TYPE080_FourPhaseAssessmentFlow(BaseIntelligenceType):
    def __init__(self):
        metadata = IntelligenceTypeMetadata(
            type_id="TYPE-080",
            fidelity=0.90,
            source_sessions=["W001", "W002", ...]
        )
        super().__init__(metadata)

        # Hard-coded phase requirements
        self.PHASE_REQUIREMENTS = {...}

    async def execute(self, input: IntelligenceInput) -> IntelligenceOutput:
        # Executable coaching logic
        return adaptive_questions
```

✅ **Status:** All 6 assessment types implemented (TYPE-080 through TYPE-085)

---

### ✅ 4. BaseAgent Infrastructure (primitives/base_agent.py)

**Purpose:** Enforce dependency injection of database-backed registry

**Lines 93-95:**
```python
# These will be injected by the agent factory
self.fact_store = None
self.intelligence_registry = None  # ← Should be DATABASE registry
```

**Lines 453-463:**
```python
def set_dependencies(self, fact_store, intelligence_registry):
    """Inject dependencies (called by agent factory)"""
    self.fact_store = fact_store
    self.intelligence_registry = intelligence_registry  # ← DATABASE registry
```

✅ **Status:** Correct design, expects database-backed registry

---

### ✅ 5. Primitives Module Exports (primitives/__init__.py)

**Lines 12-14:**
```python
from .base_agent import BaseAgent
from .fact_store import FactStore
from .intelligence_registry import IntelligenceRegistry  # ← DATABASE registry
```

✅ **Status:** Exports database-backed registry as intended

---

## ❌ THE BUG: Assessment Agent Uses Wrong Registry

### AssessmentAgentV2 Imports (Lines 22-36)

```python
from primitives import (
    BaseAgent,          # ✅ CORRECT - uses database-backed BaseAgent
    AgentQuery,
    AgentResponse,
    FactCategory,
    FactSet,
    Fact,
)

# ❌ WRONG REGISTRY!
from intelligence import (
    get_intelligence_registry,  # ← Returns PYTHON-ONLY registry
    IntelligenceInput,
)
```

### The Broken Flow

**What happens now (BROKEN):**

```
Line 923: registry = get_intelligence_registry()
              ↓
   intelligence/registry.py (Python-only)
              ↓
   _register_all_types() - Hard-coded instantiation
              ↓
   Returns Python class instances
              ↓
   NO DATABASE QUERY
              ↓
   NO source data provenance
              ↓
   NO coaching fidelity scores
              ↓
   NO 5-level hierarchy from database
```

**What SHOULD happen (INTENDED):**

```
Line 923: registry = self.intelligence_registry  # ← Injected DATABASE registry
              ↓
   primitives/intelligence_registry.py
              ↓
   Query: SELECT * FROM intelligence_type_registry WHERE type_id = 'TYPE-080'
              ↓
   IntelligenceType.from_db_row(row) - Load JSONB components
              ↓
   Returns IntelligenceType with:
   - Framework from database
   - Tactics from database
   - Techniques from database
   - Chips from database
   - Source sessions (W001-W093)
   - Coaching fidelity (90%)
              ↓
   Pass to Python execution class
              ↓
   HYBRID: Database metadata + Python execution
```

---

## Evidence of Implementation vs Usage Gap

### ✅ IMPLEMENTED CORRECTLY

**File:** `primitives/__init__.py`
```python
from .intelligence_registry import IntelligenceRegistry  # DATABASE-backed
```

**File:** `primitives/intelligence_registry.py` (Lines 109-131)
```python
async def get(self, type_id: str) -> Optional[IntelligenceType]:
    """Get an intelligence type by ID"""
    query = """
        SELECT *
        FROM intelligence_type_registry
        WHERE type_id = $1 AND active = true
    """
    row = await execute_one(query, type_id)
    return IntelligenceType.from_db_row(row)
```

**File:** `primitives/intelligence_type.py` (Lines 176-206)
```python
@classmethod
def from_db_row(cls, row: Dict[str, Any]) -> 'IntelligenceType':
    """Create IntelligenceType from database row"""
    components_data = row.get('components')
    return cls(
        type_id=row['type_id'],
        components=IntelligenceComponents(**components_data),  # ← JSONB from DB
        source_data=row.get('source_data', []),                # ← W001-W093
        coaching_fidelity_score=row.get('coaching_fidelity_score', 0.0)
    )
```

✅ **All infrastructure works**

---

### ❌ USED INCORRECTLY

**File:** `agents/assessment_agent_v2.py` (Lines 33-35)
```python
from intelligence import (
    get_intelligence_registry,  # ❌ WRONG - Python-only
    IntelligenceInput,
)
```

**File:** `agents/assessment_agent_v2.py` (Line 923)
```python
registry = get_intelligence_registry()  # ❌ Should be self.intelligence_registry
```

**File:** `intelligence/registry.py` (Lines 64-72)
```python
def _register_all_types(self):
    """Register all available intelligence types"""
    # ❌ HARD-CODED - No database query
    self.register(TYPE080_FourPhaseAssessmentFlow())
    self.register(TYPE081_IvyScoreCalculation())
    # ... etc
```

❌ **Wrong registry imported and used**

---

## The Hybrid Pattern (As Designed)

### Step 1: Database Registry Loads Metadata

```python
# primitives/intelligence_registry.py
intelligence_data = await registry.get('TYPE-080')  # ← Queries database

# Returns IntelligenceType with:
intelligence_data.components.framework.name  # "4-Quadrant Diagnostic Framework"
intelligence_data.components.tactics[0].name  # "Academic Foundation Audit"
intelligence_data.source_data  # ["W001_initial_assessment", ...]
intelligence_data.coaching_fidelity_score  # 0.90
```

### Step 2: Python Class Receives Database Data

```python
# intelligence/types/type_080_assessment_flow.py
class TYPE080_FourPhaseAssessmentFlow(BaseIntelligenceType):
    def __init__(self, intelligence_data: IntelligenceType = None):
        # ✅ SHOULD accept database data
        if intelligence_data:
            # Use database framework, tactics, techniques
            self.framework = intelligence_data.components.framework
            self.tactics = intelligence_data.components.tactics
        else:
            # Fallback to hard-coded
            self.PHASE_REQUIREMENTS = {...}
```

### Step 3: Execute with Hybrid Logic

```python
async def execute(self, input: IntelligenceInput) -> IntelligenceOutput:
    # Use database tactics to guide LLM
    framework = self.framework  # From database

    # Execute Python logic using database metadata
    questions = self._generate_questions_using_tactics(
        tactics=self.tactics,  # From database
        student_facts=input.facts
    )

    return IntelligenceOutput(next_questions=questions)
```

### Step 4: LLM Augmentation

```python
# Agent uses output
output = await type_080.execute(intelligence_input)
question = output.next_questions[0].question

# LLM makes it natural
natural_response = await claude_client.chat(
    system=f"You are a college counselor. Framework: {framework}",
    messages=[{"role": "user", "content": question}]
)
```

### Step 5: EQ Enhancement

```python
# EQ service enhances coaching quality
enhanced = await eq_service.enhance(
    message=natural_response,
    intelligence_type="TYPE-080"
)
```

---

## The Fix

### Change 1: AssessmentAgentV2 Imports

**File:** `agents/assessment_agent_v2.py`

**Current (Lines 33-36):**
```python
from intelligence import (
    get_intelligence_registry,  # ❌ WRONG
    IntelligenceInput,
)
```

**Should be:**
```python
# IntelligenceInput is still needed from intelligence module
from intelligence.types import IntelligenceInput

# But registry should come from injected dependency (self.intelligence_registry)
# OR if we need to get it directly:
# from primitives import IntelligenceRegistry
```

### Change 2: Use Injected Registry

**File:** `agents/assessment_agent_v2.py` (Line 923)

**Current:**
```python
registry = get_intelligence_registry()  # ❌ Python-only
type_080 = registry.get("TYPE-080")
```

**Should be:**
```python
# Option A: Use injected registry (BEST)
type_080_data = await self.intelligence_registry.get("TYPE-080")  # ← Database
type_080 = TYPE080_FourPhaseAssessmentFlow(intelligence_data=type_080_data)

# Option B: If intelligence_registry not set, fallback
if self.intelligence_registry:
    type_080_data = await self.intelligence_registry.get("TYPE-080")
    type_080 = TYPE080_FourPhaseAssessmentFlow(intelligence_data=type_080_data)
else:
    # Fallback to Python-only
    registry = get_intelligence_registry()
    type_080 = registry.get("TYPE-080")
```

### Change 3: Python Intelligence Types Accept Database Data

**File:** `intelligence/types/type_080_assessment_flow.py` (Line 69)

**Current:**
```python
def __init__(self):
    metadata = IntelligenceTypeMetadata(...)
    super().__init__(metadata)
    self.PHASE_REQUIREMENTS = {...}  # Hard-coded
```

**Should be:**
```python
def __init__(self, intelligence_data: Optional['IntelligenceType'] = None):
    if intelligence_data:
        # Use database metadata
        metadata = IntelligenceTypeMetadata(
            type_id=intelligence_data.type_id,
            name=intelligence_data.name,
            fidelity=intelligence_data.coaching_fidelity_score,
            source_sessions=intelligence_data.source_data
        )

        # Extract phase requirements from database tactics
        self.PHASE_REQUIREMENTS = self._parse_tactics_to_phase_requirements(
            intelligence_data.components.tactics
        )
    else:
        # Fallback to hard-coded
        metadata = IntelligenceTypeMetadata(...)
        self.PHASE_REQUIREMENTS = {...}

    super().__init__(metadata)
```

---

## Why This Matters

### Current State (BROKEN)

```
Database (49 types) ← NEVER QUERIED
      ↓
   ISOLATED

Python Registry (6 types) ← USED
      ↓
   Hard-coded
      ↓
   Agent gets TYPE-080
      ↓
   NO database metadata
   NO source provenance
   NO fidelity scores
```

### Intended State (HYBRID)

```
Database (49 types) ← QUERIED
      ↓
   Loads IntelligenceType with JSONB components
      ↓
Python Class receives database data
      ↓
   Executes with framework/tactics from database
      ↓
   LLM augments using database framework
      ↓
   EQ enhancement adds coaching quality
      ↓
   RESULT: 92% coaching fidelity
```

---

## Impact on BUG #016

This explains ALL the symptoms:

1. **Only TYPE-080 called**
   - Agent uses Python registry, which only registers types
   - No code to orchestrate all 6 types
   - Database has metadata but it's never loaded

2. **No IvyScore calculation (TYPE-081)**
   - TYPE-081 exists in database with 9-dimension rubric
   - Python implementation exists
   - But agent never calls it (no orchestration code)

3. **Citations show generic types**
   - Agent doesn't access database metadata
   - No framework names, tactics, or fidelity scores
   - Can't show what intelligence is actually being used

4. **Missing academic assessment**
   - TYPE-080 database has "Academic Foundation Audit" tactic
   - But Python implementation uses hard-coded PHASE_REQUIREMENTS
   - Database tactics never loaded

---

## Verification

### Test if Database Registry Works

```python
# This SHOULD work (hybrid architecture is implemented)
from primitives import IntelligenceRegistry

registry = IntelligenceRegistry()
type_080_data = await registry.get('TYPE-080')

print(type_080_data.components.framework.name)
# Output: "4-Quadrant Diagnostic Framework"

print(type_080_data.components.tactics[0].name)
# Output: "Academic Foundation Audit"

print(type_080_data.source_data)
# Output: ["W001_initial_assessment", "W004_strategic_profile", ...]

print(type_080_data.coaching_fidelity_score)
# Output: 0.90
```

### Test Current Agent (Broken)

```python
from intelligence import get_intelligence_registry

registry = get_intelligence_registry()
type_080 = registry.get("TYPE-080")

print(type(type_080))
# Output: <class 'TYPE080_FourPhaseAssessmentFlow'>
# ❌ This is Python class, not IntelligenceType from database

print(hasattr(type_080, 'components'))
# Output: False
# ❌ No database components

print(type_080.metadata.fidelity)
# Output: 0.90
# ✓ Hard-coded in Python class, not from database
```

---

## Summary

**The hybrid architecture (Option C) was CORRECTLY implemented:**

✅ Database intelligence registry (`primitives/intelligence_registry.py`)
✅ Database intelligence type model (`primitives/intelligence_type.py`)
✅ Python intelligence classes (`intelligence/types/`)
✅ BaseAgent dependency injection (`primitives/base_agent.py`)
✅ Source data corpus (8.2MB coaching sessions)
✅ Database migrations (49 intelligence types)

**But AssessmentAgentV2 BYPASSES it:**

❌ Imports standalone Python registry instead of primitives registry
❌ Never uses injected `self.intelligence_registry`
❌ Never queries database
❌ Never loads IntelligenceType metadata
❌ Breaks hybrid architecture chain

**The fix is simple:**
1. Change import from `intelligence` to use injected `self.intelligence_registry`
2. Load database metadata: `await self.intelligence_registry.get('TYPE-080')`
3. Pass to Python class: `TYPE080_FourPhaseAssessmentFlow(intelligence_data)`
4. Python class uses database tactics instead of hard-coded logic

**Result:** True hybrid flow: Database metadata + Python execution + LLM augmentation + EQ enhancement

---

**End of Addendum V3**
