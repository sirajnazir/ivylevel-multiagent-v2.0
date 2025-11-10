"""TYPE-036: Essay Draft Review

Reviews essay drafts and provides comprehensive feedback across multiple dimensions.
"""

import logging
from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType

intelligence_logger = logging.getLogger('intelligence')


class EssayDraftReview(BaseIntelligenceType):
    """Essay Draft Review Intelligence"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-036",
            name="Essay Draft Review",
            description="Reviews essay drafts and provides comprehensive feedback"
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute essay draft review

        Args:
            context: {
                "draft_text": str,
                "essay_prompt": {
                    "prompt_text": str,
                    "word_limit": int,
                    "prompt_type": str
                },
                "outline_used": Dict (optional),
                "draft_number": int (1, 2, 3, etc.)
            }

        Returns:
            {
                "triggered": bool,
                "data": {
                    "overall_score": float,
                    "overall_grade": str,
                    "dimension_scores": {
                        "content_quality": float,
                        "structure": float,
                        "voice": float,
                        "prompt_response": float,
                        "technical_writing": float,
                        "impact": float
                    },
                    "strengths": List[str],
                    "areas_for_improvement": List[{
                        "dimension": str,
                        "issue": str,
                        "severity": str,
                        "suggestion": str
                    }],
                    "prompt_alignment": {
                        "addresses_prompt": bool,
                        "coverage": str,
                        "missing_elements": List[str]
                    },
                    "structure_analysis": {
                        "opening_strength": str,
                        "body_organization": str,
                        "conclusion_strength": str,
                        "transitions": str
                    },
                    "voice_analysis": {
                        "authenticity": str,
                        "tone": str,
                        "consistency": str
                    },
                    "technical_issues": List[{
                        "type": str,
                        "location": str,
                        "description": str
                    }],
                    "word_count_analysis": {
                        "current_count": int,
                        "target": int,
                        "status": str,
                        "recommendation": str
                    },
                    "next_steps": List[str],
                    "readiness_level": str
                }
            }
        """
        try:
            draft_text = context.get("draft_text", "")
            essay_prompt = context.get("essay_prompt", {})
            draft_number = context.get("draft_number", 1)

            # Analyze across 6 dimensions
            dimension_scores = self._score_dimensions(draft_text, essay_prompt)

            # Calculate overall score
            overall_score = self._calculate_overall_score(dimension_scores)
            overall_grade = self._determine_grade(overall_score)

            # Identify strengths
            strengths = self._identify_strengths(dimension_scores, draft_text)

            # Identify areas for improvement
            areas_for_improvement = self._identify_improvements(dimension_scores, draft_text, essay_prompt)

            # Analyze prompt alignment
            prompt_alignment = self._analyze_prompt_alignment(draft_text, essay_prompt)

            # Analyze structure
            structure_analysis = self._analyze_structure(draft_text)

            # Analyze voice
            voice_analysis = self._analyze_voice(draft_text)

            # Identify technical issues
            technical_issues = self._identify_technical_issues(draft_text)

            # Analyze word count
            word_count_analysis = self._analyze_word_count(draft_text, essay_prompt)

            # Determine readiness and next steps
            readiness_level = self._determine_readiness(overall_score, draft_number)
            next_steps = self._generate_next_steps(areas_for_improvement, readiness_level, draft_number)

            result = {
                "triggered": True,
                "data": {
                    "overall_score": round(overall_score, 3),
                    "overall_grade": overall_grade,
                    "dimension_scores": {k: round(v, 3) for k, v in dimension_scores.items()},
                    "strengths": strengths,
                    "areas_for_improvement": areas_for_improvement,
                    "prompt_alignment": prompt_alignment,
                    "structure_analysis": structure_analysis,
                    "voice_analysis": voice_analysis,
                    "technical_issues": technical_issues,
                    "word_count_analysis": word_count_analysis,
                    "next_steps": next_steps,
                    "readiness_level": readiness_level
                }
            }

            intelligence_logger.info(
                f"TYPE-036 Essay Draft Review completed: "
                f"Score {overall_score:.2f}, Grade {overall_grade}, "
                f"{len(areas_for_improvement)} improvements identified"
            )

            return result

        except Exception as e:
            intelligence_logger.error(f"TYPE-036 execution failed: {str(e)}")
            return {"triggered": False, "data": {}, "error": str(e)}

    def _score_dimensions(self, draft_text: str, essay_prompt: Dict[str, Any]) -> Dict[str, float]:
        """Score essay across 6 dimensions"""

        scores = {}

        # 1. Content Quality (0-1)
        scores["content_quality"] = self._score_content_quality(draft_text)

        # 2. Structure (0-1)
        scores["structure"] = self._score_structure(draft_text)

        # 3. Voice (0-1)
        scores["voice"] = self._score_voice(draft_text)

        # 4. Prompt Response (0-1)
        scores["prompt_response"] = self._score_prompt_response(draft_text, essay_prompt)

        # 5. Technical Writing (0-1)
        scores["technical_writing"] = self._score_technical_writing(draft_text)

        # 6. Impact (0-1)
        scores["impact"] = self._score_impact(draft_text)

        return scores

    def _score_content_quality(self, draft_text: str) -> float:
        """Score content quality: specificity, details, depth"""
        score = 0.50  # Base score

        # Check for specific details (numbers, names, dates)
        specific_indicators = ["$", "%", "th grade", "year", "week", "day"]
        if any(indicator in draft_text for indicator in specific_indicators):
            score += 0.20

        # Check for vivid details
        if len(draft_text) > 300 and draft_text.count(".") >= 5:
            score += 0.15

        # Check for depth (longer thoughtful pieces)
        if len(draft_text) > 500:
            score += 0.15

        return min(score, 1.0)

    def _score_structure(self, draft_text: str) -> float:
        """Score structure: organization, flow, transitions"""
        score = 0.50  # Base score

        # Check for paragraph structure
        paragraphs = draft_text.split("\n\n")
        if 3 <= len(paragraphs) <= 7:
            score += 0.20

        # Check for transition words
        transitions = ["however", "although", "because", "when", "after", "before", "as", "while", "eventually", "finally"]
        transition_count = sum(1 for t in transitions if t in draft_text.lower())
        if transition_count >= 3:
            score += 0.15

        # Check for clear beginning/end
        if len(draft_text) > 200:
            score += 0.15

        return min(score, 1.0)

    def _score_voice(self, draft_text: str) -> float:
        """Score voice: authenticity, personal tone, consistency"""
        score = 0.50  # Base score

        # Check for first person
        first_person_count = draft_text.lower().count("i ") + draft_text.lower().count("my ") + draft_text.lower().count("me ")
        if first_person_count >= 3:
            score += 0.20

        # Check for personal reflection
        reflection_words = ["realized", "learned", "understood", "discovered", "felt", "thought", "believed"]
        if any(word in draft_text.lower() for word in reflection_words):
            score += 0.15

        # Check for conversational tone (contractions are okay in college essays)
        if "'" in draft_text:
            score += 0.10

        return min(score, 1.0)

    def _score_prompt_response(self, draft_text: str, essay_prompt: Dict[str, Any]) -> float:
        """Score how well essay responds to prompt"""
        score = 0.60  # Base score for attempting the prompt

        prompt_text = essay_prompt.get("prompt_text", "").lower()

        # Check for key prompt words in essay
        prompt_keywords = [word for word in prompt_text.split() if len(word) > 4]
        matches = sum(1 for keyword in prompt_keywords if keyword in draft_text.lower())

        if matches >= 2:
            score += 0.20

        # Check if essay seems on-topic
        if len(draft_text) > 300:
            score += 0.20

        return min(score, 1.0)

    def _score_technical_writing(self, draft_text: str) -> float:
        """Score technical writing: grammar, mechanics, clarity"""
        score = 0.70  # Assume decent baseline

        # Simple checks (real grammar checking would need external library)

        # Check for reasonable sentence length variety
        sentences = draft_text.split(".")
        if len(sentences) > 5:
            score += 0.15

        # Check for paragraph breaks
        if "\n" in draft_text:
            score += 0.10

        # Penalize very short text
        if len(draft_text) < 200:
            score -= 0.20

        return max(min(score, 1.0), 0.0)

    def _score_impact(self, draft_text: str) -> float:
        """Score impact: memorability, emotional resonance, insight"""
        score = 0.50  # Base score

        # Check for vivid language
        vivid_words = ["bright", "dark", "sharp", "soft", "loud", "quiet", "warm", "cold"]
        if any(word in draft_text.lower() for word in vivid_words):
            score += 0.15

        # Check for emotional words
        emotion_words = ["excited", "nervous", "proud", "disappointed", "amazed", "grateful", "frustrated"]
        if any(word in draft_text.lower() for word in emotion_words):
            score += 0.15

        # Check for insight/reflection
        insight_words = ["realized", "understood", "discovered", "learned", "recognized"]
        if any(word in draft_text.lower() for word in insight_words):
            score += 0.20

        return min(score, 1.0)

    def _calculate_overall_score(self, dimension_scores: Dict[str, float]) -> float:
        """Calculate overall score from dimension scores"""

        # Weights for each dimension
        weights = {
            "content_quality": 0.25,
            "structure": 0.20,
            "voice": 0.15,
            "prompt_response": 0.20,
            "technical_writing": 0.10,
            "impact": 0.10
        }

        overall = sum(dimension_scores[dim] * weights[dim] for dim in weights)
        return overall

    def _determine_grade(self, overall_score: float) -> str:
        """Convert score to letter grade"""
        if overall_score >= 0.93:
            return "A"
        elif overall_score >= 0.90:
            return "A-"
        elif overall_score >= 0.87:
            return "B+"
        elif overall_score >= 0.83:
            return "B"
        elif overall_score >= 0.80:
            return "B-"
        elif overall_score >= 0.77:
            return "C+"
        elif overall_score >= 0.73:
            return "C"
        elif overall_score >= 0.70:
            return "C-"
        elif overall_score >= 0.60:
            return "D"
        else:
            return "F"

    def _identify_strengths(self, dimension_scores: Dict[str, float], draft_text: str) -> List[str]:
        """Identify essay strengths"""
        strengths = []

        # Find dimensions scoring well
        for dimension, score in dimension_scores.items():
            if score >= 0.80:
                dimension_name = dimension.replace("_", " ").title()
                strengths.append(f"Strong {dimension_name.lower()} (score: {score:.2f})")

        # Add specific strengths
        if len(draft_text) > 500:
            strengths.append("Good length and development")

        if draft_text.count("\n\n") >= 3:
            strengths.append("Well-organized with clear paragraphs")

        return strengths[:5]  # Top 5

    def _identify_improvements(
        self,
        dimension_scores: Dict[str, float],
        draft_text: str,
        essay_prompt: Dict[str, Any]
    ) -> List[Dict[str, str]]:
        """Identify areas for improvement"""
        improvements = []

        # Check each dimension
        for dimension, score in dimension_scores.items():
            if score < 0.70:
                severity = "high" if score < 0.50 else "medium"
                issue, suggestion = self._get_improvement_details(dimension, draft_text, essay_prompt)

                improvements.append({
                    "dimension": dimension.replace("_", " ").title(),
                    "issue": issue,
                    "severity": severity,
                    "suggestion": suggestion
                })

        # Sort by severity
        improvements.sort(key=lambda x: 0 if x["severity"] == "high" else 1)

        return improvements

    def _get_improvement_details(
        self,
        dimension: str,
        draft_text: str,
        essay_prompt: Dict[str, Any]
    ) -> tuple:
        """Get specific issue and suggestion for a dimension"""

        if dimension == "content_quality":
            return (
                "Essay needs more specific details and examples",
                "Add concrete details: names, numbers, specific moments, sensory descriptions"
            )
        elif dimension == "structure":
            return (
                "Organization could be clearer",
                "Ensure clear opening, logical body paragraphs, and strong conclusion. Add transitions."
            )
        elif dimension == "voice":
            return (
                "Voice could be more authentic and personal",
                "Write as you speak. Include your thoughts, feelings, and personal insights."
            )
        elif dimension == "prompt_response":
            return (
                "Essay doesn't fully address the prompt",
                "Review prompt carefully. Make sure you directly answer all parts of the question."
            )
        elif dimension == "technical_writing":
            return (
                "Grammar, mechanics, or clarity issues present",
                "Proofread carefully. Read aloud. Check for run-ons, fragments, and clarity."
            )
        else:  # impact
            return (
                "Essay lacks emotional impact or insight",
                "Show the significance. What did this mean to you? Why does it matter?"
            )

    def _analyze_prompt_alignment(self, draft_text: str, essay_prompt: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze how well essay aligns with prompt"""

        prompt_text = essay_prompt.get("prompt_text", "").lower()

        # Simple keyword matching
        addresses_prompt = len(draft_text) > 200  # Basic check

        # Coverage assessment
        if addresses_prompt:
            coverage = "complete"
        else:
            coverage = "partial"

        missing_elements = []
        if "challenge" in prompt_text and "challenge" not in draft_text.lower():
            missing_elements.append("Explicit discussion of the challenge")

        if "learn" in prompt_text and "learn" not in draft_text.lower():
            missing_elements.append("What you learned from the experience")

        return {
            "addresses_prompt": addresses_prompt,
            "coverage": coverage,
            "missing_elements": missing_elements
        }

    def _analyze_structure(self, draft_text: str) -> Dict[str, str]:
        """Analyze essay structure"""

        paragraphs = draft_text.split("\n\n")

        # Analyze opening
        if len(paragraphs) > 0 and len(paragraphs[0]) > 100:
            opening_strength = "strong"
        elif len(paragraphs) > 0:
            opening_strength = "adequate"
        else:
            opening_strength = "weak"

        # Analyze body
        if len(paragraphs) >= 3:
            body_organization = "well-organized"
        elif len(paragraphs) >= 2:
            body_organization = "adequate"
        else:
            body_organization = "needs_development"

        # Analyze conclusion
        if len(paragraphs) > 0 and len(paragraphs[-1]) > 50:
            conclusion_strength = "strong"
        else:
            conclusion_strength = "weak"

        # Analyze transitions
        transition_words = ["however", "although", "therefore", "when", "after", "while"]
        transition_count = sum(1 for word in transition_words if word in draft_text.lower())

        if transition_count >= 3:
            transitions = "smooth"
        elif transition_count >= 1:
            transitions = "adequate"
        else:
            transitions = "choppy"

        return {
            "opening_strength": opening_strength,
            "body_organization": body_organization,
            "conclusion_strength": conclusion_strength,
            "transitions": transitions
        }

    def _analyze_voice(self, draft_text: str) -> Dict[str, str]:
        """Analyze essay voice"""

        # Authenticity
        first_person = draft_text.lower().count("i ") + draft_text.lower().count("my ")
        if first_person >= 5:
            authenticity = "authentic"
        elif first_person >= 2:
            authenticity = "moderate"
        else:
            authenticity = "distant"

        # Tone
        if any(word in draft_text.lower() for word in ["excited", "proud", "grateful", "love"]):
            tone = "enthusiastic"
        elif any(word in draft_text.lower() for word in ["challenge", "difficult", "struggle"]):
            tone = "reflective"
        else:
            tone = "neutral"

        # Consistency
        consistency = "consistent"  # Default

        return {
            "authenticity": authenticity,
            "tone": tone,
            "consistency": consistency
        }

    def _identify_technical_issues(self, draft_text: str) -> List[Dict[str, str]]:
        """Identify technical writing issues"""
        issues = []

        # Very basic checks (real grammar checking needs external tools)

        # Check for extremely long sentences
        sentences = draft_text.split(".")
        for i, sentence in enumerate(sentences):
            if len(sentence) > 300:
                issues.append({
                    "type": "sentence_length",
                    "location": f"Sentence {i+1}",
                    "description": "Very long sentence - consider breaking into shorter sentences"
                })

        # Check for missing punctuation at end
        if draft_text and draft_text[-1] not in ".!?":
            issues.append({
                "type": "punctuation",
                "location": "End of essay",
                "description": "Essay should end with proper punctuation"
            })

        return issues[:5]  # Limit to top 5

    def _analyze_word_count(self, draft_text: str, essay_prompt: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze word count"""

        current_count = len(draft_text.split())
        target = essay_prompt.get("word_limit", 650)

        # Determine status
        if current_count > target * 1.1:
            status = "over_limit"
            recommendation = f"Cut approximately {current_count - target} words to meet limit"
        elif current_count > target:
            status = "slightly_over"
            recommendation = f"Trim {current_count - target} words"
        elif current_count >= target * 0.9:
            status = "on_target"
            recommendation = "Word count is appropriate"
        elif current_count >= target * 0.7:
            status = "under_target"
            recommendation = f"Add approximately {target - current_count} words for better development"
        else:
            status = "significantly_under"
            recommendation = f"Need {target - current_count} more words - expand with details and examples"

        return {
            "current_count": current_count,
            "target": target,
            "status": status,
            "recommendation": recommendation
        }

    def _determine_readiness(self, overall_score: float, draft_number: int) -> str:
        """Determine readiness level"""

        if overall_score >= 0.90:
            return "ready_for_polish"
        elif overall_score >= 0.80:
            return "needs_minor_revision"
        elif overall_score >= 0.70:
            return "needs_moderate_revision"
        elif overall_score >= 0.60:
            return "needs_major_revision"
        else:
            return "needs_substantial_rework"

    def _generate_next_steps(
        self,
        areas_for_improvement: List[Dict[str, str]],
        readiness_level: str,
        draft_number: int
    ) -> List[str]:
        """Generate next steps based on feedback"""

        next_steps = []

        # Priority improvements
        high_priority = [area for area in areas_for_improvement if area["severity"] == "high"]
        if high_priority:
            next_steps.append(f"Priority: Address {high_priority[0]['dimension']} - {high_priority[0]['suggestion']}")

        # Readiness-based guidance
        if readiness_level == "ready_for_polish":
            next_steps.append("Move to final polish phase - check for typos, word choice, flow")
        elif readiness_level == "needs_minor_revision":
            next_steps.append("Make targeted revisions to address feedback areas")
        elif readiness_level in ["needs_moderate_revision", "needs_major_revision"]:
            next_steps.append("Revise draft addressing all feedback areas, then request another review")
        else:
            next_steps.append("Consider restructuring or rewriting substantial portions")

        # Draft-specific guidance
        if draft_number == 1:
            next_steps.append("This is your first draft - focus on big picture issues before polishing details")

        next_steps.append("Read draft aloud to catch awkward phrasing and rhythm issues")

        return next_steps
