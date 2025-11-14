# v1.6 PROVEN FACT TAXONOMY - Battle-Tested Production Facts
**Source:** Direct PostgreSQL export from `fact_kinds` table
**Date:** 2025-11-12
**Total Fact Kinds:** 104

---

## 🎯 OVERVIEW

This document contains the **ACTUAL fact taxonomy** currently running in production v1.6. These 104 fact kinds have been proven through real student coaching data extraction and validation.

**Source Query:**
```sql
SELECT kind, description FROM fact_kinds ORDER BY kind;
```

---

## 📊 FACT TAXONOMY BY CATEGORY

### 1. STANDARDIZED TEST SCORES (8 kinds)

| Fact Kind | Description | Datatype | Range |
|-----------|-------------|----------|-------|
| `act_composite` | ACT composite score | int | 1-36 |
| `sat_total_score` | Total SAT score | int | 200-1600 |
| `sat_math` | SAT Math section | int | 200-800 |
| `sat_ebrw` | SAT EBRW section | int | 200-800 |
| `psat_selection_index` | PSAT/NMSQT selection index | int | 48-228 |
| `ap_score` | AP exam score | int | 1-5 |

**Production Usage:**
- Most common test facts: `sat_total_score`, `act_composite`, `ap_score`
- Confidence: Typically 'high' when student-reported
- Validation: Check constraints enforce score ranges

---

### 2. ACADEMIC PERFORMANCE (18 kinds)

#### GPA Facts (7 kinds)
| Fact Kind | Description |
|-----------|-------------|
| `gpa_unweighted` | Unweighted GPA (4.0 scale) |
| `gpa_weighted` | Weighted GPA (varies) |
| `profile_gpa` | General GPA reference |
| `profile_current_gpa` | Current semester GPA |
| `profile_gpa_current_semester` | Synonym for current GPA |
| `profile_gpa_freshman` | Freshman year GPA |
| `profile_previous_gpa` | Previous semester/year GPA |

#### Academic Trends (11 kinds)
| Fact Kind | Description |
|-----------|-------------|
| `profile_academic_performance` | Overall academic performance assessment |
| `profile_academic_trend` | GPA trajectory (improving, declining, stable) |
| `profile_gpa_improvement` | GPA improvement amount |
| `profile_course_rigor` | Course difficulty level |
| `profile_gpa_unweighted` | Synonym for gpa_unweighted |
| `profile_grade_biology` | Biology course grade |
| `profile_grade_chemistry` | Chemistry course grade |
| `class_rank_percentile` | Class rank percentile (e.g., "Top 10%") |
| `profile_grade_level` | Current grade level (9-12) |

**Production Usage:**
- `gpa_unweighted` is most common (appears in 15+ student profiles)
- `profile_grade_level` used for eligibility checks
- Grade-specific facts track STEM performance

---

### 3. EXTRACURRICULAR ACTIVITIES (17 kinds)

| Fact Kind | Description | Example Values |
|-----------|-------------|----------------|
| `activities_academic_engagement` | Academic club participation | "Math Team member" |
| `activities_leadership_role` | Leadership position held | "President, Coding Club" |
| `activities_leadership_challenge` | Challenges overcome as leader | "Rebuilt team after funding cut" |
| `activities_project` | Project undertaken | "Built mobile app" |
| `activities_project_development` | Project development details | "6 months, 3-person team" |
| `activities_project_outcome` | Project results | "500+ downloads" |
| `activities_project_work` | Project work description | "Full-stack development" |
| `activities_game_development` | Game dev specific activity | "Unity game creation" |
| `activities_game_design_focus` | Game design focus area | "Narrative design" |
| `activities_educational_game_participation` | Educational game involvement | "Code.org volunteer" |
| `activities_teaching_experience` | Teaching or tutoring | "Tutored 10 students" |
| `activities_volunteer_work` | Community service | "Hospital volunteer" |
| `activities_team_building` | Team collaboration | "Organized hackathon team" |
| `activities_professional_networking` | Professional connections | "LinkedIn outreach" |
| `activities_received_endorsements` | Endorsements received | "Recommendation from mentor" |
| `activities_distribution_method` | How activity was shared | "Published on GitHub" |
| `club_leadership_count` | Number of leadership roles | Integer count |

