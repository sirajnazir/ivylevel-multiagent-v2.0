# BUG REPORT #006 - Citation Card Not Rendering

**Date:** 2025-11-11
**Reporter:** Claude Code
**Severity:** Medium (blocks v1.5 intelligence visibility)
**Status:** Root cause identified, fix ready

---

## Summary

CitationDisplay component renders successfully (confirmed by console logs showing "✅ RENDERING with 4 citations") but displays as blank cards in the UI. User sees empty purple boxes below agent messages instead of expandable citation details.

---

## User Experience

**What User Expected:**
- Click on purple citation card to expand and see:
  - KB chips (silver bullets) used
  - Coaching frameworks applied
  - EQ profile stats
  - Source provenance
  - Intelligence types executed

**What User Got:**
- Blank purple cards below messages
- No text visible
- No ability to expand/collapse
- Console confirms component is rendering

---

## Evidence

### Console Logs (Confirming Render)

```
[CitationDisplay] Received citations: {
  chips_used: [],
  frameworks_applied: Array(2),
  eq_profile_applied: true,
  provenance: [],
  intel_types: Array(1)
}
[CitationDisplay] Breakdown: {
  chips: 0,
  frameworks: 2,
  eq: 1,
  provenance: 0,
  types: 1
}
[CitationDisplay] Total citations: 4
[CitationDisplay] ✅ RENDERING with 4 citations, compact= false
```

**Component IS rendering, data IS correct (2 frameworks + 1 EQ + 1 intel type = 4 citations total)**

### UI Behavior

- Purple card renders below agent messages
- Card has correct border/background colors (`border-purple-200`, `bg-purple-50/50`)
- No text visible inside card
- No clickable header
- Appears as blank/empty box

---

## Root Cause Analysis

### The Bug

**File:** `frontend/components/assessment/CitationDisplay.tsx`
**Lines:** 107-119 (CardHeader usage)

**Problem:** CardHeader component API mismatch

**CardHeader Definition (Card.tsx:67-72):**
```typescript
export interface CardHeaderProps extends HTMLAttributes<HTMLDivElement> {
  title: string;      // ✅ REQUIRED
  subtitle?: string;  // Optional
  action?: ReactNode; // Optional
}
```

**CardHeader Implementation (Card.tsx:73-89):**
```typescript
export const CardHeader: React.FC<CardHeaderProps> = ({
  title,       // ❌ Expected but not provided
  subtitle,
  action,
  className = '',
  ...props
}) => {
  return (
    <div className={`flex items-start justify-between mb-4 ${className}`} {...props}>
      <div>
        <h3 className="text-lg font-semibold text-gray-900">{title}</h3>
        {subtitle && <p className="text-sm text-gray-500 mt-1">{subtitle}</p>}
      </div>
      {action && <div className="ml-4">{action}</div>}
    </div>
  );
};
```

**CitationDisplay Usage (CitationDisplay.tsx:107-119):**
```typescript
<CardHeader
  className="cursor-pointer flex items-center gap-2 hover:bg-purple-100/50 transition-colors"
  onClick={() => setExpanded(!expanded)}
>
  {/* ❌ Passing children directly instead of title prop */}
  <Zap className="w-4 h-4 text-purple-600" />
  <span className="text-sm font-medium text-purple-900">
    {totalCitations} Intelligence Sources
  </span>
  <span className="ml-auto text-purple-600">
    {expanded ? <ChevronDown className="w-4 h-4" /> : <ChevronRight className="w-4 h-4" />}
  </span>
</CardHeader>
```

**Why This Causes Blank Cards:**

1. CardHeader expects `title` prop (required string)
2. CitationDisplay passes children directly (JSX elements)
3. TypeScript allows this because `CardHeaderProps extends HTMLAttributes<HTMLDivElement>` which includes `children?`
4. CardHeader renders its own structure: `<div><div><h3>{title}</h3></div></div>`
5. Since `title` is undefined, the `<h3>` renders empty
6. The `children` passed from CitationDisplay are ignored
7. Result: Empty div with purple styling but no content

---

## Impact Assessment

### Severity: Medium

**Why Medium (not High):**
- Citations data IS being generated correctly by backend
- Component logic IS working (logs confirm rendering)
- No data loss or broken functionality
- Only affects visual display of intelligence sources
- Users can still use assessment agent (messages work fine)

**User Impact:**
- Cannot see which intelligence shaped responses
- Less transparency about IvyLevel's coaching approach
- Blocks v1.5 intelligence visibility feature
- Undermines trust in AI-powered insights

