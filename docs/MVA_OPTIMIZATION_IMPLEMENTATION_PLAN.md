# MVA Optimization - Complete Implementation Plan

**Version:** v3.2.0 (MVA Optimization)
**Date:** 2025-11-17
**Goal:** Reduce assessment friction from 30+ minutes to 10-15 minutes while maintaining intelligence

---

## Executive Summary

### The Problem
- Current assessment asks 75+ facts across 4 phases
- Students feel interrogated and overwhelmed
- "I told you already" frustration
- Takes 30-45 minutes to complete

### The Solution
- Focus on 6 MVA (Minimum Viable Assessment) facts
- Add escape hatches (skip, defer, redirect)
- Show simple progress (3 of 6, not Phase 1 Layer 3)
- Pre-fill from intake form
- Allow strategy discussion after 4 of 6 MVA facts

### The Result
- Assessment completes in 10-15 minutes
- User feels in control
- Same intelligence (TYPE-080 through 085 still execute)
- Better UX while maintaining coaching quality

---

## The 6 MVA Facts

| MVA Fact | Friendly Name | Time Estimate | Alternatives | Priority |
|----------|--------------|---------------|--------------|----------|
| `grade` | Grade Level | 30 seconds | profile_grade_level, class_year | P0 |
| `school` | School Context | 1 minute | context_educational_setting, high_school | P0 |
| `passion` | Core Passion | 3-5 minutes | interests_academic_subject, activities_project | P0 |
| `involvement` | Current Activities | 5-7 minutes | activities, extracurriculars | P1 |
| `gpa` | Academic Standing | 2 minutes | profile_gpa, gpa_unweighted | P1 |
| `dream_school` | College Goals | 2-3 minutes | target_colleges, interests_career_interest | P1 |

**Total Time:** 10-15 minutes (with conversation flow)

---

## Implementation Plan

### Phase 1: Backend Changes (TYPE-080 MVA Configuration)

#### File 1: `backend/intelligence/types/type_080_assessment_flow.py`

**Change 1.1: Add MVA Configuration**

**Location:** After line 107 (in `__init__` method)

```python
def __init__(self, intelligence_data=None):
    # ... existing initialization code ...

    super().__init__(metadata)

    # ✅ NEW: MVA (Minimum Viable Assessment) Configuration
    self.MVA_FACTS = {
        "grade": {
            "priority": "P0",
            "friendly_name": "Grade Level",
            "time_estimate": "30 seconds",
            "skip_after_attempts": 2,
            "alternatives": ["profile_grade_level", "class_year", "grade_level"],
            "intake_field": "grade",  # Maps to intake form field
            "fact_kind": "profile_grade_level"
        },
        "school": {
            "priority": "P0",
            "friendly_name": "School Context",
            "time_estimate": "1 minute",
            "skip_after_attempts": 2,
            "alternatives": ["context_educational_setting", "high_school", "school_name"],
            "intake_field": "school_name",
            "fact_kind": "context_educational_setting"
        },
        "passion": {
            "priority": "P0",
            "friendly_name": "Core Passion",
            "time_estimate": "3-5 minutes",
            "skip_after_attempts": 3,
            "alternatives": ["interests_academic_subject", "interests_career_interest", "activities_project"],
            "intake_field": "top_interests",
            "fact_kind": "interests_academic_subject"
        },
        "involvement": {
            "priority": "P1",
            "friendly_name": "Current Activities",
            "time_estimate": "5-7 minutes",
            "skip_after_attempts": 3,
            "alternatives": ["activities", "extracurriculars", "current_activities", "activities_project"],
            "intake_field": "biggest_concern",  # Can infer from concerns
            "fact_kind": "activities_project"
        },
        "gpa": {
            "priority": "P1",
            "friendly_name": "Academic Standing",
            "time_estimate": "2 minutes",
            "skip_after_attempts": 2,
            "alternatives": ["profile_gpa", "gpa_unweighted", "gpa_weighted"],
            "intake_field": "gpa_range",
            "fact_kind": "gpa_unweighted"
        },
        "dream_school": {
            "priority": "P1",
            "friendly_name": "College Goals",
            "time_estimate": "2-3 minutes",
            "skip_after_attempts": 3,
            "alternatives": ["target_colleges", "dream_schools", "college_list"],
            "intake_field": "has_dream_school",
            "fact_kind": "interests_career_interest"
        }
    }

    # Track attempts per MVA fact
    self.mva_attempts = {key: 0 for key in self.MVA_FACTS.keys()}
    self.mva_skipped = set()  # Track which MVA facts user skipped
    self.mva_deferred = set()  # Track which MVA facts user deferred
```

**Change 1.2: Modify Phase Requirements to be MVA-Focused**

**Location:** Replace lines 109-153 (existing PHASE_REQUIREMENTS)