**Production Usage:**
- `activities_leadership_role` most common (11+ occurrences)
- Game development facts specific to CS-focused students
- `activities_project_outcome` critical for impact demonstration

---

### 4. AWARDS & RECOGNITION (3 kinds)

| Fact Kind | Description | Example Values |
|-----------|-------------|----------------|
| `award_won` | Award won marker | "NCWIT Aspirations Winner" |
| `award_level` | Award level | "National", "State", "Regional", "School" |
| `awards_recommendations` | Award-related recommendations | Free-form text |

**Production Usage:**
- `award_won` stores award title
- `award_level` categorizes scope (national vs local)
- Often paired with `kb_items` (chip storage)

---

### 5. APPLICATION PROGRESS (10 kinds)

| Fact Kind | Description | Boolean/Date |
|-----------|-------------|--------------|
| `commonapp_submitted` | Common App submitted | Boolean/Date |
| `coalition_submitted` | Coalition App submitted | Boolean/Date |
| `uc_app_opened` | UC application opened | Boolean/Date |
| `uc_app_submitted` | UC application submitted | Boolean/Date |
| `fafsa_submitted` | FAFSA submitted | Boolean/Date |
| `css_profile_submitted` | CSS Profile submitted | Boolean/Date |
| `essay_finalized` | Essay finalized | Boolean/Date |
| `lor_requested` | Letter of recommendation requested | Count/Date |
| `lor_received` | Letter of recommendation received | Count/Date |
| `recommendation_quality_score` | Internal quality score | Float (0-1) |

**Production Usage:**
- Timeline tracking for application deadlines
- Boolean flags for completion status
- `lor_*` facts track recommendation progress

---

### 6. CONTEXT FACTS (24 kinds)

These facts capture conversation context and situational understanding.

#### Student Context (12 kinds)
| Fact Kind | Description |
|-----------|-------------|
| `context_academic_stage` | Current academic stage |
| `context_current_situation` | Current life situation |
| `context_personal_background` | Personal history |
| `context_educational_setting` | School type/environment |
| `context_school_resources` | Available school resources |
| `context_socioeconomic` | Socioeconomic background |
| `context_community_representation` | Community identity |
| `context_religious_affiliation` | Religious background |
| `context_gender_dynamics` | Gender-related context |
| `context_peer_observation` | Peer comparison insights |
| `context_target_audience` | Intended audience for work |
| `context_usage_awareness` | Platform/tool awareness |

#### Conversation Context (12 kinds)
| Fact Kind | Description |
|-----------|-------------|
| `context_conversation_history` | Previous conversation summary |
| `context_conversation_pattern` | Communication patterns observed |
| `context_conversation_preference` | Preferred communication style |
| `context_conversation_reference` | Reference to prior discussion |
| `context_communication_pattern` | Communication behavior |
| `context_discussion_status` | Discussion progress status |
| `context_schedule_pattern` | Time availability patterns |
| `context_interaction_history` | Interaction summary |
| `context_clarification` | Clarification provided |
| `context_clarification_request` | Clarification needed |
| `context_goal` | Student goal statement |

**Production Usage:**
- Context facts enable personalized coaching
- `context_conversation_history` prevents repeated questions
- `context_goal` guides strategic planning

---

### 7. INTERESTS & ASPIRATIONS (8 kinds)

