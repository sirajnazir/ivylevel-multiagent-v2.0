# Documentation Reorganization Plan v2.4.0
**Date:** 2025-11-16
**Status:** Ready to Execute

---

## Reorganization Strategy

### 1. New Folder Structure

```
docs/
├── specifications/          # Technical specifications
│   ├── platform/           # Platform-wide specs (LATEST versions only)
│   ├── backend/            # Backend specs
│   ├── frontend/           # Frontend specs
│   ├── database/           # Database schemas
│   └── agents/             # Agent-specific specs
│
├── architecture/           # Architecture documentation
│   ├── platform/           # Overall platform architecture
│   ├── backend/            # Backend architecture
│   ├── frontend/           # Frontend architecture
│   └── hybrid-intelligence/# Hybrid intelligence architecture
│
├── features/              # Feature documentation
│   └── [Feature docs with version + timestamp]
│
├── bug-reports/           # Bug tracking
│   ├── resolved/          # Fixed bugs (with version + date)
│   └── active/            # Active bugs
│
├── implementation/        # Implementation tracking
│   ├── completed/         # Completed implementations
│   └── in-progress/       # Active implementations
│
├── validation-reports/    # Test and validation reports
│   └── [Daily/milestone reports with dates]
│
├── guides/               # User and developer guides
│   ├── user/            # User guides
│   └── developer/       # Developer guides
│
├── migration/           # Migration documentation
│   └── [v1.6 → v2.0 migration docs]
│
└── archive/            # Historical documentation
    ├── v1.0-specs/     # Old v1.0 specifications
    └── old-reports/    # Old validation reports
```

---

## 2. File Naming Convention

**Format:** `{CATEGORY}_{VERSION}_{DESCRIPTION}_{YYYYMMDD}.md`

**Examples:**
- `PLATFORM_SPEC_v2.4.0_20251116.md`
- `BACKEND_ARCHITECTURE_v2.4.0_20251116.md`
- `BUG_REPORT_016_v2.4.0_FIXED_20251115.md`
- `FEATURE_EQ_ENHANCEMENT_v2.3.0_20251114.md`

---

## 3. File Migration Mapping

### Specifications (Keep LATEST versions only)

**Platform Specifications:**
```
CURRENT: docs/specifications/IVYLEVEL_V2.1.3_SPECIFICATION.md
NEW:     docs/specifications/platform/PLATFORM_SPEC_v2.4.0_20251116.md
ACTION:  Update to v2.4.0, rename

ARCHIVE: docs/specifications/IVYLEVEL_V1.{0-6}_SPECIFICATION.md
NEW:     docs/archive/v1.0-specs/
ACTION:  Move old versions to archive
```

**Backend Specifications:**
```
CURRENT: docs/specifications/BACKEND_V2.4_CLEAN_SPECIFICATION.md (JUST CREATED)
NEW:     docs/specifications/backend/BACKEND_SPEC_v2.4.0_20251116.md
ACTION:  Rename, keep in backend/

CURRENT: docs/backend/BACKEND_V2_CLEAN_SPECIFICATION.md
ACTION:  Duplicate, archive older one

CURRENT: docs/backend/BACKEND_NEW_V2_GUIDE.md
NEW:     docs/guides/developer/BACKEND_SETUP_GUIDE_v2.4.0_20251116.md
ACTION:  Move to guides, rename
```

**Frontend Specifications:**
```
CURRENT: docs/specifications/FRONTEND_V2.4_CLEAN_SPECIFICATION.md (JUST CREATED)
NEW:     docs/specifications/frontend/FRONTEND_SPEC_v2.4.0_20251116.md
ACTION:  Rename, keep in frontend/

CURRENT: docs/frontend/FRONTEND_*.md (4 files)
ACTION:  Consolidate or archive
```