```python
# ✅ MODIFIED: MVA-focused phase requirements
self.PHASE_REQUIREMENTS = {
    AssessmentPhase.DISCOVERY: {
        "required_data": ["grade", "school", "passion"],  # Only 3 P0 MVA facts
        "optional_data": ["personality_type", "friend_group_size", "career_goals"],
        "completion_threshold": 0.66,  # 2 of 3 is enough to progress
        "friendly_name": "Getting to Know You"
    },
    AssessmentPhase.NARRATIVE: {
        "required_data": ["involvement", "gpa"],  # 2 P1 MVA facts
        "optional_data": ["unique_experiences", "core_values", "challenges_overcome"],
        "completion_threshold": 0.5,  # 1 of 2 is enough
        "friendly_name": "Understanding Your Journey"
    },
    AssessmentPhase.STRATEGY: {
        "required_data": ["dream_school"],  # Last MVA fact
        "optional_data": ["target_schools", "academic_gaps", "ec_gaps", "awards_gaps"],
        "completion_threshold": 0.5,  # Very flexible
        "friendly_name": "Planning Your Path"
    },
    AssessmentPhase.TIME: {
        "required_data": [],  # All optional
        "optional_data": ["weekly_schedule", "time_constraints", "available_hours"],
        "completion_threshold": 0.0,  # Can complete with 0
        "friendly_name": "Execution Planning"
    }
}
```

**Change 1.3: Add MVA Checking Helper**

**Location:** After line 322 (after `_has_semantic_match` method)

```python
def _check_mva_collected(self, facts: Dict[str, Any]) -> Dict[str, bool]:
    """
    Check which MVA facts have been collected

    Returns dict mapping MVA key → collected status
    """
    mva_status = {}

    for mva_key, mva_config in self.MVA_FACTS.items():
        # Check if we have this fact or any alternative
        has_fact = any(
            self._has_semantic_match(alt, facts)
            for alt in mva_config['alternatives']
        )

        # Also check if it was populated from intake
        if not has_fact and mva_config.get('intake_field'):
            # Check if intake data exists
            intake_field = mva_config['intake_field']
            has_fact = intake_field in facts and facts[intake_field]

        mva_status[mva_key] = has_fact

    return mva_status

def _get_mva_completion_count(self, facts: Dict[str, Any]) -> int:
    """Get count of collected MVA facts"""
    mva_status = self._check_mva_collected(facts)
    return sum(1 for collected in mva_status.values() if collected)

def _can_skip_to_strategy(self, facts: Dict[str, Any]) -> bool:
    """Check if enough MVA facts collected to skip ahead"""
    mva_count = self._get_mva_completion_count(facts)
    # Need 4 of 6 MVA facts to unlock strategy discussion
    return mva_count >= 4
```

**Change 1.4: Modify Question Generation to Respect Attempts**

**Location:** Replace `_generate_adaptive_questions` method (lines 328-365)

```python
def _generate_adaptive_questions(
    self,
    current_phase: AssessmentPhase,
    phase_statuses: Dict[AssessmentPhase, Dict[str, Any]],
    facts: Dict[str, Any]
) -> List[AdaptiveQuestion]:
    """
    Generate adaptive questions with MVA focus and attempt tracking
    """
    current_status = phase_statuses[current_phase]
    missing_data = current_status["missing_data"]

    if not missing_data:
        logger.info(f"[TYPE-080] No missing data for {current_phase.value}")
        return []

    questions = []

    # ✅ MODIFIED: Generate questions with attempt awareness
    for data_key in missing_data[:3]:  # Still top 3
        # Check if this is an MVA fact
        if data_key in self.MVA_FACTS:
            mva_config = self.MVA_FACTS[data_key]

            # Check attempts
            attempts = self.mva_attempts.get(data_key, 0)

            # Skip if exceeded max attempts
            if attempts >= mva_config['skip_after_attempts']:
                logger.info(f"[TYPE-080] Skipping {data_key} - exceeded {attempts} attempts")
                continue

            # Skip if user explicitly skipped
            if data_key in self.mva_skipped:
                logger.info(f"[TYPE-080] Skipping {data_key} - user skipped")
                continue

        # Get question from question bank
        question_data = self.QUESTION_BANK.get(current_phase, {}).get(data_key)

        if question_data:
            # Increment attempt counter for MVA facts
            if data_key in self.MVA_FACTS:
                self.mva_attempts[data_key] = attempts + 1

            questions.append(
                create_question(
                    text=question_data["question"],
                    category=question_data["category"],
                    priority=QuestionPriority.P0 if question_data["priority"] == "P0" else QuestionPriority.P1,
                    rationale=question_data["rationale"],
                    metadata={
                        "data_key": data_key,
                        "phase": current_phase.value,
                        "attempts": self.mva_attempts.get(data_key, 0),
                        "is_mva": data_key in self.MVA_FACTS,
                        "can_skip": data_key in self.MVA_FACTS,
                        "time_estimate": self.MVA_FACTS.get(data_key, {}).get('time_estimate', 'a few minutes')
                    }
                )
            )

    return questions
```

---

### Phase 2: Assessment Agent Changes (Escape Hatches & Progress)

#### File 2: `backend/agents/assessment_agent_v2.py`

**Change 2.1: Add MVA Progress Tracking**

**Location:** After line 800 (after fact extraction section)

