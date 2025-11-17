# IvyLevel Documentation Directory
**Version:** v2.4.0
**Last Updated:** 2025-11-16
**Total Documents:** 176 markdown files

---

## Quick Navigation2

**Start Here:**
- [`README.md`](README.md) - Project overview and getting started
- [`START_HERE.md`](START_HERE.md) - Session orientation for Claude Code
- [`CLAUDE.md`](CLAUDE.md) - Development rules and guardrails
- [`IMPLEMENTATION_TRACKER.md`](IMPLEMENTATION_TRACKER.md) - Current implementation status

**Latest Release:**
- [`RELEASE_NOTES_v2.4.0.md`](#) - v2.4.0 Release Notes (Hybrid Architecture + Cleanup)

---

## Documentation Structure

```
docs/
├── specifications/      # Technical Specifications
├── architecture/        # Architecture Documentation
├── features/           # Feature Documentation
├── bug-reports/        # Bug Tracking & Fixes
├── implementation/     # Implementation Tracking
├── validation-reports/ # Testing & Validation
├── guides/            # User & Developer Guides
├── migration/         # Migration Documentation
├── backend/           # Backend-Specific Docs
├── frontend/          # Frontend-Specific Docs
├── database/          # Database Documentation
├── old_v10_specs/     # v1.0 Historical Specs
└── archive/           # Archived Documentation
```

---

## 📋 Core Specifications (LATEST)

### Platform Specifications

| Document | Version | Date | Description |
|----------|---------|------|-------------|
| [IVYLEVEL_V2.1.3_SPECIFICATION.md](docs/specifications/IVYLEVEL_V2.1.3_SPECIFICATION.md) | v2.1.3 | 2025-11-13 | **LATEST** Platform specification (UX enhancements) |
| [IVYLEVEL_V1.6_SPECIFICATION.md](docs/specifications/IVYLEVEL_V1.6_SPECIFICATION.md) | v1.6 | 2025-11-08 | Production v1.6 specification (reference) |

> **Note:** v2.4.0 specification to be created combining backend + frontend + hybrid architecture

### Backend Specifications

| Document | Version | Date | Description |
|----------|---------|------|-------------|
| [BACKEND_V2.4_CLEAN_SPECIFICATION.md](docs/specifications/BACKEND_V2.4_CLEAN_SPECIFICATION.md) | **v2.4.0** | **2025-11-16** | **✅ CURRENT** Complete backend specification |
| [BACKEND_V2_CLEAN_SPECIFICATION.md](docs/backend/BACKEND_V2_CLEAN_SPECIFICATION.md) | v2.0 | 2025-11-12 | Backend v2.0 (older version) |
| [BACKEND_NEW_V2_GUIDE.md](docs/backend/BACKEND_NEW_V2_GUIDE.md) | v2.0 | 2025-11-12 | Backend setup guide |

### Frontend Specifications

| Document | Version | Date | Description |
|----------|---------|------|-------------|
| [FRONTEND_V2.4_CLEAN_SPECIFICATION.md](docs/specifications/FRONTEND_V2.4_CLEAN_SPECIFICATION.md) | **v2.4.0** | **2025-11-16** | **✅ CURRENT** Complete frontend specification |
| [FRONTEND_ARCHITECTURE_V2.4.md](docs/frontend/FRONTEND_ARCHITECTURE_V2.4.md) | v2.4.0 | 2025-11-16 | Frontend architecture & data flow |
| [FRONTEND_DOCUMENTATION_INDEX.md](docs/frontend/FRONTEND_DOCUMENTATION_INDEX.md) | v2.4.0 | 2025-11-16 | Frontend documentation index |

### Agent Specifications

| Document | Version | Date | Description |
|----------|---------|------|-------------|
| [ASSESSMENT_AGENT_TECHNICAL_SPEC_v1.6.md](docs/specifications/ASSESSMENT_AGENT_TECHNICAL_SPEC_v1.6.md) | v1.6 | 2025-11-08 | Assessment agent technical specification |

> **Note:** Agent specifications are part of platform specs (see above)

### Database Specifications

| Document | Version | Date | Description |
|----------|---------|------|-------------|
| [v1.6_ACTUAL_DATABASE_SCHEMA.md](docs/specifications/v1.6_ACTUAL_DATABASE_SCHEMA.md) | v1.6 | 2025-11-08 | Production database schema |
| [v1.6_PROVEN_FACT_TAXONOMY.md](docs/specifications/v1.6_PROVEN_FACT_TAXONOMY.md) | v1.6 | 2025-11-08 | Fact taxonomy (27 layers) |
| [DATABASE_CLEANUP_REPORT_2025_11_15.md](docs/database/DATABASE_CLEANUP_REPORT_2025_11_15.md) | - | 2025-11-15 | Database cleanup report |
| [DATABASE_FORENSICS_COMPLETE.md](docs/database/DATABASE_FORENSICS_COMPLETE.md) | v1.6 | 2025-11-10 | Database forensics analysis |

---

## 🏗️ Architecture Documentation

### Platform Architecture

| Document | Version | Date | Description |
|----------|---------|------|-------------|
| [HYBRID_INTELLIGENCE_ARCHITECTURE_V2.4.md](docs/architecture/HYBRID_INTELLIGENCE_ARCHITECTURE_V2.4.md) | **v2.4.0** | **2025-11-15** | **✅ CURRENT** Hybrid intelligence architecture |
| [V2_CLEAN_ARCHITECTURE_v2.0.md](docs/architecture/V2_CLEAN_ARCHITECTURE_v2.0.md) | v2.0 | 2025-11-12 | Clean v2.0 architecture |
| [FOUNDATIONAL_ARCHITECTURE_ANALYSIS.md](docs/architecture/FOUNDATIONAL_ARCHITECTURE_ANALYSIS.md) | v1.6 | 2025-11-10 | Foundational architecture analysis |
| [DEVELOPMENT_GUARDRAILS.md](docs/architecture/DEVELOPMENT_GUARDRAILS.md) | v2.4.0 | 2025-11-16 | Development guardrails & best practices |

### Historical Architecture

| Document | Version | Date | Description |
|----------|---------|------|-------------|
| [HYBRID_INTELLIGENCE_ARCHITECTURE_v1.6.md](docs/architecture/HYBRID_INTELLIGENCE_ARCHITECTURE_v1.6.md) | v1.6 | 2025-11-08 | v1.6 hybrid architecture (reference) |

---

## ✨ Feature Documentation

| Feature | Version | Date | Status | Documentation |
|---------|---------|------|--------|---------------|
| **EQ Enhancement** | v2.3.0 | 2025-11-14 | ✅ Complete | [EQ_ENHANCEMENT_V2_3_0_COMPLETE.md](docs/features/EQ_ENHANCEMENT_V2_3_0_COMPLETE.md) |
| **Auto-Reset** | v2.1.0 | 2025-11-12 | ✅ Complete | [AUTO_RESET_MECHANISM_DOCUMENTATION.md](docs/features/AUTO_RESET_MECHANISM_DOCUMENTATION.md) |

### Feature Test Results

| Feature | Test Report | Date |
|---------|------------|------|
| EQ Enhancement | [EQ_ENHANCEMENT_V2_3_0_API_TEST_RESULTS.md](docs/features/EQ_ENHANCEMENT_V2_3_0_API_TEST_RESULTS.md) | 2025-11-14 |
| Auto-Reset | [AUTO_RESET_TEST_ACCOUNTS.md](docs/features/AUTO_RESET_TEST_ACCOUNTS.md) | 2025-11-12 |

---

## 🐛 Bug Reports & Fixes

### Bug Status Summary

**Document:** [BUG_STATUS_SUMMARY.md](docs/bug-reports/BUG_STATUS_SUMMARY.md) (v2.4.0, 2025-11-16)

### Major Bug Fixes (Resolved)

| Bug | Title | Version | Date | Status | Documentation |
|-----|-------|---------|------|--------|---------------|
| **#016** | Hybrid Architecture Fix | v2.4.0 | 2025-11-15 | ✅ Fixed | [BUG_REPORT_016_V2.4.0_HYBRID_ARCHITECTURE_FIX_COMPLETE.md](docs/bug-reports/BUG_REPORT_016_V2.4.0_HYBRID_ARCHITECTURE_FIX_COMPLETE.md) |
| **#015** | Critical UX Issues | v2.1.3 | 2025-11-13 | ✅ Fixed | [BUG_REPORT_015_IMPLEMENTATION_COMPLETE.md](docs/bug-reports/BUG_REPORT_015_IMPLEMENTATION_COMPLETE.md) |
| **#014** | v2.1.2 Implementation Failures | v2.1.2 | 2025-11-13 | ✅ Fixed | [BUG_REPORT_014_RESOLUTION.md](docs/bug-reports/BUG_REPORT_014_RESOLUTION.md) |
| **#013** | Assessment Agent UX Issues | v2.1.3 | 2025-11-13 | ✅ Fixed | [BUG_REPORT_013_CRITICAL_ASSESSMENT_AGENT_UX_ISSUES.md](docs/bug-reports/BUG_REPORT_013_CRITICAL_ASSESSMENT_AGENT_UX_ISSUES.md) |
| **#012** | Welcome Message Hardcoded Question | v2.1.3 | 2025-11-13 | ✅ Fixed | [BUG_REPORT_012_WELCOME_MESSAGE_HARDCODED_QUESTION.md](docs/bug-reports/BUG_REPORT_012_WELCOME_MESSAGE_HARDCODED_QUESTION.md) |
| **#011** | Duplicate Question Echo | v2.1.2 | 2025-11-12 | ✅ Fixed | [BUG_REPORT_011_DUPLICATE_QUESTION_ECHO.md](docs/bug-reports/BUG_REPORT_011_DUPLICATE_QUESTION_ECHO.md) |
| **#009** | TYPE-080 Ignores Collected Facts | v1.6 | 2025-11-10 | ✅ Fixed | [BUG_009_LLM_EXTRACTION_COMPLETE.md](docs/bug-reports/BUG_009_LLM_EXTRACTION_COMPLETE.md) |
| **#007** | Complete Architecture Cleanup | v2.0 | 2025-11-12 | ✅ Fixed | [BUG_REPORT_007_COMPLETE_ARCHITECTURE_CLEANUP.md](docs/bug-reports/BUG_REPORT_007_COMPLETE_ARCHITECTURE_CLEANUP.md) |
| **#006** | Agent Name Initialization | v2.0 | 2025-11-12 | ✅ Fixed | [BUG_006_AGENT_NAME_AUDIT.md](docs/bug-reports/BUG_006_AGENT_NAME_AUDIT.md) |
| **#004** | Assessment Welcome Message | v1.6 | 2025-11-09 | ✅ Fixed | [BUG_004_COMPLETE_PACKAGE_SUMMARY.md](docs/bug-reports/BUG_004_COMPLETE_PACKAGE_SUMMARY.md) |
| **#003** | Anthropic Message Format | v1.0 | 2025-11-08 | ✅ Fixed | [BUG_REPORT_003_FIX_IMPLEMENTATION_COMPLETE.md](docs/bug-reports/BUG_REPORT_003_FIX_IMPLEMENTATION_COMPLETE.md) |
| **#002** | Memory System Database Mismatch | v1.0 | 2025-11-08 | ✅ Fixed | [BUG_REPORT_002_MEMORY_SYSTEM_DATABASE_MISMATCH.md](docs/bug-reports/BUG_REPORT_002_MEMORY_SYSTEM_DATABASE_MISMATCH.md) |
| **#001** | Multiple Import/Validation Issues | v1.0 | 2025-11-08 | ✅ Fixed | Multiple BUG_REPORT_001_*.md files |

### Bug Report Index

**Complete bug report listing:** [docs/bug-reports/](docs/bug-reports/) (76 bug-related documents)

---

## 🚀 Implementation Documentation

### Completed Implementations

| Implementation | Version | Date | Documentation |
|---------------|---------|------|---------------|
| **Hybrid Intelligence** | v1.3 | 2025-11-08 | [HYBRID_INTELLIGENCE_IMPLEMENTATION_COMPLETE.md](docs/implementation/HYBRID_INTELLIGENCE_IMPLEMENTATION_COMPLETE.md) |
| **GamePlan Agent** | v1.5 | 2025-11-09 | [GAMEPLAN_AGENT_COMPLETE.md](docs/implementation/GAMEPLAN_AGENT_COMPLETE.md) |
| **Platform v1.2** | v1.2 | 2025-11-08 | [IVYLEVEL_V1.2_IMPLEMENTATION_COMPLETE.md](docs/implementation/IVYLEVEL_V1.2_IMPLEMENTATION_COMPLETE.md) |
| **Intelligence Integration** | v1.3 | 2025-11-08 | [INTELLIGENCE_INTEGRATION_V1_3_COMPLETE.md](docs/implementation/INTELLIGENCE_INTEGRATION_V1_3_COMPLETE.md) |

### Implementation Status Reports

| Report | Date | Documentation |
|--------|------|---------------|
| Complete Implementation Summary | 2025-11-09 | [COMPLETE_IMPLEMENTATION_SUMMARY.md](docs/implementation/COMPLETE_IMPLEMENTATION_SUMMARY.md) |
| Full Implementation Status | 2025-11-09 | [FULL_IMPLEMENTATION_STATUS_REPORT.md](docs/implementation/FULL_IMPLEMENTATION_STATUS_REPORT.md) |
| Implementation Audit | 2025-11-09 | [IMPLEMENTATION_AUDIT.md](docs/implementation/IMPLEMENTATION_AUDIT.md) |

**Complete implementation docs:** [docs/implementation/](docs/implementation/) (28 implementation documents)

---

## ✅ Validation & Testing

### Daily Validation Reports

| Day(s) | Date | Report |
|-------|------|--------|
| Day 1 | 2025-11-08 | [DAY_1_VALIDATION_SUMMARY.md](docs/validation-reports/DAY_1_VALIDATION_SUMMARY.md) |
| Day 2-18 | 2025-11-08 to 11-10 | [DAY_2_VALIDATION_REPORT.md](docs/validation-reports/DAY_2_VALIDATION_REPORT.md) ... [DAY_18_VALIDATION_REPORT.md](docs/validation-reports/DAY_18_VALIDATION_REPORT.md) |
| Days 19-21 | 2025-11-10 | [DAYS_19-21_VALIDATION_REPORT.md](docs/validation-reports/DAYS_19-21_VALIDATION_REPORT.md) |
| Days 22-27 | 2025-11-11 | [DAYS_22-27_VALIDATION_REPORT.md](docs/validation-reports/DAYS_22-27_VALIDATION_REPORT.md) |
| Days 28-30 | 2025-11-11 | [DAYS_28-30_VALIDATION_REPORT.md](docs/validation-reports/DAYS_28-30_VALIDATION_REPORT.md) |
| Days 31-33 | 2025-11-12 | [DAYS_31-33_VALIDATION_REPORT.md](docs/validation-reports/DAYS_31-33_VALIDATION_REPORT.md) |
| Days 34-39 | 2025-11-12 | [DAYS_34-39_VALIDATION_REPORT.md](docs/validation-reports/DAYS_34-39_VALIDATION_REPORT.md) |
| Days 40-45 | 2025-11-13 | [DAYS_40-45_VALIDATION_REPORT.md](docs/validation-reports/DAYS_40-45_VALIDATION_REPORT.md) |

### Milestone Validation Reports

| Milestone | Date | Report |
|-----------|------|--------|
| v1.0 System Ready | 2025-11-08 | [SYSTEM_READY_V1_0.md](docs/validation-reports/SYSTEM_READY_V1_0.md) |
| v1.1 Implementation Complete | 2025-11-08 | [V1_1_IMPLEMENTATION_COMPLETE.md](docs/validation-reports/V1_1_IMPLEMENTATION_COMPLETE.md) |
| Setup Complete | 2025-11-08 | [SETUP_COMPLETE.md](docs/validation-reports/SETUP_COMPLETE.md) |
| Integration Complete | 2025-11-08 | [INTEGRATION_COMPLETE.md](docs/validation-reports/INTEGRATION_COMPLETE.md) |
| Specialist Agents Complete | 2025-11-10 | [SPECIALIST_AGENTS_COMPLETION_REPORT.md](docs/validation-reports/SPECIALIST_AGENTS_COMPLETION_REPORT.md) |

**Complete validation reports:** [docs/validation-reports/](docs/validation-reports/) (41 validation documents)

---

## 📚 Guides

### User Guides

| Guide | Version | Date | Documentation |
|-------|---------|------|---------------|
| **Student Onboarding** | v2.4.0 | 2025-11-16 | [STUDENT_ONBOARDING_GUIDE.md](docs/guides/STUDENT_ONBOARDING_GUIDE.md) |
| **Quick Start** | v2.4.0 | 2025-11-16 | [QUICK_START.md](docs/guides/QUICK_START.md) |
| **Quick Start Next Steps** | v2.4.0 | 2025-11-16 | [QUICK_START_NEXT_STEPS.md](docs/guides/QUICK_START_NEXT_STEPS.md) |

### Developer Guides

| Guide | Version | Date | Documentation |
|-------|---------|------|---------------|
| **Testing Guide** | v2.4.0 | 2025-11-16 | [TESTING_GUIDE.md](docs/guides/TESTING_GUIDE.md) |
| **Trace Integration** | v2.4.0 | 2025-11-16 | [TRACE_INTEGRATION_GUIDE.md](docs/guides/TRACE_INTEGRATION_GUIDE.md) |
| **Agent Flow Detailed** | v2.4.0 | 2025-11-16 | [AGENT_FLOW_DETAILED.md](docs/guides/AGENT_FLOW_DETAILED.md) |
| **V1.0 Component Copy** | v1.0 | 2025-11-08 | [V10_COMPONENT_COPY_GUIDE.md](docs/guides/V10_COMPONENT_COPY_GUIDE.md) |

---

## 🔄 Migration Documentation (v1.6 → v2.0)

| Document | Purpose | Documentation |
|----------|---------|---------------|
| **Master Execution Guide** | Complete migration workflow | [MASTER_EXECUTION_GUIDE_NO_TIMELINES.md](docs/migration/MASTER_EXECUTION_GUIDE_NO_TIMELINES.md) |
| **Enhanced Master Prompt** | Migration specifications | [ENHANCED_MASTER_PROMPT_v2.0_MIGRATION.md](docs/migration/ENHANCED_MASTER_PROMPT_v2.0_MIGRATION.md) |
| **Critical Rules** | File & doc management | [CRITICAL_RULES_File_and_Doc_Management.md](docs/migration/CRITICAL_RULES_File_and_Doc_Management.md) |
| **Official Naming** | v1.6, v2.0, VXPro v1.0 naming | [OFFICIAL_NAMING_CONVENTIONS.md](docs/migration/OFFICIAL_NAMING_CONVENTIONS.md) |
| **Deliverable 1** | v1.6 Forensic Analysis | [DELIVERABLE_1_v1.6_Proven_Platform_Forensic_Analysis.md](docs/migration/DELIVERABLE_1_v1.6_Proven_Platform_Forensic_Analysis.md) |
| **Deliverable 2** | v1.6 ↔ v2.0 Gap Analysis | [DELIVERABLE_2_COMP_GAP_ANALYSIS_v1.6_v2.0.md](docs/migration/DELIVERABLE_2_COMP_GAP_ANALYSIS_v1.6_v2.0.md) |

**Complete migration docs:** [docs/migration/](docs/migration/) (13 migration documents)

---

## 📦 Archive

### Old v1.0 Specifications

**Location:** [docs/old_v10_specs/](docs/old_v10_specs/)

| Document | Description |
|----------|-------------|
| [MASTER_PROD_TECH_SPEC.md](docs/old_v10_specs/MASTER_PROD_TECH_SPEC.md) | v1.0 production technical specification |
| [PROD_DB_ARCH.md](docs/old_v10_specs/PROD_DB_ARCH.md) | v1.0 production database architecture |

### Archived Specifications

**Location:** [docs/specifications/](docs/specifications/)

- `IVYLEVEL_V1.0_SPECIFICATION.md` through `IVYLEVEL_V1.6_SPECIFICATION.md` (historical versions)
- `INTELLIGENCE_INTEGRATION_V1_3.md` (integrated into v2.x specs)
- `v1.6_to_v2.0_MIGRATION_MAP.md` (see migration docs)

---

## 📊 Documentation Statistics

### By Category

| Category | Active Docs | Description |
|----------|------------|-------------|
| **Specifications** | 17 | Platform, backend, frontend, database, agents |
| **Architecture** | 9 | Platform, backend, frontend, hybrid intelligence |
| **Features** | 4 | EQ enhancement, auto-reset |
| **Bug Reports** | 76 | All bugs tracked and resolved |
| **Implementation** | 28 | Implementation tracking and summaries |
| **Validation** | 41 | Daily and milestone validation reports |
| **Guides** | 7 | User and developer guides |
| **Migration** | 13 | v1.6 → v2.0 migration documentation |
| **Archive** | 2 | Old v1.0 specifications |
| **Backend** | 2 | Backend-specific documentation |
| **Frontend** | 4 | Frontend-specific documentation |
| **Database** | 2 | Database cleanup and forensics |

**Total:** 176 markdown documents

### Version Coverage

- **v1.0 - v1.6:** Historical specifications (archived)
- **v2.0:** Clean architecture reconstruction
- **v2.1.x:** UX enhancements (v2.1.2, v2.1.3)
- **v2.3.0:** EQ enhancement feature
- **v2.4.0:** Hybrid architecture fix + frontend/backend cleanup (CURRENT)

---

## 🔍 Finding Documentation

### By Topic

**Getting Started:**
- Start with [`README.md`](README.md) for project overview
- Follow [`QUICK_START.md`](docs/guides/QUICK_START.md) for setup
- Review [`STUDENT_ONBOARDING_GUIDE.md`](docs/guides/STUDENT_ONBOARDING_GUIDE.md) for user flow

**Understanding the Architecture:**
- [HYBRID_INTELLIGENCE_ARCHITECTURE_V2.4.md](docs/architecture/HYBRID_INTELLIGENCE_ARCHITECTURE_V2.4.md) - Complete hybrid architecture
- [FRONTEND_ARCHITECTURE_V2.4.md](docs/frontend/FRONTEND_ARCHITECTURE_V2.4.md) - Frontend architecture & data flow
- [BACKEND_V2.4_CLEAN_SPECIFICATION.md](docs/specifications/BACKEND_V2.4_CLEAN_SPECIFICATION.md) - Backend architecture

**Current Specifications:**
- Platform: [IVYLEVEL_V2.1.3_SPECIFICATION.md](docs/specifications/IVYLEVEL_V2.1.3_SPECIFICATION.md) (will be updated to v2.4.0)
- Backend: [BACKEND_V2.4_CLEAN_SPECIFICATION.md](docs/specifications/BACKEND_V2.4_CLEAN_SPECIFICATION.md)
- Frontend: [FRONTEND_V2.4_CLEAN_SPECIFICATION.md](docs/specifications/FRONTEND_V2.4_CLEAN_SPECIFICATION.md)
- Database: [v1.6_ACTUAL_DATABASE_SCHEMA.md](docs/specifications/v1.6_ACTUAL_DATABASE_SCHEMA.md)

**Development:**
- Rules: [`CLAUDE.md`](CLAUDE.md) - Development rules and guardrails
- Testing: [TESTING_GUIDE.md](docs/guides/TESTING_GUIDE.md)
- Backend Setup: [BACKEND_NEW_V2_GUIDE.md](docs/backend/BACKEND_NEW_V2_GUIDE.md)

**Bug Tracking:**
- Status: [BUG_STATUS_SUMMARY.md](docs/bug-reports/BUG_STATUS_SUMMARY.md)
- Latest Fix: [BUG_REPORT_016_V2.4.0_HYBRID_ARCHITECTURE_FIX_COMPLETE.md](docs/bug-reports/BUG_REPORT_016_V2.4.0_HYBRID_ARCHITECTURE_FIX_COMPLETE.md)

**Migration (v1.6 → v2.0):**
- Master Guide: [MASTER_EXECUTION_GUIDE_NO_TIMELINES.md](docs/migration/MASTER_EXECUTION_GUIDE_NO_TIMELINES.md)
- Gap Analysis: [DELIVERABLE_2_COMP_GAP_ANALYSIS_v1.6_v2.0.md](docs/migration/DELIVERABLE_2_COMP_GAP_ANALYSIS_v1.6_v2.0.md)

---

## 🆕 Recent Updates (v2.4.0 - 2025-11-16)

### New Documentation

1. **Backend Clean Specification** - [BACKEND_V2.4_CLEAN_SPECIFICATION.md](docs/specifications/BACKEND_V2.4_CLEAN_SPECIFICATION.md)
   - Complete backend file system structure
   - Module documentation with line counts
   - API endpoints and database schema
   - Clean architecture compliance

2. **Frontend Clean Specification** - [FRONTEND_V2.4_CLEAN_SPECIFICATION.md](docs/specifications/FRONTEND_V2.4_CLEAN_SPECIFICATION.md)
   - Complete frontend file system (71 files, 31 directories)
   - Component architecture (50 components)
   - API integration and data flow
   - Zero hardcoding compliance

3. **Frontend Architecture** - [FRONTEND_ARCHITECTURE_V2.4.md](docs/frontend/FRONTEND_ARCHITECTURE_V2.4.md)
   - Component hierarchy (5 layers)
   - Complete data flow patterns
   - Hybrid backend integration
   - State management architecture

4. **Hybrid Architecture Fix** - [BUG_REPORT_016_V2.4.0_HYBRID_ARCHITECTURE_FIX_COMPLETE.md](docs/bug-reports/BUG_REPORT_016_V2.4.0_HYBRID_ARCHITECTURE_FIX_COMPLETE.md)
   - Fixed standalone registry issue
   - Restored Database + Python + LLM + EQ flow
   - Intelligence metadata now loaded from database

### Cleanup Activities

- **Backend Cleanup:** Archived wrong implementation files to `backend-archive-20251115_233000/`
- **Frontend Cleanup:** Archived 4 backup files to `archive/frontend-archive-20251116_000000/`
- **Documentation Cleanup:** This index created to organize 176 documents

---

## 📝 Documentation Best Practices

### For Contributors

1. **Naming Convention:**
   - Format: `{CATEGORY}_{VERSION}_{DESCRIPTION}_{YYYYMMDD}.md`
   - Example: `FEATURE_NEW_AGENT_v2.5.0_20251117.md`

2. **Location:**
   - Specifications → `docs/specifications/{platform|backend|frontend|database|agents}/`
   - Architecture → `docs/architecture/{platform|backend|frontend|hybrid-intelligence}/`
   - Features → `docs/features/`
   - Bug Reports → `docs/bug-reports/resolved/` (when fixed)
   - Guides → `docs/guides/{user|developer}/`

3. **Version Tracking:**
   - Always include version number in filename
   - Add date in YYYYMMDD format
   - Update this DOCS_DIRECTORY.md when adding new docs

4. **Archiving:**
   - Move old versions to `docs/archive/`
   - Keep only LATEST version in main folders
   - Maintain historical versions for reference

---

## 🔗 External Resources

**GitHub Repository:** (TBD)
**Production URL:** (TBD)
**API Documentation:** See [BACKEND_V2.4_CLEAN_SPECIFICATION.md](docs/specifications/BACKEND_V2.4_CLEAN_SPECIFICATION.md)
**Database Schema:** See [v1.6_ACTUAL_DATABASE_SCHEMA.md](docs/specifications/v1.6_ACTUAL_DATABASE_SCHEMA.md)

---

## 📞 Support

**For Questions:**
- Review [`START_HERE.md`](START_HERE.md) for session orientation
- Check [`CLAUDE.md`](CLAUDE.md) for development rules
- Search this directory for relevant documentation

**For Bugs:**
- Check [BUG_STATUS_SUMMARY.md](docs/bug-reports/BUG_STATUS_SUMMARY.md)
- Create new bug report in `docs/bug-reports/`
- Follow format: `BUG_REPORT_{number}_{description}.md`

**For Features:**
- Document in `docs/features/FEATURE_{name}_v{version}_{date}.md`
- Include implementation details and test results

---

**Last Updated:** 2025-11-16
**Maintained By:** IvyLevel Development Team
**Document Version:** 1.0

---

**END OF DOCS_DIRECTORY.md**
