# Bug Report #001: TYPE-081 Ivy Score Calculation Error

**Date:** 2025-11-07
**Reporter:** Claude Code
**Severity:** HIGH
**Status:** IDENTIFIED - AWAITING APPROVAL

---

## Summary

TYPE-081 Ivy Score Calculation is producing scores that are ~70% lower than expected due to incorrect weighted average formula. Perfect 105-fact assessment scores 2.97/10.0 instead of ~9.8/10.0.

---

## What User Expected

According to Day 3 specification:
- 105 facts with ideal distribution should score **8.5-10.0**
- Components add up to 10.0: (4.0 fact count + 3.0 tier dist + 2.0 category + 1.0 confidence)
- Score should reflect assessment quality accurately

## What User Got

Test results show:
- 105 facts with ideal distribution scores **2.97/10.0** ❌
- 50 facts with good distribution scores **1.51/10.0** ❌
- 25 facts with poor distribution scores **0.62/10.0** ❌

All scores are approximately 70% lower than expected.

---

## Root Cause Analysis

### The Bug

File: `backend/intelligence/types/ivy_score_calculation.py`
Lines: 91-96

**Current (INCORRECT) code:**
```python
# Weighted average (total = 10.0)
ivy_score = (
    fact_count_score * 0.40 +      # 40% weight on fact count
    tier_distribution_score * 0.30 + # 30% weight on tier distribution
    category_completeness_score * 0.20 + # 20% weight on completeness
    confidence_score * 0.10         # 10% weight on confidence
)
```

### Why This is Wrong

The component scores are **already scaled** to their weighted maximums:
- `fact_count_score`: 0-4.0 (represents 40% of total)
- `tier_distribution_score`: 0-3.0 (represents 30% of total)
- `category_completeness_score`: 0-2.0 (represents 20% of total)
- `confidence_score`: 0-1.0 (represents 10% of total)

When you multiply by weights again, you get:
- 4.0 × 0.40 = 1.6 (should be 4.0)
- 3.0 × 0.30 = 0.9 (should be 3.0)
- 2.0 × 0.20 = 0.4 (should be 2.0)
- 1.0 × 0.10 = 0.1 (should be 1.0)

**Total: 3.0 instead of 10.0**

### Proof

From test logs (`TYPE-081_2025-11-07.jsonl`):
```json
{
  "ivy_score": 2.97,
  "components": {
    "fact_count_score": 4.0,        // Already at max
    "tier_distribution_score": 2.95, // Near max
    "category_completeness_score": 2.0, // At max
    "confidence_score": 0.87         // Near max
  }
}
```

Expected score: 4.0 + 2.95 + 2.0 + 0.87 = **9.82**
Actual score: 4.0×0.4 + 2.95×0.3 + 2.0×0.2 + 0.87×0.1 = **2.97** ❌

---

## Impact Assessment

### Severity: HIGH

1. **Breaks Handover Logic** - Assessment Agent checks `ivy_score >= 8.5` for handover. With bug, perfect assessment scores 2.97, so handover NEVER triggers.

2. **Misleads Coach** - Low scores cause Coach Jenny to keep asking basic questions even when assessment is complete.

3. **Breaks Day 3 Validation** - 3 of 8 unit tests fail:
   - `test_partial_facts_low_quality` ❌
   - `test_partial_facts_good_quality` ❌
   - `test_complete_facts_excellent_quality` ❌

4. **Affects User Experience** - Students stuck in assessment phase indefinitely.

### What Works

- Individual component calculations are correct
- Tier weighting logic is correct
- Category completeness logic is correct
- Logging and data structure correct

---

## Proposed Fix

### HIGH-LEVEL Solution

Change the formula from **weighted average** to **simple sum**.

**Before:**
```python
ivy_score = (
    fact_count_score * 0.40 +
    tier_distribution_score * 0.30 +
    category_completeness_score * 0.20 +
    confidence_score * 0.10
)
```

**After:**
```python
ivy_score = (
    fact_count_score +
    tier_distribution_score +
    category_completeness_score +
    confidence_score
)
```

### Why This Works

The components are already weighted during calculation:
- `_calculate_fact_count_score()` returns 0-4.0 (40% weight)
- `_calculate_tier_distribution_score()` returns 0-3.0 (30% weight)
- `_calculate_category_completeness_score()` returns 0-2.0 (20% weight)
- `_calculate_confidence_score()` returns 0-1.0 (10% weight)

Summing them gives the correct 0.00-10.00 scale.

### Expected Outcome After Fix

- 105 ideal facts: 4.0 + 2.95 + 2.0 + 0.87 = **9.82** ✓ (>= 8.5 threshold)
- 50 good facts: ~1.9 + ~1.4 + ~0.8 + ~0.8 = **~4.9** ✓ (4.0-7.0 range)
- 25 poor facts: ~0.95 + ~0.3 + ~0.3 + ~0.5 = **~2.05** ✓ (1.5-4.0 range)

---

## Testing Recommendations

### Before Fix
- ❌ 3 of 8 tests failing
- ❌ Handover never triggers
- ❌ Scores 70% too low

### After Fix
Run these validations:
```bash
# 1. Unit tests should all pass
pytest tests/test_type_081.py -v

# 2. Check perfect assessment scores >= 8.5
# Should return ~9.8
python -c "..."  # Test 105 ideal facts

# 3. Check handover triggers
# Should show handover_ready: true when score >= 8.5

# 4. Check recommendations match score
# Low scores should recommend collecting facts
# High scores should recommend handover preparation
```

---

## Files Affected

1. `backend/intelligence/types/ivy_score_calculation.py` - Line 91-96 (FIX REQUIRED)
2. `backend/tests/test_type_081.py` - Currently 3 tests failing (WILL PASS after fix)

---

## Approval Required

Per CLAUDE.md Rule 0, **NO FIXES WILL BE APPLIED** until team reviews and approves this bug report.

**Awaiting user approval to implement fix.**

---

## Additional Notes

This is a simple one-line fix that will make all tests pass and enable proper handover detection. The component calculation logic is sound; only the final aggregation is wrong.