```python
def _get_user_friendly_progress(self, facts: FactSet) -> Dict[str, Any]:
    """
    Generate user-friendly progress info (not technical phases/layers)

    Returns simple progress like "3 of 6 questions" instead of "Phase 1 Layer 3"
    """
    if not hasattr(self, 'type_080') or not self.type_080:
        # TYPE-080 not loaded yet
        return {
            'progress_percentage': 0,
            'mva_collected': 0,
            'mva_total': 6,
            'status_message': 'Starting assessment...',
            'simple_format': '0 of 6 questions',
            'can_skip_to_strategy': False,
            'mva_status': {}
        }

    # Get MVA status from TYPE-080
    facts_dict = self._facts_to_dict(facts)
    mva_status_bool = self.type_080._check_mva_collected(facts_dict)

    # Build detailed status
    mva_status = {}
    mva_collected = 0

    for mva_key, collected in mva_status_bool.items():
        mva_config = self.type_080.MVA_FACTS[mva_key]
        mva_status[mva_key] = {
            'collected': collected,
            'friendly_name': mva_config['friendly_name'],
            'priority': mva_config['priority'],
            'time_estimate': mva_config['time_estimate']
        }

        if collected:
            mva_collected += 1

    # Calculate progress
    total_mva = len(self.type_080.MVA_FACTS)
    progress_pct = (mva_collected / total_mva) * 100

    # Generate friendly status message
    if mva_collected < 3:
        status_msg = f"Getting to know you ({mva_collected} of {total_mva} basics)"
    elif mva_collected < 5:
        status_msg = f"Learning about your goals ({mva_collected} of {total_mva} topics)"
    elif mva_collected < 6:
        status_msg = f"Almost done with basics! ({mva_collected} of {total_mva})"
    else:
        status_msg = f"Core assessment complete! ({mva_collected} of {total_mva})"

    return {
        'progress_percentage': round(progress_pct, 1),
        'mva_collected': mva_collected,
        'mva_total': total_mva,
        'status_message': status_msg,
        'mva_status': mva_status,
        'simple_format': f"{mva_collected} of {total_mva} questions",
        'can_skip_to_strategy': mva_collected >= 4,  # 4 of 6 allows skip
        'estimated_time_remaining': self._estimate_time_remaining(mva_status)
    }

def _estimate_time_remaining(self, mva_status: Dict) -> str:
    """Estimate time remaining based on uncollected MVA facts"""
    total_minutes = 0

    for mva_key, status in mva_status.items():
        if not status['collected']:
            # Parse time estimate (e.g., "3-5 minutes" → 4 minutes avg)
            time_str = status['time_estimate']
            if '-' in time_str:
                # Range like "3-5 minutes"
                parts = time_str.split('-')
                min_time = int(''.join(filter(str.isdigit, parts[0])))
                max_time = int(''.join(filter(str.isdigit, parts[1])))
                avg_time = (min_time + max_time) / 2
            else:
                # Single value like "2 minutes"
                avg_time = int(''.join(filter(str.isdigit, time_str)))

            total_minutes += avg_time

    if total_minutes < 1:
        return "Almost done!"
    elif total_minutes < 5:
        return f"About {int(total_minutes)} minutes left"
    else:
        return f"About {int(total_minutes)} minutes remaining"

def _facts_to_dict(self, facts: FactSet) -> Dict[str, Any]:
    """Convert FactSet to dict for TYPE-080"""
    facts_dict = {}
    for fact in facts.facts:
        facts_dict[fact.kind] = fact.value
    return facts_dict
```

**Change 2.2: Add Escape Hatch Detection**

**Location:** After progress tracking methods (after Change 2.1)

```python
async def _detect_escape_request(
    self,
    message: str,
    conversation_history: List[Dict]
) -> Optional[str]:
    """
    Detect if user wants to skip, defer, or redirect

    Returns: "skip", "defer", "redirect", or None
    """
    message_lower = message.lower().strip()

    # Skip patterns
    skip_phrases = [
        "skip", "pass", "next question", "move on", "don't know",
        "not sure", "can't answer", "rather not say"
    ]

    # Defer patterns
    defer_phrases = [
        "later", "come back", "think about it", "answer later",
        "not ready", "need time"
    ]

    # Redirect patterns
    redirect_phrases = [
        "can we talk about", "i want to discuss", "instead",
        "what about", "i'd rather", "more interested in"
    ]

    # Check patterns
    for phrase in skip_phrases:
        if phrase in message_lower:
            return "skip"

    for phrase in defer_phrases:
        if phrase in message_lower:
            return "defer"

    for phrase in redirect_phrases:
        if phrase in message_lower:
            return "redirect"

    # Check for very short answers after repeated asks
    if len(message) < 10:
        # Check if same question asked 2+ times
        recent_agent_messages = [
            msg['content'] for msg in conversation_history[-6:]
            if msg['role'] == 'assistant'
        ]

        # If last 2 agent messages were similar (same question), user is stuck
        if len(recent_agent_messages) >= 2:
            if self._messages_similar(recent_agent_messages[-1], recent_agent_messages[-2]):
                return "skip"  # Infer user wants to skip

    return None

def _messages_similar(self, msg1: str, msg2: str) -> bool:
    """Check if two messages are similar (same question)"""
    # Simple similarity: check if key phrases match
    words1 = set(msg1.lower().split())
    words2 = set(msg2.lower().split())

    # Jaccard similarity
    intersection = words1 & words2
    union = words1 | words2

    similarity = len(intersection) / len(union) if union else 0

    return similarity > 0.7  # 70% word overlap = same question
```

