"""
TYPE-080: Four-Phase Assessment Flow Intelligence

Purpose: Orchestrate comprehensive student assessment through 4 progressive phases
with readiness gates and adaptive questioning strategies.

Framework: Discovery → Narrative → Strategy → Time (4-Phase Flow)
- Phase 1 (Discovery): Identity, passions, strengths, constraints
- Phase 2 (Narrative): Unique story, positioning, authentic voice
- Phase 3 (Strategy): Target schools, gaps, roadmap
- Phase 4 (Time): Capacity, priorities, execution plan

Intelligence Extraction: W001-W008 coaching sessions
(Jenny's systematic assessment approach with Huda)

Created: 2025-11-15
Version: v2.0 Python Migration
"""

import logging
from typing import Dict, Any, List, Optional
from enum import Enum

from .base_intelligence_type import (
    BaseIntelligenceType,
    IntelligenceTypeMetadata,
    IntelligenceCategory,
    IntelligenceInput,
    IntelligenceOutput,
    AdaptiveQuestion,
    QuestionPriority,
    ExtractedFact,
    create_question,
    create_fact,
)

logger = logging.getLogger(__name__)


# ============================================================================
# TYPES & ENUMS
# ============================================================================

class AssessmentPhase(Enum):
    """Assessment phase identifiers"""
    DISCOVERY = "discovery"
    NARRATIVE = "narrative"
    STRATEGY = "strategy"
    TIME = "time"


# ============================================================================
# TYPE-080 IMPLEMENTATION
# ============================================================================

