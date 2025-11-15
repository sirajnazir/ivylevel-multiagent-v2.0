# Bug Analysis: Phase Progression Stuck at Layer 7

**Date:** 2025-11-11
**Status:** 🟡 PARTIALLY FIXED

## Issue Summary

After fixing fact extraction bugs, facts are now being collected correctly, but phase progression stops at **Phase 1, Layer 7** and won't advance to Phase 2.

## Root Causes Found

### 🔴 Bug #1: Fact Kind Mismatch in Phase Requirements (FIXED)

**Problem:**
`PHASE_REQUIRED_FACTS` dictionary used old namespaced fact kinds that don't exist in database.

**Examples:**
```python
# BEFORE (wrong - doesn't exist in database)
"academic.grade_level"
"test.sat_total"
"academic.gpa_unweighted"

# AFTER (correct - matches database)
"profile_grade_level"
"sat_total_score"
"gpa_unweighted"
```

**Files Modified:**
- `backend/agents/assessment_agent.py` lines 45-71

**Fix Applied:**
Updated all fact kind references to match `fact_kinds` table in database.

---

### 🟡 Bug #2: Insufficient Fact Extraction (ONGOING)

**Problem:**
Out of 25 messages with rich information, only **5 facts** were extracted.

**Example:**
- Message: "CS, math, data science" → extracted 1 fact: `interests_academic_subject`
- Message: "Satori educational game" → extracted 1 fact: `activities_project`
- Message: "3 APs" → extracted 0 facts ❌
- Message: "Mountain House High School" → extracted 0 facts ❌
- Message: "empowering young girls in tech" → extracted 0 facts ❌
- Message: "need financial aid" → extracted 0 facts ❌

**Root Cause:**
1. Regex patterns are too limited (only match very specific formats)
2. LLM extraction is not aggressive enough
3. Many valuable facts don't map to existing fact kinds in database

**Impact:**
- Need **25 facts** to advance to Phase 2
- Currently extracting ~5 facts from 25 messages
- Would need **125 messages** to get 25 facts at current rate
- Conversation becomes tediously long

---

## Phase Progression Requirements

### Current System

```python
PHASE_MIN_FACTS = {
    1: 25,   # Need 25 facts to advance to Phase 2
    2: 45,   # Need 45 facts to advance to Phase 3
    3: 65,   # Need 65 facts to advance to Phase 4
    4: 85    # Need 85 facts to complete
}

PHASE_LAYER_RANGES = {
    1: (1, 7),    # Phase 1: Layers 1-7
    2: (8, 14),   # Phase 2: Layers 8-14
    3: (15, 21),  # Phase 3: Layers 15-21
    4: (22, 27)   # Phase 4: Layers 22-27
}
```

### Why Stuck at Layer 7

1. **Layer advances** automatically with each message until max layer (7 for Phase 1)
2. **Phase advancement** requires:
   - Being at max layer for current phase (✅ at Layer 7)
   - Having minimum fact count (❌ need 25, have 5)
   - Having required critical facts (✅ have `sat_total_score`)

3. Once at Layer 7, can't go to Layer 8 without advancing phase
4. Can't advance phase without 25 facts
5. Stuck in loop at Layer 7

---

## Testing Results

### Test Scenario
25 messages with comprehensive information:
- Grade level
- GPA
- SAT score
- Interests (CS, math, data science)
- Activities (game development)
- Project (Satori)
- Impact (100 users)
- AP courses
- School name
- Goals (Ivy+)
- Financial situation
- And more...

### Results

```
Facts collected: 5/25 needed
Facts extracted:
  - profile_grade_level
  - gpa_unweighted
  - sat_total_score
  - interests_academic_subject
  - activities_project

Phase: 1
Layer: 7 (stuck - can't advance)
```

---

## Solutions Proposed

### Option 1: Improve Fact Extraction (Recommended)

**Expand LLM extraction capabilities:**

```python
# Current LLM prompt is too restrictive
# Add more fact kinds to extraction prompt
# Make LLM more aggressive about extracting facts

system_prompt = f"""Extract ALL relevant facts from student's response.

Extract facts for these categories:
- Academic: grade_level, gpa, test_scores, ap_courses, school_name
- Activities: projects, leadership, volunteer, jobs
- Interests: intended_major, subjects, career_goals
- Context: family_background, challenges, financial_needs
- Goals: target_colleges, reasons_for_colleges

Be LIBERAL in extraction - if student mentions something factual, extract it.
"""
```

**Benefits:**
- More facts extracted per message
- Faster progression through phases
- Better student profile

---

### Option 2: Lower Fact Thresholds (Quick Fix)

**Reduce minimum fact requirements:**

```python
# BEFORE
PHASE_MIN_FACTS = {1: 25, 2: 45, 3: 65, 4: 85}

# AFTER
PHASE_MIN_FACTS = {1: 8, 2: 15, 3: 22, 4: 30}
```

**Benefits:**
- Immediate fix
- Phases progress naturally
- Conversation feels less repetitive

**Drawbacks:**
- Less comprehensive profiles
- May miss important information

---

### Option 3: Hybrid Approach (Best)

1. **Improve extraction** (Option 1) to get more facts per message
2. **Lower thresholds** slightly (Option 2) to reasonable levels
3. **Add more fact kinds** to database for things currently not captured

**Suggested thresholds:**
```python
PHASE_MIN_FACTS = {
    1: 12,   # Down from 25 (48% reduction)
    2: 20,   # Down from 45 (56% reduction)
    3: 28,   # Down from 65 (57% reduction)
    4: 35    # Down from 85 (59% reduction)
}
```

**Reasoning:**
- With improved extraction: ~2-3 facts per relevant message
- 12 facts = ~4-6 substantial messages in Phase 1
- Total 35 facts = ~12-18 messages across all phases
- More reasonable conversation length

---

## Immediate Fix Applied

**File:** `backend/agents/assessment_agent.py`

**Changes:**
1. Lines 47-71: Updated `PHASE_REQUIRED_FACTS` to use correct fact kinds
2. Lines 384-386: Fixed SAT/ACT check to use `sat_total_score` and `act_composite`
3. Lines 447-448: Fixed constraint check to use correct fact kinds

**Status:** ✅ Fact kind mismatches resolved

---

## Recommended Next Steps

1. **Immediate (5 min):** Lower `PHASE_MIN_FACTS` thresholds to `{1: 12, 2: 20, 3: 28, 4: 35}`
2. **Short-term (30 min):** Expand LLM extraction prompt to extract more fact types
3. **Medium-term (2 hours):** Add more fact kinds to database for commonly mentioned info
4. **Long-term (1 day):** Implement adaptive fact extraction based on conversation context

---

## Files to Modify

### Immediate Fix (Lower Thresholds)

**File:** `backend/agents/assessment_agent.py`
**Line:** 73

```python
# Change from:
PHASE_MIN_FACTS = {1: 25, 2: 45, 3: 65, 4: 85}

# To:
PHASE_MIN_FACTS = {1: 12, 2: 20, 3: 28, 4: 35}
```

---

## Conclusion

The phase progression system is **working correctly** but is blocked by **insufficient fact extraction**. The agent stuck at Layer 7 because it needs 25 facts but only extracted 5 from 25 messages (20% extraction rate).

**Fix fact kind mismatches:** ✅ DONE
**Improve fact extraction:** 🟡 RECOMMENDED
**Lower thresholds:** 🟡 QUICK FIX AVAILABLE

User should choose between quick fix (lower thresholds) or proper fix (improve extraction).