**Change 2.3: Add Escape Hatch Handlers**

**Location:** After escape detection (after Change 2.2)

```python
async def _handle_escape_request(
    self,
    escape_type: str,
    current_question: Optional[str],
    state: RequestStateManager
) -> str:
    """
    Handle user's escape hatch request gracefully
    """

    if escape_type == "skip":
        # Mark current MVA fact as skipped
        if current_question and hasattr(self, 'type_080'):
            # Find which MVA fact this question relates to
            for mva_key, mva_config in self.type_080.MVA_FACTS.items():
                if any(alt in current_question.lower() for alt in mva_config['alternatives']):
                    self.type_080.mva_skipped.add(mva_key)
                    logger.info(f"[ESCAPE] User skipped MVA fact: {mva_key}")
                    break

        # Get next question
        response = "No problem! Let's move forward. "

        # Check if can skip to strategy
        facts = await state.get_facts()
        progress = self._get_user_friendly_progress(facts)

        if progress['can_skip_to_strategy']:
            response += "We've covered enough basics to start talking about your college strategy! What schools are you considering?"
        else:
            response += await self._get_next_mva_question(state, skip_current=True)

        return response

    elif escape_type == "defer":
        # Mark as deferred
        if current_question and hasattr(self, 'type_080'):
            for mva_key in self.type_080.MVA_FACTS.keys():
                if any(alt in current_question.lower() for alt in self.type_080.MVA_FACTS[mva_key]['alternatives']):
                    self.type_080.mva_deferred.add(mva_key)
                    logger.info(f"[ESCAPE] User deferred MVA fact: {mva_key}")
                    break

        response = "Absolutely! We can come back to that when you're ready. Let's talk about something else in the meantime. "
        response += await self._get_next_mva_question(state, skip_current=True)

        return response

    elif escape_type == "redirect":
        # User wants to discuss something specific
        response = """I hear you! Let's focus on what's important to you right now.

What would you like to talk about? We can discuss:
• Your college goals and dream schools
• Your passions and what makes you excited
• Your activities and what you spend time on
• Challenges you've overcome
• Or anything else on your mind!

What feels most important to discuss?"""

        return response

    return "Let's continue..."

async def _get_next_mva_question(
    self,
    state: RequestStateManager,
    skip_current: bool = False
) -> str:
    """
    Get next MVA question, skipping current if requested
    """
    if not hasattr(self, 'type_080'):
        return "Tell me more about yourself."

    facts = await state.get_facts()
    facts_dict = self._facts_to_dict(facts)

    # Get uncollected MVA facts
    mva_status = self.type_080._check_mva_collected(facts_dict)
    uncollected = [
        mva_key for mva_key, collected in mva_status.items()
        if not collected
        and mva_key not in self.type_080.mva_skipped
        and mva_key not in self.type_080.mva_deferred
    ]

    if not uncollected:
        # All MVA facts collected!
        return "We've covered the essentials! Let's dive deeper into your college strategy."

    # Get next MVA question
    next_mva_key = uncollected[0]
    question = self.type_080.QUESTION_BANK.get(
        AssessmentPhase.DISCOVERY, {}
    ).get(next_mva_key, {}).get('question', "Tell me more.")

    return question
```

**Change 2.4: Integrate Escape Detection into Main Flow**

**Location:** In `generate_response` method, after fact extraction (around line 805)

```python
async def generate_response(self, query: AgentQuery, state: RequestStateManager) -> str:
    """Generate response using hybrid architecture"""

    # ... existing code for loading state, extracting facts ...

    # ========================================================================
    # ✅ NEW: Check for escape hatches BEFORE orchestration
    # ========================================================================

    escape_type = await self._detect_escape_request(
        query.message,
        self.conversation_history
    )

    if escape_type:
        logger.info(f"[ESCAPE] Detected escape request: {escape_type}")

        # Get current question (last agent message)
        current_question = None
        if self.conversation_history:
            last_agent_msg = next(
                (msg['content'] for msg in reversed(self.conversation_history) if msg['role'] == 'assistant'),
                None
            )
            current_question = last_agent_msg

        # Handle escape
        escape_response = await self._handle_escape_request(
            escape_type,
            current_question,
            state
        )

        # Store conversation
        await self._store_conversation_turn(query.student_id, query.message, escape_response)

        # Build citations
        response_with_citations = await self._build_citations(escape_response, facts)

        return response_with_citations

    # ... continue with normal orchestration flow ...
```

---

### Phase 3: Intake Form Integration

#### File 3: Create `backend/api/routes/intake.py`

