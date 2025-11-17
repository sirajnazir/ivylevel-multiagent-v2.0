# Backend Archive - November 15, 2025 23:30 PST

## Reason for Archive

This directory contains files that were **architecturally incorrect** and have been removed from the active codebase as part of **v2.4.0 Hybrid Architecture Fix**.

---

## Archived Files

### `intelligence_registry_WRONG_STANDALONE.py`

**Original Location:** `backend/intelligence/registry.py`

**Date Archived:** 2025-11-15 23:30 PST

**Reason for Removal:**
This file implemented a standalone Python-only intelligence registry that bypassed the intended hybrid architecture.

**Problems:**
1. ❌ Hard-coded Python class instantiation (no database queries)
2. ❌ No access to intelligence type metadata from database
3. ❌ No fidelity scores (85%-92%)
4. ❌ No source provenance (W001-W093 coaching sessions)
5. ❌ No framework, tactics, or techniques from database
6. ❌ Caused architectural confusion (two separate registries)
7. ❌ Broke hybrid flow: Database + Python + LLM + EQ

**What it was:**
```python
class IntelligenceRegistry:
    """Standalone Python registry - NO DATABASE"""

    def _register_all_types(self):
        # Hard-coded instantiation
        self.register(TYPE080_FourPhaseAssessmentFlow())
        self.register(TYPE081_IvyScoreCalculation())
        # ... etc - NO DATABASE QUERY
```

**What should be used instead:**
```python
from primitives import IntelligenceRegistry  # ← Database-backed

registry = IntelligenceRegistry()
type_080_data = await registry.get("TYPE-080")  # ← Queries database
```

**Impact:**
- AssessmentAgentV2 was using this wrong registry
- Never queried `intelligence_type_registry` table
- Never loaded 5-level hierarchy (framework, tactics, techniques, chips)
- Broke hybrid architecture chain

**Fix Applied:**
- Removed `intelligence/registry.py`
- Updated `intelligence/__init__.py` to not export registry
- Updated `agents/assessment_agent_v2.py` to use `primitives.IntelligenceRegistry`
- Updated `intelligence/types/type_080_*.py` to accept database data

**See Also:**
- `docs/bug-reports/BUG_REPORT_016_V2.4.0_HYBRID_ARCHITECTURE_FIX_COMPLETE.md`
- `docs/bug-reports/BUG_REPORT_016_ADDENDUM_V3_HYBRID_ARCHITECTURE_BREAK.md`

---

## Do NOT Restore These Files

These files represent a broken architecture pattern. They were removed intentionally.

**If you need intelligence registry functionality:**
- Use `primitives.IntelligenceRegistry` (database-backed)
- DO NOT recreate standalone Python registry
- DO NOT bypass database intelligence metadata

---

## Correct Architecture (v2.4.0+)

```
Database Intelligence
(intelligence_type_registry table)
        ↓
primitives.IntelligenceRegistry
(queries database, loads JSONB)
        ↓
IntelligenceType model
(framework, tactics, techniques)
        ↓
Python Intelligence Classes
(accept intelligence_data parameter)
        ↓
Execute with hybrid logic
        ↓
LLM augmentation
        ↓
EQ enhancement
        ↓
RESULT: 92% coaching fidelity
```

---

**Archive created by:** Claude Code (Anthropic)
**Bug Report:** BUG #016 - Hybrid Architecture Fix
**Version:** v2.4.0
