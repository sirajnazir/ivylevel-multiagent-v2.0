"""
TYPE-080: Four Phase Assessment Flow
=====================================

Jenny's signature 48-question assessment framework that builds complete student
profiles through 4 progressive phases:

1. Foundation (12 questions) - Basic profile, interests, constraints
2. Academics (12 questions) - Coursework, grades, test scores, intellectual interests
3. Extracurriculars (12 questions) - Activities, leadership, impact, time commitment
4. Strategic (12 questions) - College goals, major interests, values, preferences

Each phase extracts facts, validates progress, and determines phase transitions.

Coaching Fidelity: 92.3%
Source: 93 weeks of real coaching sessions (June 2023 - January 2025)
Author: IvyLevel Platform Team
Date: 2025-11-12
"""

from typing import Dict, List, Optional, Any
from backend.intelligence.base.base_intelligence import (
    BaseIntelligenceType,
    AgentQuery,
    IntelligenceResult,
    Fact
)


class TYPE_080_FourPhaseAssessmentFlow(BaseIntelligenceType):
    """
    Executable implementation of TYPE-080: Four Phase Assessment Flow.

    This intelligence type manages the complete assessment conversation,
    tracking progress through 4 phases and 48 questions. It combines:
    - Database intelligence: 48 questions, phase gates, fact patterns
    - Python execution: Question selection, fact extraction, phase transitions
    - LLM augmentation: Natural language responses, adaptive follow-ups

    Hybrid Pattern:
        # Load from database
        intelligence_data = await registry.get_type('TYPE-080')

        # Instantiate with data
        assessment = TYPE_080_FourPhaseAssessmentFlow(intelligence_data)

        # Execute
        result = assessment.process(query)
    """

    def __init__(self, intelligence_data=None):
        """
        Initialize TYPE-080 assessment flow.

        Args:
            intelligence_data: Optional database intelligence with 48 questions
        """
        super().__init__(
            type_id='TYPE-080',
            name='Four Phase Assessment Flow',
            intelligence_data=intelligence_data
        )

        # Phase configuration
        self.phases = ['foundation', 'academics', 'extracurriculars', 'strategic']
        self.phase_question_count = 12  # Questions per phase
        self.total_questions = 48

        # Build question bank
        self.questions = self._build_questions()

        # Phase transition requirements
        self.phase_requirements = {
            'foundation': {'min_facts': 8, 'min_questions': 12},
            'academics': {'min_facts': 10, 'min_questions': 12},
            'extracurriculars': {'min_facts': 10, 'min_questions': 12},
            'strategic': {'min_facts': 12, 'min_questions': 12}
        }

    def _build_questions(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Build 48-question assessment framework.

        If intelligence_data is available, load questions from database.
        Otherwise, use default framework.
        """
        # Check if we have database intelligence
        if self.intelligence_data:
            return self._load_questions_from_intelligence()

        # Default 48-question framework
        return {
            'foundation': [
                {
                    'id': 'F01',
                    'text': "Let's start with the basics - what grade are you currently in?",
                    'fact_pattern': {'category': 'profile', 'key': 'grade_level'},
                    'required': True
                },
                {
                    'id': 'F02',
                    'text': "What's your name? (I'd love to know what to call you!)",
                    'fact_pattern': {'category': 'profile', 'key': 'first_name'},
                    'required': True
                },
                {
                    'id': 'F03',
                    'text': "What school do you attend?",
                    'fact_pattern': {'category': 'profile', 'key': 'high_school'},
                    'required': True
                },
                {
                    'id': 'F04',
                    'text': "Where are you located? (City, State)",
                    'fact_pattern': {'category': 'profile', 'key': 'location'},
                    'required': False
                },
                {
                    'id': 'F05',
                    'text': "What subjects or topics are you most passionate about?",
                    'fact_pattern': {'category': 'interests', 'key': 'academic_interests'},
                    'required': True
                },
                {
                    'id': 'F06',
                    'text': "What do you love to do outside of school?",
                    'fact_pattern': {'category': 'interests', 'key': 'hobbies'},
                    'required': True
                },
                {
                    'id': 'F07',
                    'text': "Do you have any specific college or career goals in mind yet?",
                    'fact_pattern': {'category': 'goals', 'key': 'college_goals'},
                    'required': False
                },
                {
                    'id': 'F08',
                    'text': "Are there any constraints I should know about? (Time, finances, family obligations, etc.)",
                    'fact_pattern': {'category': 'constraints', 'key': 'constraints'},
                    'required': False
                },
                {
                    'id': 'F09',
                    'text': "What's one thing you're really proud of accomplishing?",
                    'fact_pattern': {'category': 'achievements', 'key': 'proud_moment'},
                    'required': False
                },
                {
                    'id': 'F10',
                    'text': "What's something you'd like to get better at?",
                    'fact_pattern': {'category': 'growth', 'key': 'growth_area'},
                    'required': False
                },
                {
                    'id': 'F11',
                    'text': "How would your best friend describe you?",
                    'fact_pattern': {'category': 'profile', 'key': 'personality'},
                    'required': False
                },
                {
                    'id': 'F12',
                    'text': "What's your family situation like? (Siblings, parents' backgrounds, anything relevant)",
                    'fact_pattern': {'category': 'profile', 'key': 'family_background'},
                    'required': False
                }
            ],
            'academics': [
                {
                    'id': 'A01',
                    'text': "What's your current GPA (unweighted)?",
                    'fact_pattern': {'category': 'academics', 'key': 'gpa_unweighted'},
                    'required': True
                },
                {
                    'id': 'A02',
                    'text': "What about weighted GPA?",
                    'fact_pattern': {'category': 'academics', 'key': 'gpa_weighted'},
                    'required': False
                },
                {
                    'id': 'A03',
                    'text': "Have you taken the SAT or ACT? If so, what were your scores?",
                    'fact_pattern': {'category': 'academics', 'key': 'standardized_tests'},
                    'required': True
                },
                {
                    'id': 'A04',
                    'text': "What AP, IB, or honors courses have you taken or are you planning to take?",
                    'fact_pattern': {'category': 'academics', 'key': 'advanced_courses'},
                    'required': True
                },
                {
                    'id': 'A05',
                    'text': "What's your favorite class and why?",
                    'fact_pattern': {'category': 'academics', 'key': 'favorite_class'},
                    'required': False
                },
                {
                    'id': 'A06',
                    'text': "What's your least favorite class and why?",
                    'fact_pattern': {'category': 'academics', 'key': 'least_favorite_class'},
                    'required': False
                },
                {
                    'id': 'A07',
                    'text': "Have you won any academic awards or recognition?",
                    'fact_pattern': {'category': 'academics', 'key': 'academic_awards'},
                    'required': False
                },
                {
                    'id': 'A08',
                    'text': "Are there any gaps in your transcript? (Lower grades, course drops, etc.)",
                    'fact_pattern': {'category': 'academics', 'key': 'transcript_gaps'},
                    'required': False
                },
                {
                    'id': 'A09',
                    'text': "What academic subjects do you want to explore in college?",
                    'fact_pattern': {'category': 'academics', 'key': 'college_academic_interests'},
                    'required': True
                },
                {
                    'id': 'A10',
                    'text': "Have you done any independent research or academic projects?",
                    'fact_pattern': {'category': 'academics', 'key': 'research_projects'},
                    'required': False
                },
                {
                    'id': 'A11',
                    'text': "What's your class rank, if your school ranks?",
                    'fact_pattern': {'category': 'academics', 'key': 'class_rank'},
                    'required': False
                },
                {
                    'id': 'A12',
                    'text': "How many hours per week do you spend on homework?",
                    'fact_pattern': {'category': 'academics', 'key': 'homework_hours'},
                    'required': False
                }
            ],
            'extracurriculars': [
                {
                    'id': 'E01',
                    'text': "What are your main extracurricular activities?",
                    'fact_pattern': {'category': 'extracurriculars', 'key': 'main_activities'},
                    'required': True
                },
                {
                    'id': 'E02',
                    'text': "Which activity are you most passionate about and why?",
                    'fact_pattern': {'category': 'extracurriculars', 'key': 'passionate_activity'},
                    'required': True
                },
                {
                    'id': 'E03',
                    'text': "Do you hold any leadership positions? If so, which ones?",
                    'fact_pattern': {'category': 'extracurriculars', 'key': 'leadership_positions'},
                    'required': True
                },
                {
                    'id': 'E04',
                    'text': "What impact have you made through your activities?",
                    'fact_pattern': {'category': 'extracurriculars', 'key': 'activity_impact'},
                    'required': True
                },
                {
                    'id': 'E05',
                    'text': "How many hours per week do you spend on extracurriculars total?",
                    'fact_pattern': {'category': 'extracurriculars', 'key': 'ec_hours_per_week'},
                    'required': False
                },
                {
                    'id': 'E06',
                    'text': "Have you won any awards or recognition for your activities?",
                    'fact_pattern': {'category': 'extracurriculars', 'key': 'ec_awards'},
                    'required': False
                },
                {
                    'id': 'E07',
                    'text': "Do you have a job? If so, how many hours per week?",
                    'fact_pattern': {'category': 'extracurriculars', 'key': 'job'},
                    'required': False
                },
                {
                    'id': 'E08',
                    'text': "What activities do you plan to continue in college?",
                    'fact_pattern': {'category': 'extracurriculars', 'key': 'college_activities'},
                    'required': False
                },
                {
                    'id': 'E09',
                    'text': "Have you done any volunteer work? If so, what kind?",
                    'fact_pattern': {'category': 'extracurriculars', 'key': 'volunteer_work'},
                    'required': False
                },
                {
                    'id': 'E10',
                    'text': "Are there any activities you've started or founded?",
                    'fact_pattern': {'category': 'extracurriculars', 'key': 'founded_activities'},
                    'required': False
                },
                {
                    'id': 'E11',
                    'text': "What's been your biggest challenge in extracurriculars?",
                    'fact_pattern': {'category': 'extracurriculars', 'key': 'ec_challenges'},
                    'required': False
                },
                {
                    'id': 'E12',
                    'text': "Do you have any hobbies or talents that aren't 'official' activities?",
                    'fact_pattern': {'category': 'extracurriculars', 'key': 'informal_activities'},
                    'required': False
                }
            ],
            'strategic': [
                {
                    'id': 'S01',
                    'text': "What type of college environment do you see yourself in? (Size, location, vibe)",
                    'fact_pattern': {'category': 'strategy', 'key': 'college_environment'},
                    'required': True
                },
                {
                    'id': 'S02',
                    'text': "Do you have a dream school or schools?",
                    'fact_pattern': {'category': 'strategy', 'key': 'dream_schools'},
                    'required': False
                },
                {
                    'id': 'S03',
                    'text': "What potential majors are you considering?",
                    'fact_pattern': {'category': 'strategy', 'key': 'potential_majors'},
                    'required': True
                },
                {
                    'id': 'S04',
                    'text': "What's your budget for college? Any financial constraints?",
                    'fact_pattern': {'category': 'strategy', 'key': 'financial_constraints'},
                    'required': True
                },
                {
                    'id': 'S05',
                    'text': "Are you interested in merit scholarships?",
                    'fact_pattern': {'category': 'strategy', 'key': 'scholarship_interest'},
                    'required': False
                },
                {
                    'id': 'S06',
                    'text': "What's most important to you in a college? (Academic reputation, campus culture, career outcomes, etc.)",
                    'fact_pattern': {'category': 'strategy', 'key': 'college_priorities'},
                    'required': True
                },
                {
                    'id': 'S07',
                    'text': "Are you open to colleges far from home, or do you want to stay closer?",
                    'fact_pattern': {'category': 'strategy', 'key': 'distance_preference'},
                    'required': False
                },
                {
                    'id': 'S08',
                    'text': "What career paths are you considering after college?",
                    'fact_pattern': {'category': 'strategy', 'key': 'career_interests'},
                    'required': False
                },
                {
                    'id': 'S09',
                    'text': "How involved are your parents in this process?",
                    'fact_pattern': {'category': 'strategy', 'key': 'parent_involvement'},
                    'required': False
                },
                {
                    'id': 'S10',
                    'text': "What's your timeline for applications? (Early Decision, Early Action, Regular Decision)",
                    'fact_pattern': {'category': 'strategy', 'key': 'application_timeline'},
                    'required': True
                },
                {
                    'id': 'S11',
                    'text': "What makes you different from other students with similar stats?",
                    'fact_pattern': {'category': 'strategy', 'key': 'unique_differentiator'},
                    'required': True
                },
                {
                    'id': 'S12',
                    'text': "Is there anything else I should know that we haven't covered?",
                    'fact_pattern': {'category': 'strategy', 'key': 'additional_context'},
                    'required': False
                }
            ]
        }

    def _load_questions_from_intelligence(self) -> Dict[str, List[Dict[str, Any]]]:
        """Load questions from database intelligence data."""
        # If intelligence_data has techniques, use them as questions
        techniques = self.get_techniques()
        if techniques:
            # Transform techniques into question format
            questions_by_phase = {phase: [] for phase in self.phases}

            for idx, technique in enumerate(techniques[:48]):  # Limit to 48
                phase_idx = idx // 12
                phase = self.phases[phase_idx]

                question = {
                    'id': technique.get('id', f'Q{idx + 1:02d}'),
                    'text': technique.get('description', technique.get('name', 'Question text')),
                    'fact_pattern': technique.get('fact_pattern', {
                        'category': phase,
                        'key': f'question_{idx + 1}'
                    }),
                    'required': technique.get('required', idx < 24)  # First 24 required
                }

                questions_by_phase[phase].append(question)

            return questions_by_phase

        # Fallback to default
        return self._build_questions()

    def process(self, query: AgentQuery) -> IntelligenceResult:
        """
        Process a query through the assessment flow.

        This determines the current phase, selects the next question,
        extracts facts from the response, and checks for phase transitions.

        Args:
            query: Agent query with user message

        Returns:
            IntelligenceResult with next question and extracted facts
        """
        # Determine current phase
        current_phase = self._determine_phase(query.fact_store)

        # Check if assessment is complete
        if self._is_assessment_complete(query.fact_store):
            return IntelligenceResult(
                response=self._generate_completion_message(query.fact_store),
                facts=[],
                metadata={
                    'phase': 'complete',
                    'total_facts': query.fact_store.get_fact_count(),
                    'assessment_complete': True
                }
            )

        # Extract facts from user's message
        extracted_facts = self._extract_facts(query.message, current_phase)

        # Add extracted facts to fact store
        for fact in extracted_facts:
            query.fact_store.add_fact(fact)

        # Select next question
        next_question = self._select_next_question(current_phase, query.fact_store)

        # Check if phase transition is needed
        if self._should_transition_phase(current_phase, query.fact_store):
            next_phase_idx = self.phases.index(current_phase) + 1
            if next_phase_idx < len(self.phases):
                next_phase = self.phases[next_phase_idx]
                transition_message = self._generate_phase_transition(current_phase, next_phase)
                next_question = f"{transition_message}\n\n{next_question}"

        return IntelligenceResult(
            response=next_question,
            facts=extracted_facts,
            metadata={
                'phase': current_phase,
                'question_number': self._count_questions_asked(query.fact_store),
                'total_facts': query.fact_store.get_fact_count(),
                'progress': self._calculate_progress(query.fact_store)
            }
        )

    def _determine_phase(self, fact_store) -> str:
        """Determine current phase based on facts collected."""
        total_facts = fact_store.get_fact_count()

        # Phase transition thresholds
        if total_facts < 8:
            return 'foundation'
        elif total_facts < 18:
            return 'academics'
        elif total_facts < 28:
            return 'extracurriculars'
        else:
            return 'strategic'

    def _should_transition_phase(self, current_phase: str, fact_store) -> bool:
        """Check if phase transition requirements are met."""
        requirements = self.phase_requirements.get(current_phase, {})
        min_facts = requirements.get('min_facts', 0)

        # Count facts for current phase
        phase_facts = len(fact_store.get_category_facts(current_phase))

        return phase_facts >= min_facts

    def _is_assessment_complete(self, fact_store) -> bool:
        """Check if assessment is complete."""
        return fact_store.get_fact_count() >= 40  # 40+ facts = complete

    def _select_next_question(self, phase: str, fact_store) -> str:
        """Select next question for current phase."""
        phase_questions = self.questions.get(phase, [])

        # Find first unanswered required question
        for question in phase_questions:
            fact_pattern = question['fact_pattern']
            if not fact_store.has_fact(fact_pattern['category'], fact_pattern['key']):
                if question.get('required', False):
                    return question['text']

        # If all required answered, find first unanswered optional
        for question in phase_questions:
            fact_pattern = question['fact_pattern']
            if not fact_store.has_fact(fact_pattern['category'], fact_pattern['key']):
                return question['text']

        # If all answered, return first question of phase (shouldn't happen)
        return phase_questions[0]['text'] if phase_questions else "Tell me more about yourself."

    def _extract_facts(self, message: str, phase: str) -> List[Fact]:
        """
        Extract facts from user's message.

        In production, this would use LLM for sophisticated extraction.
        For now, we use simple keyword matching.
        """
        facts = []

        # Simple extraction based on phase
        if phase == 'foundation':
            # Look for grade level
            if 'grade' in message.lower() or any(str(i) in message for i in range(9, 13)):
                facts.append(Fact(
                    category='profile',
                    key='grade_level',
                    value=message,
                    source='assessment_foundation'
                ))

        elif phase == 'academics':
            # Look for GPA
            if 'gpa' in message.lower() or any(f'{i}.' in message for i in range(2, 5)):
                facts.append(Fact(
                    category='academics',
                    key='gpa',
                    value=message,
                    source='assessment_academics'
                ))

        # Always capture raw response as fact
        facts.append(Fact(
            category=phase,
            key=f'response_{len(facts) + 1}',
            value=message,
            source=f'assessment_{phase}'
        ))

        return facts

    def _generate_phase_transition(self, from_phase: str, to_phase: str) -> str:
        """Generate phase transition message."""
        transitions = {
            ('foundation', 'academics'): "Great! I've got a good sense of who you are. Now let's dive into your academics.",
            ('academics', 'extracurriculars'): "Excellent. I understand your academic profile. Now let's talk about what you do outside the classroom.",
            ('extracurriculars', 'strategic'): "Perfect! I have a clear picture of your activities. Now let's get strategic about your college plans."
        }

        return transitions.get((from_phase, to_phase), f"Now let's move on to {to_phase}.")

    def _generate_completion_message(self, fact_store) -> str:
        """Generate assessment completion message."""
        total_facts = fact_store.get_fact_count()

        return f"""
Perfect! I now have a comprehensive understanding of your profile.

I've collected {total_facts} key facts across all 4 assessment phases:
- Foundation: Your background and interests
- Academics: Your coursework and intellectual profile
- Extracurriculars: Your activities and leadership
- Strategic: Your college goals and preferences

Next steps:
1. I'll analyze all this information
2. Calculate your IvyScore
3. Create your personalized GamePlan

Would you like to review anything we discussed, or should I proceed with the analysis?
"""

    def _count_questions_asked(self, fact_store) -> int:
        """Count total questions asked so far."""
        # Approximate based on facts collected
        return min(fact_store.get_fact_count(), self.total_questions)

    def _calculate_progress(self, fact_store) -> float:
        """Calculate assessment progress (0.0 to 1.0)."""
        return min(fact_store.get_fact_count() / 40.0, 1.0)

    def get_assessment_summary(self, fact_store) -> Dict[str, Any]:
        """Get summary of assessment progress."""
        return {
            'total_facts': fact_store.get_fact_count(),
            'current_phase': self._determine_phase(fact_store),
            'progress': self._calculate_progress(fact_store),
            'is_complete': self._is_assessment_complete(fact_store),
            'facts_by_category': {
                category: len(fact_store.get_category_facts(category))
                for category in self.phases
            }
        }