```python
"""
Intake Form API Routes

Handles pre-assessment intake form submission and pre-filling of MVA facts.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from typing import List, Optional
import logging

from primitives.fact_store import get_fact_store
from database import execute_one, execute_update

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/intake", tags=["intake"])


class IntakeFormData(BaseModel):
    """Intake form submission data"""

    # Auto-filled from payment
    name: str
    email: EmailStr

    # Quick dropdowns (5 seconds each)
    grade: str  # "9th", "10th", "11th", "12th"
    school_type: str  # "Public", "Private", "Boarding", "Other"
    school_name: Optional[str] = None  # Optional - can ask later
    gpa_range: str  # "4.0+", "3.5-4.0", "3.0-3.5", "Below 3.0", "Not Sure"

    # Smart multi-select
    top_interests: List[str]  # ["STEM", "Humanities", "Arts", "Business", "Undecided"]

    # Slider
    extracurricular_count: int  # 0-10+

    # Yes/No/Maybe
    has_dream_school: str  # "Yes", "No", "Exploring"

    # One open field
    biggest_concern: str  # Free text, 1-2 sentences


@router.post("/submit")
async def submit_intake_form(data: IntakeFormData):
    """
    Process intake form and pre-populate MVA facts

    This drastically reduces assessment time by pre-filling 4-5 of 6 MVA facts
    """
    try:
        # Generate student_id from email (or get from auth)
        student_id = f"student-{data.email.split('@')[0]}"

        # Get fact store
        fact_store = get_fact_store()

        # Map intake data to MVA facts
        facts_to_store = []

        # 1. Grade (MVA fact: grade)
        grade_map = {
            "9th": "9",
            "10th": "10",
            "11th": "11",
            "12th": "12"
        }
        if data.grade in grade_map:
            facts_to_store.append({
                'kind': 'profile_grade_level',
                'value': grade_map[data.grade],
                'confidence': 1.0,
                'extraction_source': 'intake_form'
            })

        # 2. School (MVA fact: school) - if provided
        if data.school_name:
            facts_to_store.append({
                'kind': 'context_educational_setting',
                'value': data.school_name,
                'confidence': 1.0,
                'extraction_source': 'intake_form'
            })

        # 3. GPA (MVA fact: gpa)
        gpa_map = {
            "4.0+": "4.0",
            "3.5-4.0": "3.75",
            "3.0-3.5": "3.25",
            "Below 3.0": "2.8",
            "Not Sure": None
        }
        if data.gpa_range in gpa_map and gpa_map[data.gpa_range]:
            facts_to_store.append({
                'kind': 'gpa_unweighted',
                'value': gpa_map[data.gpa_range],
                'confidence': 0.8,  # Lower confidence - it's a range
                'extraction_source': 'intake_form'
            })

        # 4. Interests (MVA fact: passion)
        for interest in data.top_interests:
            if interest != "Undecided":
                facts_to_store.append({
                    'kind': 'interests_academic_subject',
                    'value': interest,
                    'confidence': 0.9,
                    'extraction_source': 'intake_form'
                })

        # 5. Dream school (MVA fact: dream_school)
        if data.has_dream_school == "Yes":
            # Mark that they have dream schools (will ask which ones)
            facts_to_store.append({
                'kind': 'context_goal',
                'value': 'has_dream_schools',
                'confidence': 0.9,
                'extraction_source': 'intake_form'
            })

        # 6. Extract from biggest_concern using LLM
        if data.biggest_concern:
            # This could reveal activities, challenges, values
            # Store as context for now, let assessment agent extract
            facts_to_store.append({
                'kind': 'context_current_situation',
                'value': data.biggest_concern,
                'confidence': 0.7,
                'extraction_source': 'intake_form'
            })

        # Store all facts
        for fact_data in facts_to_store:
            await fact_store.store_fact(
                student_id=student_id,
                kind=fact_data['kind'],
                value=fact_data['value'],
                confidence=fact_data['confidence'],
                extraction_source=fact_data['extraction_source']
            )

        logger.info(
            f"[INTAKE] Stored {len(facts_to_store)} facts for {student_id} from intake form"
        )

        # Create conversation_state record
        await _init_conversation_state(student_id)

        return {
            "success": True,
            "student_id": student_id,
            "facts_populated": len(facts_to_store),
            "message": f"Pre-filled {len(facts_to_store)} facts from intake form. Assessment ready to start!"
        }

    except Exception as e:
        logger.error(f"[INTAKE] Error processing form: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


async def _init_conversation_state(student_id: str):
    """Initialize conversation_state for new student"""
    query = """
        INSERT INTO conversation_state (
            student_id, current_phase, current_layer,
            facts_collected, message_count, welcome_sent
        )
        VALUES ($1, 1, 1, 0, 0, false)
        ON CONFLICT (student_id) DO NOTHING
    """
    await execute_update(query, student_id)


@router.get("/prefill/{student_id}")
async def get_prefilled_facts(student_id: str):
    """
    Get which MVA facts were pre-filled from intake

    Useful for frontend to show progress immediately
    """
    fact_store = get_fact_store()
    facts = await fact_store.get_facts(student_id)

    # Check which MVA facts exist
    mva_facts_found = {
        'grade': any(f.kind == 'profile_grade_level' for f in facts.facts),
        'school': any(f.kind == 'context_educational_setting' for f in facts.facts),
        'gpa': any(f.kind == 'gpa_unweighted' for f in facts.facts),
        'passion': any(f.kind == 'interests_academic_subject' for f in facts.facts),
        'involvement': any(f.kind == 'activities_project' for f in facts.facts),
        'dream_school': any(f.kind in ['target_colleges', 'context_goal'] for f in facts.facts)
    }

    count = sum(1 for v in mva_facts_found.values() if v)

    return {
        "student_id": student_id,
        "mva_prefilled": mva_facts_found,
        "total_prefilled": count,
        "progress_percentage": (count / 6) * 100,
        "message": f"{count} of 6 MVA facts pre-filled from intake form"
    }
```

