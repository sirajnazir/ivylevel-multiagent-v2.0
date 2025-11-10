# Bug Report #001: Missing Intelligence Type Flow in Assessment Agent

**Date:** 2025-11-07
**Reporter:** System Analysis
**Severity:** HIGH
**Component:** Assessment Agent
**Status:** OPEN

---

## Executive Summary

The Assessment Agent is currently functioning as a basic LLM wrapper instead of utilizing the sophisticated intelligence type system documented in v36.2. The conversation is natural and "Jenny-like" because Claude's base model is good at coaching, but it's missing all the structured intelligence that made the original system work: fact extraction, gap analysis, 4-phase progression, and the 105-fact target.

---

## What User Expected vs. What User Got

### User Expectation (Based on v36.2 Documentation)
```
Student: "Been developing games for education since middle school"
↓
Assessment Agent:
  1. Extracts facts: activity="game development", duration="since middle school", impact="education"
  2. Stores in database with tier priority
  3. Runs TYPE-082 Gap Analysis to identify missing information
  4. Consults TYPE-080 to determine current phase (1-4 of assessment)
  5. Generates next question targeting highest-priority gap
  6. Tracks progress: 3/105 facts collected
  7. Responds with phase-appropriate follow-up
```

### What User Actually Got
```
Student: "Been developing games for education since middle school"
↓
Assessment Agent:
  1. Sends message directly to Claude API
  2. Gets generic coaching response
  3. Returns response
  4. Facts collected: 0
  5. No gap analysis
  6. No phase tracking
  7. No structured progression
```

---

## Conversation Analysis

### Sample Conversation
```
User: "hi"
Jenny: Generic greeting

User: "just starting to prepare"
Jenny: Generic encouragement

User: "CS, Data Science"
Jenny: Generic interest probe

User: "Been developing games for education since middle school"
Jenny: Generic excitement + follow-up

User: "Synthoria - to tech young girls learn ethical AI"
Jenny: Generic validation + deeper probe
```

### What's Missing
1. **No Fact Extraction**: Each response should extract 3-5 facts
2. **No Fact Storage**: Nothing being saved to `facts` table
3. **No Gap Analysis**: Not identifying what information is missing
4. **No Phase Detection**: Not tracking which of 4 phases student is in
5. **No Progress Tracking**: Should show "12/105 facts collected"
6. **No Structured Questions**: Questions are generic, not targeting specific gaps

---

## Technical Analysis

### Current Implementation

**File:** `backend/agents/assessment_agent.py`

```python
async def run(self, user_message: str) -> Dict[str, Any]:
    # 1. Get basic context from memory
    context = await self.get_context()

    # 2. Build simple system prompt
    system_prompt = self._build_system_prompt(context)

    # 3. Call LLM directly - NO INTELLIGENCE TYPES USED
    messages = [
        {"role": "user", "content": user_message}
    ]
    response = await self.call_llm(messages)

    # 4. Save to memory - NO FACT EXTRACTION
    await self.save_interaction(user_message, response)

    # 5. Return with hardcoded facts_collected: 0
    return {
        "response": response,
        "agent": "assessment",
        "facts_collected": 0  # ← Always zero!
    }
```

**Problems:**
1. Line 3: No intelligence type invocation
2. Line 12: Direct LLM call bypasses intelligence system
3. Line 15: No fact extraction from user message
4. Line 19: Hardcoded `facts_collected: 0`

### What SHOULD Be Implemented

Based on v36.2 TypeScript implementation and MASTER_PROD_TECH_SPEC.md:

```python
async def run(self, user_message: str) -> Dict[str, Any]:
    # 1. Extract facts from user message using TYPE-085
    extracted_facts = await self.use_intelligence(
        "TYPE-085",
        {
            "message": user_message,
            "conversation_history": await self.get_context()
        }
    )

    # 2. Save facts to warm memory (PostgreSQL facts table)
    for fact in extracted_facts['facts']:
        await self.memory.warm.store_fact(fact)

    # 3. Get current fact count and gaps using TYPE-082
    gap_analysis = await self.use_intelligence(
        "TYPE-082",
        {
            "student_id": self.student_id,
            "current_facts": await self.memory.warm.get_all_facts()
        }
    )

    # 4. Determine assessment phase using TYPE-080
    phase_info = await self.use_intelligence(
        "TYPE-080",
        {
            "facts_collected": gap_analysis['fact_count'],
            "target_facts": 105,
            "conversation_turns": gap_analysis['turn_count']
        }
    )

    # 5. Generate next question targeting highest-priority gap
    next_question = await self._generate_question(
        phase=phase_info['current_phase'],
        gaps=gap_analysis['top_gaps'],
        student_context=await self.get_context()
    )

    # 6. Build response with intelligence
    response = await self.call_llm([
        {"role": "system", "content": self._build_system_prompt_with_intelligence(
            phase=phase_info,
            gaps=gap_analysis,
            question=next_question
        )},
        {"role": "user", "content": user_message}
    ])

    # 7. Check if ready for handover to GamePlan
    handover_ready = gap_analysis['fact_count'] >= 95 and \
                     gap_analysis['quality_score'] >= 0.85

    return {
        "response": response,
        "agent": "assessment",
        "facts_collected": gap_analysis['fact_count'],
        "target_facts": 105,
        "current_phase": phase_info['current_phase'],
        "quality_score": gap_analysis['quality_score'],
        "handover_ready": handover_ready,
        "gaps": gap_analysis['top_gaps'][:5]
    }
```

---

## Missing Intelligence Types

### Currently Implemented
- ✅ TYPE-082: Gap Analysis Engine (exists but NOT CALLED)

### Not Yet Implemented (Critical)
- ❌ TYPE-080: Four Phase Assessment Flow
- ❌ TYPE-081: Ivy Score Calculation
- ❌ TYPE-083: Question Generator
- ❌ TYPE-084: Conversation State Manager
- ❌ TYPE-085: Fact Extractor
- ❌ TYPE-086: Handover Validator

---

## Database Impact

### Facts Table
```sql
SELECT COUNT(*) FROM facts WHERE student_id = 'e86fbc5e-c3f4-4eae-89c7-2b577e99a994';
-- Expected: 12+ facts after 8-message conversation
-- Actual: 0 facts (nothing being extracted or stored)
```

### Conversations Table
```sql
SELECT COUNT(*) FROM conversations WHERE student_id = 'e86fbc5e-c3f4-4eae-89c7-2b577e99a994';
-- Expected: 8+ messages stored
-- Actual: Unknown (need to verify if memory.save_interaction works)
```

---

## Expected Behavior Based on v36.2

### According to MASTER_PROD_TECH_SPEC.md v34.3:

> **v34.3** - Enhanced Assessment to Jenny-Quality Standard (Raised assessment quality bar to match Jenny's 1-hour comprehensive sessions: 90+ facts, 45+ questions, quality score 8.5+ + AssessmentFactTracker with **105 facts across 5 tiers** (Profile 25, Activities 30, Context 20, Gaps 15, Psychology 15) + AssessmentQuestionGenerator with 105 fact-to-question mappings, 8 follow-up patterns, Jenny's linguistic DNA + Enhanced HandoverValidator with 30 quality gates...

### Target Metrics
- **Facts to collect:** 105 minimum (90+ for handover)
- **Questions to ask:** 45+ minimum
- **Quality score:** 8.5+ (out of 10)
- **Conversation turns:** 45+ before handover
- **Current actual:** 0 facts, ~8 turns, no quality tracking

### 5-Tier Fact Structure
1. **Profile (25 facts):** Grade, GPA, test scores, school, graduation year
2. **Activities (30 facts):** ECs, leadership, awards, competitions
3. **Context (20 facts):** Family, location, resources, constraints
4. **Gaps (15 facts):** Weaknesses, improvement areas, timeline gaps
5. **Psychology (15 facts):** Motivations, values, fears, dreams

**Current implementation:** None of these tiers are being tracked

---

## Intelligence Type Specifications Needed

### TYPE-080: Four Phase Assessment Flow

**Purpose:** Determine which of 4 assessment phases student is in

**Phases:**
1. **Discovery (0-25 facts):** Broad exploration, trust building
2. **Deep Dive (26-60 facts):** Detailed probing, gap identification
3. **Validation (61-90 facts):** Cross-verification, quality checks
4. **Synthesis (91-105 facts):** Final gaps, handover preparation

**Input:**
- `facts_collected`: int
- `target_facts`: int (105)
- `conversation_turns`: int
- `quality_score`: float

**Output:**
- `current_phase`: int (1-4)
- `phase_name`: str
- `completion_percentage`: float
- `recommended_question_style`: str

### TYPE-085: Fact Extractor

**Purpose:** Extract structured facts from student messages

**Input:**
- `message`: str
- `conversation_history`: List[Dict]

**Output:**
```python
{
    "facts": [
        {
            "category": "activities",
            "tier": 2,
            "fact_type": "extracurricular",
            "value": "game development",
            "confidence": 0.95,
            "source": "user message",
            "evidence": "Been developing games for education since middle school"
        },
        {
            "category": "activities",
            "tier": 2,
            "fact_type": "duration",
            "value": "3+ years",
            "confidence": 0.9,
            "source": "user message",
            "evidence": "since middle school"
        }
    ],
    "extracted_count": 2
}
```

---

## Root Causes

### 1. Intelligence Types Not Implemented
- Only TYPE-082 exists in codebase
- TYPE-080, TYPE-085, TYPE-086 missing entirely
- Registry exists but types don't call each other

### 2. Assessment Agent Not Wired to Intelligence System
- `run()` method bypasses intelligence types
- Direct LLM call instead of intelligence-driven flow
- No fact extraction logic

### 3. Memory System Not Used Properly
- Hot memory (Redis): May be working but not verified
- Warm memory (PostgreSQL): `store_fact()` method exists but never called
- Cold memory (Pinecone): Not relevant for facts

### 4. No Quality Metrics
- No tracking of fact count
- No quality scoring
- No handover validation
- No phase progression

---

## Impact Assessment

### Severity: HIGH

**Why:**
1. **Core Functionality Missing:** The entire purpose of Assessment Agent is fact collection
2. **No Progress Tracking:** Can't tell when student is ready for GamePlan handover
3. **Generic Experience:** User gets basic chatbot instead of intelligent coach
4. **No Data Accumulation:** Facts table remains empty, can't build student profile
5. **Blocks Multi-Agent Flow:** Can't handover to GamePlan without validated assessment

### User Impact
- ✅ Conversation feels natural (Claude is good at coaching)
- ❌ No structured progression (random questions)
- ❌ No fact accumulation (data not saved)
- ❌ Can't measure progress (no metrics)
- ❌ Never completes assessment (no exit criteria)
- ❌ Can't move to GamePlan Agent (no handover)

---

## Reproduction Steps

1. Start chat at http://localhost:3000/chat
2. Send message: "Hi, I want to apply to Stanford"
3. Have 8+ message conversation
4. Check database:
   ```sql
   SELECT COUNT(*) FROM facts WHERE student_id = 'e86fbc5e-c3f4-4eae-89c7-2b577e99a994';
   ```
5. **Expected:** 12+ facts
6. **Actual:** 0 facts
7. Check API response:
   ```json
   {
     "response": "...",
     "agent": "assessment",
     "facts_collected": 0  ← Always zero
   }
   ```

---

## Proposed Fix (High-Level Only - DO NOT IMPLEMENT)

### Phase 1: Implement Critical Intelligence Types
1. Create `backend/intelligence/types/fact_extractor.py` (TYPE-085)
2. Create `backend/intelligence/types/four_phase_flow.py` (TYPE-080)
3. Create `backend/intelligence/types/handover_validator.py` (TYPE-086)
4. Register all types in `backend/intelligence/registry.py`

### Phase 2: Wire Assessment Agent to Intelligence System
1. Update `backend/agents/assessment_agent.py::run()` method
2. Add fact extraction after user message
3. Add gap analysis before generating response
4. Add phase detection for question generation
5. Add handover validation for completion check

### Phase 3: Enhance Memory System Usage
1. Implement `warm_memory.store_fact()` properly
2. Implement `warm_memory.get_all_facts()` for gap analysis
3. Add fact retrieval by tier/category
4. Add quality scoring logic

### Phase 4: Add Progress Tracking
1. Return fact count in API responses
2. Add progress percentage calculation
3. Add quality score tracking
4. Add handover readiness flag

---

## Dependencies

### Code Files to Modify
- `backend/agents/assessment_agent.py` (main logic)
- `backend/intelligence/registry.py` (add new types)
- `backend/memory/warm_memory.py` (enhance fact storage)

### New Files to Create
- `backend/intelligence/types/fact_extractor.py`
- `backend/intelligence/types/four_phase_flow.py`
- `backend/intelligence/types/handover_validator.py`
- `backend/intelligence/types/question_generator.py`

### Database Tables (Already Exist)
- ✅ `facts` table (ready to use)
- ✅ `conversations` table (ready to use)
- ✅ `student_progress` view (ready to use)

---

## Reference Documentation

### V36.2 TypeScript Implementation
Location: Not found in migrated data (need to locate original v36.2 codebase)

Required files:
- `AssessmentAgent.ts`
- `AssessmentFactTracker.ts`
- `AssessmentQuestionGenerator.ts`
- `TYPE-080.ts`, `TYPE-085.ts`, `TYPE-086.ts`

### V10 Documentation
- `/docs/v10_reference/MASTER_PROD_TECH_SPEC.md` (lines 45-144)
- Confirms v34.3 implementation with 105 facts, 5 tiers, quality gates

---

## Testing Recommendations

### Unit Tests Needed
1. Test fact extraction from various message types
2. Test gap analysis with different fact counts
3. Test phase detection (0-25, 26-60, 61-90, 91-105)
4. Test handover validation logic

### Integration Tests Needed
1. End-to-end assessment flow (0 → 105 facts)
2. Database fact storage and retrieval
3. Quality score calculation
4. Handover trigger conditions

### Validation Criteria
- [ ] Facts extracted and stored in database
- [ ] Fact count increases with each message
- [ ] Phase progression works (1 → 2 → 3 → 4)
- [ ] Quality score calculated correctly
- [ ] Handover triggers at 95+ facts with 0.85+ quality
- [ ] API response includes all metadata (facts_collected, phase, quality_score)

---

## Team Notes

### Why It "Works" But Doesn't Work
The conversation feels natural because:
1. Claude Sonnet 4 is inherently good at coaching
2. The system prompt mentions "Coach Jenny"
3. The LLM generates empathetic, probing questions

But it's fundamentally broken because:
1. No data is being collected
2. No intelligence is being applied
3. No progress is being tracked
4. No structured methodology is being followed

### What User Sees vs. Reality

**User sees:** "Wow, this AI coach is really good at asking questions!"

**Reality:**
- It's just Claude being Claude
- Zero facts collected: `SELECT COUNT(*) FROM facts` = 0
- Zero intelligence types used
- Zero progress toward 105-fact goal
- Zero handover readiness

---

## Priority & Timeline

**Priority:** P0 - Critical
**Estimated Effort:** 3-5 days
**Blocks:** GamePlan Agent implementation, multi-agent handoffs

**Recommended Approach:**
1. Locate v36.2 TypeScript intelligence type implementations
2. Translate TYPE-080, TYPE-085, TYPE-086 to Python
3. Wire intelligence types into Assessment Agent
4. Test with real conversation (verify facts accumulate)
5. Validate handover criteria work

---

**Report Generated:** 2025-11-07
**Next Action:** Team review and prioritization
**Related Bugs:** None (first bug report)
