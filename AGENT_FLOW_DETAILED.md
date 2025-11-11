# Agent Flow: From User Prompt to LLM Response

## Complete Bit-by-Bit Flow with Intelligence Types

This document details the **exact execution flow** when a user enters a prompt in an agent, showing how the system uses **both LLM intelligence AND specific intelligence types** to generate intelligent responses.

---

## Architecture Overview

```
User Input → Assessment Agent → Intelligence Types (TYPE-080, TYPE-085, etc.)
           ↓                    ↓
      Store Facts          Build Context
           ↓                    ↓
      Call Claude LLM ← Inject Intelligence Data
           ↓
      Return Response
```

**Key Principle**: The agent uses **intelligence types FIRST** to analyze, then uses **Claude LLM** to generate natural language responses based on that analysis.

---

## Step-by-Step Flow: Assessment Agent Example

### Request Entry Point

**File**: `backend/api/routers/assessment.py:31-74`

```python
@router.post("/message", response_model=MessageResponse)
async def send_message(request: MessageRequest):
    """Entry point for assessment messages"""

    # 1. Create agent instance
    agent = AssessmentAgent(request.student_id)

    # 2. Run agent with user message
    result = await agent.run(request.message)

    # 3. Return enhanced response
    return MessageResponse(
        response=result.get('response'),
        phase=agent.current_phase,
        layer=current_layer,
        facts_collected=agent.facts_collected,
        intelligence_traces=recent_traces
    )
```

**What Happens**: API endpoint receives user message and delegates to agent.

---

### Agent Initialization

**File**: `backend/agents/base_agent.py:27-47`

```python
class BaseAgent(ABC):
    def __init__(self, student_id: str, agent_name: str, db_session=None):
        self.student_id = student_id
        self.agent_name = agent_name

        # 1. Initialize 3-tier memory system
        self.memory = MemorySystem(student_id, db_session)

        # 2. Initialize Anthropic Claude client
        self.anthropic = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

        # 3. Load intelligence types for this agent
        self.intelligence_types = intelligence_registry.get_by_agent(agent_name)
```

**What Happens**:
- Memory system connects to PostgreSQL (warm), Redis (hot), Pinecone (cold)
- Claude API client initialized
- Intelligence types loaded from registry (TYPE-080, TYPE-081, TYPE-082, TYPE-083, TYPE-085 for assessment agent)

---

### Main Agent Run Method

**File**: `backend/agents/assessment_agent.py:28-247`

This is where the magic happens. The agent follows a **7-step intelligence pipeline** before calling the LLM:

#### **STEP 1: Extract Facts Using TYPE-085** (Lines 40-52)

```python
# STEP 1: Extract facts using TYPE-085
extraction_result = await self.use_intelligence("TYPE-085", {
    "message": user_message,
    "conversation_history": await self.get_context(),
    "student_id": self.student_id
})

extracted_facts = extraction_result.get("facts", [])
```

**Intelligence Type**: TYPE-085 (Fact Extractor)
**Purpose**: Parse user message to extract structured facts
**Input**: Raw user message + conversation history
**Output**: Array of facts with structure:
```python
{
    "tier": "vital",  # vital, important, nice-to-have
    "category": "academic",  # academic, extracurricular, personal, etc.
    "fact_type": "gpa",
    "value": "3.8",
    "confidence": 0.95,
    "evidence": "Student said: 'I have a 3.8 GPA'"
}
```

**How It Works**:
- Calls `self.use_intelligence()` (base_agent.py:87-101)
- Looks up TYPE-085 in loaded intelligence types
- Executes `intelligence.execute(input_data)`
- Intelligence type uses **LLM with specialized prompt** to extract facts
- Returns structured data

---

#### **STEP 2: Store Facts in Database** (Lines 54-69)

```python
# STEP 2: Store facts in database
for fact in extracted_facts:
    await self.memory.warm.store_fact(
        tier=fact["tier"],
        category=fact["category"],
        fact_type=fact["fact_type"],
        value=fact["value"],
        confidence=fact["confidence"],
        evidence=fact.get("evidence", ""),
        source_message=user_message
    )

# Update count from database
self.facts_collected = await self.memory.warm.get_fact_count()
```