class TYPE080_FourPhaseAssessmentFlow(BaseIntelligenceType):
    """
    Four-Phase Assessment Flow Intelligence

    Systematically guides students through comprehensive assessment:
    1. Discovery - Who are you?
    2. Narrative - What's your story?
    3. Strategy - What's the plan?
    4. Time - How will you execute?

    Fidelity: 90% (directly from W001-W008 coaching sessions)
    """

    def __init__(self, intelligence_data=None):
        """
        Initialize TYPE-080 with optional database intelligence data

        Args:
            intelligence_data: Optional IntelligenceType from database (hybrid architecture)
        """
        # If database intelligence provided, use it (HYBRID MODE)
        if intelligence_data:
            metadata = IntelligenceTypeMetadata(
                type_id=intelligence_data.type_id,
                name=intelligence_data.name,
                description=intelligence_data.description,
                category=IntelligenceCategory.ASSESSMENT,
                fidelity=intelligence_data.coaching_fidelity_score,
                version=intelligence_data.version,
                source_sessions=intelligence_data.source_data
            )
            # Store database components for reference
            self._db_framework = intelligence_data.components.framework
            self._db_tactics = intelligence_data.components.tactics
            self._db_techniques = intelligence_data.components.techniques
        else:
            # Fallback to hard-coded metadata (STANDALONE MODE)
            metadata = IntelligenceTypeMetadata(
                type_id="TYPE-080",
                name="Four-Phase Assessment Flow",
                description="Orchestrates 4-phase comprehensive assessment with adaptive questioning",
                category=IntelligenceCategory.ASSESSMENT,
                fidelity=0.90,
                version="2.0.0",
                source_sessions=["W001", "W002", "W003", "W004", "W005", "W006", "W007", "W008"]
            )
            self._db_framework = None
            self._db_tactics = None
            self._db_techniques = None

        super().__init__(metadata)

        # ========================================================================
        # MVA (MINIMUM VIABLE ASSESSMENT) CONFIGURATION - v3.2.0
        # ========================================================================
        # 6 critical facts that enable rapid value delivery (10-15 min assessment)
        # Pre-filled from 2-3 min intake form, focusing conversation on gaps
        self.MVA_FACTS = {
            "grade": {
                "priority": "P0",
                "friendly_name": "Grade Level",
                "time_estimate": "30 seconds",
                "skip_after_attempts": 2,
                "alternatives": ["profile_grade_level", "class_year", "current_grade"],
                "intake_field": "grade",
                "fact_kind": "profile_grade_level",
                "question_templates": [
                    "What grade are you currently in?",
                    "Are you a freshman, sophomore, junior, or senior?"
                ]
            },
            "school": {
                "priority": "P0",
                "friendly_name": "School Context",
                "time_estimate": "1 minute",
                "skip_after_attempts": 2,
                "alternatives": ["context_educational_setting", "school_name"],
                "intake_field": "school_name",
                "fact_kind": "context_educational_setting",
                "question_templates": [
                    "What school do you attend?",
                    "Tell me about your high school - public, private, charter?"
                ]
            },
            "passion": {
                "priority": "P0",
                "friendly_name": "Core Passion",
                "time_estimate": "3-5 minutes",
                "skip_after_attempts": 3,
                "alternatives": ["interests", "interests_academic_subject", "passion_area", "academic_interests"],
                "intake_field": "interests",
                "fact_kind": "interests_academic_subject",
                "question_templates": [
                    "What subjects or activities make you lose track of time?",
                    "What are you genuinely curious about?",
                    "If you had a free Saturday, what would you choose to do?"
                ]
            },
            "involvement": {
                "priority": "P1",
                "friendly_name": "Current Activities",
                "time_estimate": "5-7 minutes",
                "skip_after_attempts": 3,
                "alternatives": ["activities", "activities_project", "extracurriculars", "ec_list"],
                "intake_field": "activities",
                "fact_kind": "activities_project",
                "question_templates": [
                    "Walk me through how you currently spend your time outside class.",
                    "What activities are you involved in right now?",
                    "What do you do after school and on weekends?"
                ]
            },
            "gpa": {
                "priority": "P1",
                "friendly_name": "Academic Standing",
                "time_estimate": "2 minutes",
                "skip_after_attempts": 2,
                "alternatives": ["gpa_unweighted", "gpa_weighted", "academic_performance"],
                "intake_field": "gpa",
                "fact_kind": "gpa_unweighted",
                "question_templates": [
                    "What's your current GPA (unweighted if you know it)?",
                    "How are you doing academically? GPA-wise?"
                ]
            },
            "dream_school": {
                "priority": "P1",
                "friendly_name": "College Goals",
                "time_estimate": "2-3 minutes",
                "skip_after_attempts": 2,
                "alternatives": ["context_goal", "dream_schools", "college_goals"],
                "intake_field": "dream_school",
                "fact_kind": "context_goal",
                "question_templates": [
                    "Do you have any dream schools in mind?",
                    "Are there colleges you're excited about?",
                    "What kind of college environment are you looking for?"
                ]
            }
        }

        # MVA completion thresholds
        self.MVA_MIN_FOR_STRATEGY = 4  # Can skip to strategy discussion after 4 of 6 MVA facts
        self.MVA_TOTAL = 6

        # Phase requirements (data needed per phase)
        self.PHASE_REQUIREMENTS = {
            AssessmentPhase.DISCOVERY: {
                "required_data": [
                    "grade", "high_school", "interests", "activities",
                    "target_major", "target_colleges"
                ],
                "optional_data": [
                    "personality_type", "friend_group_size", "career_goals"
                ],
                "completion_threshold": 0.7  # 70% of required data
            },
            AssessmentPhase.NARRATIVE: {
                "required_data": [
                    "unique_experiences", "core_values", "challenges_overcome",
                    "defining_moments", "identity_keywords", "authentic_voice",
                    "standout_qualities"
                ],
                "optional_data": [
                    "family_immigration_story", "cultural_background", "adversity_faced"
                ],
                "completion_threshold": 0.7
            },
            AssessmentPhase.STRATEGY: {
                "required_data": [
                    "target_schools", "academic_gaps", "ec_gaps", "awards_gaps",
                    "competitive_positioning", "reach_match_safety_schools",
                    "application_strategy"
                ],
                "optional_data": [
                    "legacy_connections", "recruited_athlete_status", "geographic_diversity"
                ],
                "completion_threshold": 0.75
            },
            AssessmentPhase.TIME: {
                "required_data": [
                    "weekly_schedule", "time_constraints", "available_hours",
                    "priority_activities", "execution_capacity", "deadline_awareness",
                    "commitment_level"
                ],
                "optional_data": [
                    "family_obligations", "work_commitments", "health_constraints"
                ],
                "completion_threshold": 0.7
            }
        }

        # Phase order
        self.PHASE_ORDER = [
            AssessmentPhase.DISCOVERY,
            AssessmentPhase.NARRATIVE,
            AssessmentPhase.STRATEGY,
            AssessmentPhase.TIME
        ]

        # Question bank for each phase
        self.QUESTION_BANK = self._build_question_bank()

    # ========================================================================
    # MAIN EXECUTION
    # ========================================================================

    async def execute(self, input: IntelligenceInput) -> IntelligenceOutput:
        """
        Execute four-phase assessment flow logic

        Returns adaptive questions based on current phase completion
        """
        logger.info(f"[TYPE-080] Executing for student {input.student_id}")

        # Detect current phase
        current_phase = self._detect_current_phase(input.facts)
        logger.info(f"[TYPE-080] Current phase: {current_phase.value}")

        # Calculate phase statuses
        phase_statuses = self._calculate_all_phase_statuses(input.facts)

        # Generate adaptive questions for current phase
        adaptive_questions = self._generate_adaptive_questions(
            current_phase,
            phase_statuses,
            input.facts
        )

        # Extract insights
        insights = self._extract_cross_phase_insights(phase_statuses)

        # Generate next actions
        recommendations = self._generate_recommendations(
            current_phase,
            phase_statuses
        )

        # Calculate overall completion
        overall_completion = self._calculate_overall_completion(phase_statuses)

        # Build metadata
        metadata = {
            "current_phase": current_phase.value,
            "overall_completion": overall_completion,
            "phase_statuses": {
                phase.value: {
                    "completion": status["completion_percentage"],
                    "is_complete": status["is_complete"],
                    "missing_count": len(status["missing_data"])
                }
                for phase, status in phase_statuses.items()
            }
        }

        return IntelligenceOutput(
            response=None,  # Questions are returned separately
            facts_extracted=[],  # Facts extracted separately by agent
            confidence=0.9,
            next_questions=adaptive_questions,
            insights=insights,
            recommendations=recommendations,
            metadata=metadata
        )

    # ========================================================================
    # PHASE DETECTION & STATUS
    # ========================================================================

    def _detect_current_phase(self, facts: Dict[str, Any]) -> AssessmentPhase:
        """Detect which phase student is currently in"""
        phase_statuses = self._calculate_all_phase_statuses(facts)

        # Find first incomplete phase
        for phase in self.PHASE_ORDER:
            if not phase_statuses[phase]["is_complete"]:
                return phase

        # All complete, return last phase
        return AssessmentPhase.TIME

    def _calculate_all_phase_statuses(
        self,
        facts: Dict[str, Any]
    ) -> Dict[AssessmentPhase, Dict[str, Any]]:
        """Calculate status for all phases"""
        return {
            phase: self._calculate_phase_status(phase, facts)
            for phase in self.PHASE_ORDER
        }

    def _calculate_phase_status(
        self,
        phase: AssessmentPhase,
        facts: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Calculate status for a single phase"""
        requirements = self.PHASE_REQUIREMENTS[phase]
        required_data = requirements["required_data"]
        threshold = requirements["completion_threshold"]

        # Check which data exists (with semantic matching)
        collected_data = []
        missing_data = []

        for data_key in required_data:
            if self._has_semantic_match(data_key, facts):
                collected_data.append(data_key)
            else:
                missing_data.append(data_key)

        # Calculate completion
        completion_percentage = (
            (len(collected_data) / len(required_data) * 100)
            if required_data else 100
        )

        # Check if complete
        is_complete = (completion_percentage / 100) >= threshold
        readiness_gate_passed = is_complete

        logger.debug(
            f"[TYPE-080] Phase {phase.value}: "
            f"{completion_percentage:.0f}% complete, "
            f"{len(collected_data)}/{len(required_data)} collected"
        )

        return {
            "phase": phase,
            "completion_percentage": completion_percentage,
            "is_complete": is_complete,
            "missing_data": missing_data,
            "collected_data": collected_data,
            "readiness_gate_passed": readiness_gate_passed
        }

    def _has_semantic_match(self, required_field: str, facts: Dict[str, Any]) -> bool:
        """
        Check if we have semantically related data for a field

        Allows "current_activities" to satisfy "activities", etc.
        """
        # Direct match
        if required_field in facts:
            return True

        # Semantic mappings
        # Maps required fields to possible fact kinds that satisfy them
        mappings = {
            "activities": ["current_activities", "activities", "extracurriculars", "projects", "activities_volunteer_work", "activities_project", "activities_leadership_role"],
            "interests": ["interests", "passions", "subjects", "interests_academic_subject", "interests_career_interest"],
            "target_major": ["target_major", "intended_major", "major", "interests_career_interest"],
            "high_school": ["high_school", "school_name", "school", "context_educational_setting"],  # ✅ FIX: Add context_educational_setting
            "grade": ["grade", "class_year", "profile_grade_level", "grade_level"],  # ✅ FIX: Add profile_grade_level
            "target_colleges": ["target_colleges", "dream_schools", "college_list"],
        }

        acceptable_fields = mappings.get(required_field, [required_field])

        return any(field in facts for field in acceptable_fields)

    # ========================================================================
    # MVA (MINIMUM VIABLE ASSESSMENT) METHODS - v3.2.0
    # ========================================================================

    def get_mva_status(self, facts: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get MVA completion status

        Returns which MVA facts are collected, missing, and if ready for strategy
        """
        collected_mva = []
        missing_mva = []

        for mva_key, mva_config in self.MVA_FACTS.items():
            # Check if this MVA fact is collected (semantic match)
            alternatives = mva_config["alternatives"]
            has_fact = any(alt in facts for alt in alternatives)

            if has_fact:
                collected_mva.append(mva_key)
            else:
                missing_mva.append(mva_key)

        count = len(collected_mva)
        total = self.MVA_TOTAL
        can_skip_to_strategy = count >= self.MVA_MIN_FOR_STRATEGY

        return {
            "collected": collected_mva,
            "missing": missing_mva,
            "count": count,
            "total": total,
            "percentage": (count / total) * 100,
            "can_skip_to_strategy": can_skip_to_strategy,
            "progress_display": f"{count} of {total} questions"
        }

    def get_next_mva_question(self, facts: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Get next MVA question to ask

        Prioritizes P0 over P1, returns None if all MVA collected
        """
        mva_status = self.get_mva_status(facts)

        if not mva_status["missing"]:
            return None

        # Prioritize by P0 then P1
        p0_missing = []
        p1_missing = []

        for mva_key in mva_status["missing"]:
            mva_config = self.MVA_FACTS[mva_key]
            if mva_config["priority"] == "P0":
                p0_missing.append(mva_key)
            else:
                p1_missing.append(mva_key)

        # Ask P0 first, then P1
        next_mva_key = p0_missing[0] if p0_missing else p1_missing[0]
        next_mva_config = self.MVA_FACTS[next_mva_key]

        # Select first question template
        question_text = next_mva_config["question_templates"][0]

        return {
            "mva_key": next_mva_key,
            "question": question_text,
            "friendly_name": next_mva_config["friendly_name"],
            "priority": next_mva_config["priority"],
            "skip_after_attempts": next_mva_config["skip_after_attempts"],
            "fact_kind": next_mva_config["fact_kind"]
        }

    def is_mva_fact_collected(self, mva_key: str, facts: Dict[str, Any]) -> bool:
        """Check if specific MVA fact is collected"""
        if mva_key not in self.MVA_FACTS:
            return False

        alternatives = self.MVA_FACTS[mva_key]["alternatives"]
        return any(alt in facts for alt in alternatives)

    # ========================================================================
    # ADAPTIVE QUESTIONING
    # ========================================================================

    def _generate_adaptive_questions(
        self,
        current_phase: AssessmentPhase,
        phase_statuses: Dict[AssessmentPhase, Dict[str, Any]],
        facts: Dict[str, Any]
    ) -> List[AdaptiveQuestion]:
        """Generate adaptive questions for current phase"""
        current_status = phase_statuses[current_phase]
        missing_data = current_status["missing_data"]

        if not missing_data:
            logger.info(f"[TYPE-080] No missing data for {current_phase.value}")
            return []

        questions = []

        # Generate questions for top 3 missing items
        for data_key in missing_data[:3]:
            question_data = self.QUESTION_BANK.get(current_phase, {}).get(data_key)

            if question_data:
                questions.append(
                    create_question(
                        question=question_data["question"],
                        category=question_data["category"],
                        priority=QuestionPriority[question_data["priority"]],
                        rationale=question_data["rationale"]
                    )
                )

        logger.info(f"[TYPE-080] Generated {len(questions)} questions for {current_phase.value}")

        return questions

    # ========================================================================
    # INSIGHTS & RECOMMENDATIONS
    # ========================================================================

    def _extract_cross_phase_insights(
        self,
        phase_statuses: Dict[AssessmentPhase, Dict[str, Any]]
    ) -> List[str]:
        """Extract cross-phase insights"""
        insights = []

        discovery_complete = phase_statuses[AssessmentPhase.DISCOVERY]["is_complete"]
        narrative_complete = phase_statuses[AssessmentPhase.NARRATIVE]["is_complete"]
        strategy_complete = phase_statuses[AssessmentPhase.STRATEGY]["is_complete"]
        time_complete = phase_statuses[AssessmentPhase.TIME]["is_complete"]

        if discovery_complete and narrative_complete:
            insights.append("Strong foundation: Identity (Discovery) + Story (Narrative) aligned")

        if narrative_complete and strategy_complete:
            insights.append("Narrative → Strategy coherence validated")

        if strategy_complete and not time_complete:
            insights.append("Strategy defined but execution capacity not assessed - reality check needed")

        completed_phases = sum(1 for status in phase_statuses.values() if status["is_complete"])
        if completed_phases == 4:
            insights.append("Comprehensive assessment complete! Ready for strategic execution.")

        return insights

    def _generate_recommendations(
        self,
        current_phase: AssessmentPhase,
        phase_statuses: Dict[AssessmentPhase, Dict[str, Any]]
    ) -> List[str]:
        """Generate recommended next actions"""
        recommendations = []

        current_status = phase_statuses[current_phase]
        missing_count = len(current_status["missing_data"])

        if missing_count > 0:
            recommendations.append(
                f"Focus on completing {current_phase.value} phase "
                f"({missing_count} items remaining)"
            )

        if current_status["readiness_gate_passed"]:
            # Check if there's a next phase
            current_index = self.PHASE_ORDER.index(current_phase)
            if current_index < len(self.PHASE_ORDER) - 1:
                next_phase = self.PHASE_ORDER[current_index + 1]
                recommendations.append(
                    f"Ready to advance to {next_phase.value} phase!"
                )

        return recommendations

    def _calculate_overall_completion(
        self,
        phase_statuses: Dict[AssessmentPhase, Dict[str, Any]]
    ) -> float:
        """Calculate overall assessment completion"""
        total = sum(
            status["completion_percentage"]
            for status in phase_statuses.values()
        )
        return total / len(phase_statuses)

    # ========================================================================
    # QUESTION BANK
    # ========================================================================

    def _build_question_bank(self) -> Dict[AssessmentPhase, Dict[str, Dict[str, str]]]:
        """Build question bank for all phases"""
        return {
            AssessmentPhase.DISCOVERY: {
                "grade": {
                    "question": "What grade are you in right now?",
                    "category": "Academic Foundation",
                    "priority": "P0",
                    "rationale": "Essential baseline for timeline planning"
                },
                "high_school": {
                    "question": "What school do you currently attend?",
                    "category": "Academic Foundation",
                    "priority": "P0",
                    "rationale": "Context for rigor and opportunities"
                },
                "interests": {
                    "question": "What subjects make you lose track of time? What topics do you find yourself researching outside of class?",
                    "category": "Interests",
                    "priority": "P0",
                    "rationale": "Critical for understanding intellectual passions"
                },
                "activities": {
                    "question": "Walk me through your activities outside of school. What do you spend your time on and why?",
                    "category": "Activities",
                    "priority": "P0",
                    "rationale": "Reveals extracurriculars and time allocation"
                },
                "target_major": {
                    "question": "What do you think you might want to study in college? Any major or field that excites you?",
                    "category": "Academic Goals",
                    "priority": "P1",
                    "rationale": "Helps frame narrative and school selection"
                },
                "target_colleges": {
                    "question": "Do you have any dream schools or colleges you are thinking about?",
                    "category": "College Goals",
                    "priority": "P1",
                    "rationale": "Informs strategic planning and positioning"
                }
            },
            AssessmentPhase.NARRATIVE: {
                "unique_experiences": {
                    "question": "What experiences have shaped who you are? What moments defined your journey?",
                    "category": "Unique Experiences",
                    "priority": "P0",
                    "rationale": "Foundation of authentic narrative"
                },
                "core_values": {
                    "question": "What principles guide your decisions? What do you stand for?",
                    "category": "Core Values",
                    "priority": "P0",
                    "rationale": "Essential for narrative coherence"
                },
                "challenges_overcome": {
                    "question": "What obstacles have you faced, and how did you navigate them?",
                    "category": "Narrative Depth",
                    "priority": "P0",
                    "rationale": "Reveals resilience and growth"
                },
                "defining_moments": {
                    "question": "If you had to pick one or two moments that made you who you are today, what would they be?",
                    "category": "Narrative Depth",
                    "priority": "P0",
                    "rationale": "Core essay material"
                },
                "identity_keywords": {
                    "question": "How would your closest friends describe you in 3-5 words?",
                    "category": "Identity Formation",
                    "priority": "P1",
                    "rationale": "External validation of self-perception"
                },
                "authentic_voice": {
                    "question": "When you write or speak, what makes it uniquely YOU?",
                    "category": "Authentic Voice",
                    "priority": "P1",
                    "rationale": "Essay voice development"
                },
                "standout_qualities": {
                    "question": "What makes you different from other students with similar stats?",
                    "category": "Standout Qualities",
                    "priority": "P0",
                    "rationale": "Competitive differentiation"
                }
            },
            AssessmentPhase.STRATEGY: {
                "target_schools": {
                    "question": "What schools excite you and why? What programs/opportunities align with your goals?",
                    "category": "Target Schools",
                    "priority": "P0",
                    "rationale": "Drives entire strategic plan"
                },
                "academic_gaps": {
                    "question": "Looking at your transcript, where do you see room for growth academically?",
                    "category": "Academic Gaps",
                    "priority": "P1",
                    "rationale": "Identifies areas for improvement"
                },
                "ec_gaps": {
                    "question": "What extracurricular areas could strengthen your profile?",
                    "category": "EC Gaps",
                    "priority": "P1",
                    "rationale": "Activity portfolio optimization"
                },
                "awards_gaps": {
                    "question": "What competitions or awards could showcase your strengths?",
                    "category": "Awards Gaps",
                    "priority": "P1",
                    "rationale": "Recognition opportunities"
                },
                "competitive_positioning": {
                    "question": "How do you stack up against other applicants to your target schools?",
                    "category": "Competitive Positioning",
                    "priority": "P0",
                    "rationale": "Reality calibration"
                },
                "reach_match_safety_schools": {
                    "question": "Which schools are reaches, matches, and safeties for you?",
                    "category": "School Strategy",
                    "priority": "P0",
                    "rationale": "Balanced college list"
                },
                "application_strategy": {
                    "question": "How will you approach applications? ED, EA, RD strategy?",
                    "category": "Application Strategy",
                    "priority": "P0",
                    "rationale": "Timeline and resource allocation"
                }
            },
            AssessmentPhase.TIME: {
                "weekly_schedule": {
                    "question": "Walk me through a typical week. What takes up your time?",
                    "category": "Weekly Schedule",
                    "priority": "P0",
                    "rationale": "Reality check on capacity"
                },
                "available_hours": {
                    "question": "How many hours per week can you realistically dedicate to priority activities?",
                    "category": "Available Hours",
                    "priority": "P0",
                    "rationale": "Capacity planning foundation"
                },
                "time_constraints": {
                    "question": "What commitments limit your time? (Family, work, health, etc.)",
                    "category": "Time Constraints",
                    "priority": "P0",
                    "rationale": "Realistic constraint mapping"
                },
                "priority_activities": {
                    "question": "If you could only focus on 3 activities, which would they be and why?",
                    "category": "Priority Activities",
                    "priority": "P0",
                    "rationale": "Focus and impact maximization"
                },
                "execution_capacity": {
                    "question": "On a scale of 1-10, how confident are you in executing your plan?",
                    "category": "Execution Capacity",
                    "priority": "P1",
                    "rationale": "Self-assessment of readiness"
                },
                "deadline_awareness": {
                    "question": "What key deadlines are you tracking? (Applications, tests, competitions)",
                    "category": "Deadline Awareness",
                    "priority": "P0",
                    "rationale": "Timeline management"
                },
                "commitment_level": {
                    "question": "How committed are you to this process? What might derail you?",
                    "category": "Commitment Level",
                    "priority": "P1",
                    "rationale": "Accountability and obstacle planning"
                }
            }
        }