**Register route in `backend/api/main.py`:**

```python
# Add to imports
from api.routes import intake

# Add to app
app.include_router(intake.router)
```

---

### Phase 4: Frontend Changes

#### File 4: Create `frontend/components/IntakeForm.tsx`

```typescript
'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';

interface IntakeFormData {
  name: string;
  email: string;
  grade: string;
  school_type: string;
  school_name?: string;
  gpa_range: string;
  top_interests: string[];
  extracurricular_count: number;
  has_dream_school: string;
  biggest_concern: string;
}

export default function IntakeForm() {
  const router = useRouter();
  const [formData, setFormData] = useState<IntakeFormData>({
    name: '',
    email: '',
    grade: '',
    school_type: '',
    school_name: '',
    gpa_range: '',
    top_interests: [],
    extracurricular_count: 0,
    has_dream_school: '',
    biggest_concern: ''
  });

  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);

    try {
      const response = await fetch('/api/intake/submit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
      });

      const result = await response.json();

      if (result.success) {
        // Redirect to assessment with pre-filled facts
        router.push(`/assessment?student_id=${result.student_id}&prefilled=${result.facts_populated}`);
      }
    } catch (error) {
      console.error('Intake form error:', error);
      alert('Failed to submit form. Please try again.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="intake-form-container">
      <div className="intake-header">
        <h1>Quick Start: Let's Get to Know You</h1>
        <p className="time-estimate">⏱️ Takes 2-3 minutes</p>
      </div>

      <form onSubmit={handleSubmit} className="intake-form">
        {/* Section 1: Auto-filled */}
        <section className="form-section">
          <h2>Your Info</h2>
          <div className="form-row">
            <input
              type="text"
              placeholder="Full Name"
              value={formData.name}
              onChange={(e) => setFormData({...formData, name: e.target.value})}
              required
            />
            <input
              type="email"
              placeholder="Email"
              value={formData.email}
              onChange={(e) => setFormData({...formData, email: e.target.value})}
              required
            />
          </div>
        </section>

        {/* Section 2: Quick dropdowns */}
        <section className="form-section">
          <h2>Academic Background</h2>

          <div className="form-field">
            <label>What grade are you in?</label>
            <select
              value={formData.grade}
              onChange={(e) => setFormData({...formData, grade: e.target.value})}
              required
            >
              <option value="">Select grade...</option>
              <option value="9th">9th Grade (Freshman)</option>
              <option value="10th">10th Grade (Sophomore)</option>
              <option value="11th">11th Grade (Junior)</option>
              <option value="12th">12th Grade (Senior)</option>
            </select>
          </div>

          <div className="form-field">
            <label>What's your current GPA range?</label>
            <select
              value={formData.gpa_range}
              onChange={(e) => setFormData({...formData, gpa_range: e.target.value})}
              required
            >
              <option value="">Select range...</option>
              <option value="4.0+">4.0+ (Perfect or near-perfect)</option>
              <option value="3.5-4.0">3.5-4.0 (Strong)</option>
              <option value="3.0-3.5">3.0-3.5 (Good)</option>
              <option value="Below 3.0">Below 3.0</option>
              <option value="Not Sure">Not sure yet</option>
            </select>
          </div>

          <div className="form-field">
            <label>School name (optional - we can ask later)</label>
            <input
              type="text"
              placeholder="e.g., Mountain House High School"
              value={formData.school_name}
              onChange={(e) => setFormData({...formData, school_name: e.target.value})}
            />
          </div>
        </section>

        {/* Section 3: Multi-select interests */}
        <section className="form-section">
          <h2>What Are You Into?</h2>
          <div className="form-field">
            <label>Select your top interests (choose all that apply)</label>
            <div className="interest-chips">
              {['STEM', 'Humanities', 'Arts', 'Business', 'Undecided'].map(interest => (
                <button
                  key={interest}
                  type="button"
                  className={`interest-chip ${formData.top_interests.includes(interest) ? 'selected' : ''}`}
                  onClick={() => {
                    const interests = formData.top_interests.includes(interest)
                      ? formData.top_interests.filter(i => i !== interest)
                      : [...formData.top_interests, interest];
                    setFormData({...formData, top_interests: interests});
                  }}
                >
                  {interest}
                </button>
              ))}
            </div>
          </div>
        </section>

        {/* Section 4: EC slider */}
        <section className="form-section">
          <h2>Activities</h2>
          <div className="form-field">
            <label>How many extracurricular activities are you involved in?</label>
            <input
              type="range"
              min="0"
              max="10"
              value={formData.extracurricular_count}
              onChange={(e) => setFormData({...formData, extracurricular_count: parseInt(e.target.value)})}
              className="ec-slider"
            />
            <div className="slider-value">{formData.extracurricular_count}+ activities</div>
          </div>
        </section>

        {/* Section 5: Dream school */}
        <section className="form-section">
          <h2>College Goals</h2>
          <div className="form-field">
            <label>Do you have dream schools in mind?</label>
            <div className="radio-group">
              {['Yes', 'No', 'Exploring'].map(option => (
                <label key={option} className="radio-option">
                  <input
                    type="radio"
                    name="has_dream_school"
                    value={option}
                    checked={formData.has_dream_school === option}
                    onChange={(e) => setFormData({...formData, has_dream_school: e.target.value})}
                    required
                  />
                  {option}
                </label>
              ))}
            </div>
          </div>
        </section>

        {/* Section 6: One open field */}
        <section className="form-section">
          <h2>What's On Your Mind?</h2>
          <div className="form-field">
            <label>In 1-2 sentences, what's your biggest college admissions worry?</label>
            <textarea
              placeholder="e.g., No extracurriculars, no honors courses, unsure of major..."
              value={formData.biggest_concern}
              onChange={(e) => setFormData({...formData, biggest_concern: e.target.value})}
              required
              rows={3}
            />
            <div className="char-count">{formData.biggest_concern.length} characters</div>
          </div>
        </section>

        <button type="submit" className="submit-btn" disabled={submitting}>
          {submitting ? 'Processing...' : 'Start My Assessment →'}
        </button>
      </form>
    </div>
  );
}
```