**Agent Specifications:**
```
CURRENT: docs/specifications/ASSESSMENT_AGENT_TECHNICAL_SPEC_v1.6.md
NEW:     docs/specifications/agents/ASSESSMENT_AGENT_SPEC_v2.4.0_20251116.md
ACTION:  Update to v2.4.0, move to agents/
```

**Database Specifications:**
```
CURRENT: docs/specifications/v1.6_ACTUAL_DATABASE_SCHEMA.md
NEW:     docs/specifications/database/DATABASE_SCHEMA_v2.4.0_20251116.md
ACTION:  Update to v2.4.0, move to database/

CURRENT: docs/specifications/v1.6_PROVEN_FACT_TAXONOMY.md
NEW:     docs/specifications/database/FACT_TAXONOMY_v2.4.0_20251116.md
ACTION:  Update, move to database/
```

---

### Architecture Documentation

**Platform Architecture:**
```
CURRENT: docs/architecture/V2_CLEAN_ARCHITECTURE_v2.0.md
NEW:     docs/architecture/platform/PLATFORM_ARCHITECTURE_v2.4.0_20251116.md
ACTION:  Update to v2.4.0, rename

CURRENT: docs/architecture/FOUNDATIONAL_ARCHITECTURE_ANALYSIS.md
NEW:     docs/architecture/platform/FOUNDATIONAL_ANALYSIS_v1.6_20251110.md
ACTION:  Add version, move to platform/
```

**Backend Architecture:**
```
(No specific backend architecture docs yet - will create)
NEW:     docs/architecture/backend/BACKEND_ARCHITECTURE_v2.4.0_20251116.md
ACTION:  Create new doc summarizing backend architecture
```

**Frontend Architecture:**
```
CURRENT: docs/architecture/FRONTEND_ARCHITECTURE_V2.4.md (JUST CREATED)
NEW:     docs/architecture/frontend/FRONTEND_ARCHITECTURE_v2.4.0_20251116.md
ACTION:  Move to frontend/, rename

CURRENT: docs/frontend/FRONTEND_ARCHITECTURE_V2.4.md (duplicate?)
ACTION:  Check if duplicate, remove if so
```

**Hybrid Intelligence:**
```
CURRENT: docs/architecture/HYBRID_INTELLIGENCE_ARCHITECTURE_V2.4.md
NEW:     docs/architecture/hybrid-intelligence/HYBRID_INTEL_ARCH_v2.4.0_20251115.md
ACTION:  Move to hybrid-intelligence/, rename

CURRENT: docs/architecture/HYBRID_INTELLIGENCE_ARCHITECTURE_v1.6.md
NEW:     docs/archive/v1.0-specs/HYBRID_INTEL_ARCH_v1.6_ARCHIVED.md
ACTION:  Archive old version
```

**Development Guides:**
```
CURRENT: docs/architecture/DEVELOPMENT_GUARDRAILS.md
NEW:     docs/guides/developer/DEVELOPMENT_GUARDRAILS_v2.4.0_20251116.md
ACTION:  Move to guides, add version
```

---

### Features

**EQ Enhancement:**
```
CURRENT: docs/features/EQ_ENHANCEMENT_V2_3_0_COMPLETE.md
NEW:     docs/features/FEATURE_EQ_ENHANCEMENT_v2.3.0_20251114.md
ACTION:  Rename with standard format

CURRENT: docs/features/EQ_ENHANCEMENT_V2_3_0_API_TEST_RESULTS.md
NEW:     docs/validation-reports/EQ_ENHANCEMENT_TESTS_v2.3.0_20251114.md
ACTION:  Move to validation-reports
```

**Auto-Reset:**
```
CURRENT: docs/features/AUTO_RESET_MECHANISM_DOCUMENTATION.md
NEW:     docs/features/FEATURE_AUTO_RESET_v2.1.0_20251112.md
ACTION:  Rename, add version

CURRENT: docs/features/AUTO_RESET_TEST_ACCOUNTS.md
NEW:     docs/guides/developer/AUTO_RESET_GUIDE_v2.1.0_20251112.md
ACTION:  Move to guides
```