**What Happens**:
- Each extracted fact stored in PostgreSQL `vital_facts` table
- Facts linked to student via `student_id` foreign key
- Fact count updated (0 → 4 → 10 → ... → 105)
- Enables progressive data building

---

#### **STEP 3: Determine Phase Using TYPE-080** (Lines 71-93)

```python
# STEP 3: Determine phase using TYPE-080
phase_result = await self.use_intelligence("TYPE-080", {
    "facts_collected": self.facts_collected,
    "target_facts": self.target_facts,
    "conversation_turns": self.conversation_turns,
    "student_id": self.student_id
})

phase_data = phase_result.get("data", {})
new_phase = phase_data.get("current_phase", 1)

# Detect phase transition
if new_phase != self.last_phase:
    intelligence_logger.info(f"🎯 PHASE TRANSITION: {self.last_phase} → {new_phase}")
    self.last_phase = new_phase

self.current_phase = new_phase
```

**Intelligence Type**: TYPE-080 (Four Phase Flow)
**Purpose**: Determine which of 4 assessment phases student is in
**Input**: Facts collected, conversation turns, progress metrics
**Output**: Phase data:
```python
{
    "current_phase": 2,
    "phase_name": "Narrative",
    "phase_completion": 0.45,
    "recommended_question_style": "story-focused",
    "focus_areas": ["personal experiences", "motivations", "challenges"],
    "completion_percentage": 42.5
}
```

**Phase Mapping**:
- **Phase 1 (Discovery)**: 0-30 facts, exploratory questions
- **Phase 2 (Narrative)**: 31-60 facts, story-focused questions
- **Phase 3 (Strategy)**: 61-85 facts, planning questions
- **Phase 4 (Time)**: 86-105 facts, timeline questions

---

#### **STEP 4: Calculate Quality Score Using TYPE-081** (Lines 95-117)

```python
# STEP 4: Calculate quality score using TYPE-081
all_facts = await self.memory.warm.get_all_facts()

score_result = await self.use_intelligence("TYPE-081", {
    "facts": all_facts,
    "target_facts": self.target_facts,
    "student_id": self.student_id
})

score_data = score_result.get("data", {})
ivy_score = score_data.get("ivy_score", 0.0)
score_components = score_data.get("components", {})
recommendations = score_data.get("recommendations", [])
```

**Intelligence Type**: TYPE-081 (Ivy Score Calculation)
**Purpose**: Calculate quality/completeness of collected facts
**Input**: All facts collected so far
**Output**: Score breakdown:
```python
{
    "ivy_score": 7.2,  # Out of 10.0
    "components": {
        "fact_count_score": 6.5,
        "tier_distribution_score": 7.8,
        "category_completeness_score": 7.0,
        "confidence_score": 7.5
    },
    "recommendations": [
        "Collect more facts about extracurricular leadership",
        "Need details about test scores (SAT/ACT)",
        "Missing information about target universities"
    ]
}
```

---

#### **STEP 5: Analyze Gaps Using TYPE-082** (Lines 119-127)

```python
# STEP 5: Analyze gaps using TYPE-082
gap_analysis = await self.use_intelligence("TYPE-082", {
    "student_id": self.student_id,
    "current_facts": all_facts
})

gaps = gap_analysis.get("gaps", [])
```

**Intelligence Type**: TYPE-082 (Gap Analysis Engine)
**Purpose**: Identify missing critical information
**Input**: All collected facts
**Output**: Gap list:
```python
{
    "gaps": [
        {
            "category": "academic",
            "description": "GPA not provided",
            "priority": "high",
            "suggested_question": "What's your current GPA?"
        },
        {
            "category": "extracurricular",
            "description": "No leadership activities mentioned",
            "priority": "medium",
            "suggested_question": "Have you held any leadership positions?"
        }
    ]
}
```

---

#### **STEP 6: Extract Potential Indicators Using TYPE-083** (Lines 129-149)

```python
# STEP 6: Extract potential indicators using TYPE-083
potential_result = await self.use_intelligence("TYPE-083", {
    "facts": all_facts,
    "conversation_history": await self.get_context(),
    "student_id": self.student_id
})

potential_data = potential_result.get("data", {})
overall_potential = potential_data.get("overall_potential", 0.0)
indicators = potential_data.get("indicators", {})
narrative_hooks = potential_data.get("narrative_hooks", [])
```