#### File 5: Create `frontend/components/AssessmentProgress.tsx`

```typescript
'use client';

interface MVAStatus {
  collected: boolean;
  friendly_name: string;
  priority: string;
  time_estimate: string;
}

interface ProgressData {
  progress_percentage: number;
  mva_collected: number;
  mva_total: number;
  status_message: string;
  simple_format: string;
  can_skip_to_strategy: boolean;
  mva_status: Record<string, MVAStatus>;
  estimated_time_remaining?: string;
}

interface AssessmentProgressProps {
  progressData: ProgressData;
  onSkipToStrategy?: () => void;
}

export default function AssessmentProgress({
  progressData,
  onSkipToStrategy
}: AssessmentProgressProps) {
  const {
    simple_format,
    progress_percentage,
    mva_status,
    status_message,
    can_skip_to_strategy,
    estimated_time_remaining
  } = progressData;

  return (
    <div className="assessment-progress">
      {/* Simple, friendly progress indicator */}
      <div className="progress-header">
        <div className="progress-title-row">
          <span className="progress-title">Quick Check-in</span>
          <span className="progress-count">{simple_format}</span>
        </div>
        {estimated_time_remaining && (
          <span className="time-remaining">⏱️ {estimated_time_remaining}</span>
        )}
      </div>

      {/* Visual progress bar */}
      <div className="progress-bar-container">
        <div className="progress-bar">
          <div
            className="progress-fill"
            style={{
              width: `${progress_percentage}%`,
              transition: 'width 0.3s ease'
            }}
          />
        </div>
        <span className="progress-percentage">{Math.round(progress_percentage)}%</span>
      </div>

      {/* Status message */}
      <p className="status-message">{status_message}</p>

      {/* Collapsed by default, expandable for details */}
      <details className="progress-details">
        <summary>See what we've covered</summary>
        <div className="mva-checklist">
          {Object.entries(mva_status).map(([key, status]) => (
            <div
              key={key}
              className={`mva-item ${status.collected ? 'collected' : 'pending'}`}
            >
              <span className="mva-icon">
                {status.collected ? '✓' : '⚬'}
              </span>
              <span className="mva-name">{status.friendly_name}</span>
              {!status.collected && (
                <span className="mva-time-estimate">{status.time_estimate}</span>
              )}
            </div>
          ))}
        </div>
      </details>

      {/* Skip ahead option when appropriate */}
      {can_skip_to_strategy && onSkipToStrategy && (
        <div className="skip-ahead-section">
          <p className="skip-ahead-message">
            You've shared enough for us to start strategizing!
          </p>
          <button
            className="skip-ahead-btn"
            onClick={onSkipToStrategy}
          >
            Jump to College Strategy →
          </button>
        </div>
      )}
    </div>
  );
}
```

---

## Implementation Checklist

### Backend (Python)