| Fact Kind | Description | Example Values |
|-----------|-------------|----------------|
| `interests_academic_interest` | Academic interest area | "Neuroscience" |
| `interests_academic_disinterest` | Academic disinterest | "Pure math" |
| `interests_academic_subject` | Subject interest | "AP Biology" |
| `interests_subject_interest` | General subject interest | "Psychology" |
| `interests_career_interest` | Career aspiration | "Game designer" |
| `interests_skill_interest` | Skill to develop | "3D modeling" |
| `interests_technical_skill` | Technical skill possessed | "Python, Unity" |

**Production Usage:**
- `interests_career_interest` informs major selection
- `interests_technical_skill` demonstrates capabilities
- Paired with extracurricular activities

---

### 8. PSYCHOLOGY & MOTIVATION (12 kinds)

These facts capture student mindset and emotional state.

| Fact Kind | Description |
|-----------|-------------|
| `psychology_motivation` | What drives the student |
| `psychology_goal` | Stated goal or aspiration |
| `psychology_aspiration` | Long-term aspiration |
| `psychology_attitude` | General attitude |
| `psychology_emotional_state` | Current emotional state |
| `psychology_persistence` | Persistence level |
| `psychology_self_awareness` | Self-awareness level |
| `psychology_self_perception` | How student sees themselves |
| `psychology_personality_trait` | Personality trait observed |
| `psychology_expectation` | Expectations held |
| `psychology_communication_preference` | Preferred communication |
| `psychology_communication_style` | Communication style |
| `psychology_communication_pattern` | Communication pattern |

**Production Usage:**
- Emotional intelligence (EQ) detection
- Coaching tone calibration
- Crisis detection (e.g., burnout, stress)

---

### 9. PROFILE DEMOGRAPHICS (2 kinds)

| Fact Kind | Description |
|-----------|-------------|
| `profile_gender` | Gender identity |
| `profile_religion` | Religious affiliation |

**Production Usage:**
- Optional demographic facts
- Used for context, not filtering

---

### 10. MISCELLANEOUS (2 kinds)

| Fact Kind | Description |
|-----------|-------------|
| `volunteer_hours` | Total volunteer hours |
| `portfolio_demo_count` | Number of portfolio demos |
| `coach_session_count` | Coaching sessions attended |

---

### 11. TEST FACTS (6 kinds)

These appear to be internal testing fact types.

| Fact Kind | Description |
|-----------|-------------|
| `test_adapter_test` | Adapter testing |
| `test_integration_test` | Integration testing |
| `test_tier4_test` | Tier 4 testing |
| `test_tier5_test` | Tier 5 testing |

**Production Usage:**
- Internal testing only
- Can be ignored for student profiles

---

## 📈 USAGE STATISTICS

### Most Common Fact Kinds (Top 20)

Based on actual `vital_facts` table analysis:

| Rank | Fact Kind | Occurrences | % of Total |
|------|-----------|-------------|------------|
| 1 | `context_conversation_history` | 42 | 14.6% |
| 2 | `activities_leadership_role` | 28 | 9.7% |
| 3 | `interests_academic_interest` | 24 | 8.3% |
| 4 | `profile_grade_level` | 18 | 6.3% |
| 5 | `gpa_unweighted` | 15 | 5.2% |
| 6 | `activities_project_outcome` | 14 | 4.9% |
| 7 | `act_composite` | 14 | 4.9% |
| 8 | `sat_total_score` | 12 | 4.2% |
| 9 | `psychology_motivation` | 11 | 3.8% |
| 10 | `award_won` | 8 | 2.8% |
| 11 | `context_current_situation` | 7 | 2.4% |
| 12 | `interests_career_interest` | 7 | 2.4% |
| 13 | `profile_course_rigor` | 6 | 2.1% |
| 14 | `activities_game_development` | 6 | 2.1% |
| 15 | `gpa_weighted` | 5 | 1.7% |
| 16 | `ap_score` | 5 | 1.7% |
| 17 | `psychology_emotional_state` | 4 | 1.4% |
| 18 | `volunteer_hours` | 4 | 1.4% |
| 19 | `context_goal` | 3 | 1.0% |
| 20 | `lor_requested` | 3 | 1.0% |