---

### Bug Reports

**Resolved Bugs:**
```
CURRENT: docs/bug-reports/BUG_REPORT_016_V2.4.0_HYBRID_ARCHITECTURE_FIX_COMPLETE.md
NEW:     docs/bug-reports/resolved/BUG_016_HYBRID_ARCH_FIX_v2.4.0_20251115.md
ACTION:  Move to resolved/, rename

CURRENT: docs/bug-reports/BUG_REPORT_015_*.md (7 files)
NEW:     docs/bug-reports/resolved/BUG_015_UX_ISSUES_v2.1.3_20251113.md
ACTION:  Consolidate into single file, move to resolved/

CURRENT: docs/bug-reports/BUG_REPORT_001-014_*.md
ACTION:  Move all COMPLETE/FIXED bugs to resolved/ with proper naming
```

**Active Bugs:**
```
(None currently - all resolved)
```

**Bug Status:**
```
CURRENT: docs/bug-reports/BUG_STATUS_SUMMARY.md
NEW:     docs/bug-reports/BUG_STATUS_SUMMARY_v2.4.0_20251116.md
ACTION:  Keep in bug-reports/ root, add version
```

---

### Implementation Tracking

**Completed Implementations:**
```
CURRENT: docs/implementation/IVYLEVEL_V1.2_IMPLEMENTATION_COMPLETE.md
NEW:     docs/implementation/completed/PLATFORM_IMPL_v1.2_COMPLETE_20251108.md
ACTION:  Move to completed/, rename

CURRENT: docs/implementation/GAMEPLAN_AGENT_COMPLETE.md
NEW:     docs/implementation/completed/GAMEPLAN_AGENT_IMPL_v1.5_COMPLETE_20251109.md
ACTION:  Move to completed/, rename

(Similar for all *_COMPLETE.md files)
```

**In-Progress:**
```
(None currently - all completed)
```

---

### Validation Reports

**Daily Reports:**
```
CURRENT: docs/validation-reports/DAY_*_VALIDATION_REPORT.md (18 files)
NEW:     docs/validation-reports/VALIDATION_DAY_{01-18}_2025110{8-10}.md
ACTION:  Rename with actual dates (need to extract from content)

CURRENT: docs/validation-reports/DAYS_*_VALIDATION_REPORT.md (6 multi-day reports)
NEW:     docs/validation-reports/VALIDATION_DAYS_{19-21}_{22-27}_etc_20251110-12.md
ACTION:  Rename with date ranges
```

**Milestone Reports:**
```
CURRENT: docs/validation-reports/SYSTEM_READY_V1_0.md
NEW:     docs/validation-reports/MILESTONE_v1.0_READY_20251108.md
ACTION:  Rename

CURRENT: docs/validation-reports/V1_1_IMPLEMENTATION_COMPLETE.md
NEW:     docs/validation-reports/MILESTONE_v1.1_COMPLETE_20251108.md
ACTION:  Rename
```

---

### Guides

**User Guides:**
```
CURRENT: docs/guides/STUDENT_ONBOARDING_GUIDE.md
NEW:     docs/guides/user/STUDENT_ONBOARDING_v2.4.0_20251116.md
ACTION:  Move to user/, add version

CURRENT: docs/guides/QUICK_START.md
NEW:     docs/guides/user/QUICK_START_v2.4.0_20251116.md
ACTION:  Move to user/, add version
```

**Developer Guides:**
```
CURRENT: docs/guides/TESTING_GUIDE.md
NEW:     docs/guides/developer/TESTING_GUIDE_v2.4.0_20251116.md
ACTION:  Move to developer/, add version

CURRENT: docs/guides/TRACE_INTEGRATION_GUIDE.md
NEW:     docs/guides/developer/TRACE_INTEGRATION_v2.4.0_20251116.md
ACTION:  Move to developer/, add version

CURRENT: docs/guides/AGENT_FLOW_DETAILED.md
NEW:     docs/guides/developer/AGENT_FLOW_DETAILED_v2.4.0_20251116.md
ACTION:  Move to developer/, add version
```