- [ ] **File 1:** Modify `backend/intelligence/types/type_080_assessment_flow.py`
  - [ ] Add MVA_FACTS configuration (Change 1.1)
  - [ ] Modify PHASE_REQUIREMENTS to be MVA-focused (Change 1.2)
  - [ ] Add MVA checking helpers (Change 1.3)
  - [ ] Modify question generation with attempt tracking (Change 1.4)

- [ ] **File 2:** Modify `backend/agents/assessment_agent_v2.py`
  - [ ] Add user-friendly progress tracking (Change 2.1)
  - [ ] Add escape hatch detection (Change 2.2)
  - [ ] Add escape hatch handlers (Change 2.3)
  - [ ] Integrate into main flow (Change 2.4)

- [ ] **File 3:** Create `backend/api/routes/intake.py`
  - [ ] Implement intake form submission
  - [ ] Add MVA fact pre-population
  - [ ] Add prefill status endpoint

- [ ] **File 4:** Update `backend/api/main.py`
  - [ ] Register intake router

### Frontend (TypeScript/React)

- [ ] **File 5:** Create `frontend/components/IntakeForm.tsx`
  - [ ] Build quick intake form (2-3 minutes)
  - [ ] Implement form submission
  - [ ] Add redirect to assessment

- [ ] **File 6:** Create `frontend/components/AssessmentProgress.tsx`
  - [ ] Build progress display component
  - [ ] Add skip-to-strategy button
  - [ ] Add expandable MVA checklist

- [ ] **File 7:** Update `frontend/app/assessment/page.tsx`
  - [ ] Integrate AssessmentProgress component
  - [ ] Add escape hatch button UI
  - [ ] Handle skip-to-strategy action

### Database

- [ ] **Migration:** No new tables needed (uses existing vital_facts)
- [ ] **Verification:** Test intake form → fact storage → assessment flow

---

## Testing Plan

### Test 1: Intake Form Pre-fill
```bash
# Submit intake form
curl -X POST http://localhost:8000/api/intake/submit \
  -H 'Content-Type: application/json' \
  -d '{
    "name": "Test Student",
    "email": "test@example.com",
    "grade": "10th",
    "school_type": "Public",
    "school_name": "Test High School",
    "gpa_range": "3.5-4.0",
    "top_interests": ["STEM", "Business"],
    "extracurricular_count": 5,
    "has_dream_school": "Yes",
    "biggest_concern": "Not enough leadership roles"
  }'

# Expected: 4-5 MVA facts pre-populated
```

### Test 2: MVA Progress Tracking
```bash
# Start assessment after intake
curl -X POST http://localhost:8000/api/agents/v2/chat \
  -H 'Content-Type: application/json' \
  -d '{
    "agent_type": "assessment",
    "student_id": "student-test",
    "message": ""
  }'

# Expected response includes:
# - progress_percentage: ~67% (4 of 6 MVA)
# - simple_format: "4 of 6 questions"
# - can_skip_to_strategy: true
```

### Test 3: Escape Hatch (Skip)
```bash
# User says "skip" or "not sure"
curl -X POST http://localhost:8000/api/agents/v2/chat \
  -H 'Content-Type: application/json' \
  -d '{
    "agent_type": "assessment",
    "student_id": "student-test",
    "message": "skip this question"
  }'

# Expected: Agent moves to next MVA question
```

### Test 4: Skip to Strategy
```bash
# After 4 MVA facts, user clicks "Jump to Strategy"
curl -X POST http://localhost:8000/api/agents/v2/chat \
  -H 'Content-Type: application/json' \
  -d '{
    "agent_type": "assessment",
    "student_id": "student-test",
    "message": "I want to talk about college strategy"
  }'

# Expected: Agent switches to STRATEGY phase questions
```

---

## Rollout Strategy

### Phase 1: Backend Implementation (Week 1)
- Implement TYPE-080 MVA configuration
- Add progress tracking and escape hatches
- Create intake form API
- Test with curl/Postman

### Phase 2: Frontend Integration (Week 2)
- Build IntakeForm component
- Build AssessmentProgress component
- Integrate into assessment page
- Test end-to-end flow

### Phase 3: User Testing (Week 3)
- Test with real students
- Monitor completion rates
- Collect feedback
- Iterate on UX

### Phase 4: Optimization (Week 4)
- A/B test intake form variations
- Tune escape hatch thresholds
- Optimize question wording
- Monitor MVA completion time

---

## Success Metrics

### Before MVA Optimization
- Average assessment time: 30-45 minutes
- Completion rate: ~60%
- User frustration: High ("I told you already")
- Time to first value: 30+ minutes

### After MVA Optimization (Goals)
- Average assessment time: **10-15 minutes**
- Completion rate: **85%+**
- User frustration: **Low** (escape hatches reduce friction)
- Time to first value: **2-3 minutes** (intake form pre-fills)

### Key Performance Indicators (KPIs)
- MVA completion rate (target: 90%+)
- Intake form completion time (target: <3 min)
- Escape hatch usage (monitor: should be <20%)
- Skip-to-strategy usage (monitor: expect ~30%)

---

**Version:** v3.2.0
**Status:** ✅ READY FOR IMPLEMENTATION
**Estimated Implementation Time:** 2-3 weeks
