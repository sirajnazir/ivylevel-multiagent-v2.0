# BUG REPORT #015 - SOURCE FILES REFERENCE
# Complete Source Code for Team Analysis

**Document ID:** BUG_REPORT_015_SOURCE_FILES
**Date:** 2025-11-15
**Purpose:** Complete source code reference for team review

---

## 📋 Table of Contents

1. [Backend Source Files](#backend-source-files)
2. [Frontend Source Files](#frontend-source-files)
3. [Key Code Sections](#key-code-sections)

---

## 🔧 Backend Source Files

### File 1: AssessmentAgentV2 (Modified)

**Path:** `/backend/agents/assessment_agent_v2.py`

**Lines Modified:** 338-420 (added handle_query override)

See file for complete implementation.

---

### File 2: IntelligenceTracer (NEW)

**Path:** `/backend/intelligence/intelligence_tracer.py`

See file for complete implementation.

---

### File 3: Intelligence __init__ (Modified)

**Path:** `/backend/intelligence/__init__.py`

See file for exports.

---

## 🎨 Frontend Source Files

### File 4: Assessment Page (Modified)

**Path:** `/frontend/app/assessment/page.tsx`

**Lines Modified:**
- Line 40: Added debugTraces state
- Lines 100-104: Initialize debug traces from welcome
- Lines 116-125: Add user message before API call
- Lines 153-157: Accumulate debug traces
- Lines 306-332: Debug trace viewer UI

See file for complete implementation.

---

## 🔑 Key Code Sections

### Section 1: handle_query() Override

Location: `/backend/agents/assessment_agent_v2.py:338-420`

Purpose: Add citations and debug traces to all responses

---

### Section 2: IntelligenceTracer Class

Location: `/backend/intelligence/intelligence_tracer.py:66-318`

Purpose: Comprehensive debug tracing system

---

### Section 3: handleSendMessage Fix

Location: `/frontend/app/assessment/page.tsx:111-175`

Purpose: Display user messages in chat

---

### Section 4: Debug Trace Viewer UI

Location: `/frontend/app/assessment/page.tsx:306-332`

Purpose: Display longitudinal trace log

---

**END OF SOURCE FILES REFERENCE**

For complete source code, see the actual files in the repository.