**Intelligence Type**: TYPE-083 (Potential Indicator Extraction)
**Purpose**: Analyze student's Ivy League potential beyond facts
**Input**: Facts + conversation history
**Output**: Potential indicators:
```python
{
    "overall_potential": 0.78,
    "indicators": {
        "intellectual_curiosity": {
            "score": 0.82,
            "evidence": "Asked deep questions about CS theory"
        },
        "growth_trajectory": {
            "score": 0.75,
            "evidence": "Improved GPA from 3.4 to 3.9"
        },
        "resilience": {
            "score": 0.70,
            "evidence": "Overcame family challenges"
        },
        "leadership_potential": {
            "score": 0.80,
            "evidence": "Founded coding club, led team projects"
        },
        "authenticity": {
            "score": 0.85,
            "evidence": "Genuine passion for helping others through tech"
        }
    },
    "narrative_hooks": [
        "First-generation college student building educational tools",
        "Used programming to help family's small business during pandemic",
        "Mentoring younger students in underserved community"
    ]
}
```

---

#### **STEP 7: Build Intelligent Context** (Lines 151-158)

```python
# STEP 7: Build intelligent context
context = self._build_intelligent_context(
    phase_data=phase_data,
    score_data=score_data,
    potential_data=potential_data,
    gaps=gaps,
    facts=all_facts
)
```

**Method**: `_build_intelligent_context()` (Lines 302-356)
**Purpose**: Synthesize ALL intelligence data into structured prompt for Claude
**Output**: Rich context string:

```
You are Coach Jenny, an experienced college admissions coach.

ASSESSMENT PHASE: Narrative (Phase 2/4)
PROGRESS: 42/105 facts collected (40.0%)
QUALITY SCORE: 7.2/10.0 (Good)
POTENTIAL SCORE: 0.78/1.00

POTENTIAL INDICATORS:
- Intellectual Curiosity: 0.82
- Growth Trajectory: 0.75
- Resilience: 0.70
- Leadership: 0.80
- Authenticity: 0.85

NARRATIVE HOOKS DETECTED:
- First-generation college student building educational tools
- Used programming to help family's small business during pandemic
- Mentoring younger students in underserved community

PHASE FOCUS AREAS:
- Personal experiences
- Motivations behind interests
- Challenges overcome

QUESTION STYLE: story-focused

KNOWN FACTS (42):
  - academic: GPA 3.8 unweighted
  - academic: SAT 1520 (Math 780, Verbal 740)
  - extracurricular: Founded coding club (president)
  - extracurricular: Volunteer tutor (3 years)
  - personal: First-generation college student
  - target_universities: MIT, Stanford, Carnegie Mellon
  ... (showing 10 most recent)

TOP GAPS:
  - extracurricular: No summer programs mentioned
  - academic: Missing AP course details
  - personal: Need more about family background

RECOMMENDATIONS:
- Collect more facts about extracurricular leadership depth
- Need details about summer activities/employment
- Missing information about awards/recognition

Ask ONE specific question that:
1. Fits the current phase (Narrative)
2. Targets a gap (summer programs)
3. Explores potential indicators (growth, resilience)
4. Helps identify narrative hooks for essays
```

**Key Insight**: This context contains **data-driven intelligence** from 5 different intelligence types, giving Claude a structured view of:
- What we know (facts)
- What we don't know (gaps)
- How good our data is (quality score)
- Student's potential (indicators)
- What to ask next (recommendations)

---

#### **STEP 8: Call Claude LLM** (Lines 161-162)

```python
# STEP 8: Call Claude
messages = [{"role": "user", "content": context + "\n\nStudent: " + user_message}]
response = await self.call_llm(messages)
```

**Method**: `call_llm()` from base_agent.py:69-85

```python
async def call_llm(self, messages: List[Dict[str, str]], max_tokens: int = 1000) -> str:
    """Call Claude API"""
    response = self.anthropic.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=max_tokens,
        messages=messages
    )

    return response.content[0].text
```

**What Happens**:
1. Intelligent context injected BEFORE user message
2. Claude sees full picture: phase, facts, gaps, quality, potential
3. Claude generates **contextually aware** response
4. Response naturally asks questions that target gaps and explore potential

