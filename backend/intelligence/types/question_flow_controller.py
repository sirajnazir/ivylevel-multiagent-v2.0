"""TYPE-084: Question Flow Controller

Controls the dynamic flow of assessment questions.
"""

from typing import Any, Dict, List
from backend.intelligence.types.base import BaseIntelligenceType


class QuestionFlowController(BaseIntelligenceType):
    """Question Flow Controller - controls dynamic flow of assessment questions"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-084",
            name="Question Flow Controller",
            description="Controls dynamic flow of assessment questions"
        )

        # Coverage areas and their priorities
        self.coverage_areas = {
            "academic_profile": {
                "priority": 1.0,
                "min_questions": 3,
                "topics": ["gpa", "courses", "academic_interests", "performance_trends"]
            },
            "extracurriculars": {
                "priority": 0.95,
                "min_questions": 4,
                "topics": ["activities", "leadership", "time_commitment", "impact"]
            },
            "awards_honors": {
                "priority": 0.85,
                "min_questions": 2,
                "topics": ["awards", "competitions", "recognition"]
            },
            "interests_passions": {
                "priority": 0.90,
                "min_questions": 3,
                "topics": ["intellectual_curiosity", "hobbies", "learning_style"]
            },
            "goals_aspirations": {
                "priority": 0.80,
                "min_questions": 2,
                "topics": ["college_goals", "career_aspirations", "major_interests"]
            },
            "challenges_growth": {
                "priority": 0.75,
                "min_questions": 2,
                "topics": ["obstacles", "resilience", "personal_growth"]
            },
            "background_context": {
                "priority": 0.70,
                "min_questions": 2,
                "topics": ["family", "location", "opportunities", "constraints"]
            }
        }

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Control question flow dynamically"""
        conversation_history = context.get("conversation_history", [])
        current_coverage = context.get("current_coverage", {})
        time_elapsed = context.get("time_elapsed", 0)
        time_remaining = context.get("time_remaining", 60)
        student_responsiveness = context.get("student_responsiveness", "medium")
        detected_priorities = context.get("detected_priorities", [])

        # Determine current flow state
        flow_state = self._determine_flow_state(
            conversation_history,
            current_coverage,
            time_elapsed,
            time_remaining
        )

        # Analyze coverage status
        coverage_status = self._analyze_coverage(
            current_coverage,
            conversation_history
        )

        # Identify priority areas
        priority_areas = self._identify_priority_areas(
            coverage_status,
            detected_priorities,
            time_remaining
        )

        # Select next question
        next_question = self._select_next_question(
            flow_state,
            priority_areas,
            conversation_history,
            current_coverage,
            student_responsiveness
        )

        # Generate branching rationale
        branching_rationale = self._generate_branching_rationale(
            next_question,
            flow_state,
            priority_areas,
            coverage_status
        )

        # Identify follow-up needs
        follow_up_needed = self._identify_follow_ups(
            conversation_history,
            current_coverage
        )

        # Estimate remaining questions
        estimated_remaining = self._estimate_remaining_questions(
            coverage_status,
            time_remaining,
            student_responsiveness
        )

        # Allocate time
        time_allocation = self._allocate_time(
            priority_areas,
            time_remaining,
            estimated_remaining
        )

        return {
            "triggered": True,
            "data": {
                "next_question": next_question,
                "flow_state": flow_state,
                "branching_rationale": branching_rationale,
                "coverage_status": coverage_status,
                "priority_areas": priority_areas,
                "estimated_questions_remaining": estimated_remaining,
                "follow_up_needed": follow_up_needed,
                "time_allocation": time_allocation
            }
        }

    def _determine_flow_state(
        self,
        conversation_history: List[Dict],
        current_coverage: Dict,
        time_elapsed: int,
        time_remaining: int
    ) -> str:
        """Determine current flow state"""
        questions_asked = len(conversation_history)
        total_time = time_elapsed + time_remaining

        # Opening state (first 1-2 questions)
        if questions_asked <= 2:
            return "opening"

        # Closing state (last 10% of time or high coverage)
        coverage_score = self._calculate_coverage_score(current_coverage)
        if time_remaining < total_time * 0.10 or coverage_score >= 0.90:
            return "closing"

        # Investigation state
        if any(area.get("needs_investigation", False)
               for area in current_coverage.values()):
            return "investigation"

        # Clarification state
        if any(area.get("needs_clarification", False)
               for area in current_coverage.values()):
            return "clarification"

        # Validation state
        if coverage_score >= 0.70 and questions_asked >= 10:
            return "validation"

        # Exploration state (default)
        return "exploration"

    def _calculate_coverage_score(self, current_coverage: Dict) -> float:
        """Calculate overall coverage score"""
        if not current_coverage:
            return 0.0

        total_score = 0.0
        total_weight = 0.0

        for area_name, area_config in self.coverage_areas.items():
            weight = area_config["priority"]
            coverage = current_coverage.get(area_name, {}).get("coverage", 0.0)

            total_score += coverage * weight
            total_weight += weight

        return total_score / total_weight if total_weight > 0 else 0.0

    def _analyze_coverage(
        self,
        current_coverage: Dict,
        conversation_history: List[Dict]
    ) -> Dict:
        """Analyze coverage status for each area"""
        coverage_status = {}

        for area_name, area_config in self.coverage_areas.items():
            area_data = current_coverage.get(area_name, {})

            # Calculate coverage percentage
            topics_covered = area_data.get("topics_covered", [])
            required_topics = area_config["topics"]
            coverage_pct = len(topics_covered) / len(required_topics) if required_topics else 0

            # Check question count
            questions_asked = area_data.get("questions_asked", 0)
            min_questions = area_config["min_questions"]
            questions_met = questions_asked >= min_questions

            # Determine status
            if coverage_pct >= 0.80 and questions_met:
                status = "complete"
            elif coverage_pct >= 0.50:
                status = "in_progress"
            elif questions_asked > 0:
                status = "started"
            else:
                status = "not_started"

            coverage_status[area_name] = {
                "status": status,
                "coverage_percentage": round(coverage_pct * 100, 1),
                "questions_asked": questions_asked,
                "questions_needed": max(0, min_questions - questions_asked),
                "topics_covered": topics_covered,
                "topics_remaining": [t for t in required_topics if t not in topics_covered],
                "priority": area_config["priority"]
            }

        return coverage_status

    def _identify_priority_areas(
        self,
        coverage_status: Dict,
        detected_priorities: List[str],
        time_remaining: int
    ) -> List[str]:
        """Identify priority areas for next questions"""
        priorities = []

        # If time is short, focus on incomplete high-priority areas
        if time_remaining < 15:
            for area_name, status in coverage_status.items():
                if (status["status"] in ["not_started", "started"] and
                    status["priority"] >= 0.85):
                    priorities.append(area_name)
        else:
            # Normal priority: incomplete areas by priority
            for area_name, status in coverage_status.items():
                if status["status"] != "complete":
                    priorities.append(area_name)

            # Sort by priority score
            priorities.sort(
                key=lambda a: coverage_status[a]["priority"],
                reverse=True
            )

        # Boost detected priorities to top
        for detected in detected_priorities:
            if detected in priorities:
                priorities.remove(detected)
                priorities.insert(0, detected)

        return priorities[:3]  # Top 3 priorities

    def _select_next_question(
        self,
        flow_state: str,
        priority_areas: List[str],
        conversation_history: List[Dict],
        current_coverage: Dict,
        student_responsiveness: str
    ) -> Dict:
        """Select the next question to ask"""
        # Opening questions
        if flow_state == "opening":
            if len(conversation_history) == 0:
                return {
                    "type": "discovery",
                    "area": "general",
                    "question": "Tell me about yourself - what are you most excited about in school right now?",
                    "expected_duration": 5,
                    "follow_up_strategy": "explore_interests"
                }
            else:
                return {
                    "type": "discovery",
                    "area": "academic_profile",
                    "question": "What classes are you taking this year, and which ones do you enjoy most?",
                    "expected_duration": 5,
                    "follow_up_strategy": "academic_depth"
                }

        # Closing questions
        if flow_state == "closing":
            return {
                "type": "validation",
                "area": "general",
                "question": "Is there anything important about your background or goals that we haven't discussed yet?",
                "expected_duration": 3,
                "follow_up_strategy": "final_clarifications"
            }

        # Exploration questions (default)
        if priority_areas:
            next_area = priority_areas[0]
            return {
                "type": "discovery",
                "area": next_area,
                "question": self._generate_discovery_question(next_area),
                "expected_duration": 5,
                "follow_up_strategy": "explore_breadth"
            }

        # Fallback
        return {
            "type": "discovery",
            "area": "interests_passions",
            "question": "What do you love to do outside of school?",
            "expected_duration": 5,
            "follow_up_strategy": "personal_interests"
        }

    def _generate_discovery_question(self, area_name: str) -> str:
        """Generate discovery question for area"""
        templates = {
            "academic_profile": "What's your current GPA, and how have your grades trended over time?",
            "extracurriculars": "What activities are you involved in outside of class?",
            "awards_honors": "Have you won any awards or received recognition for your work?",
            "interests_passions": "What subjects or activities are you most passionate about?",
            "goals_aspirations": "What are your goals for college and your future career?",
            "challenges_growth": "What challenges have you faced in high school?",
            "background_context": "Tell me about your family and where you're from."
        }
        return templates.get(area_name, "Tell me about this area of your life.")

    def _generate_branching_rationale(
        self,
        next_question: Dict,
        flow_state: str,
        priority_areas: List[str],
        coverage_status: Dict
    ) -> str:
        """Explain why this question was chosen"""
        area = next_question["area"]

        if flow_state == "opening":
            return "Building rapport and establishing baseline understanding"
        elif flow_state == "closing":
            return "Wrapping up assessment and capturing any remaining important information"
        elif flow_state == "investigation":
            return f"Deep diving into {area} which appears to be a significant area"
        elif flow_state == "clarification":
            return f"Clarifying details about {area} to ensure accurate understanding"
        elif flow_state == "validation":
            return f"Validating understanding of {area} before moving forward"
        else:
            return f"Exploring {area} as a priority area with incomplete coverage"

    def _identify_follow_ups(
        self,
        conversation_history: List[Dict],
        current_coverage: Dict
    ) -> List[str]:
        """Identify areas needing follow-up"""
        follow_ups = []

        for area_name, area_data in current_coverage.items():
            # Incomplete coverage
            if area_data.get("coverage", 0) < 0.50:
                follow_ups.append(f"Complete coverage of {area_name}")

            # Vague responses detected
            if area_data.get("vague_responses", 0) > 0:
                follow_ups.append(f"Get more specific details about {area_name}")

            # Red flags
            if area_data.get("red_flags", []):
                follow_ups.append(f"Investigate concerns in {area_name}")

        return follow_ups[:5]  # Top 5

    def _estimate_remaining_questions(
        self,
        coverage_status: Dict,
        time_remaining: int,
        student_responsiveness: str
    ) -> int:
        """Estimate how many more questions needed"""
        # Count incomplete areas
        incomplete_areas = sum(
            1 for status in coverage_status.values()
            if status["status"] != "complete"
        )

        # Base estimate: 2-3 questions per incomplete area
        base_questions = incomplete_areas * 2.5

        # Adjust for responsiveness
        if student_responsiveness == "high":
            efficiency = 1.2
        elif student_responsiveness == "low":
            efficiency = 0.8
        else:
            efficiency = 1.0

        adjusted_questions = base_questions / efficiency

        # Cap by time available (assume 5 min per question)
        max_by_time = time_remaining / 5

        return int(min(adjusted_questions, max_by_time))

    def _allocate_time(
        self,
        priority_areas: List[str],
        time_remaining: int,
        estimated_questions: int
    ) -> Dict:
        """Allocate time across priority areas"""
        if not priority_areas or estimated_questions == 0:
            return {}

        time_per_question = time_remaining / max(estimated_questions, 1)

        allocation = {}
        for area in priority_areas:
            allocation[area] = {
                "estimated_minutes": round(time_per_question * 2, 1),
                "priority_rank": priority_areas.index(area) + 1
            }

        return allocation
