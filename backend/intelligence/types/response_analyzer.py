"""TYPE-087: Response Analyzer

Analyzes student responses for quality, depth, and insights.
"""

from typing import Any, Dict, List
from backend.intelligence.types.base import BaseIntelligenceType


class ResponseAnalyzer(BaseIntelligenceType):
    """Response Analyzer - analyzes student responses for quality and insights"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-087",
            name="Response Analyzer",
            description="Analyzes student responses for quality and insights"
        )

        # Quality thresholds
        self.quality_thresholds = {
            "detailed": 0.80,
            "adequate": 0.60,
            "vague": 0.40,
            "minimal": 0.20
        }

        # Red flag keywords
        self.red_flag_patterns = {
            "academic_struggle": ["failing", "dropped", "bad grades", "not doing well"],
            "lack_passion": ["have to", "supposed to", "my parents want"],
            "burnout": ["stressed", "overwhelmed", "exhausted", "can't handle"],
            "unrealistic": ["definitely getting into", "guaranteed", "easy"],
            "prestige_focused": ["only applying to ivies", "top 10", "ranking"]
        }

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze student response"""
        question = context.get("question", "")
        response = context.get("response", "")
        context_data = context.get("context", {})

        # Assess quality
        quality_assessment = self._assess_quality(response, question)

        # Determine response type
        response_type = self._determine_response_type(quality_assessment)

        # Extract insights
        insights_extracted = self._extract_insights(response, question, context_data)

        # Detect red flags
        red_flags = self._detect_red_flags(response, context_data)

        # Identify clarification needs
        clarification_needs = self._identify_clarification_needs(
            response,
            quality_assessment,
            insights_extracted
        )

        # Assess authenticity
        authenticity_score = self._assess_authenticity(response, context_data)

        # Detect emotional tone
        emotional_tone = self._detect_emotional_tone(response)

        # Determine if follow-up needed
        follow_up_recommended = self._should_follow_up(
            quality_assessment,
            red_flags,
            clarification_needs
        )

        # Generate follow-up questions
        follow_up_questions = self._generate_follow_up_questions(
            response,
            quality_assessment,
            red_flags,
            clarification_needs
        )

        # Extract key takeaways
        key_takeaways = self._extract_key_takeaways(
            insights_extracted,
            quality_assessment
        )

        return {
            "triggered": True,
            "data": {
                "quality_assessment": quality_assessment,
                "response_type": response_type,
                "insights_extracted": insights_extracted,
                "red_flags": red_flags,
                "clarification_needs": clarification_needs,
                "authenticity_score": authenticity_score,
                "emotional_tone": emotional_tone,
                "follow_up_recommended": follow_up_recommended,
                "follow_up_questions": follow_up_questions,
                "key_takeaways": key_takeaways
            }
        }

    def _assess_quality(self, response: str, question: str) -> Dict:
        """Assess response quality"""
        # Specificity: Check for concrete details
        specificity = self._calculate_specificity(response)

        # Depth: Check for thoughtful reflection
        depth = self._calculate_depth(response)

        # Relevance: Check if on-topic
        relevance = self._calculate_relevance(response, question)

        # Completeness: Check if fully answers
        completeness = self._calculate_completeness(response, question)

        # Overall quality (weighted average)
        overall_quality = (
            specificity * 0.30 +
            depth * 0.30 +
            relevance * 0.20 +
            completeness * 0.20
        )

        return {
            "specificity": round(specificity, 2),
            "depth": round(depth, 2),
            "relevance": round(relevance, 2),
            "completeness": round(completeness, 2),
            "overall_quality": round(overall_quality, 2)
        }

    def _calculate_specificity(self, response: str) -> float:
        """Calculate specificity score"""
        score = 0.5  # Base

        response_lower = response.lower()

        # Check for specific details
        has_numbers = any(char.isdigit() for char in response)
        has_names = any(word[0].isupper() for word in response.split() if len(word) > 2)

        if has_numbers:
            score += 0.20
        if has_names:
            score += 0.15

        # Check for vague words
        vague_words = ["things", "stuff", "something", "kind of", "sort of", "maybe"]
        vague_count = sum(1 for word in vague_words if word in response_lower)

        if vague_count == 0:
            score += 0.15
        elif vague_count >= 3:
            score -= 0.15

        # Check length
        word_count = len(response.split())
        if word_count >= 50:
            score += 0.10
        elif word_count < 15:
            score -= 0.10

        return min(1.0, max(0.0, score))

    def _calculate_depth(self, response: str) -> float:
        """Calculate depth score"""
        score = 0.5

        response_lower = response.lower()

        # Check for reflection indicators
        reflection_words = ["learned", "realized", "understood", "grew", "discovered", "because"]
        reflection_count = sum(1 for word in reflection_words if word in response_lower)

        if reflection_count >= 2:
            score += 0.25
        elif reflection_count >= 1:
            score += 0.15

        # Check for multi-sentence structure
        sentences = response.split(".")
        if len(sentences) >= 3:
            score += 0.15

        # Check for explanations (why/how)
        has_explanation = "because" in response_lower or "why" in response_lower or "how" in response_lower
        if has_explanation:
            score += 0.10

        return min(1.0, max(0.0, score))

    def _calculate_relevance(self, response: str, question: str) -> float:
        """Calculate relevance score"""
        # Simple heuristic: check for keyword overlap
        question_words = set(question.lower().split())
        response_words = set(response.lower().split())

        # Remove common words
        stop_words = {"a", "an", "the", "is", "are", "was", "were", "what", "how", "why", "tell", "me", "about", "your"}
        question_words -= stop_words
        response_words -= stop_words

        if not question_words:
            return 0.8  # Can't determine, assume decent

        overlap = len(question_words & response_words)
        relevance = overlap / len(question_words)

        return min(1.0, relevance + 0.3)  # Boost base score

    def _calculate_completeness(self, response: str, question: str) -> float:
        """Calculate completeness score"""
        word_count = len(response.split())

        # Very short responses are incomplete
        if word_count < 10:
            return 0.2
        elif word_count < 20:
            return 0.5
        elif word_count < 40:
            return 0.7
        else:
            return 0.9

    def _determine_response_type(self, quality_assessment: Dict) -> str:
        """Determine response type from quality"""
        overall = quality_assessment["overall_quality"]

        if overall >= self.quality_thresholds["detailed"]:
            return "detailed"
        elif overall >= self.quality_thresholds["adequate"]:
            return "adequate"
        elif overall >= self.quality_thresholds["vague"]:
            return "vague"
        elif overall >= self.quality_thresholds["minimal"]:
            return "minimal"
        else:
            return "unclear"

    def _extract_insights(
        self,
        response: str,
        question: str,
        context: Dict
    ) -> List[Dict]:
        """Extract insights from response"""
        insights = []
        response_lower = response.lower()

        # Academic insights
        if any(word in response_lower for word in ["gpa", "grade", "class", "course"]):
            insights.append({
                "category": "academic",
                "insight": "Student discussed academic performance",
                "confidence": 0.8
            })

        # Extracurricular insights
        if any(word in response_lower for word in ["club", "team", "activity", "volunteer"]):
            insights.append({
                "category": "extracurricular",
                "insight": "Student is involved in activities",
                "confidence": 0.8
            })

        # Personal insights
        if any(word in response_lower for word in ["love", "passion", "enjoy", "excited"]):
            insights.append({
                "category": "personal",
                "insight": "Student expressed genuine interest/passion",
                "confidence": 0.7
            })

        # Aspirational insights
        if any(word in response_lower for word in ["want to", "hope to", "plan to", "goal"]):
            insights.append({
                "category": "aspirational",
                "insight": "Student articulated future goals",
                "confidence": 0.7
            })

        return insights

    def _detect_red_flags(self, response: str, context: Dict) -> List[Dict]:
        """Detect potential red flags"""
        red_flags = []
        response_lower = response.lower()

        for flag_type, patterns in self.red_flag_patterns.items():
            for pattern in patterns:
                if pattern in response_lower:
                    red_flags.append({
                        "type": flag_type,
                        "severity": "high" if flag_type in ["academic_struggle", "burnout"] else "medium",
                        "description": f"Detected pattern: {pattern}",
                        "requires_follow_up": True
                    })

        return red_flags

    def _identify_clarification_needs(
        self,
        response: str,
        quality_assessment: Dict,
        insights: List[Dict]
    ) -> List[str]:
        """Identify what needs clarification"""
        needs = []

        # Low specificity
        if quality_assessment["specificity"] < 0.50:
            needs.append("Need more specific details and examples")

        # Low depth
        if quality_assessment["depth"] < 0.50:
            needs.append("Need deeper reflection on why/how")

        # Few insights
        if len(insights) < 2:
            needs.append("Need more substantial information")

        return needs

    def _assess_authenticity(self, response: str, context: Dict) -> float:
        """Assess authenticity of response"""
        score = 0.7  # Base

        response_lower = response.lower()

        # Check for genuine language
        genuine_indicators = ["i", "my", "personally", "really", "honestly"]
        genuine_count = sum(1 for word in genuine_indicators if word in response_lower)

        if genuine_count >= 3:
            score += 0.20
        elif genuine_count >= 1:
            score += 0.10

        # Check for overly formal language
        formal_indicators = ["furthermore", "moreover", "thus", "therefore"]
        formal_count = sum(1 for word in formal_indicators if word in response_lower)

        if formal_count >= 2:
            score -= 0.15

        return min(1.0, max(0.0, score))

    def _detect_emotional_tone(self, response: str) -> str:
        """Detect emotional tone"""
        response_lower = response.lower()

        # Enthusiasm
        enthusiasm_words = ["love", "excited", "passionate", "amazing", "awesome"]
        enthusiasm_count = sum(1 for word in enthusiasm_words if word in response_lower)

        if enthusiasm_count >= 2:
            return "enthusiastic"

        # Concern/stress
        concern_words = ["worried", "stressed", "anxious", "difficult", "struggle"]
        concern_count = sum(1 for word in concern_words if word in response_lower)

        if concern_count >= 2:
            return "concerned"

        # Ambivalence
        ambivalent_words = ["maybe", "not sure", "don't know", "uncertain"]
        ambivalent_count = sum(1 for word in ambivalent_words if word in response_lower)

        if ambivalent_count >= 2:
            return "ambivalent"

        return "neutral"

    def _should_follow_up(
        self,
        quality_assessment: Dict,
        red_flags: List[Dict],
        clarification_needs: List[str]
    ) -> bool:
        """Determine if follow-up needed"""
        # Always follow up on red flags
        if len(red_flags) > 0:
            return True

        # Follow up if quality is low
        if quality_assessment["overall_quality"] < 0.60:
            return True

        # Follow up if clarification needed
        if len(clarification_needs) >= 2:
            return True

        return False

    def _generate_follow_up_questions(
        self,
        response: str,
        quality_assessment: Dict,
        red_flags: List[Dict],
        clarification_needs: List[str]
    ) -> List[str]:
        """Generate follow-up questions"""
        questions = []

        # Address red flags
        for flag in red_flags[:2]:  # Top 2
            if flag["type"] == "academic_struggle":
                questions.append("Can you tell me more about the academic challenges you mentioned?")
            elif flag["type"] == "burnout":
                questions.append("How are you managing your workload and stress?")

        # Address low specificity
        if quality_assessment["specificity"] < 0.50 and len(questions) < 3:
            questions.append("Can you give me a specific example?")

        # Address low depth
        if quality_assessment["depth"] < 0.50 and len(questions) < 3:
            questions.append("What did you learn from that experience?")

        return questions[:3]  # Max 3 follow-ups

    def _extract_key_takeaways(
        self,
        insights: List[Dict],
        quality_assessment: Dict
    ) -> List[str]:
        """Extract key takeaways from response"""
        takeaways = []

        # Summarize insights
        for insight in insights[:3]:  # Top 3
            takeaways.append(insight["insight"])

        # Add quality note if relevant
        if quality_assessment["overall_quality"] >= 0.80:
            takeaways.append("Response was detailed and thoughtful")
        elif quality_assessment["overall_quality"] < 0.40:
            takeaways.append("Response needs more depth and specificity")

        return takeaways