**Example Claude Response**:
```
"I'd love to hear more about what you did during your summers. Many students
who are passionate about CS like you pursue summer programs, internships, or
independent projects. Did you have any experiences like that? I'm particularly
curious if there were moments where you had to overcome challenges or push
yourself outside your comfort zone."
```

**Why This Works**:
- Question targets gap (summer programs)
- Explores potential indicator (resilience)
- Fits phase 2 (narrative style)
- Natural, conversational tone

---

#### **STEP 9: Save Interaction** (Lines 164-165)

```python
# STEP 9: Save interaction
await self.save_interaction(user_message, response)
```

**What Happens**:
- User message + agent response stored in `interactions` table
- Linked to student via `student_id`
- Builds conversation history for future context

---

#### **STEP 10: Check Handover Readiness** (Lines 167-172)

```python
# STEP 10: Check handover readiness
handover_ready = (
    self.facts_collected >= 95 and
    ivy_score >= 8.5 and
    self.current_phase == 4
)
```

**What Happens**:
- Checks if assessment is complete (95+ facts, high quality, final phase)
- If ready, prepares handoff to GamePlan agent
- Passes assessment summary with all collected data

---

#### **STEP 11: Return Rich Response** (Lines 201-247)

```python
response_data = {
    "response": response,  # Claude's natural language response
    "agent": "assessment",

    # Progress tracking
    "facts_collected": self.facts_collected,
    "target_facts": self.target_facts,
    "completion_percentage": 40.0,

    # Phase info (from TYPE-080)
    "current_phase": 2,
    "phase_name": "Narrative",
    "phase_completion": 0.45,
    "recommended_question_style": "story-focused",

    # Quality (from TYPE-081)
    "ivy_score": 7.2,
    "quality_components": {...},
    "recommendations": [...],
    "gaps_remaining": 3,

    # Potential (from TYPE-083)
    "overall_potential": 0.78,
    "potential_indicators": {...},
    "narrative_hooks": [...],

    # Handover
    "handover_ready": False,

    # Debug
    "facts_extracted_this_turn": 4,
    "execution_time_ms": 1250
}

return response_data
```

**What Frontend Receives**:
- Natural language response for display
- Phase/layer tracking for progress UI
- Facts collected for progress bar
- Intelligence metadata for chips/badges

---

## Intelligence Type Execution Flow

When agent calls `await self.use_intelligence("TYPE-085", input_data)`, here's what happens:

### 1. Lookup in Registry

**File**: `backend/agents/base_agent.py:87-101`

```python
async def use_intelligence(self, type_code: str, input_data: Dict[str, Any]):
    # 1. Validate intelligence type exists
    if type_code not in self.intelligence_types:
        raise ValueError(f"Intelligence type {type_code} not loaded")

    # 2. Get intelligence instance
    intelligence = self.intelligence_types[type_code]

    # 3. Execute intelligence
    return await intelligence.execute(input_data)
```

### 2. Intelligence Type Execute Method

**File**: `backend/intelligence/types/base.py:18-27`

```python
class BaseIntelligenceType(ABC):
    @abstractmethod
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the intelligence type logic"""
        pass
```

Each intelligence type implements this method with:
- Input validation
- LLM call with specialized prompt
- Output parsing and structuring
- Error handling

### Example: TYPE-085 (Fact Extractor)

```python
class FactExtractor(BaseIntelligenceType):
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        message = input_data["message"]
        history = input_data.get("conversation_history", {})

        # Build specialized extraction prompt
        prompt = f"""Extract structured facts from this student message.

Message: {message}

Extract facts with this structure:
- tier: vital/important/nice-to-have
- category: academic/extracurricular/personal/target_universities
- fact_type: gpa/test_score/activity/etc
- value: actual value
- confidence: 0.0-1.0
- evidence: exact quote from message

Return JSON array of facts."""

        # Call LLM with specialized prompt
        response = await self.call_llm([{"role": "user", "content": prompt}])

        # Parse JSON response
        facts = json.loads(response)

        # Return structured output
        return {"facts": facts}
```

**Key Principle**: Each intelligence type is a **specialized LLM call** with:
- Domain-specific prompt
- Structured input/output
- Consistent interface

---