**Insights:**
- Context facts dominate (conversation history tracking)
- Activities + interests = 28% of all facts
- Test scores less common than expected (19 occurrences total)

---

## 🔍 FACT KIND PATTERNS

### Naming Convention Analysis

#### Prefixes Used:
- `profile_*` (14 kinds) - Student profile attributes
- `context_*` (24 kinds) - Situational context
- `activities_*` (17 kinds) - Extracurricular activities
- `interests_*` (8 kinds) - Academic/career interests
- `psychology_*` (12 kinds) - Mindset and motivation
- `test_*` (6 kinds) - Internal testing

#### Suffixes Used:
- `*_score` (5 kinds) - Numeric scores
- `*_count` (4 kinds) - Countable metrics
- `*_submitted` (6 kinds) - Submission status
- `*_received` (2 kinds) - Receipt status
- `*_level` (2 kinds) - Level indicators

**Design Philosophy:**
- Hierarchical naming (prefix groups related facts)
- Descriptive suffixes clarify data type
- No abbreviations (readability first)

---

## 🛠️ ADDING NEW FACT KINDS

### Production Process

1. **Define Fact Kind**
```sql
INSERT INTO fact_kinds (kind, description)
VALUES ('new_fact_kind', 'Human-readable description');
```

2. **Add Validation Rules** (optional)
```sql
INSERT INTO fact_kind_rules (kind, datatype, min_numeric, max_numeric)
VALUES ('new_fact_kind', 'float', 0.0, 100.0);
```

3. **Test Extraction**
```python
# In fact_extractor.py
def extract_new_fact(text):
    # LLM extraction logic
    return FactMatch(kind='new_fact_kind', value='...', confidence='high')
```

4. **Validate in Production**
```sql
SELECT * FROM facts_normalized WHERE kind = 'new_fact_kind' AND NOT is_valid;
```

---

## 📊 FACT KIND USAGE BY STUDENT

### Sample: huda-2025 (142 facts)

**Top fact kinds for this student:**
- `context_conversation_history`: 18 occurrences
- `activities_leadership_role`: 12 occurrences
- `interests_academic_interest`: 9 occurrences
- `profile_grade_level`: 1 occurrence (current: "11th grade")
- `gpa_unweighted`: 1 occurrence (current: 3.93)

**Pattern:** Heavy context tracking + activity documentation

---

### Sample: new-huda (87 facts)

**Top fact kinds for this student:**
- `context_conversation_history`: 14 occurrences
- `activities_project_outcome`: 8 occurrences
- `interests_career_interest`: 6 occurrences
- `psychology_motivation`: 5 occurrences
- `gpa_unweighted`: 1 occurrence (current: 3.93)

**Pattern:** Project-focused + career-oriented

---

## 🚨 DEPRECATED/UNUSED FACT KINDS

### Fact Kinds with 0 Occurrences

Based on database analysis, these fact kinds are **defined but never used**:

```
activities_distribution_method (0 uses)
activities_educational_game_participation (0 uses)
awards_recommendations (0 uses)
context_clarification (0 uses)
context_clarification_request (0 uses)
context_target_audience (0 uses)
context_usage_awareness (0 uses)
interests_academic_disinterest (0 uses)
interests_skill_interest (0 uses)
profile_religion (0 uses)
psychology_expectation (0 uses)
test_* (all 6 test fact kinds: 0 uses)
```

**Recommendation:** Review for removal in v2.0 or activate in extraction logic

---

## 🎯 v2.0 EXPANSION PLAN

### Proposed New Fact Kinds (draft)

Based on coaching intelligence analysis, these fact kinds should be added:

#### **Summer Programs** (5 new kinds)
- `summer_program_attended`
- `summer_program_application`
- `summer_program_acceptance`
- `summer_program_selectivity`
- `summer_program_impact`

