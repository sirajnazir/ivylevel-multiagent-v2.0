# 🏷️ IvyLevel Naming Conventions - OFFICIAL

**Purpose:** Eliminate confusion between platform versions and upgrade project  
**Status:** MANDATORY - Use these names consistently  
**Date:** 2025-11-12

---

## 📋 Official Naming Structure

### Platform Versions (What We're Running)

**Current Production Platform:**
- **Name:** `v1.6` or `IvyLevel v1.6`
- **Description:** Current production platform with working Assessment Agent
- **Status:** ✅ STABLE - In production
- **Key Features:**
  - 27-layer assessment framework
  - 100% fact extraction rate
  - 15 intelligence types
  - Working phase progression
  - Stable database schema

**Target Production Platform:**
- **Name:** `v2.0` or `IvyLevel v2.0`
- **Description:** Target platform we're migrating TO
- **Status:** 🎯 TARGET - Not yet in production
- **Key Features:**
  - BaseAgent architecture
  - 46+ intelligence types
  - IntelligenceRegistry system
  - Two-stream model
  - Archetype system
  - Framework chips

---

### Upgrade Project (How We Get There)

**Upgrade Specifications:**
- **Name:** `VXPro v1.0` (NOT "v2.0", NOT "VXPro v2.0")
- **Full Name:** VXPro (Version X Professional) v1.0
- **Description:** The specifications, architecture, and migration plan to upgrade from v1.6 to v2.0
- **Status:** 📖 REFERENCE - The "blueprint"
- **Deliverables:**
  1. Complete Assessment Agent Target Specification
  2. First-Principles System Architecture
  3. Comprehensive Gap Analysis (v1.6 vs v2.0)
  4. Strategic Upgrade Roadmap
  5. Complete Implementation Code
  6. Quality Validation System
  7. Visual Architecture Diagrams
  8. E2E Technical Specification

---

## 🎯 Clear Separation

```
┌─────────────────────────────────────────────────────────────┐
│                    WHAT vs HOW                              │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  PLATFORM VERSIONS (What We're Running)                     │
│  ├─ v1.6 = Current production                              │
│  └─ v2.0 = Target production                               │
│                                                             │
│  UPGRADE PROJECT (How We Get There)                        │
│  └─ VXPro v1.0 = Blueprint/specs to go from v1.6 → v2.0   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## ✅ Correct Usage Examples

### When Talking About Platform

**Correct:**
- "Current platform v1.6 has 100% fact extraction"
- "Target platform v2.0 will have 46 intelligence types"
- "We're migrating from v1.6 to v2.0"
- "v2.0 feature: BaseAgent architecture"

**Incorrect:**
- ❌ "VXPro has 100% fact extraction" (VXPro is specs, not platform)
- ❌ "v2.0 specs" (specs are VXPro v1.0, platform is v2.0)

### When Talking About Specifications

**Correct:**
- "According to VXPro v1.0 specs..."
- "VXPro v1.0 Deliverable 2 defines BaseAgent"
- "Follow the VXPro v1.0 architecture"
- "VXPro v1.0 specifies 46 intelligence types"

**Incorrect:**
- ❌ "According to v2.0 specs" (use "VXPro v1.0 specs")
- ❌ "VXPro v2.0" (it's VXPro v1.0)
- ❌ "Version X Professional v2.0" (it's v1.0)

### When Talking About Migration

**Correct:**
- "Migrating from v1.6 to v2.0 using VXPro v1.0 specs"
- "VXPro v1.0 provides the roadmap from v1.6 to v2.0"
- "Following VXPro v1.0 deliverables to build v2.0"
- "Current state: v1.6, target state: v2.0, plan: VXPro v1.0"

**Incorrect:**
- ❌ "Migrating from v1.6 to VXPro" (VXPro is the plan, not destination)
- ❌ "Building VXPro v2.0" (it's already v1.0, we're building v2.0)

---

## 📝 Document Naming

### File Names

**Platform-related files:**
```
✅ CORRECT:
- v1.6_current_state_report.md
- v2.0_target_architecture.md
- gap_analysis_v1.6_vs_v2.0.md
- migration_v1.6_to_v2.0_plan.md

❌ INCORRECT:
- vxpro_current_state.md
- v2.0_specs.md (use vxpro_v1.0_specs.md)
```

**VXPro specification files:**
```
✅ CORRECT:
- VXPro_v1.0_DELIVERABLE_1.pdf
- VXPro_v1.0_architecture.md
- VXPro_v1.0_implementation_guide.md

❌ INCORRECT:
- VXPro_v2.0_DELIVERABLE_1.pdf
- v2.0_architecture.md (if referring to specs)
```

### Git Tags

```
✅ CORRECT:
- v1.6.0 (platform version)
- v1.6.1 (platform patch)
- v2.0-step-A1-complete (platform v2.0 migration step)
- v2.0-phase-A-complete (platform v2.0 migration phase)
- v2.0.0 (platform v2.0 release)

❌ INCORRECT:
- vxpro-v1.0 (VXPro is specs, not platform code)
- vxpro-step-A1 (migration steps are for platform v2.0)
```

### Commit Messages

```
✅ CORRECT:
feat(v2.0/agents): Add BaseAgent per VXPro v1.0 specs
fix(v1.6/facts): Correct fact extraction edge case
docs(vxpro): Update VXPro v1.0 implementation tracker