## Complete Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│ USER ENTERS PROMPT: "I'm interested in computer science..."     │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ API ENDPOINT: POST /api/assessment/message                       │
│ File: backend/api/routers/assessment.py:31                      │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ AGENT INITIALIZATION                                             │
│ - Load memory system (PostgreSQL/Redis/Pinecone)                │
│ - Load Claude API client                                         │
│ - Load intelligence types (TYPE-080, 081, 082, 083, 085)        │
│ File: backend/agents/base_agent.py:27-47                        │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 1: FACT EXTRACTION (TYPE-085)                              │
│ Input: User message                                              │
│ Process: LLM extracts structured facts                           │
│ Output: [{tier, category, fact_type, value, confidence}]        │
│ File: backend/agents/assessment_agent.py:40-52                  │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 2: STORE FACTS                                             │
│ Action: INSERT INTO vital_facts (student_id, tier, value, ...)  │
│ Result: facts_collected = 4 (was 0)                             │
│ File: backend/agents/assessment_agent.py:54-69                  │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 3: PHASE DETERMINATION (TYPE-080)                          │
│ Input: facts_collected=4, target=105, turns=1                   │
│ Process: LLM determines phase based on progress                 │
│ Output: {phase: 1, name: "Discovery", completion: 0.04}         │
│ File: backend/agents/assessment_agent.py:71-93                  │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 4: QUALITY CALCULATION (TYPE-081)                          │
│ Input: all_facts (4 facts)                                      │
│ Process: LLM scores fact quality/completeness                   │
│ Output: {ivy_score: 2.5, components: {...}, recommendations}    │
│ File: backend/agents/assessment_agent.py:95-117                 │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 5: GAP ANALYSIS (TYPE-082)                                 │
│ Input: all_facts                                                 │
│ Process: LLM identifies missing critical information            │
│ Output: {gaps: [{category, description, priority}]}             │
│ File: backend/agents/assessment_agent.py:119-127                │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 6: POTENTIAL EXTRACTION (TYPE-083)                         │
│ Input: all_facts + conversation_history                         │
│ Process: LLM identifies Ivy League potential indicators         │
│ Output: {potential: 0.65, indicators: {...}, narrative_hooks}   │
│ File: backend/agents/assessment_agent.py:129-149                │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 7: BUILD INTELLIGENT CONTEXT                               │
│ Combines:                                                        │
│ - Phase data (from TYPE-080)                                    │
│ - Quality score (from TYPE-081)                                 │
│ - Gaps (from TYPE-082)                                          │
│ - Potential indicators (from TYPE-083)                          │
│ - All facts                                                      │
│ Output: Rich structured prompt (400+ lines)                     │
│ File: backend/agents/assessment_agent.py:302-356                │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 8: CALL CLAUDE LLM                                         │
│ Input: Intelligent context + user message                       │
│ Model: claude-sonnet-4-20250514                                 │
│ Process: Claude generates natural language response             │
│ Output: Conversational question targeting gaps                  │
│ File: backend/agents/base_agent.py:69-85                        │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 9: SAVE INTERACTION                                        │
│ Action: INSERT INTO interactions (student_id, user_msg, bot_msg)│
│ Result: Conversation history persisted                          │
│ File: backend/agents/assessment_agent.py:164-165                │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 10: CHECK HANDOVER                                         │
│ Condition: facts >= 95 AND ivy_score >= 8.5 AND phase == 4      │
│ Result: handover_ready = False (only 4 facts so far)            │
│ File: backend/agents/assessment_agent.py:167-198                │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEP 11: RETURN RICH RESPONSE                                   │
│ {                                                                │
│   response: "I'd love to understand what sparked...",            │
│   facts_collected: 4,                                            │
│   phase: 1,                                                      │
│   layer: 1,                                                      │
│   ivy_score: 2.5,                                                │
│   potential_indicators: {...},                                   │
│   intelligence_traces: [...]                                     │
│ }                                                                │
│ File: backend/agents/assessment_agent.py:201-247                │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ API RESPONSE                                                     │
│ Frontend receives JSON with response + metadata                 │
│ File: backend/api/routers/assessment.py:64-75                   │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ FRONTEND DISPLAY                                                 │
│ - Message: "I'd love to understand what sparked..."              │
│ - Phase: "Phase 1/4 • Layer 1/27"                                │
│ - Progress: "4/105 facts" (progress bar)                         │
│ - Intelligence chips: TYPE-085, TYPE-080, TYPE-081, TYPE-082... │
│ File: frontend/app/assessment/page.tsx                          │
└──────────────────────────────────────────────────────────────────┘
```

---

## Intelligence Types Used by Assessment Agent

| Type Code | Name | Purpose | When Called |
|-----------|------|---------|-------------|
| **TYPE-085** | Fact Extractor | Extract structured facts from user message | Every turn (Step 1) |
| **TYPE-080** | Four Phase Flow | Determine current assessment phase (1-4) | Every turn (Step 3) |
| **TYPE-081** | Ivy Score Calculation | Calculate quality/completeness of facts | Every turn (Step 4) |
| **TYPE-082** | Gap Analysis Engine | Identify missing critical information | Every turn (Step 5) |
| **TYPE-083** | Potential Indicator Extraction | Analyze Ivy League potential indicators | Every turn (Step 6) |
| **TYPE-084** | Question Flow Controller | Determine next question strategy | On-demand |
| **TYPE-086** | Gap Priority Analyzer | Prioritize which gaps to address first | On-demand |
| **TYPE-087** | Response Analyzer | Analyze quality of student responses | On-demand |
| **TYPE-088** | Assessment Quality Gate | Validate assessment completion | Before handover |

---

## How Intelligence Types Use LLM

Each intelligence type is **NOT hardcoded logic** - it uses the LLM with specialized prompts:

### Example: TYPE-081 (Ivy Score Calculation)

**Without Intelligence Type (naive approach)**:
```python
# ❌ BAD: Hardcoded scoring
def calculate_score(facts):
    return len(facts) / 105 * 10  # Just count facts
