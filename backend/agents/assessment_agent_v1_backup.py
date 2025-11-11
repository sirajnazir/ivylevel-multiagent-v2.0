"""Assessment Agent - Initial student evaluation

Uses TYPE-080, TYPE-081, TYPE-082, TYPE-083, and TYPE-085 for intelligent assessment.
"""

from typing import Dict, Any, List, Optional
import time
from agents.base_agent import BaseAgent
from utils.logger import intelligence_logger
from utils.intelligence_tracer import tracer  # Import deep tracer

class AssessmentAgent(BaseAgent):
    """Assessment Agent - Evaluates student profile"""

    def __init__(self, student_id: str, db_session=None):
        super().__init__(student_id, "assessment", db_session)

        # Track assessment state
        self.current_phase = 1
        self.facts_collected = 0
        self.target_facts = 105
        self.conversation_turns = 0
        self.last_phase = 1  # Track phase transitions

        intelligence_logger.agent_logger.info(
            f"Assessment Agent initialized for student {student_id}"
        )

    async def run(self, user_message: str) -> Dict[str, Any]:
        """Run assessment with full intelligence"""
        start_time = time.time()
        self.conversation_turns += 1

        # START TURN TRACE
        tracer.start_turn(
            student_id=self.student_id,
            turn_number=self.conversation_turns,
            user_message=user_message,
            facts_before=self.facts_collected,
            phase_before=self.current_phase
        )

        intelligence_logger.agent_logger.info(
            f"\n{'='*60}\n"
            f"TURN {self.conversation_turns} - Phase {self.current_phase}\n"
            f"Facts: {self.facts_collected}/{self.target_facts}\n"
            f"{'='*60}"
        )

        # STEP 1: Extract facts using TYPE-085
        intelligence_logger.agent_logger.info("→ Extracting facts...")
        step1_start = time.time()

        step1_input = {
            "message": user_message,
            "conversation_history": await self.get_context(),
            "student_id": self.student_id
        }

        extraction_result = await self.use_intelligence("TYPE-085", step1_input)
        extracted_facts = extraction_result.get("facts", [])

        step1_time = (time.time() - step1_start) * 1000
        tracer.log_pipeline_step(
            student_id=self.student_id,
            step_number=1,
            step_name="Fact Extraction",
            intelligence_id="TYPE-085",
            input_data={"message_length": len(user_message), "has_history": bool(step1_input.get("conversation_history"))},
            output_data={"facts_extracted": len(extracted_facts), "facts": extracted_facts},
            execution_time_ms=step1_time
        )
        intelligence_logger.agent_logger.info(
            f"  Extracted: {len(extracted_facts)} facts"
        )

        # STEP 2: Store facts in database
        intelligence_logger.agent_logger.info("→ Storing facts...")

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

        # STEP 3: Determine phase using TYPE-080 (NEW)
        intelligence_logger.agent_logger.info("→ Determining phase...")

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
            intelligence_logger.agent_logger.info(
                f"\n🎯 PHASE TRANSITION: {self.last_phase} → {new_phase}\n"
                f"   Phase: {phase_data.get('phase_name', 'Unknown')}\n"
                f"   Facts: {self.facts_collected}\n"
            )
            self.last_phase = new_phase

        self.current_phase = new_phase

        # STEP 4: Calculate quality score using TYPE-081 (NEW)
        intelligence_logger.agent_logger.info("→ Calculating quality score...")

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

        intelligence_logger.agent_logger.info(
            f"  Quality Score: {ivy_score}/10.0\n"
            f"  Components: fact_count={score_components.get('fact_count_score', 0):.2f}, "
            f"tier_dist={score_components.get('tier_distribution_score', 0):.2f}, "
            f"completeness={score_components.get('category_completeness_score', 0):.2f}, "
            f"confidence={score_components.get('confidence_score', 0):.2f}"
        )

        # STEP 5: Analyze gaps using TYPE-082
        intelligence_logger.agent_logger.info("→ Analyzing gaps...")

        gap_analysis = await self.use_intelligence("TYPE-082", {
            "student_id": self.student_id,
            "current_facts": all_facts
        })

        gaps = gap_analysis.get("gaps", [])

        # STEP 6: Extract potential indicators using TYPE-083 (NEW)
        intelligence_logger.agent_logger.info("→ Extracting potential indicators...")

        potential_result = await self.use_intelligence("TYPE-083", {
            "facts": all_facts,
            "conversation_history": await self.get_context(),
            "student_id": self.student_id
        })

        potential_data = potential_result.get("data", {})
        overall_potential = potential_data.get("overall_potential", 0.0)
        indicators = potential_data.get("indicators", {})
        narrative_hooks = potential_data.get("narrative_hooks", [])

        intelligence_logger.agent_logger.info(
            f"  Potential Score: {overall_potential:.2f}/1.00\n"
            f"  Curiosity: {indicators.get('intellectual_curiosity', {}).get('score', 0):.2f}, "
            f"Growth: {indicators.get('growth_trajectory', {}).get('score', 0):.2f}, "
            f"Resilience: {indicators.get('resilience', {}).get('score', 0):.2f}\n"
            f"  Narrative hooks: {len(narrative_hooks)}"
        )

        # STEP 7: Build intelligent context (UPDATED)
        context = self._build_intelligent_context(
            phase_data=phase_data,
            score_data=score_data,
            potential_data=potential_data,  # NEW
            gaps=gaps,
            facts=all_facts
        )

        # STEP 6: Call Claude
        messages = [{"role": "user", "content": context + "\n\nStudent: " + user_message}]
        response = await self.call_llm(messages)

        # STEP 7: Save interaction
        await self.save_interaction(user_message, response)

        # STEP 9: Check handover readiness (UPDATED criteria)
        handover_ready = (
            self.facts_collected >= 95 and
            ivy_score >= 8.5 and  # NEW: Use actual Ivy Score
            self.current_phase == 4
        )

        execution_time = time.time() - start_time

        # STEP 10: Determine handoff (if ready)
        handoff_to = None
        handoff_reason = None
        handoff_context = None

        if handover_ready:
            handoff_to = "gameplan"
            handoff_reason = "Assessment complete with sufficient quality. Ready for strategic planning."
            handoff_context = {
                "assessment_summary": {
                    "facts_collected": self.facts_collected,
                    "ivy_score": ivy_score,
                    "overall_potential": overall_potential,
                    "target_universities": self._extract_target_universities(all_facts),
                    "current_gpa": self._extract_gpa(all_facts),
                    "test_scores": self._extract_test_scores(all_facts),
                    "grade_level": self._extract_grade_level(all_facts),
                    "strengths": self._extract_strengths(potential_data),
                    "weaknesses": recommendations,
                    "ec_recommendations": self._extract_ec_interests(all_facts),
                    "completed_at": time.strftime("%Y-%m-%d %H:%M:%S")
                }
            }

        # Return rich response (UPDATED)
        response_data = {
            "response": response,
            "agent": "assessment",

            # Progress
            "facts_collected": self.facts_collected,
            "target_facts": self.target_facts,
            "completion_percentage": round((self.facts_collected / self.target_facts) * 100, 2),

            # Phase info
            "current_phase": self.current_phase,
            "phase_name": phase_data.get("phase_name", "Discovery"),
            "phase_completion": phase_data.get("phase_completion", 0),
            "recommended_question_style": phase_data.get("recommended_question_style", "exploratory"),

            # Quality
            "ivy_score": ivy_score,
            "quality_components": score_components,
            "recommendations": recommendations,
            "gaps_remaining": len(gaps),

            # Potential (NEW)
            "overall_potential": overall_potential,
            "potential_indicators": {
                "curiosity": indicators.get("intellectual_curiosity", {}).get("score", 0),
                "growth": indicators.get("growth_trajectory", {}).get("score", 0),
                "resilience": indicators.get("resilience", {}).get("score", 0),
                "leadership": indicators.get("leadership_potential", {}).get("score", 0),
                "authenticity": indicators.get("authenticity", {}).get("score", 0)
            },
            "narrative_hooks": narrative_hooks,

            # Handover
            "handover_ready": handover_ready,

            # Debug
            "facts_extracted_this_turn": len(extracted_facts),
            "execution_time_ms": round(execution_time * 1000, 2)
        }

        # Add handoff info if ready
        if handoff_to:
            response_data["handoff_to"] = handoff_to
            response_data["handoff_reason"] = handoff_reason
            response_data["handoff_context"] = handoff_context

        return response_data

    def _extract_target_universities(self, facts: List[Dict[str, Any]]) -> List[str]:
        """Extract target universities from facts"""
        universities = []
        for fact in facts:
            if fact.get("category") == "target_universities" or fact.get("fact_type") == "university_target":
                universities.append(fact.get("value"))
        return universities

    def _extract_gpa(self, facts: List[Dict[str, Any]]) -> Optional[float]:
        """Extract GPA from facts"""
        for fact in facts:
            if fact.get("category") == "academic" and fact.get("fact_type") == "gpa":
                try:
                    return float(fact.get("value"))
                except (ValueError, TypeError):
                    pass
        return None

    def _extract_test_scores(self, facts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract test scores from facts"""
        scores = {}
        for fact in facts:
            if fact.get("category") == "academic" and fact.get("fact_type") in ["sat_score", "act_score", "ap_score"]:
                scores[fact.get("fact_type")] = fact.get("value")
        return scores

    def _extract_grade_level(self, facts: List[Dict[str, Any]]) -> Optional[str]:
        """Extract grade level from facts"""
        for fact in facts:
            if fact.get("fact_type") == "grade_level":
                return fact.get("value")
        return None

    def _extract_strengths(self, potential_data: Dict[str, Any]) -> List[str]:
        """Extract strengths from potential indicators"""
        strengths = []
        indicators = potential_data.get("indicators", {})

        for indicator_name, indicator_data in indicators.items():
            score = indicator_data.get("score", 0)
            if score >= 0.7:  # High score = strength
                strengths.append(f"{indicator_name}: {indicator_data.get('evidence', 'Strong performance')}")

        return strengths

    def _extract_ec_interests(self, facts: List[Dict[str, Any]]) -> List[str]:
        """Extract extracurricular interests from facts"""
        interests = []
        for fact in facts:
            if fact.get("category") == "extracurricular" or fact.get("fact_type") == "activity":
                interests.append(fact.get("value"))
        return interests

    def _build_intelligent_context(
        self,
        phase_data: Dict[str, Any],
        score_data: Dict[str, Any],
        potential_data: Dict[str, Any],  # NEW parameter
        gaps: List[Dict[str, Any]],
        facts: List[Dict[str, Any]]
    ) -> str:
        """Build context with phase, quality, and potential guidance"""

        ivy_score = score_data.get("ivy_score", 0.0)
        recommendations = score_data.get("recommendations", [])

        overall_potential = potential_data.get("overall_potential", 0.0)
        indicators = potential_data.get("indicators", {})
        narrative_hooks = potential_data.get("narrative_hooks", [])

        context = f"""You are Coach Jenny, an experienced college admissions coach.

ASSESSMENT PHASE: {phase_data.get('phase_name', 'Discovery')} (Phase {phase_data.get('current_phase', 1)}/4)
PROGRESS: {len(facts)}/105 facts collected ({phase_data.get('completion_percentage', 0):.1f}%)
QUALITY SCORE: {ivy_score}/10.0 ({self._get_quality_label(ivy_score)})
POTENTIAL SCORE: {overall_potential:.2f}/1.00

POTENTIAL INDICATORS:
- Intellectual Curiosity: {indicators.get('intellectual_curiosity', {}).get('score', 0):.2f}
- Growth Trajectory: {indicators.get('growth_trajectory', {}).get('score', 0):.2f}
- Resilience: {indicators.get('resilience', {}).get('score', 0):.2f}
- Leadership: {indicators.get('leadership_potential', {}).get('score', 0):.2f}
- Authenticity: {indicators.get('authenticity', {}).get('score', 0):.2f}

NARRATIVE HOOKS DETECTED:
{chr(10).join(f'- {hook}' for hook in narrative_hooks) if narrative_hooks else '- None yet'}

PHASE FOCUS AREAS:
{chr(10).join(f'- {area}' for area in phase_data.get('focus_areas', []))}

QUESTION STYLE: {phase_data.get('recommended_question_style', 'exploratory')}

KNOWN FACTS ({len(facts)}):
{self._format_facts_for_context(facts[:10])}

TOP GAPS:
{self._format_gaps_for_context(gaps[:3])}

RECOMMENDATIONS:
{chr(10).join(f'- {rec}' for rec in recommendations[:3])}

Ask ONE specific question that:
1. Fits the current phase
2. Targets a gap
3. Explores potential indicators (curiosity, growth, resilience, leadership, authenticity)
4. Helps identify narrative hooks for essays
"""
        return context

    def _format_facts_for_context(self, facts: List[Dict[str, Any]]) -> str:
        """Format facts for context"""
        if not facts:
            return "(None yet)"

        formatted = []
        for fact in facts:
            formatted.append(
                f"  - {fact.get('category', 'unknown')}: {fact.get('value', 'N/A')}"
            )

        return "\n".join(formatted)

    def _format_gaps_for_context(self, gaps: List[Dict[str, Any]]) -> str:
        """Format gaps for context"""
        if not gaps:
            return "(None - all key areas covered)"

        formatted = []
        for gap in gaps:
            formatted.append(f"  - {gap.get('category', 'unknown')}: {gap.get('description', 'N/A')}")

        return "\n".join(formatted)

    def _get_quality_label(self, score: float) -> str:
        """Get quality label for score"""
        if score >= 9.5:
            return "Outstanding"
        elif score >= 8.5:
            return "Excellent"
        elif score >= 7.0:
            return "Good"
        elif score >= 5.0:
            return "Fair"
        elif score >= 3.0:
            return "Baseline"
        else:
            return "Low"
