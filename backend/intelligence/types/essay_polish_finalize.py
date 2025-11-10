"""TYPE-038: Essay Polish & Finalize

Final polish and quality checks before essay submission.
"""

import logging
from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType

intelligence_logger = logging.getLogger('intelligence')


class EssayPolishFinalize(BaseIntelligenceType):
    """Essay Polish & Finalize Intelligence"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-038",
            name="Essay Polish & Finalize",
            description="Final polish and quality checks before submission"
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute essay polish and finalize

        Args:
            context: {
                "final_draft": str,
                "essay_prompt": {
                    "prompt_text": str,
                    "word_limit": int,
                    "prompt_type": str,
                    "school": str (optional)
                },
                "submission_deadline": str (optional)
            }

        Returns:
            {
                "triggered": bool,
                "data": {
                    "polish_score": float,
                    "readiness_assessment": {
                        "is_ready": bool,
                        "confidence_level": str,
                        "final_grade_estimate": str,
                        "submission_recommendation": str
                    },
                    "final_checks": {
                        "word_count_check": {
                            "current": int,
                            "limit": int,
                            "status": str,
                            "action_needed": str
                        },
                        "prompt_alignment_check": {
                            "fully_addresses_prompt": bool,
                            "missing_elements": List[str]
                        },
                        "opening_strength_check": {
                            "score": float,
                            "assessment": str,
                            "suggestion": str
                        },
                        "closing_strength_check": {
                            "score": float,
                            "assessment": str,
                            "suggestion": str
                        },
                        "flow_check": {
                            "score": float,
                            "issues": List[str]
                        },
                        "voice_consistency_check": {
                            "score": float,
                            "issues": List[str]
                        }
                    },
                    "polish_opportunities": List[{
                        "location": str,
                        "current_text": str,
                        "suggested_improvement": str,
                        "improvement_type": str
                    }],
                    "final_proofreading": {
                        "potential_issues": List[{
                            "type": str,
                            "location": str,
                            "description": str
                        }],
                        "proofreading_checklist": List[str]
                    },
                    "submission_checklist": List[{
                        "item": str,
                        "checked": bool,
                        "critical": bool
                    }],
                    "final_recommendations": List[str]
                }
            }
        """
        try:
            final_draft = context.get("final_draft", "")
            essay_prompt = context.get("essay_prompt", {})

            # Calculate polish score
            polish_score = self._calculate_polish_score(final_draft, essay_prompt)

            # Assess readiness for submission
            readiness_assessment = self._assess_readiness(final_draft, essay_prompt, polish_score)

            # Perform final checks
            final_checks = self._perform_final_checks(final_draft, essay_prompt)

            # Identify polish opportunities
            polish_opportunities = self._identify_polish_opportunities(final_draft)

            # Final proofreading
            final_proofreading = self._final_proofreading(final_draft)

            # Create submission checklist
            submission_checklist = self._create_submission_checklist(essay_prompt)

            # Generate final recommendations
            final_recommendations = self._generate_final_recommendations(
                readiness_assessment, final_checks, polish_opportunities
            )

            result = {
                "triggered": True,
                "data": {
                    "polish_score": round(polish_score, 3),
                    "readiness_assessment": readiness_assessment,
                    "final_checks": final_checks,
                    "polish_opportunities": polish_opportunities,
                    "final_proofreading": final_proofreading,
                    "submission_checklist": submission_checklist,
                    "final_recommendations": final_recommendations
                }
            }

            intelligence_logger.info(
                f"TYPE-038 Essay Polish & Finalize completed: "
                f"Polish score {polish_score:.2f}, "
                f"Ready: {readiness_assessment['is_ready']}"
            )

            return result

        except Exception as e:
            intelligence_logger.error(f"TYPE-038 execution failed: {str(e)}")
            return {"triggered": False, "data": {}, "error": str(e)}

    def _calculate_polish_score(self, final_draft: str, essay_prompt: Dict[str, Any]) -> float:
        """Calculate overall polish score (0-1)"""

        scores = []

        # Word count alignment
        word_count = len(final_draft.split())
        word_limit = essay_prompt.get("word_limit", 650)

        if 0.9 * word_limit <= word_count <= word_limit:
            scores.append(1.0)
        elif 0.8 * word_limit <= word_count <= 1.1 * word_limit:
            scores.append(0.80)
        else:
            scores.append(0.60)

        # Opening strength
        paragraphs = final_draft.split("\n\n")
        if paragraphs and len(paragraphs[0]) >= 100:
            scores.append(0.90)
        elif paragraphs and len(paragraphs[0]) >= 50:
            scores.append(0.70)
        else:
            scores.append(0.50)

        # Closing strength
        if paragraphs and len(paragraphs[-1]) >= 80:
            scores.append(0.90)
        elif paragraphs and len(paragraphs[-1]) >= 40:
            scores.append(0.70)
        else:
            scores.append(0.50)

        # Flow (transitions)
        transition_words = ["however", "although", "therefore", "when", "after", "while", "as", "because"]
        transition_count = sum(1 for word in transition_words if word in final_draft.lower())
        if transition_count >= 4:
            scores.append(0.90)
        elif transition_count >= 2:
            scores.append(0.75)
        else:
            scores.append(0.60)

        # Voice consistency (first person usage)
        first_person_count = final_draft.lower().count("i ") + final_draft.lower().count("my ")
        if 5 <= first_person_count <= 20:
            scores.append(0.90)
        elif first_person_count >= 2:
            scores.append(0.75)
        else:
            scores.append(0.60)

        return sum(scores) / len(scores)

    def _assess_readiness(
        self,
        final_draft: str,
        essay_prompt: Dict[str, Any],
        polish_score: float
    ) -> Dict[str, Any]:
        """Assess if essay is ready for submission"""

        # Determine readiness
        is_ready = polish_score >= 0.85

        # Confidence level
        if polish_score >= 0.90:
            confidence_level = "very_high"
            final_grade_estimate = "A/A-"
            submission_recommendation = "Essay is polished and ready to submit with confidence"
        elif polish_score >= 0.85:
            confidence_level = "high"
            final_grade_estimate = "A-/B+"
            submission_recommendation = "Essay is ready to submit. Minor polish opportunities identified but not critical."
        elif polish_score >= 0.75:
            confidence_level = "moderate"
            final_grade_estimate = "B+/B"
            submission_recommendation = "Consider one more round of polish to strengthen weak areas before submitting"
        else:
            confidence_level = "low"
            final_grade_estimate = "B/B-"
            submission_recommendation = "Additional revision recommended before submission"

        return {
            "is_ready": is_ready,
            "confidence_level": confidence_level,
            "final_grade_estimate": final_grade_estimate,
            "submission_recommendation": submission_recommendation
        }

    def _perform_final_checks(self, final_draft: str, essay_prompt: Dict[str, Any]) -> Dict[str, Any]:
        """Perform comprehensive final checks"""

        # Word count check
        word_count = len(final_draft.split())
        word_limit = essay_prompt.get("word_limit", 650)

        if word_count > word_limit:
            wc_status = "over_limit"
            wc_action = f"REQUIRED: Cut {word_count - word_limit} words to meet limit"
        elif word_count > word_limit * 0.95:
            wc_status = "optimal"
            wc_action = "No action needed - word count is optimal"
        elif word_count >= word_limit * 0.85:
            wc_status = "acceptable"
            wc_action = "Word count acceptable, could add a few more words if desired"
        else:
            wc_status = "under_target"
            wc_action = f"Consider adding {int(word_limit * 0.90 - word_count)} words for better development"

        # Prompt alignment check
        prompt_text = essay_prompt.get("prompt_text", "").lower()
        missing_elements = []

        if "challenge" in prompt_text and "challenge" not in final_draft.lower():
            missing_elements.append("Explicit mention of the challenge")

        if "learn" in prompt_text and "learn" not in final_draft.lower():
            missing_elements.append("What you learned")

        if "why" in prompt_text and essay_prompt.get("prompt_type") == "why_school":
            school = essay_prompt.get("school", "this school")
            if school.lower() not in final_draft.lower():
                missing_elements.append(f"Specific mention of {school}")

        # Opening strength check
        paragraphs = final_draft.split("\n\n")
        opening_score = 0.70
        opening_assessment = "adequate"
        opening_suggestion = ""

        if paragraphs and len(paragraphs[0]) >= 120:
            opening_score = 0.95
            opening_assessment = "strong"
            opening_suggestion = "Opening effectively hooks the reader"
        elif paragraphs and len(paragraphs[0]) >= 80:
            opening_score = 0.80
            opening_assessment = "good"
            opening_suggestion = "Opening is solid, could be slightly more engaging"
        else:
            opening_score = 0.60
            opening_assessment = "weak"
            opening_suggestion = "Consider strengthening opening with more vivid hook"

        # Closing strength check
        closing_score = 0.70
        closing_assessment = "adequate"
        closing_suggestion = ""

        if paragraphs and len(paragraphs[-1]) >= 100:
            closing_score = 0.95
            closing_assessment = "strong"
            closing_suggestion = "Conclusion provides thoughtful reflection and closure"
        elif paragraphs and len(paragraphs[-1]) >= 60:
            closing_score = 0.80
            closing_assessment = "good"
            closing_suggestion = "Conclusion is solid"
        else:
            closing_score = 0.60
            closing_assessment = "weak"
            closing_suggestion = "Strengthen conclusion with deeper reflection"

        # Flow check
        flow_score = 0.75
        flow_issues = []

        transition_count = sum(1 for word in ["however", "although", "when", "after", "while", "because"]
                               if word in final_draft.lower())

        if transition_count < 2:
            flow_issues.append("Limited transitions between ideas")
            flow_score = 0.60
        elif transition_count >= 4:
            flow_score = 0.90

        if len(paragraphs) < 3:
            flow_issues.append("Consider breaking into more paragraphs")
            flow_score = min(flow_score, 0.70)

        # Voice consistency check
        voice_score = 0.75
        voice_issues = []

        first_person_count = final_draft.lower().count("i ") + final_draft.lower().count("my ")
        if first_person_count < 3:
            voice_issues.append("Voice could be more personal")
            voice_score = 0.65

        if "one should" in final_draft.lower() or "people must" in final_draft.lower():
            voice_issues.append("Avoid impersonal language like 'one should'")
            voice_score = min(voice_score, 0.70)

        return {
            "word_count_check": {
                "current": word_count,
                "limit": word_limit,
                "status": wc_status,
                "action_needed": wc_action
            },
            "prompt_alignment_check": {
                "fully_addresses_prompt": len(missing_elements) == 0,
                "missing_elements": missing_elements
            },
            "opening_strength_check": {
                "score": round(opening_score, 2),
                "assessment": opening_assessment,
                "suggestion": opening_suggestion
            },
            "closing_strength_check": {
                "score": round(closing_score, 2),
                "assessment": closing_assessment,
                "suggestion": closing_suggestion
            },
            "flow_check": {
                "score": round(flow_score, 2),
                "issues": flow_issues
            },
            "voice_consistency_check": {
                "score": round(voice_score, 2),
                "issues": voice_issues
            }
        }

    def _identify_polish_opportunities(self, final_draft: str) -> List[Dict[str, str]]:
        """Identify specific polish opportunities"""

        opportunities = []

        # Check for weak words
        weak_words = ["very", "really", "quite", "somewhat", "rather", "just"]
        for word in weak_words:
            if f" {word} " in final_draft.lower():
                opportunities.append({
                    "location": "Throughout essay",
                    "current_text": f"Contains weak modifier '{word}'",
                    "suggested_improvement": f"Remove or replace '{word}' with more specific language",
                    "improvement_type": "word_choice"
                })
                break  # Only flag once

        # Check for passive voice indicators
        passive_indicators = ["was ", " were ", "been "]
        passive_count = sum(final_draft.lower().count(indicator) for indicator in passive_indicators)

        if passive_count > 3:
            opportunities.append({
                "location": "Multiple locations",
                "current_text": "Some passive voice constructions",
                "suggested_improvement": "Consider active voice where possible for more dynamic writing",
                "improvement_type": "sentence_structure"
            })

        # Check for clichés
        cliches = ["at the end of the day", "think outside the box", "when all is said and done"]
        for cliche in cliches:
            if cliche in final_draft.lower():
                opportunities.append({
                    "location": "Contains cliché phrase",
                    "current_text": f"'{cliche}'",
                    "suggested_improvement": "Replace with original, specific language",
                    "improvement_type": "originality"
                })

        return opportunities[:5]  # Top 5

    def _final_proofreading(self, final_draft: str) -> Dict[str, Any]:
        """Final proofreading check"""

        potential_issues = []

        # Check for very long sentences
        sentences = final_draft.split(".")
        for i, sentence in enumerate(sentences):
            if len(sentence) > 300:
                potential_issues.append({
                    "type": "sentence_length",
                    "location": f"Sentence {i+1}",
                    "description": "Very long sentence - verify it's clear and readable"
                })

        # Check for double spaces
        if "  " in final_draft:
            potential_issues.append({
                "type": "formatting",
                "location": "Multiple locations",
                "description": "Double spaces detected - clean up formatting"
            })

        # Check for proper ending
        if final_draft and final_draft[-1] not in ".!?":
            potential_issues.append({
                "type": "punctuation",
                "location": "End of essay",
                "description": "Essay should end with proper punctuation"
            })

        # Proofreading checklist
        proofreading_checklist = [
            "Read essay aloud to catch awkward phrasing",
            "Check for typos and spelling errors",
            "Verify all punctuation is correct",
            "Check for consistent verb tense",
            "Verify proper capitalization",
            "Check that all sentences are complete",
            "Remove any double spaces or formatting issues",
            "Verify word count is within limit",
            "Check that essay has your name (if required)",
            "Save final version with clear filename"
        ]

        return {
            "potential_issues": potential_issues,
            "proofreading_checklist": proofreading_checklist
        }

    def _create_submission_checklist(self, essay_prompt: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create submission checklist"""

        checklist = [
            {
                "item": "Essay is within word limit",
                "checked": False,
                "critical": True
            },
            {
                "item": "Essay fully addresses the prompt",
                "checked": False,
                "critical": True
            },
            {
                "item": "Opening hooks reader's attention",
                "checked": False,
                "critical": False
            },
            {
                "item": "Essay has clear paragraphs and structure",
                "checked": False,
                "critical": False
            },
            {
                "item": "Voice is authentic and personal",
                "checked": False,
                "critical": False
            },
            {
                "item": "No grammar, spelling, or punctuation errors",
                "checked": False,
                "critical": True
            },
            {
                "item": "Conclusion provides meaningful reflection",
                "checked": False,
                "critical": False
            },
            {
                "item": "Essay has been proofread by at least one other person",
                "checked": False,
                "critical": False
            },
            {
                "item": "Final version saved with clear filename",
                "checked": False,
                "critical": True
            },
            {
                "item": "Correct essay uploaded to correct application",
                "checked": False,
                "critical": True
            }
        ]

        return checklist

    def _generate_final_recommendations(
        self,
        readiness_assessment: Dict[str, Any],
        final_checks: Dict[str, Any],
        polish_opportunities: List[Dict[str, str]]
    ) -> List[str]:
        """Generate final recommendations"""

        recommendations = []

        # Readiness-based
        if not readiness_assessment["is_ready"]:
            recommendations.append("Address all critical issues before submitting")

        # Word count
        wc_status = final_checks["word_count_check"]["status"]
        if wc_status == "over_limit":
            recommendations.append("CRITICAL: Must cut words to meet word limit before submission")

        # Prompt alignment
        if not final_checks["prompt_alignment_check"]["fully_addresses_prompt"]:
            recommendations.append("Ensure all parts of the prompt are explicitly addressed")

        # Opening/closing
        if final_checks["opening_strength_check"]["score"] < 0.75:
            recommendations.append("Strengthen opening to better hook the reader")

        if final_checks["closing_strength_check"]["score"] < 0.75:
            recommendations.append("Enhance conclusion with deeper reflection")

        # Polish opportunities
        if len(polish_opportunities) > 0:
            recommendations.append(f"Consider {len(polish_opportunities)} polish opportunities identified")

        # General
        recommendations.append("Have someone else read essay before submitting")
        recommendations.append("Read essay aloud one final time to catch any issues")

        # If ready
        if readiness_assessment["is_ready"]:
            recommendations.append("Essay is ready for submission!")

        return recommendations