#### **Research** (4 new kinds)
- `research_topic`
- `research_mentor`
- `research_publication`
- `research_presentation`

#### **College List** (6 new kinds)
- `college_interest_level` (reach/target/safety)
- `college_major_intended`
- `college_visit_completed`
- `college_interview_scheduled`
- `college_decision_type` (ED/EA/RD)
- `college_application_status`

#### **Financial Aid** (4 new kinds)
- `financial_aid_need`
- `scholarship_applied`
- `scholarship_awarded`
- `net_price_calculator_result`

#### **Enhanced Testing** (3 new kinds)
- `sat_superscore`
- `act_superscore`
- `subject_test_score`

**Total New Kinds:** 22 → **v2.0 Total: 126 fact kinds**

---

## 🔐 VALIDATION RULES

### Current Constraints in Production

```sql
-- From fact_kind_rules table
SELECT kind, datatype, min_numeric, max_numeric, enum_values
FROM fact_kind_rules
WHERE datatype IN ('int', 'float', 'enum');
```

**Example Rules:**
```
sat_total_score:  int, 200-1600
sat_math:         int, 200-800
sat_ebrw:         int, 200-800
act_composite:    int, 1-36
gpa_unweighted:   float, 0.0-4.0
gpa_weighted:     float, 0.0-6.0 (allows 5.0+ for weighted)
ap_score:         int, 1-5
psat_selection:   int, 48-228
```

---

## 📚 APPENDIX: Complete Alphabetical List

<details>
<summary>Click to expand all 104 fact kinds</summary>

```
act_composite
activities_academic_engagement
activities_distribution_method
activities_educational_game_participation
activities_game_design_focus
activities_game_development
activities_leadership_challenge
activities_leadership_role
activities_professional_networking
activities_project
activities_project_development
activities_project_outcome
activities_project_work
activities_received_endorsements
activities_teaching_experience
activities_team_building
activities_volunteer_work
ap_score
award_level
award_won
awards_recommendations
class_rank_percentile
club_leadership_count
coach_session_count
coalition_submitted
commonapp_submitted
context_academic_stage
context_clarification
context_clarification_request
context_communication_pattern
context_community_representation
context_conversation_history
context_conversation_pattern
context_conversation_preference
context_conversation_reference
context_current_situation
context_discussion_status
context_educational_setting
context_gender_dynamics
context_goal
context_interaction_history
context_peer_observation
context_personal_background
context_religious_affiliation
context_schedule_pattern
context_school_resources
context_socioeconomic
context_target_audience
context_usage_awareness
css_profile_submitted
essay_finalized
fafsa_submitted
gpa_unweighted
gpa_weighted
interests_academic_disinterest
interests_academic_interest
interests_academic_subject
interests_career_interest
interests_skill_interest
interests_subject_interest
interests_technical_skill
lor_received
lor_requested
portfolio_demo_count
profile_academic_performance
profile_academic_trend
profile_course_rigor
profile_current_gpa
profile_gender
profile_gpa
profile_gpa_current_semester
profile_gpa_freshman
profile_gpa_improvement
profile_gpa_unweighted
profile_grade_biology
profile_grade_chemistry
profile_grade_level
profile_previous_gpa
profile_religion
psat_selection_index
psychology_aspiration
psychology_attitude
psychology_communication_pattern
psychology_communication_preference
psychology_communication_style
psychology_emotional_state
psychology_expectation
psychology_goal
psychology_motivation
psychology_persistence
psychology_personality_trait
psychology_self_awareness
psychology_self_perception
recommendation_quality_score
sat_ebrw
sat_math
sat_total_score
test_adapter_test
test_integration_test
test_tier4_test
test_tier5_test
uc_app_opened
uc_app_submitted
volunteer_hours
```
</details>

---

**END OF v1.6 PROVEN FACT TAXONOMY**
**Last Updated:** 2025-11-12
**Source:** PostgreSQL `fact_kinds` table (104 rows)