```

**With Intelligence Type (smart approach)**:
```python
# ✅ GOOD: LLM-based intelligent scoring
class IvyScoreCalculation(BaseIntelligenceType):
    async def execute(self, input_data):
        facts = input_data["facts"]

        prompt = f"""You are an expert college admissions analyst.

Calculate an Ivy League readiness score (0-10) based on these {len(facts)} facts:

{json.dumps(facts, indent=2)}

Consider:
1. Fact count (target: 105)
2. Tier distribution (vital vs nice-to-have)
3. Category completeness (academic, EC, personal, etc.)
4. Confidence levels (high confidence = better)

Return JSON:
{{
    "ivy_score": 7.2,
    "components": {{
        "fact_count_score": 6.5,
        "tier_distribution_score": 7.8,
        "category_completeness_score": 7.0,
        "confidence_score": 7.5
    }},
    "recommendations": [
        "Collect more facts about X",
        "Need higher confidence on Y"
    ]
}}"""

        response = await self.call_llm([{"role": "user", "content": prompt}])
        return json.loads(response)
```

**Key Difference**:
- Intelligence type uses **LLM reasoning** to evaluate quality
- Not just counting - analyzing distribution, completeness, confidence
- Provides actionable recommendations
- Adapts to different student profiles

---

## Why This Architecture Works

### 1. Separation of Concerns
- **Intelligence types**: Domain logic (facts, gaps, scoring)
- **LLM**: Natural language generation
- **Memory**: Data persistence
- **Agent**: Orchestration

### 2. Composability
- Agent chains multiple intelligence types
- Each type outputs structured data
- Next type consumes previous outputs
- LLM gets synthesized context

### 3. Traceability
- Every intelligence invocation logged
- Frontend shows which types were used
- Debug what drove specific responses
- Improve individual intelligence types independently

### 4. Data-Driven Responses
- LLM doesn't guess what to ask
- Intelligence types analyze gaps → LLM asks about gaps
- Quality score low? → LLM focuses on depth
- Phase 2? → LLM shifts to narrative style

### 5. Progressive Building
- Facts accumulate: 0 → 4 → 10 → 42 → 95 → 105
- Phase transitions automatically: 1 → 2 → 3 → 4
- Quality improves: 2.5 → 5.0 → 7.5 → 9.0
- Context gets richer with each turn

---

## Example: Full Turn Walkthrough

### Turn 1

**User Input**: "Hi, I'm interested in computer science and want to apply to top universities."

**STEP 1 - TYPE-085 (Fact Extraction)**:
```json
{
  "facts": [
    {"tier": "vital", "category": "academic", "fact_type": "intended_major",
     "value": "Computer Science", "confidence": 0.95},
    {"tier": "important", "category": "target_universities", "fact_type": "tier_preference",
     "value": "Top-tier universities", "confidence": 0.90}
  ]
}
```
Result: 2 facts stored

**STEP 2**: Facts stored in database, facts_collected = 2

**STEP 3 - TYPE-080 (Phase Determination)**:
```json
{
  "current_phase": 1,
  "phase_name": "Discovery",
  "completion_percentage": 1.9,
  "recommended_question_style": "exploratory",
  "focus_areas": ["academic background", "initial interests", "basic profile"]
}
```

**STEP 4 - TYPE-081 (Quality Score)**:
```json
{
  "ivy_score": 1.5,
  "components": {
    "fact_count_score": 1.9,
    "tier_distribution_score": 2.0,
    "category_completeness_score": 1.0,
    "confidence_score": 1.5
  },
  "recommendations": [
    "Need GPA and test scores",
    "Missing extracurricular activities",
    "No information about awards/achievements"
  ]
}
```

**STEP 5 - TYPE-082 (Gap Analysis)**:
```json
{
  "gaps": [
    {"category": "academic", "description": "GPA unknown", "priority": "high"},
    {"category": "academic", "description": "Test scores missing", "priority": "high"},
    {"category": "extracurricular", "description": "No activities mentioned", "priority": "high"}
  ]
}
```

**STEP 6 - TYPE-083 (Potential Indicators)**:
```json
{
  "overall_potential": 0.45,
  "indicators": {
    "intellectual_curiosity": {"score": 0.60, "evidence": "Expressed interest in CS"},
    "growth_trajectory": {"score": 0.30, "evidence": "Insufficient data"},
    "resilience": {"score": 0.30, "evidence": "No evidence yet"}
  },
  "narrative_hooks": []
}
```

**STEP 7**: Build context combining all intelligence data

**STEP 8 - Call Claude**:
```
Claude receives:
---
ASSESSMENT PHASE: Discovery (Phase 1/4)
PROGRESS: 2/105 facts (1.9%)
QUALITY SCORE: 1.5/10.0 (Low)
POTENTIAL SCORE: 0.45/1.00

