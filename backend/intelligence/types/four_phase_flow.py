"""TYPE-080: Four-Phase Assessment Flow

Orchestrates progression through 4 assessment phases:
1. Discovery (0-25 facts): Broad exploration, trust building
2. Deep Dive (26-60 facts): Detailed probing, gap identification
3. Validation (61-90 facts): Cross-verification, quality checks
4. Synthesis (91-105 facts): Final gaps, handover preparation
"""

from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType
import time
from backend.utils.logger import intelligence_logger

class FourPhaseFlow(BaseIntelligenceType):
    """TYPE-080: Four-Phase Assessment Flow"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-080",
            name="Four-Phase Assessment Flow",
            description="Orchestrates 4-phase assessment progression"
        )

        # Phase definitions from v36.2
        self.phases = {
            1: {
                "name": "Discovery",
                "range": (0, 25),
                "description": "Broad exploration and trust building",
                "question_style": "open_ended_exploratory",
                "focus_areas": ["grade", "school", "gpa", "interests", "activities", "target_colleges"],
                "goals": ["build_rapport", "identify_interests", "understand_context"]
            },
            2: {
                "name": "Deep Dive",
                "range": (26, 60),
                "description": "Detailed probing and gap identification",
                "question_style": "specific_targeted",
                "focus_areas": ["activity_depth", "leadership_roles", "awards", "unique_experiences"],
                "goals": ["extract_details", "identify_gaps", "assess_depth"]
            },
            3: {
                "name": "Validation",
                "range": (61, 90),
                "description": "Cross-verification and quality checks",
                "question_style": "clarifying_validating",
                "focus_areas": ["verify_facts", "resolve_conflicts", "fill_context"],
                "goals": ["verify_accuracy", "ensure_completeness", "quality_check"]
            },
            4: {
                "name": "Synthesis",
                "range": (91, 105),
                "description": "Final gaps and handover preparation",
                "question_style": "final_clarification",
                "focus_areas": ["critical_gaps", "final_validation", "handover_readiness"],
                "goals": ["fill_critical_gaps", "prepare_handover", "final_validation"]
            }
        }

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Determine current assessment phase and generate guidance

        Input:
            - facts_collected: int
            - target_facts: int (default 105)
            - conversation_turns: int
            - student_id: str

        Output:
            - triggered: bool
            - data: {
                current_phase: int,
                phase_name: str,
                completion_percentage: float,
                phase_completion: float,
                recommended_question_style: str,
                focus_areas: List[str],
                phase_goals: List[str],
                next_milestone: int,
                should_transition: bool,
                facts_in_phase: int,
                facts_needed_for_next_phase: int
            }
        """
        start_time = time.time()

        facts_collected = input_data.get("facts_collected", 0)
        target_facts = input_data.get("target_facts", 105)
        conversation_turns = input_data.get("conversation_turns", 0)
        student_id = input_data.get("student_id", "unknown")

        # Determine phase based on facts collected
        current_phase = self._determine_phase(facts_collected)
        phase_info = self.phases[current_phase]

        # Calculate completion percentages
        overall_completion = (facts_collected / target_facts) * 100
        phase_completion = self._calculate_phase_completion(
            facts_collected,
            phase_info["range"]
        )

        # Determine next milestone
        next_milestone = self._get_next_milestone(facts_collected, current_phase)

        # Check if should transition to next phase
        should_transition = facts_collected >= phase_info["range"][1]

        # Calculate facts within this phase
        phase_start = phase_info["range"][0]
        facts_in_phase = max(0, facts_collected - phase_start)
        facts_needed = max(0, phase_info["range"][1] - facts_collected)

        result = {
            "triggered": True,
            "data": {
                "current_phase": current_phase,
                "phase_name": phase_info["name"],
                "description": phase_info["description"],
                "completion_percentage": round(overall_completion, 2),
                "phase_completion": round(phase_completion, 2),
                "recommended_question_style": phase_info["question_style"],
                "focus_areas": phase_info["focus_areas"],
                "phase_goals": phase_info["goals"],
                "next_milestone": next_milestone,
                "should_transition": should_transition,
                "facts_in_phase": facts_in_phase,
                "facts_needed_for_next_phase": facts_needed,
                "execution_time": time.time() - start_time
            }
        }

        # Log phase analysis
        intelligence_logger.log_intelligence_execution(
            type_code=self.type_code,
            input_data=input_data,
            output_data=result["data"],
            execution_time=time.time() - start_time,
            student_id=student_id
        )

        # Log phase transitions
        if should_transition and current_phase < 4:
            intelligence_logger.agent_logger.info(
                f"⚠️ PHASE TRANSITION READY: Student {student_id} ready to move from "
                f"Phase {current_phase} ({phase_info['name']}) to Phase {current_phase + 1}"
            )

        return result

    def _determine_phase(self, facts_collected: int) -> int:
        """Determine which phase student is in based on fact count"""
        for phase_num, phase_info in self.phases.items():
            min_facts, max_facts = phase_info["range"]
            if facts_collected <= max_facts:
                return phase_num

        # Beyond phase 4 (> 105 facts)
        return 4

    def _calculate_phase_completion(self, facts_collected: int, phase_range: tuple) -> float:
        """Calculate completion percentage within current phase"""
        phase_start, phase_end = phase_range

        if facts_collected < phase_start:
            return 0.0

        if facts_collected >= phase_end:
            return 100.0

        facts_in_phase = facts_collected - phase_start
        phase_total = phase_end - phase_start

        return (facts_in_phase / phase_total) * 100

    def _get_next_milestone(self, facts_collected: int, current_phase: int) -> int:
        """Get next milestone to reach"""
        milestones = [25, 60, 90, 105]

        for milestone in milestones:
            if facts_collected < milestone:
                return milestone

        return 105

    def get_phase_guidance(self, current_phase: int) -> Dict[str, Any]:
        """Get guidance for coaching in current phase"""
        phase_info = self.phases.get(current_phase, self.phases[1])

        return {
            "phase": current_phase,
            "name": phase_info["name"],
            "question_style": phase_info["question_style"],
            "focus_areas": phase_info["focus_areas"],
            "coaching_tips": self._get_coaching_tips(current_phase)
        }

    def _get_coaching_tips(self, phase: int) -> List[str]:
        """Get coaching tips for each phase"""
        tips = {
            1: [
                "Ask open-ended questions to build trust",
                "Focus on student's interests and passions",
                "Explore broadly before diving deep",
                "Let student share what excites them"
            ],
            2: [
                "Probe for specific details about activities",
                "Ask about leadership roles and impact",
                "Identify unique experiences",
                "Assess depth vs breadth of involvement"
            ],
            3: [
                "Verify facts mentioned earlier",
                "Clarify inconsistencies gently",
                "Fill in missing context",
                "Ensure accuracy of all data"
            ],
            4: [
                "Address remaining critical gaps",
                "Final verification questions",
                "Prepare for handover to GamePlan",
                "Ensure 105-fact target met"
            ]
        }

        return tips.get(phase, tips[1])