---

### Migration Documentation

**Keep All Migration Docs:**
```
CURRENT: docs/migration/* (all files)
NEW:     docs/migration/* (keep as-is, add versions where missing)
ACTION:  Minimal changes - this folder is already well-organized
```

---

### Database Documentation

```
CURRENT: docs/database/DATABASE_CLEANUP_REPORT_2025_11_15.md
NEW:     docs/database/DATABASE_CLEANUP_REPORT_20251115.md
ACTION:  Rename with proper date format

CURRENT: docs/database/DATABASE_FORENSICS_COMPLETE.md
NEW:     docs/database/DATABASE_FORENSICS_v1.6_20251110.md
ACTION:  Add version
```

---

### Archive

**Old Specifications:**
```
MOVE TO: docs/archive/v1.0-specs/
- IVYLEVEL_V1.0_SPECIFICATION.md
- IVYLEVEL_V1.1_SPECIFICATION.md
- IVYLEVEL_V1.2_SPECIFICATION.md
- IVYLEVEL_V1.3_SPECIFICATION.md
- IVYLEVEL_V1.4_SPECIFICATION.md
- IVYLEVEL_V1.5_SPECIFICATION.md
- IVYLEVEL_V1.6_SPECIFICATION.md (keep as reference)
- HYBRID_INTELLIGENCE_ARCHITECTURE_v1.6.md
- old_v10_specs/* (all files)
```

**Old Reports:**
```
MOVE TO: docs/archive/old-reports/
- Duplicate or superseded validation reports
- Old bug analysis reports that are no longer relevant
```

---

## 4. Project Root Master Documents

**Keep in Project Root:**
1. `CLAUDE.md` - Development rules (current)
2. `README.md` - Project overview (current)
3. `START_HERE.md` - Session orientation (current)
4. `IMPLEMENTATION_TRACKER.md` - Current work tracker (current)
5. `RELEASE_NOTES_V2.1.3.md` - Latest release notes (rename to v2.4.0)
6. **NEW:** `DOCS_DIRECTORY.md` - Documentation index and guide

**Update:**
- `RELEASE_NOTES_V2.1.3.md` → `RELEASE_NOTES_v2.4.0_20251116.md`
- Create new `DOCS_DIRECTORY.md`

---

## 5. Execution Steps

1. **Create new folder structure** ✅
2. **Copy files to new locations with new names**
3. **Verify all files copied correctly**
4. **Remove old docs/ folder**
5. **Rename docs-reorganized/ → docs/**
6. **Create DOCS_DIRECTORY.md**
7. **Update IMPLEMENTATION_TRACKER.md**
8. **Create RELEASE_NOTES_v2.4.0_20251116.md**
9. **Verify project root clean (only 6 .md files)**

---

## 6. Expected Final State

**Project Root (6 files):**
```
/
├── CLAUDE.md
├── README.md
├── START_HERE.md
├── IMPLEMENTATION_TRACKER.md
├── RELEASE_NOTES_v2.4.0_20251116.md
└── DOCS_DIRECTORY.md
```

**Docs Folder (Clean, Organized, Versioned):**
```
docs/
├── specifications/      # 15-20 latest specs with v2.4.0
├── architecture/        # 8-10 architecture docs
├── features/           # 3-4 feature docs
├── bug-reports/        # Status + resolved bugs
├── implementation/     # Completed implementations
├── validation-reports/ # ~30 validation reports
├── guides/            # 12-15 guides
├── migration/         # ~10 migration docs
├── database/          # 2-3 database docs
└── archive/           # ~20 old docs
```

**Total Files:**
- Current: ~176 markdown files
- After cleanup: ~120 active files (56 archived)

---

**END OF REORGANIZATION PLAN**
