# Assessment Agent - Complete Architecture & Data Flow

**Version:** v3.1.0
**Date:** 2025-11-17
**Purpose:** Comprehensive documentation of Assessment Agent's data model, intelligence types, fact collection requirements, and execution flow

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Fact Taxonomy - Complete Schema](#fact-taxonomy---complete-schema)
3. [Initial Student State](#initial-student-state)
4. [Intelligence Type Breakdown (TYPE-080 through TYPE-085)](#intelligence-type-breakdown)
5. [TYPE-080: Four-Phase Assessment Flow (The Orchestrator)](#type-080-four-phase-assessment-flow)
6. [Phase Progression Gates & Requirements](#phase-progression-gates--requirements)
7. [Mandatory vs Optional Fields](#mandatory-vs-optional-fields)
8. [Intelligence Type Execution Conditions](#intelligence-type-execution-conditions)
9. [Question Handling & Answer Processing](#question-handling--answer-processing)
10. [Complete Assessment Flow Diagram](#complete-assessment-flow-diagram)
11. [Fact Storage & Retrieval](#fact-storage--retrieval)
12. [Example: New Student Journey (new-huda)](#example-new-student-journey)

---

## Executive Summary

The Assessment Agent operates as a sophisticated multi-intelligence system that:

1. **Collects 104 different fact kinds** across 13 categories
2. **Executes 6 intelligence types** (TYPE-080 through TYPE-085) in orchestrated fashion
3. **Progresses through 4 phases** with fact-based gates (10 → 40 → 65 → 75 facts)
4. **Maps 27 conversational layers** to systematic data collection
5. **Distinguishes mandatory vs optional** facts within each phase
6. **Determines next questions** based on semantic gap analysis

**Key Innovation:** Hybrid architecture where Database (metadata) + Python (execution) + LLM (quality) combine to deliver coaching-quality assessment with 90% fidelity to human coaching sessions.

---

## Fact Taxonomy - Complete Schema

### Total Fact Kinds: 104

### Organized by Category:

#### 1. **Profile Facts** (15 kinds)
Core demographic and academic profile information.

| Fact Kind | Mandatory? | Category | Example Value |
|-----------|-----------|----------|---------------|
| `profile_grade_level` | ✅ YES | Profile | "10" |
| `profile_gender` | ❌ Optional | Profile | "Female" |
| `profile_religion` | ❌ Optional | Profile | "Muslim" |
| `profile_gpa` | ✅ YES | Academic | "3.8" |
| `profile_gpa_unweighted` | ✅ YES | Academic | "3.75" |
| `profile_gpa_current_semester` | ❌ Optional | Academic | "3.9" |
| `profile_gpa_freshman` | ❌ Optional | Academic | "3.6" |
| `profile_gpa_improvement` | ❌ Optional | Academic | "improving" |
| `profile_course_rigor` | ✅ YES | Academic | "8 APs" |
| `profile_academic_performance` | ❌ Optional | Academic | "strong" |
| `profile_academic_trend` | ❌ Optional | Academic | "upward" |
| `profile_grade_biology` | ❌ Optional | Academic | "A" |
| `profile_grade_chemistry` | ❌ Optional | Academic | "A-" |
| `profile_current_gpa` | ❌ Optional | Academic | "3.8" |
| `profile_previous_gpa` | ❌ Optional | Academic | "3.7" |

#### 2. **Testing Facts** (6 kinds)
Standardized test scores and performance.

| Fact Kind | Mandatory? | Category | Example Value |
|-----------|-----------|----------|---------------|
| `sat_total_score` | ✅ YES (if taken) | Testing | "1450" |
| `sat_ebrw` | ❌ Optional | Testing | "720" |
| `sat_math` | ❌ Optional | Testing | "730" |
| `act_composite` | ✅ YES (if taken) | Testing | "32" |
| `ap_score` | ❌ Optional | Testing | "5 on AP CS" |
| `psat_selection_index` | ❌ Optional | Testing | "1420" |

#### 3. **Context Facts** (18 kinds)
Environmental and situational context.

| Fact Kind | Mandatory? | Category | Example Value |
|-----------|-----------|----------|---------------|
| `context_educational_setting` | ✅ YES | Context | "Mountain House High" |
| `context_socioeconomic` | ❌ Optional | Context | "middle class" |
| `context_community_representation` | ❌ Optional | Context | "underrepresented" |
| `context_school_resources` | ❌ Optional | Context | "limited AP offerings" |
| `context_academic_stage` | ❌ Optional | Context | "sophomore" |
| `context_current_situation` | ❌ Optional | Context | "college planning" |
| `context_goal` | ❌ Optional | Context | "get into MIT" |
| `context_personal_background` | ❌ Optional | Context | "first-gen immigrant" |
| `context_religious_affiliation` | ❌ Optional | Context | "Muslim" |
| `context_gender_dynamics` | ❌ Optional | Context | "female in STEM" |
| `context_conversation_preference` | ❌ Optional | Context | "direct communication" |
| `context_conversation_pattern` | ❌ Optional | Context | "asks many questions" |
| `context_interaction_history` | ❌ Optional | Context | "3 sessions completed" |
| `context_schedule_pattern` | ❌ Optional | Context | "busy weekdays" |
| `context_target_audience` | ❌ Optional | Context | "young girls" |
| `context_usage_awareness` | ❌ Optional | Context | "knows platform features" |
| `context_peer_observation` | ❌ Optional | Context | "competitive cohort" |
| `context_discussion_status` | ❌ Optional | Context | "topic covered" |

#### 4. **Interest Facts** (7 kinds)
Academic interests, passions, and career aspirations.

| Fact Kind | Mandatory? | Category | Example Value |
|-----------|-----------|----------|---------------|
| `interests_academic_subject` | ✅ YES | Interests | "Computer Science" |
| `interests_career_interest` | ✅ YES | Interests | "Software Engineering" |
| `interests_skill_interest` | ❌ Optional | Interests | "Game Development" |
| `interests_technical_skill` | ❌ Optional | Interests | "Python programming" |
| `interests_subject_interest` | ❌ Optional | Interests | "AI Ethics" |
| `interests_academic_interest` | ❌ Optional | Interests | "Machine Learning" |
| `interests_academic_disinterest` | ❌ Optional | Interests | "History" |

#### 5. **Activity Facts** (13 kinds)
Extracurricular activities, projects, and involvement.

| Fact Kind | Mandatory? | Category | Example Value |
|-----------|-----------|----------|---------------|
| `activities_project` | ✅ YES | Activities | "Educational game development" |
| `activities_volunteer_work` | ❌ Optional | Activities | "Teaching coding to girls" |
| `activities_leadership_role` | ✅ YES (for T20) | Activities | "Robotics Club President" |
| `activities_game_development` | ❌ Optional | Activities | "Built 3 games" |
| `activities_teaching_experience` | ❌ Optional | Activities | "Tutored 15 students" |
| `activities_project_work` | ❌ Optional | Activities | "AI ethics research" |
| `activities_project_development` | ❌ Optional | Activities | "Developed Synthoria" |
| `activities_project_outcome` | ❌ Optional | Activities | "500 downloads" |
| `activities_game_design_focus` | ❌ Optional | Activities | "Educational games" |
| `activities_distribution_method` | ❌ Optional | Activities | "Online platforms" |
| `activities_academic_engagement` | ❌ Optional | Activities | "Science Olympiad" |
| `activities_leadership_challenge` | ❌ Optional | Activities | "Recruiting members" |
| `activities_team_building` | ❌ Optional | Activities | "Led 10-person team" |

#### 6. **Psychology Facts** (11 kinds)
Psychological attributes, motivations, and personality.

| Fact Kind | Mandatory? | Category | Example Value |
|-----------|-----------|----------|---------------|
| `psychology_motivation` | ✅ YES | Psychology | "Help girls learn coding" |
| `psychology_goal` | ✅ YES | Psychology | "Get into Stanford" |
| `psychology_aspiration` | ❌ Optional | Psychology | "Change tech diversity" |
| `psychology_attitude` | ❌ Optional | Psychology | "Optimistic" |
| `psychology_personality_trait` | ❌ Optional | Psychology | "Determined" |
| `psychology_self_perception` | ❌ Optional | Psychology | "Creative problem solver" |
| `psychology_self_awareness` | ❌ Optional | Psychology | "Aware of strengths" |
| `psychology_emotional_state` | ❌ Optional | Psychology | "Excited but anxious" |
| `psychology_expectation` | ❌ Optional | Psychology | "Expects to work hard" |
| `psychology_communication_style` | ❌ Optional | Psychology | "Direct and honest" |
| `psychology_persistence` | ❌ Optional | Psychology | "High persistence" |

#### 7. **Award/Recognition Facts** (4 kinds)
Competitions, awards, and recognition.

| Fact Kind | Mandatory? | Category | Example Value |
|-----------|-----------|----------|---------------|
| `award_won` | ❌ Optional (🔥 for T20) | Awards | "Congressional App Challenge" |
| `award_level` | ❌ Optional | Awards | "National" |
| `awards_recommendations` | ❌ Optional | Awards | "Apply to Google Code-in" |
| `recommendation_quality_score` | ❌ Optional | Awards | "8/10" |

#### 8. **Application Process Facts** (9 kinds)
Application submission and progress tracking.

| Fact Kind | Mandatory? | Category | Application | Example Value |
|-----------|-----------|----------|-------------|---------------|
| `commonapp_submitted` | ❌ Optional | Apps | Common App | "2024-11-01" |
| `coalition_submitted` | ❌ Optional | Apps | Coalition | "2024-10-15" |
| `fafsa_submitted` | ❌ Optional | Financial Aid | FAFSA | "2024-10-01" |
| `css_profile_submitted` | ❌ Optional | Financial Aid | CSS Profile | "2024-10-05" |
| `lor_requested` | ❌ Optional | Recommendations | LOR | "3 teachers" |
| `lor_received` | ❌ Optional | Recommendations | LOR | "2 received" |
| `essay_finalized` | ❌ Optional | Essays | Essay | "Common App done" |
| `portfolio_demo_count` | ❌ Optional | Portfolio | Portfolio | "4 projects" |
| `club_leadership_count` | ❌ Optional | Activities | Leadership | "2 clubs" |

#### 9. **Coaching Process Facts** (1 kind)
Internal coaching session tracking.

| Fact Kind | Mandatory? | Category | Example Value |
|-----------|-----------|----------|---------------|
| `coach_session_count` | ❌ Optional | Coaching | "5 sessions" |

#### 10. **Activity-Specific Facts** (5 kinds)
Detailed activity-specific information.

| Fact Kind | Mandatory? | Category | Example Value |
|-----------|-----------|----------|---------------|
| `activities_educational_game_participation` | ❌ Optional | Activities | "Developed 3 games" |
| `activities_professional_networking` | ❌ Optional | Activities | "Connected with 10 mentors" |
| `activities_received_endorsements` | ❌ Optional | Activities | "Endorsed by teacher" |
| `class_rank_percentile` | ❌ Optional | Academic | "Top 5%" |
| `test_adapter_test` | ❌ Optional | Testing | "Diagnostic test" |

---

## Initial Student State

When a new student (like `new-huda`) first engages with the Assessment Agent:

### Database Tables Initialized:

```sql
-- 1. conversation_state table (created automatically on first message)
INSERT INTO conversation_state (
    student_id,
    current_phase,
    current_layer,
    facts_collected,
    message_count,
    welcome_sent
) VALUES (
    'new-huda',
    1,  -- Phase 1: Introduction
    1,  -- Layer 1
    0,  -- No facts yet
    0,  -- No messages yet
    false
);

-- 2. vital_facts table (empty initially)
-- Will populate as facts are extracted

-- 3. conversation_history table (empty initially)
-- Will populate as conversation progresses
```

### Initial Fact Requirements (Phase 1):

**From TYPE-080 DISCOVERY Phase:**

**Mandatory (P0 Priority):**
- `profile_grade_level` - "What grade are you in?"
- `context_educational_setting` - "What school do you attend?"
- `interests_academic_subject` - "What subjects make you lose track of time?"
- `activities_*` - "Walk me through your activities outside of school"

**Important (P1 Priority):**
- `interests_career_interest` - "What might you want to study in college?"
- Target colleges - "Do you have any dream schools?"

**Optional:**
- Personality type
- Friend group size
- Career goals (beyond major)

---

## Intelligence Type Breakdown

### Overview of 6 Intelligence Types

| Type ID | Name | Primary Function | Execution Trigger | Fidelity |
|---------|------|------------------|-------------------|----------|
| TYPE-080 | Four-Phase Assessment Flow | Orchestrates questioning through 4 phases | **ALWAYS** (on every message) | 90% |
| TYPE-081 | IvyScore Calculation | Calculates competitiveness score (0-100) | When sufficient facts collected (25+) | 92% |
| TYPE-082 | Gap Analysis Matrix | Identifies profile gaps and priorities | After IvyScore calculated | 88% |
| TYPE-083 | Archetype Classification | Classifies student into strategic archetype | When spike identified (35+ facts) | 87% |
| TYPE-084 | Reality Calibration | Brutally honest chances assessment | When student asks "chances at X" | 86% |
| TYPE-085 | Narrative Coherence | Evaluates story clarity and authenticity | When activities + values collected | 85% |

---

## TYPE-080: Four-Phase Assessment Flow

**The Orchestrator Intelligence**

TYPE-080 is the CORE intelligence that runs on EVERY student message and determines:
1. Which phase the student is in
2. What data is missing
3. Which questions to ask next
4. When to advance to the next phase

### The 4 Phases:

#### Phase 1: DISCOVERY
**Goal:** Who are you?

**Required Data (70% threshold for completion):**
```python
required_data = [
    "grade",              # P0: What grade are you in?
    "high_school",        # P0: What school do you attend?
    "interests",          # P0: What subjects make you lose track of time?
    "activities",         # P0: Walk me through your activities
    "target_major",       # P1: What might you want to study?
    "target_colleges"     # P1: Do you have dream schools?
]
```

**Optional Data:**
- `personality_type`
- `friend_group_size`
- `career_goals`

**Completion Threshold:** 70% (need at least 4 of 6 required fields)

**Semantic Mapping:**
- "interests" satisfied by: `interests_academic_subject`, `interests_career_interest`, `passions`, `subjects`
- "activities" satisfied by: `activities_project`, `activities_volunteer_work`, `activities_leadership_role`, `extracurriculars`
- "grade" satisfied by: `profile_grade_level`, `class_year`, `grade_level`
- "high_school" satisfied by: `context_educational_setting`, `school_name`, `school`

**Example Flow:**
```
Student: (empty message - first interaction)
Agent: "What grade are you in right now?"  [P0: grade]

Student: "I'm in 10th grade"
Facts Stored: profile_grade_level = "10"
Agent: "What school do you currently attend?" [P0: high_school]

Student: "Mountain House High"
Facts Stored: context_educational_setting = "Mountain House High"
Agent: "Walk me through your activities..." [P0: activities]

Student: "I develop educational games"
Facts Stored: activities_project = "educational game development"
Agent: "What subjects make you lose track of time?" [P0: interests]

... continues until 70% threshold met
```

#### Phase 2: NARRATIVE
**Goal:** What's your story?

**Required Data (70% threshold):**
```python
required_data = [
    "unique_experiences",    # P0: What experiences shaped you?
    "core_values",          # P0: What principles guide your decisions?
    "challenges_overcome",  # P0: What obstacles have you faced?
    "defining_moments",     # P0: Pick 1-2 moments that made you who you are
    "identity_keywords",    # P1: How would friends describe you?
    "authentic_voice",      # P1: What makes your writing uniquely YOU?
    "standout_qualities"    # P0: What makes you different from similar students?
]
```

**Optional Data:**
- `family_immigration_story`
- `cultural_background`
- `adversity_faced`

**Completion Threshold:** 70% (need at least 5 of 7 required fields)

**Example Questions:**
- "What experiences have shaped who you are?"
- "What principles guide your decisions? What do you stand for?"
- "What obstacles have you faced, and how did you navigate them?"
- "If you had to pick one or two moments that made you who you are today, what would they be?"

#### Phase 3: STRATEGY
**Goal:** What's the plan?

**Required Data (75% threshold):**
```python
required_data = [
    "target_schools",           # P0: What schools excite you?
    "academic_gaps",           # P1: Where's room for academic growth?
    "ec_gaps",                 # P1: What EC areas could strengthen profile?
    "awards_gaps",             # P1: What competitions could showcase strengths?
    "competitive_positioning", # P0: How do you stack up against others?
    "reach_match_safety_schools", # P0: Which schools are reaches/matches/safeties?
    "application_strategy"     # P0: ED, EA, RD strategy?
]
```

**Optional Data:**
- `legacy_connections`
- `recruited_athlete_status`
- `geographic_diversity`

**Completion Threshold:** 75% (need at least 6 of 7 required fields)

**Note:** This phase requires TYPE-081 (IvyScore) and TYPE-082 (Gap Analysis) to have executed.

#### Phase 4: TIME
**Goal:** How will you execute?

**Required Data (70% threshold):**
```python
required_data = [
    "weekly_schedule",      # P0: Walk me through a typical week
    "time_constraints",     # P0: What commitments limit your time?
    "available_hours",      # P0: How many hours/week can you dedicate?
    "priority_activities",  # P0: If you could only focus on 3 activities...
    "execution_capacity",   # P1: On 1-10, how confident in executing plan?
    "deadline_awareness",   # P0: What key deadlines are you tracking?
    "commitment_level"      # P1: How committed are you?
]
```

**Optional Data:**
- `family_obligations`
- `work_commitments`
- `health_constraints`

**Completion Threshold:** 70% (need at least 5 of 7 required fields)

**Example Questions:**
- "Walk me through a typical week. What takes up your time?"
- "How many hours per week can you realistically dedicate to priority activities?"
- "What commitments limit your time? (Family, work, health, etc.)"
- "If you could only focus on 3 activities, which would they be and why?"

---

## Phase Progression Gates & Requirements

### Assessment Agent Phase System

**Different from TYPE-080 phases!** The Assessment Agent has its own 4-phase system with 27 layers:

| Agent Phase | Name | Layers | Min Facts | Goal |
|-------------|------|--------|-----------|------|
| 1 | Introduction | 1-3 | 10 | Build rapport and gather basic profile |
| 2 | Core Assessment | 4-14 | 40 | Systematic data collection across all categories |
| 3 | Deep Dive | 15-23 | 65 | Probe for nuance, authenticity, hidden strengths |
| 4 | Synthesis | 24-27 | 75 | Validate profile, identify gaps, prepare for transition |

### Progression Gates:

```python
# Phase 1 → Phase 2
if facts_collected >= 10 and current_layer >= 3:
    advance_to_phase(2)

# Phase 2 → Phase 3
if facts_collected >= 40 and current_layer >= 14:
    advance_to_phase(3)

# Phase 3 → Phase 4
if facts_collected >= 65 and current_layer >= 23:
    advance_to_phase(4)

# Phase 4 → Complete
if facts_collected >= 75 and current_layer >= 27:
    assessment_complete = True
```

### Relationship Between TYPE-080 Phases and Agent Phases:

```
TYPE-080 DISCOVERY     → Agent Phase 1 (Introduction) + Phase 2 (Core)
TYPE-080 NARRATIVE     → Agent Phase 2 (Core) + Phase 3 (Deep Dive)
TYPE-080 STRATEGY      → Agent Phase 3 (Deep Dive) + Phase 4 (Synthesis)
TYPE-080 TIME          → Agent Phase 4 (Synthesis)
```

**Why Two Phase Systems?**
- **TYPE-080 Phases:** Conceptual framework for WHAT to ask (thematic organization)
- **Agent Phases:** Operational gates for WHEN to transition (fact-based progression)

---

## Mandatory vs Optional Fields

### Mandatory Fields (Must Collect)

**For Phase 1 Completion (Introduction):**
- ✅ Grade level
- ✅ High school
- ✅ At least 2 interests
- ✅ At least 2 activities

**For Phase 2 Completion (Core Assessment):**
- ✅ GPA (weighted and/or unweighted)
- ✅ Test scores (SAT or ACT, if taken)
- ✅ Course rigor (AP/IB count)
- ✅ Leadership roles (at least 1)
- ✅ Target major or career interest
- ✅ Target colleges (at least 2-3 schools)
- ✅ Core values
- ✅ Challenges overcome

**For Phase 3 Completion (Deep Dive):**
- ✅ Unique experiences
- ✅ Defining moments
- ✅ Standout qualities
- ✅ Academic gaps identified
- ✅ EC gaps identified
- ✅ Awards pipeline

**For Phase 4 Completion (Synthesis):**
- ✅ Weekly schedule
- ✅ Available hours
- ✅ Priority activities (top 3)
- ✅ Deadline awareness
- ✅ Application strategy

### Optional Fields (Nice-to-Have)

**Personal Background:**
- Personality type
- Friend group size
- Family immigration story
- Cultural background
- Religious affiliation
- Gender dynamics awareness

**Academic Details:**
- Individual course grades
- GPA trend (improving/declining)
- Freshman GPA
- Current semester GPA

**Activity Details:**
- Specific project outcomes
- Distribution methods
- Team building experiences
- Professional networking
- Received endorsements

**Psychological Attributes:**
- Self-awareness level
- Emotional state
- Communication style
- Persistence level
- Attitude

### Missing Mandatory Fields → Priority Questions

TYPE-080 generates questions in **priority order**:

**P0 (Highest Priority):** Mandatory fields that block phase progression
- Grade, school, interests, activities (Discovery)
- Unique experiences, values, challenges (Narrative)
- Target schools, positioning, strategy (Strategy)
- Schedule, hours, priorities (Time)

**P1 (Medium Priority):** Important but not blocking
- Target major (can infer from interests)
- Identity keywords (can infer from conversation)
- Execution capacity (can assess from behavior)

**P2 (Lowest Priority):** Optional enrichment
- Personality type
- Friend group size
- Career goals beyond major

---

## Intelligence Type Execution Conditions

### TYPE-080 (Four-Phase Assessment Flow)
**Execution:** ✅ **ALWAYS** (on every message)

**Input Required:** None (works with 0 facts)

**Output:** List of adaptive questions for current phase

**Logic:**
```python
def execute(input):
    current_phase = detect_current_phase(facts)  # DISCOVERY, NARRATIVE, STRATEGY, TIME
    phase_status = calculate_phase_status(facts)  # completion %, missing data
    questions = generate_adaptive_questions(phase_status)  # top 3 missing items
    return questions
```

**Example:**
- Facts: 0
- Phase: DISCOVERY
- Missing: grade, school, interests, activities, major, colleges
- Questions returned: ["What grade are you in?", "What school do you attend?", "What subjects make you lose track of time?"]

---

### TYPE-081 (IvyScore Calculation)
**Execution:** ✅ When facts >= 25 **AND** core academic facts present

**Input Required:**
- GPA (weighted or unweighted)
- Test scores (SAT/ACT) **OR** "not taken yet" indicator
- Course rigor (AP/IB count)
- At least 2 activities with time commitment
- At least 1 leadership role

**Output:** IvyScore (0-100), Tier (Elite/Strong/Competitive/Developing/Foundation), Gap list

**Execution Condition:**
```python
def should_execute_type_081(facts):
    has_gpa = 'gpa' in facts or 'gpa_weighted' in facts
    has_test_scores = 'sat_total' in facts or 'act_composite' in facts or 'test_not_taken' in facts
    has_rigor = 'course_rigor' in facts or 'ap_count' in facts
    has_activities = count_facts_matching('activities_*') >= 2
    has_leadership = 'leadership_role' in facts

    return has_gpa and has_test_scores and has_rigor and has_activities and has_leadership
```

**Example:**
- Facts: 28 total
- GPA: 3.8 unweighted
- SAT: 1450
- APs: 6 APs
- Activities: 3 activities with 15hr/week total
- Leadership: Robotics Club VP
- **→ Execute TYPE-081 ✅**
- Output: IvyScore = 78, Tier = Competitive

---

### TYPE-082 (Gap Analysis Matrix)
**Execution:** ✅ After TYPE-081 executes **AND** IvyScore < 90

**Input Required:**
- IvyScore calculated
- All 9 dimensions scored
- Target school list

**Output:** Prioritized gap list (Critical/Important/Nice-to-Have), Action plans

**Execution Condition:**
```python
def should_execute_type_082(orchestration_history):
    type_081_executed = 'TYPE-081' in orchestration_history
    ivyscore = get_ivyscore_from_history()

    # Only run gap analysis if not already "Elite" tier
    return type_081_executed and ivyscore < 90
```

**Example:**
- IvyScore: 78 (Competitive tier)
- Gaps identified:
  - **CRITICAL:** SAT score (1450 → target 1520+)
  - **IMPORTANT:** National-level awards (0 → need 1-2)
  - **NICE-TO-HAVE:** Additional AP courses

---

### TYPE-083 (Archetype Classification)
**Execution:** ✅ When spike identifiable (35+ facts **AND** activity time distribution available)

**Input Required:**
- Activity list with time commitments
- Award/recognition patterns
- Interest depth indicators

**Output:** Archetype (Academic Superstar, Impact Entrepreneur, STEM Leader, etc.), Strategy alignment

**Execution Condition:**
```python
def should_execute_type_083(facts):
    fact_count = len(facts)
    has_activities_with_time = count_facts_matching('activities_*') >= 3 and 'time_commitment' in facts
    has_awards = 'award_won' in facts or count_facts_matching('award_*') >= 1

    return fact_count >= 35 and has_activities_with_time
```

**7 Archetypes:**
1. **Academic Superstar** - Perfect stats + research + Olympiads
2. **Impact Entrepreneur** - Founded initiatives with measurable outcomes
3. **Creative Innovator** - Arts, design, storytelling excellence
4. **STEM Leader** - CS/engineering depth + team leadership
5. **Community Builder** - Service leadership + systemic change
6. **Renaissance Scholar** - Genuine interdisciplinary excellence
7. **Adversity Overcomer** - Significant challenges + resilience

**Example (new-huda):**
- Activities: Educational game development (12hr/week), Teaching coding (5hr/week), Robotics club (8hr/week)
- Awards: None yet (gap identified)
- Passion: Helping girls learn coding through games
- **→ Archetype: Impact Entrepreneur** (STEM + Social Impact)

---

### TYPE-084 (Reality Calibration Protocol)
**Execution:** ✅ When student asks "chances at [school]" **OR** unrealistic expectations detected

**Input Required:**
- IvyScore
- Target school selectivity
- Historical Naviance data (if available)
- Student self-assessment

**Output:** Honest probability assessment, Recalibrated expectations, Adjusted college list

**Execution Trigger:**
```python
def should_execute_type_084(message, facts):
    # Explicit trigger
    if "chances at" in message.lower() or "realistic" in message.lower():
        return True

    # Implicit trigger: unrealistic target schools
    ivyscore = get_ivyscore(facts)
    target_schools = get_target_schools(facts)

    # If student with IvyScore 70 targets HYPSM, trigger reality check
    if ivyscore < 80 and any(school in ['Harvard', 'Stanford', 'MIT', 'Yale', 'Princeton'] for school in target_schools):
        return True

    return False
```

**Example:**
- Student: "What are my chances at MIT?"
- IvyScore: 78
- MIT median admitted IvyScore: 92
- **→ Execute TYPE-084 ✅**
- Output: "With an IvyScore of 78, MIT is a high reach. Statistically, students in the 75-80 range have ~2-3% admission rate. Let's identify gap closure strategies to improve your positioning..."

---

### TYPE-085 (Narrative Coherence Audit)
**Execution:** ✅ When activities + values + unique experiences collected

**Input Required:**
- Activity list
- Core values
- Unique experiences
- Defining moments

**Output:** Narrative threads (1-3 themes), Coherence score, Essay angle recommendations

**Execution Condition:**
```python
def should_execute_type_085(facts):
    has_activities = count_facts_matching('activities_*') >= 3
    has_values = 'core_values' in facts
    has_experiences = 'unique_experiences' in facts or 'defining_moments' in facts

    return has_activities and has_values and has_experiences
```

**Example (new-huda):**
- Activities: Educational games, Teaching coding, Robotics
- Values: Helping girls learn coding in accessible way
- Experiences: Saw sister struggle with math, inspired to create tools
- **→ Execute TYPE-085 ✅**
- Output:
  - **Thread 1:** Female empowerment in STEM through accessible education
  - **Thread 2:** Game-based learning as transformation tool
  - **Coherence Score:** 85/100 (strong thread, authentic voice)
  - **Essay Angle:** "From watching my sister struggle with math to creating games that help hundreds of girls discover their inner coder"

---

## Question Handling & Answer Processing

### How Questions Are Generated

**Step 1:** TYPE-080 executes on every message
```python
# TYPE-080 execution
current_phase = detect_phase(facts)  # DISCOVERY
missing_data = identify_missing(current_phase, facts)  # ['interests', 'activities', 'major']
questions = select_top_3_priority(missing_data)  # P0 questions first
```

**Step 2:** Questions pass through orchestrator priority selection
```python
# Orchestrator selects highest priority question
all_questions = [
    type_080_questions,  # From TYPE-080
    type_082_gaps,       # From Gap Analysis (if executed)
    type_085_narrative   # From Narrative Audit (if executed)
]

selected = select_by_priority(all_questions)  # P0 > P1 > P2
```

**Step 3:** EQ Enhancement applies coaching tone (v2.3.0)
```python
# Original TYPE-080 question
raw_question = "What subjects make you lose track of time?"

# After EQ Enhancement
enhanced_question = """I'd love to get a sense of who you are beyond the
classroom. What subjects make you lose track of time? What topics do you
find yourself researching outside of class, just because you're curious?"""
```

**Step 4:** v3.1 Context Acknowledgment wraps question (NEW)
```python
# If user provided substantial input
user_message = "I develop educational games to help young girls learn coding"

# v3.1 generates context-aware introduction
context_acknowledgment = """That's incredible - creating educational games
specifically focused on helping young girls learn coding shows such purposeful
innovation. You're not just building games, you're actively working to close
the gender gap in tech through engaging, accessible learning experiences.

This really speaks to your values, so I'm curious - what principles guide
your decisions? What do you stand for?"""
```

### How Answers Are Processed

**Step 1:** Fact Extraction (Hybrid: Regex + LLM)

```python
# User message
message = "I'm in 10th grade at Mountain House High School"

# Regex extraction (fast)
regex_facts = [
    {'kind': 'profile_grade_level', 'value': '10', 'confidence': 0.9, 'source': 'regex'}
]

# LLM extraction (deep)
llm_facts = [
    {'kind': 'context_educational_setting', 'value': 'Mountain House High', 'confidence': 0.95, 'source': 'llm'}
]

# Combined
all_facts = regex_facts + llm_facts  # Total: 2 facts
```

**Step 2:** Fact Storage (Database)

```python
# Store to vital_facts table
for fact in all_facts:
    INSERT INTO vital_facts (
        student_id, kind, value, confidence, extraction_method
    ) VALUES (
        'new-huda', fact['kind'], fact['value'], fact['confidence'], fact['source']
    )
```

**Step 3:** State Update (RequestStateManager)

```python
# RequestStateManager marks cache as dirty
state.add_facts(all_facts)  # Stores to DB + marks dirty
state._dirty = True

# Next get_facts() reloads from DB
fresh_facts = state.get_facts()  # ✅ Sees newly stored facts
```

**Step 4:** Orchestrator Re-execution

```python
# With fresh facts, re-run orchestrator
orchestration = orchestrator.orchestrate(
    student_id='new-huda',
    facts=fresh_facts,  # Now includes grade + school
    phase=1,
    layer=1
)

# TYPE-080 sees new facts, asks different question
# Before: "What grade are you in?"
# After (grade collected): "What subjects make you lose track of time?"
```

### Handling Different Answer Types

#### 1. **Direct Answer**
```
Question: "What grade are you in?"
Answer: "I'm in 10th grade"
Processing: ✅ Extract → Store → Move to next question
```

#### 2. **Partial Answer**
```
Question: "Walk me through your activities outside of school"
Answer: "I do robotics"
Processing:
- ✅ Extract: activities_project = "robotics"
- ⚠️ Incomplete (need more detail)
- → Follow-up: "Tell me more about your robotics involvement. What's your role? How many hours/week?"
```

#### 3. **No Answer / Question Avoidance**
```
Question: "What obstacles have you faced?"
Answer: "I'm not sure"
Processing:
- ❌ No facts extracted
- → Rephrase: "Sometimes students feel awkward talking about challenges. Let me ask differently - what's been the hardest part of your journey so far?"
```

#### 4. **Indirect Answer**
```
Question: "What principles guide your decisions?"
Answer: "I develop games to help girls learn coding"
Processing:
- ✅ Extract: activities_project = "developing games for girls"
- ⚠️ Didn't answer values question
- → v3.1 Acknowledgment: "That's such a clear mission. And that tells me your core value is helping girls access coding education. Would you say that's accurate?"
```

#### 5. **Off-Topic Response**
```
Question: "What subjects make you lose track of time?"
Answer: "When can I schedule my next session?"
Processing:
- ❌ No academic facts extracted
- ✅ Extract: context_conversation_pattern = "asks logistics questions"
- → Respond to logistics + re-ask: "We can schedule after this assessment. But first, I'm curious - what subjects make you lose track of time?"
```

#### 6. **Student Asks Question Back**
```
Question: "What grade are you in?"
Answer: "What should I focus on to get into MIT?"
Processing:
- ❌ Grade not provided
- ✅ Extract: interests_career_interest = "MIT"
- → v3.0 Context-Aware Response (different path): "Great question! To give you the best advice for MIT, I need to understand where you are now. Let's start with: what grade are you in?"
```

---

## Complete Assessment Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         NEW STUDENT ARRIVES                                  │
│                         (student_id = "new-huda")                           │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ INITIALIZATION (First Message)                                              │
├─────────────────────────────────────────────────────────────────────────────┤
│ 1. Create conversation_state record:                                        │
│    - phase = 1, layer = 1, facts = 0                                       │
│ 2. Initialize RequestStateManager                                           │
│ 3. Load facts (empty)                                                       │
│ 4. Send welcome message                                                     │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ STEP 1: FACT EXTRACTION                                                     │
├─────────────────────────────────────────────────────────────────────────────┤
│ Input: Student message                                                      │
│ Process:                                                                     │
│   a) Regex extraction (GPA, SAT, grade patterns)                           │
│   b) LLM extraction (complex facts, semantic understanding)                │
│ Output: List of facts [{kind, value, confidence}]                          │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ STEP 2: FACT STORAGE                                                        │
├─────────────────────────────────────────────────────────────────────────────┤
│ Database: vital_facts table                                                 │
│ Process:                                                                     │
│   a) Validate fact kind exists in fact_kinds table                         │
│   b) Check for duplicates                                                   │
│   c) Store fact with source tracking                                        │
│   d) Invalidate RequestStateManager cache                                   │
│ Output: Facts persisted to database                                         │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ STEP 3: ORCHESTRATOR EXECUTION                                              │
├─────────────────────────────────────────────────────────────────────────────┤
│ Execute all 6 intelligence types conditionally:                             │
│                                                                              │
│ ┌─────────────────────┐                                                     │
│ │ TYPE-080            │ ✅ ALWAYS EXECUTES                                  │
│ │ Assessment Flow     │ - Detects current phase (DISCOVERY/NARRATIVE/...)  │
│ │                     │ - Calculates completion % per phase                │
│ │ Fidelity: 90%       │ - Returns top 3 adaptive questions                 │
│ └─────────────────────┘                                                     │
│                                                                              │
│ ┌─────────────────────┐                                                     │
│ │ TYPE-081            │ ⚠️ IF: facts >= 25 AND has_core_academic          │
│ │ IvyScore            │ - Scores 9 dimensions (GPA, tests, ECs, etc.)      │
│ │                     │ - Calculates weighted IvyScore (0-100)             │
│ │ Fidelity: 92%       │ - Assigns tier (Elite/Strong/Competitive/...)      │
│ └─────────────────────┘                                                     │
│                                                                              │
│ ┌─────────────────────┐                                                     │
│ │ TYPE-082            │ ⚠️ IF: TYPE-081 executed AND ivyscore < 90         │
│ │ Gap Analysis        │ - Identifies gaps in 9 dimensions                   │
│ │                     │ - Prioritizes gaps (Critical/Important/Nice)       │
│ │ Fidelity: 88%       │ - Generates action plans with time estimates       │
│ └─────────────────────┘                                                     │
│                                                                              │
│ ┌─────────────────────┐                                                     │
│ │ TYPE-083            │ ⚠️ IF: facts >= 35 AND spike_identifiable          │
│ │ Archetype           │ - Analyzes activity time distribution              │
│ │                     │ - Identifies primary spike                          │
│ │ Fidelity: 87%       │ - Maps to 1 of 7 archetypes                        │
│ └─────────────────────┘                                                     │
│                                                                              │
│ ┌─────────────────────┐                                                     │
│ │ TYPE-084            │ ⚠️ IF: student asks "chances" OR unrealistic       │
│ │ Reality Check       │ - Compares IvyScore to target school median        │
│ │                     │ - Calculates honest probability                     │
│ │ Fidelity: 86%       │ - Recalibrates expectations                        │
│ └─────────────────────┘                                                     │
│                                                                              │
│ ┌─────────────────────┐                                                     │
│ │ TYPE-085            │ ⚠️ IF: has activities + values + experiences       │
│ │ Narrative Audit     │ - Extracts 1-3 narrative threads                    │
│ │                     │ - Scores coherence (0-100)                         │
│ │ Fidelity: 85%       │ - Recommends essay angles                           │
│ └─────────────────────┘                                                     │
│                                                                              │
│ Output: OrchestrationResult with questions, insights, recommendations       │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ STEP 4: RESPONSE SELECTION                                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│ Priority Order:                                                              │
│   1. Student question? → v3.0 Context-aware response                        │
│   2. Gap insights? → TYPE-082 gap communication                             │
│   3. Adaptive questions? → TYPE-080 next question                           │
│   4. Fallback → Generic encouragement                                       │
│                                                                              │
│ Selected: TYPE-080 adaptive question (most common path)                     │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ STEP 5: v3.1 CONTEXT ACKNOWLEDGMENT                                         │
├─────────────────────────────────────────────────────────────────────────────┤
│ IF user message > 10 chars AND conversation_context exists:                │
│                                                                              │
│ Generate context-aware wrapper:                                             │
│   Input:                                                                     │
│     - User message: "I develop educational games"                           │
│     - Next question: "What principles guide your decisions?"                │
│     - Conversation history: [previous 20 messages]                          │
│                                                                              │
│   LLM Call (with context):                                                  │
│     System: "Acknowledge what student shared, then ask next question"       │
│     Messages: [context history] + current message                           │
│                                                                              │
│   Output:                                                                    │
│     "That's incredible - creating educational games specifically            │
│      focused on helping young girls learn coding shows such purposeful      │
│      innovation. You're not just building games, you're actively working    │
│      to close the gender gap in tech.                                       │
│                                                                              │
│      This really speaks to your values, so I'm curious - what principles    │
│      guide your decisions? What do you stand for?"                          │
│                                                                              │
│ ELSE: Return EQ-enhanced question directly                                  │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ STEP 6: CITATION BUILDING                                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│ Build response metadata with citations:                                     │
│                                                                              │
│ - Coaching Frameworks:                                                       │
│   • 4-Phase Assessment Framework (current: Phase X, Layer Y)               │
│   • RequestStateManager v3.1.0 (facts in memory: N)                        │
│   • 27-Layer Intelligence Framework (completion: Z%)                        │
│                                                                              │
│ - Intelligence Operations:                                                   │
│   • FACT_EXTRACTION (collected N facts total)                               │
│   • PHASE_PROGRESSION (Phase X, Layer Y/27)                                │
│   • INTELLIGENT_QUESTIONING (TYPE-080 adaptive)                             │
│                                                                              │
│ - Source Files:                                                              │
│   • EQ_PROFILE (Jenny's Coaching Style)                                     │
│   • FACT_TAXONOMY (Universal Types System)                                  │
│                                                                              │
│ Output: Response + rich metadata for frontend display                       │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ STEP 7: STATE PERSISTENCE                                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│ Update database:                                                             │
│   a) conversation_state (phase, layer, facts_collected, message_count)     │
│   b) conversation_history (user message + agent response)                  │
│   c) question_history (question asked, normalized for loop prevention)     │
│                                                                              │
│ Update RequestStateManager conversation_context:                            │
│   - Append user message                                                      │
│   - Append agent response                                                    │
│   - Keep last 20 messages for context window                                │
└────────────────────────────────┬────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ RETURN RESPONSE TO FRONTEND                                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│ {                                                                            │
│   "response": "Context-aware acknowledgment + next question",              │
│   "agent_type": "assessment",                                               │
│   "student_id": "new-huda",                                                 │
│   "phase": "2",                                                             │
│   "metadata": {                                                             │
│     "citations": { ... },                                                   │
│     "debug_traces": [ ... ]                                                 │
│   }                                                                          │
│ }                                                                            │
└─────────────────────────────────────────────────────────────────────────────┘

                            ┌──────────────────┐
                            │   LOOP REPEATS   │
                            │  ON NEXT MESSAGE │
                            └──────────────────┘
```

---

## Fact Storage & Retrieval

### Storage Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    FACT STORAGE FLOW                             │
└─────────────────────────────────────────────────────────────────┘

User Message: "I'm in 10th grade at Mountain House High"
      │
      ▼
┌─────────────────────┐
│ Fact Extraction     │
│ (Regex + LLM)       │
└──────┬──────────────┘
       │
       │ Output: [
       │   {kind: 'profile_grade_level', value: '10'},
       │   {kind: 'context_educational_setting', value: 'Mountain House High'}
       │ ]
       ▼
┌─────────────────────┐
│ RequestStateManager │
│ .add_facts()        │
└──────┬──────────────┘
       │
       │ Calls FactStore.store_fact() for each
       ▼
┌─────────────────────────────────────────────────────────────────┐
│ FactStore.store_fact()                                           │
├─────────────────────────────────────────────────────────────────┤
│ 1. Validate fact kind exists in fact_kinds table               │
│ 2. Check for duplicates in vital_facts                         │
│ 3. Get or create source_id (assessment_agent)                  │
│ 4. INSERT INTO vital_facts                                     │
│ 5. Invalidate cache                                             │
└──────┬──────────────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────────────┐
│ DATABASE: vital_facts table                                     │
├─────────────────────────────────────────────────────────────────┤
│ fact_id | student_id | kind                         | value    │
│─────────┼────────────┼──────────────────────────────┼──────────│
│ 001     | new-huda   | profile_grade_level          | 10       │
│ 002     | new-huda   | context_educational_setting  | Mountain │
│         |            |                              | House    │
│         |            |                              | High     │
└─────────────────────────────────────────────────────────────────┘
```

### Retrieval Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    FACT RETRIEVAL FLOW                           │
└─────────────────────────────────────────────────────────────────┘

Orchestrator needs facts
      │
      ▼
┌─────────────────────┐
│ RequestStateManager │
│ .get_facts()        │
└──────┬──────────────┘
       │
       │ Check cache
       ▼
   ┌─────────┐
   │ Cached? │─── NO ──┐
   └────┬────┘         │
        │              │
       YES             ▼
        │         ┌─────────────────────┐
        │         │ FactStore.get_facts()│
        │         │ (query database)     │
        │         └──────┬───────────────┘
        │                │
        │                │ SELECT * FROM vital_facts
        │                │ WHERE student_id = 'new-huda'
        │                │
        │                ▼
        │         ┌──────────────────────┐
        │         │ Build FactSet object │
        │         │ (group by category)  │
        │         └──────┬───────────────┘
        │                │
        ▼                ▼
   ┌────────────────────────────┐
   │ Return FactSet             │
   │ - facts: List[Fact]        │
   │ - by_category: Dict        │
   │ - by_kind: Dict            │
   └────────────────────────────┘
```

### Caching Strategy

**RequestStateManager Cache:**
- **Scope:** Single request (one API call)
- **Lifetime:** Created on first `get_facts()`, destroyed after response sent
- **Invalidation:** Marked dirty after `add_facts()`, auto-reloads on next `get_facts()`

**FactStore Cache:**
- **Scope:** Singleton across all requests
- **Lifetime:** Process lifetime (until backend restart)
- **Invalidation:** Cleared after fact storage
- **Purpose:** Avoid redundant DB queries within same request

**Why Two Caches?**
- **RequestStateManager:** Ensures read-your-writes consistency within a request
- **FactStore:** Performance optimization for repeated access patterns

---

## Example: New Student Journey (new-huda)

### Message 1: First Interaction (Empty Message)

**Input:**
```json
{
  "agent_type": "assessment",
  "student_id": "new-huda",
  "student_name": "Huda",
  "message": ""
}
```

**Processing:**

1. **Initialization:**
   - Create `conversation_state` record: phase=1, layer=1, facts=0
   - Create `RequestStateManager`
   - Load facts (empty)

2. **Welcome Message:**
   ```
   Hi there! I'm so excited to work with you on your college journey -
   it's going to be such a rewarding process as we explore all the
   amazing possibilities ahead of you. I love getting to know each of
   my students and understanding where they are in their academic path
   so I can provide the most helpful guidance. What grade are you in
   right now? This will help me tailor our conversations to exactly
   what you need at this stage of the process.
   ```

3. **Database State:**
   - `conversation_state`: phase=1, layer=1, facts=0, message_count=1
   - `vital_facts`: (empty)
   - `conversation_history`: 1 entry (agent welcome)

**Output:** Welcome message + grade question

---

### Message 2: Grade Provided

**Input:**
```json
{
  "message": "I'm in 10th grade"
}
```

**Processing:**

1. **Fact Extraction:**
   - Regex: `profile_grade_level = "10"` (confidence: 0.9)
   - LLM: (no additional facts)
   - Total: 1 fact

2. **Fact Storage:**
   ```sql
   INSERT INTO vital_facts (student_id, kind, value, confidence, extraction_method)
   VALUES ('new-huda', 'profile_grade_level', '10', 'HIGH', 'regex');
   ```

3. **Orchestration:**
   - **TYPE-080:** Executed
     - Current phase: DISCOVERY
     - Progress: 1/6 required fields (16%)
     - Missing: school, interests, activities, major, colleges
     - Next question priority: school (P0)

   - **TYPE-081:** NOT executed (insufficient facts: 1 < 25)
   - **TYPE-082:** NOT executed (TYPE-081 not run)
   - **TYPE-083:** NOT executed (insufficient facts: 1 < 35)
   - **TYPE-084:** NOT executed (no "chances" trigger)
   - **TYPE-085:** NOT executed (missing activities/values)

4. **Response Selection:**
   - Selected: TYPE-080 adaptive question
   - Question: "What school do you currently attend?"
   - EQ Enhancement: (adds warmth + context)
   - v3.1 Context: User message too short (<10 chars after "I'm in"), skip acknowledgment

5. **Database State:**
   - `conversation_state`: phase=1, layer=1, facts=1, message_count=2
   - `vital_facts`: 1 row (grade=10)
   - `conversation_history`: 3 entries

**Output:**
```
I'm so glad you're here and ready to start this journey together!
I know taking the first step to work with a college admissions coach
can feel both exciting and maybe a little overwhelming, but you're
in great hands. To help me understand where you're starting from and
how I can best support you, what school do you currently attend?
This will give me a good foundation to understand your academic
environment and the resources available to you.
```

---

### Message 3: School Provided

**Input:**
```json
{
  "message": "Mountain House High"
}
```

**Processing:**

1. **Fact Extraction:**
   - LLM: `context_educational_setting = "Mountain House High"` (confidence: 0.95)
   - Total: 1 fact

2. **Fact Storage:**
   ```sql
   INSERT INTO vital_facts (student_id, kind, value, confidence, extraction_method)
   VALUES ('new-huda', 'context_educational_setting', 'Mountain House High', 'HIGH', 'llm');
   ```

3. **Orchestration:**
   - **TYPE-080:** Executed
     - Current phase: DISCOVERY
     - Progress: 2/6 required fields (33%)
     - Missing: interests, activities, major, colleges
     - Next question priority: activities (P0)

4. **Response Selection:**
   - Selected: TYPE-080 adaptive question
   - Question: "Walk me through your activities outside of school. What do you spend your time on and why?"
   - EQ Enhancement: Applied
   - v3.1 Context: User message substantial but no activities mentioned yet

5. **Database State:**
   - `conversation_state`: phase=1, layer=1, facts=2, message_count=3
   - `vital_facts`: 2 rows

**Output:**
```
Got it, Mountain House High - thanks for sharing that! It's great
to connect with students from all different schools who are being
proactive about their college planning.

Now I'd love to get a sense of who you are beyond the classroom.
Walk me through your activities outside of school. What do you
spend your time on and why?
```

---

### Message 4: Activities Described

**Input:**
```json
{
  "message": "Developing Educational Games to help young girls learn AI ethics, coding, game development through fun games."
}
```

**Processing:**

1. **Fact Extraction:**
   - LLM extracts:
     - `activities_project = "Developing Educational Games to help young girls learn AI ethics, coding, game development through fun games"`
     - `interests_academic_subject = "AI ethics"`
     - `interests_academic_subject = "coding"`
     - `interests_academic_subject = "game development"`
     - `activities_volunteer_work = "helping young girls learn coding"`
     - `interests_career_interest = "educational technology"`
   - Total: 6 facts

2. **Fact Storage:**
   ```sql
   -- 6 INSERT statements
   ```

3. **Orchestration:**
   - **TYPE-080:** Executed
     - Current phase: DISCOVERY
     - Progress: 4/6 required fields (67% - close to 70% threshold!)
       - ✅ grade
       - ✅ school
       - ✅ interests (multiple)
       - ✅ activities (detailed)
       - ❌ major (can infer from interests)
       - ❌ colleges
     - Next question: Still in DISCOVERY, ask about principles/values (NARRATIVE phase bleeding in)

4. **Response Selection:**
   - Selected: TYPE-080 adaptive question
   - Question: "What principles guide your decisions? What do you stand for?"
   - v3.1 Context: ✅ YES (message > 10 chars, context exists)

5. **v3.1 Context Acknowledgment:**
   ```
   LLM Input:
   - User message: "Developing Educational Games to help young girls..."
   - Next question: "What principles guide your decisions?"
   - Context: [previous 6 messages]

   LLM Output:
   "That's incredible - creating educational games specifically focused
   on AI ethics and coding for young girls shows such purposeful
   innovation. You're not just building games, you're actively working
   to close the gender gap in tech through engaging, accessible learning
   experiences.

   This really speaks to your values, so I'm curious - what principles
   guide your decisions? What do you stand for?"
   ```

6. **Database State:**
   - `conversation_state`: phase=1, layer=2, facts=8, message_count=4
   - `vital_facts`: 8 rows
   - Phase advancement check: 8 facts < 10 required, stay in Phase 1

**Output:** Context-aware acknowledgment + values question

---

### Message 10: Approaching Phase 2

**State:**
- Facts collected: 18
- Phase: Still 1 (need 10 facts to advance)
- Layer: 4

**Trigger:** Once facts >= 10:
```python
if facts_collected >= 10 and current_layer >= 3:
    self.current_phase = 2
    self.current_layer = 4
    logger.info(f"[PHASE] Advanced to Phase 2: Core Assessment")
```

**Phase 2 Changes:**
- TYPE-080 switches from DISCOVERY to NARRATIVE/STRATEGY questions
- More probing questions about values, challenges, standout qualities
- Questions become more nuanced and deeper

---

### Message 25: TYPE-081 Executes

**State:**
- Facts collected: 28
- Has: GPA (3.8), SAT (1450), Course rigor (6 APs), Activities (3), Leadership (1)

**Orchestration:**
- **TYPE-081:** ✅ NOW EXECUTES
  - Calculates IvyScore = 78
  - Tier = Competitive
  - Gaps identified: SAT score, national awards

- **TYPE-082:** ✅ ALSO EXECUTES
  - Gap analysis: SAT (Critical), Awards (Important)
  - Action plans generated

**Output:** Agent now references IvyScore in responses:
```
Based on what you've shared, your current IvyScore is 78, putting
you in the Competitive tier for T20 schools. Your biggest opportunity
areas are test scores and national-level recognition. Let's talk about
your testing plan - when are you taking the SAT next?
```

---

## Summary

This architecture documentation provides a complete understanding of:

1. ✅ **104 fact kinds** across 13 categories
2. ✅ **6 intelligence types** with execution conditions
3. ✅ **4 TYPE-080 phases** (DISCOVERY → NARRATIVE → STRATEGY → TIME)
4. ✅ **4 Agent phases** with fact-based gates (10 → 40 → 65 → 75)
5. ✅ **Mandatory vs optional** field distinction
6. ✅ **Question generation** and **answer processing** flows
7. ✅ **Fact storage/retrieval** with caching strategy
8. ✅ **Complete flow diagram** from message to response

The Assessment Agent is a sophisticated multi-intelligence orchestration system that systematically collects 104 different fact types through adaptive questioning, executes 6 conditional intelligence types, and progresses through 4 phases with fact-based gates - all while maintaining coaching quality through EQ enhancement and context-aware responses (v3.1).

---

**Version:** v3.1.0
**Last Updated:** 2025-11-17
**Status:** ✅ COMPLETE DOCUMENTATION