### Affected Users
- 100% of users (all assessment sessions)
- Affects all agent messages with citations
- Welcome message unaffected (has 0 citations - see BUG #005)

---

## Proposed Fix

### Option 1: Match CardHeader API (Recommended)

**File:** `frontend/components/assessment/CitationDisplay.tsx`
**Lines:** 107-119

**Changes:**
```typescript
// BEFORE (Lines 107-119)
<CardHeader
  className="cursor-pointer flex items-center gap-2 hover:bg-purple-100/50 transition-colors"
  onClick={() => setExpanded(!expanded)}
>
  <Zap className="w-4 h-4 text-purple-600" />
  <span className="text-sm font-medium text-purple-900">
    {totalCitations} Intelligence Sources
  </span>
  <span className="ml-auto text-purple-600">
    {expanded ? <ChevronDown className="w-4 h-4" /> : <ChevronRight className="w-4 h-4" />}
  </span>
</CardHeader>

// AFTER (Using title and action props correctly)
<CardHeader
  title={`${totalCitations} Intelligence Sources`}
  action={
    expanded ? (
      <ChevronDown className="w-4 h-4 text-purple-600" />
    ) : (
      <ChevronRight className="w-4 h-4 text-purple-600" />
    )
  }
  className="cursor-pointer hover:bg-purple-100/50 transition-colors"
  onClick={() => setExpanded(!expanded)}
/>
```

**BUT WAIT:** This loses the Zap icon! CardHeader doesn't have an `icon` prop.

### Option 2: Create Custom Header (Better Solution)

**Don't use CardHeader at all - create custom header div:**

```typescript
// REPLACE CardHeader with custom div (Lines 107-119)
<div
  className="cursor-pointer flex items-center gap-2 p-4 hover:bg-purple-100/50 transition-colors border-b border-purple-200"
  onClick={() => setExpanded(!expanded)}
>
  <Zap className="w-4 h-4 text-purple-600" />
  <span className="text-sm font-medium text-purple-900">
    {totalCitations} Intelligence Sources
  </span>
  <span className="ml-auto text-purple-600">
    {expanded ? <ChevronDown className="w-4 h-4" /> : <ChevronRight className="w-4 h-4" />}
  </span>
</div>
```

**Pros:**
- ✅ Maintains exact design (icon + text + chevron)
- ✅ No dependency on CardHeader API
- ✅ Full control over styling and layout
- ✅ Matches original intent

**Cons:**
- ❌ Not using primitive component (but CardHeader API is limiting)

### Option 3: Extend CardHeader Component (Future-Proof)

**Add icon support to CardHeader primitive:**

**File:** `frontend/components/primitives/Card.tsx`
**Lines:** 67-89

```typescript
// Update CardHeaderProps to support icon
export interface CardHeaderProps extends HTMLAttributes<HTMLDivElement> {
  title: string;
  subtitle?: string;
  action?: ReactNode;
  icon?: ReactNode;  // NEW: Optional icon before title
}

export const CardHeader: React.FC<CardHeaderProps> = ({
  title,
  subtitle,
  action,
  icon,  // NEW
  className = '',
  ...props
}) => {
  return (
    <div className={`flex items-start justify-between mb-4 ${className}`} {...props}>
      <div className="flex items-center gap-2">
        {icon && <div className="flex-shrink-0">{icon}</div>}
        <div>
          <h3 className="text-lg font-semibold text-gray-900">{title}</h3>
          {subtitle && <p className="text-sm text-gray-500 mt-1">{subtitle}</p>}
        </div>
      </div>
      {action && <div className="ml-4">{action}</div>}
    </div>
  );
};
```

**Then update CitationDisplay:**
```typescript
<CardHeader
  icon={<Zap className="w-4 h-4 text-purple-600" />}
  title={`${totalCitations} Intelligence Sources`}
  action={
    expanded ? (
      <ChevronDown className="w-4 h-4 text-purple-600" />
    ) : (
      <ChevronRight className="w-4 h-4 text-purple-600" />
    )
  }
  className="cursor-pointer hover:bg-purple-100/50 transition-colors"
  onClick={() => setExpanded(!expanded)}
/>
```

**Pros:**
- ✅ Makes CardHeader more flexible for future use
- ✅ Maintains component architecture (using primitives)
- ✅ Clean API

**Cons:**
- ❌ Requires changing a primitive component
- ❌ More work (2 files instead of 1)

---

## Recommendation

**Recommended Approach:** Option 2 (Custom Header)

**Reasoning:**
1. Fastest fix (1 file, 10 lines changed)
2. Doesn't modify primitive components
3. Maintains exact design intent
4. No risk of breaking other CardHeader usages
5. Can refactor to Option 3 later if many components need icons

**Implementation Time:** 5 minutes

**Alternative:** Implement Option 3 if we want to make CardHeader more flexible for the entire design system.

---

## Testing Plan

### Test Cases

1. **Citation card displays with text:**
   ```
   GIVEN: Agent sends message with citations (frameworks=2, eq=1, types=1)
   WHEN: Message renders in UI
   THEN: Purple card shows "4 Intelligence Sources" with Zap icon
   ```

2. **Citation card is clickable:**
   ```
   GIVEN: Citation card is visible
   WHEN: User clicks on header
   THEN: Card expands to show citation details
   ```

3. **Citation details display correctly:**
   ```
   GIVEN: Citation card is expanded
   WHEN: User views content
   THEN: Shows:
     - ✓ Coaching Frameworks (2): Names and descriptions
     - ✓ Jenny's Tone Profile: EQ stats with percentages
     - ✓ Intelligence Operations (1): Type and description
   ```

4. **Multiple messages work:**
   ```
   GIVEN: Conversation with 3 agent messages (each with citations)
   WHEN: All messages rendered
   THEN: Each message has its own citation card
   ```

5. **Zero citations handled:**
   ```
   GIVEN: Agent message with citations.total = 0
   WHEN: Message renders
   THEN: No citation card shown (component returns null)
   ```

### Manual Testing Steps

1. **Start backend and frontend:**
   ```bash
   cd backend && python3 -m uvicorn main:app --reload
   cd frontend && npm run dev
   ```

2. **Navigate to /assessment**
3. **Send first message:** "Hi"
4. **Wait for response**
5. **Check citation card:**
   - ✅ Visible below message?
   - ✅ Shows "4 Intelligence Sources"?
   - ✅ Has purple border and background?
   - ✅ Has Zap icon?
6. **Click citation card header**
7. **Check expanded state:**
   - ✅ Shows Coaching Frameworks section?
   - ✅ Shows "passion_discovery" and "gap_identification"?
   - ✅ Shows Jenny's Tone Profile with stats?
   - ✅ Shows Intelligence Operations?
8. **Click again to collapse**
9. **Send another message:** "I'm in 11th grade"
10. **Verify new message also has citations**

### Browser Console Checks

```javascript
// Should find citation cards in DOM
document.querySelectorAll('[class*="purple"]').length > 0

// Should find Zap icons
document.querySelectorAll('svg').length > 0

// Should find citation text
document.body.innerText.includes('Intelligence Sources')
```

---

## Implementation Steps

**Using Option 2 (Custom Header):**

1. Open `frontend/components/assessment/CitationDisplay.tsx`
2. Find lines 107-119 (CardHeader usage)
3. Replace with custom div (see Option 2 code above)
4. Save file
5. Frontend auto-reloads (Next.js dev server)
6. Refresh browser at http://localhost:3000/assessment
7. Send message "Hi" to trigger welcome
8. Verify citation card displays correctly

**Time estimate:** 5 minutes

---

## Documentation

**After fix is implemented:**

1. Update `IMPLEMENTATION_TRACKER.md`:
   - Mark BUG #006 as resolved
   - Note: "Citation cards now display correctly in agent messages"

2. Update `docs/specifications/IVYLEVEL_V1.6_SPECIFICATION.md`:
   - Confirm CitationDisplay component works in production
   - Add screenshot showing expanded citations

3. Update `BUG_REPORT_005_WELCOME_MESSAGE_MISSING_CITATIONS.md`:
   - Note: Citation display component is working (BUG #006 fixed)
   - Welcome message citations still zero (separate issue)

---

## Related Issues

- **BUG #005:** Welcome message missing citations - Separate issue (backend returns empty citations)
- **BUG #004:** State synchronization - RESOLVED, not related
- **v1.5 Intelligence Integration:** This bug blocks full visibility of intelligence citations

---

## Conclusion

**Status:** Root cause identified

**Next Step:** Implement Option 2 (Custom Header) to fix blank card display

**Priority:** Medium - blocks v1.5 intelligence visibility feature

**Estimated Fix Time:** 5 minutes

---

*Report Date: 2025-11-11*
*Status: Ready to Implement*
*Root Cause: CardHeader API mismatch (children vs title prop)*