TOP GAPS:
- GPA unknown
- Test scores missing
- No activities mentioned

RECOMMENDATIONS:
- Need GPA and test scores
- Missing extracurricular activities

Ask ONE question targeting gaps.

Student: Hi, I'm interested in computer science...
---

Claude generates:
"Hi there! It's great to meet you, and I'm excited to help you navigate
your path to top computer science programs. I'd love to understand what
initially sparked your passion for computer science. Was there a specific
moment, project, or problem you encountered that made you think 'this is
what I want to dive deep into'?"
```

**STEP 9**: Save interaction to database

**STEP 10**: Check handover (False - only 2 facts)

**STEP 11**: Return response with metadata

**Frontend Displays**:
- Message: Claude's response
- Progress: "2/105 facts (1.9%)"
- Phase: "Phase 1/4 • Layer 1/27"
- Intelligence chips: TYPE-085, TYPE-080, TYPE-081, TYPE-082, TYPE-083

---

## Key Takeaway

**The agent is NOT just calling Claude directly.** It's running a sophisticated **7-step intelligence pipeline** that:

1. Extracts structured data (TYPE-085)
2. Stores facts progressively in database
3. Determines conversation phase (TYPE-080)
4. Scores data quality (TYPE-081)
5. Identifies gaps (TYPE-082)
6. Analyzes potential (TYPE-083)
7. Synthesizes all intelligence into rich context
8. **THEN** calls Claude with intelligent context

This ensures:
- ✅ Responses are data-driven, not random
- ✅ Questions target actual gaps, not guesses
- ✅ Progress is measurable (105-fact goal)
- ✅ Quality is tracked (Ivy Score)
- ✅ Handoffs happen at right time (95+ facts, 8.5+ score, phase 4)
- ✅ Every decision is traceable (intelligence logs)

**The LLM (Claude) is used BOTH**:
- **Inside intelligence types**: For domain-specific analysis (fact extraction, gap analysis, scoring)
- **In main agent**: For natural language response generation

This creates a **hybrid system** where specialized intelligence + general intelligence work together.