❌ INCORRECT:
feat(vxpro): Add BaseAgent (vxpro is not the code)
feat(v2.0): Add BaseAgent per v2.0 specs (specs are VXPro v1.0)
```

---

## 🗂️ Directory Structure

```
/project-root/
├── README.md                           → Platform overview (v1.6 → v2.0)
├── MIGRATION_STATUS.md                 → Current migration progress
│
├── /docs/
│   ├── /vxpro-v1.0/                   📁 VXPro v1.0 specifications
│   │   ├── DELIVERABLE_1_gold_spec.pdf
│   │   ├── DELIVERABLE_2_architecture.pdf
│   │   ├── DELIVERABLE_3_gap_analysis.pdf
│   │   └── ... (all 8 VXPro deliverables)
│   │
│   ├── /migration/                     📁 Migration execution docs
│   │   ├── v1.6_current_state_report.md
│   │   ├── gap_analysis_v1.6_vs_v2.0.md
│   │   ├── migration_plan_v1.6_to_v2.0.md
│   │   └── implementation_tracker.md
│   │
│   └── /specs/                         📁 Technical specs
│       ├── v1.6_tech_spec.md          → Current platform
│       ├── v2.0_tech_spec.md          → Target platform
│       └── architecture_comparison_v1.6_vs_v2.0.md
│
├── /backend/
│   ├── /agents/
│   │   ├── assessment_agent.py        → v1.6 code
│   │   └── /v2/
│   │       └── assessment_agent.py    → v2.0 code
│
└── /tests/
    ├── /v1.6/                         → v1.6 tests
    └── /v2.0/                         → v2.0 tests
```

---

## 💬 Talking Points

### In Team Discussions

**Scenario: Discussing current capabilities**
- ✅ "Our v1.6 platform currently handles..."
- ✅ "v1.6 has 15 intelligence types"
- ❌ "VXPro currently handles..." (VXPro is specs, not running code)

**Scenario: Discussing target capabilities**
- ✅ "v2.0 will have 46 intelligence types"
- ✅ "According to VXPro v1.0, v2.0 should have..."
- ❌ "VXPro will have 46 types" (v2.0 will have them, VXPro specifies them)

**Scenario: Discussing migration**
- ✅ "We're following VXPro v1.0 to migrate from v1.6 to v2.0"
- ✅ "VXPro v1.0 Phase A focuses on infrastructure"
- ❌ "We're migrating to VXPro" (migrating to v2.0, using VXPro v1.0 as guide)

### In Code Comments

```python
# ✅ CORRECT:
"""
Assessment Agent v1.6 implementation.
Will be replaced by v2.0 (see /v2/assessment_agent.py)
per VXPro v1.0 specifications.
"""

# ❌ INCORRECT:
"""
Assessment Agent v1.6 implementation.
Will be replaced by VXPro v2.0.
"""
```

---

## 🎯 Quick Reference Card

```
┌───────────────────────────────────────────────────────────┐
│                  NAMING QUICK REFERENCE                   │
├───────────────────────────────────────────────────────────┤
│                                                           │
│  PLATFORM VERSIONS                                        │
│  • v1.6 = Current production (what we have)              │
│  • v2.0 = Target production (what we want)               │
│                                                           │
│  UPGRADE PROJECT                                         │
│  • VXPro v1.0 = Specifications (how we get there)        │
│                                                           │
│  REMEMBER                                                │
│  • VXPro v1.0 is NOT a version of the platform          │
│  • VXPro v1.0 is the blueprint to build v2.0            │
│  • We migrate FROM v1.6 TO v2.0 USING VXPro v1.0        │
│                                                           │
└───────────────────────────────────────────────────────────┘
```

---

## 🔍 Search & Replace Guide

If you find incorrect naming in documents, use these replacements:

| Find | Replace With | Context |
|------|--------------|---------|
| "VXPro v2.0" | "VXPro v1.0" | VXPro is v1.0, not v2.0 |
| "v2.0 specs" | "VXPro v1.0 specs" | Specs are VXPro, platform is v2.0 |
| "migrating to VXPro" | "migrating to v2.0 using VXPro v1.0" | Destination is v2.0 |
| "VXPro platform" | "v2.0 platform" | VXPro isn't platform |
| "current VXPro" | "current v1.6 platform" | Running code is v1.6 |
| "VXPro features" | "v2.0 features (per VXPro v1.0)" | Features are in v2.0 |

---

## ✅ Validation Checklist

Before finalizing any document, verify:

- [ ] Platform versions called "v1.6" and "v2.0"
- [ ] Specifications called "VXPro v1.0"
- [ ] Never "VXPro v2.0"
- [ ] Clear distinction: v1.6 (current) → v2.0 (target) via VXPro v1.0 (plan)
- [ ] File names follow convention
- [ ] Directory structure correct
- [ ] Git tags follow convention
- [ ] Code comments use correct terms

---

## 🚨 Claude Code Acknowledgment

**Before any work, Claude Code must confirm:**

```
✅ NAMING CONVENTIONS UNDERSTOOD:

Platform Versions:
- v1.6 = Current production platform
- v2.0 = Target production platform

Upgrade Project:
- VXPro v1.0 = Specifications/blueprint

I will:
- ✅ Use "v1.6" when referring to current platform
- ✅ Use "v2.0" when referring to target platform
- ✅ Use "VXPro v1.0" when referring to specifications
- ❌ NEVER say "VXPro v2.0"
- ❌ NEVER say "migrating to VXPro"
- ❌ NEVER say "VXPro platform"

Migration formula: FROM v1.6 TO v2.0 USING VXPro v1.0

I understand this is non-negotiable.
```

---

**END OF NAMING CONVENTIONS**

**Use this as the official reference for all naming decisions.**