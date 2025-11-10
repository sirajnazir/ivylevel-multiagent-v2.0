"""TYPE-034: Essay Topic Selection

Analyzes essay prompts and student stories to recommend optimal topics.
"""

import logging
from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType

intelligence_logger = logging.getLogger('intelligence')


class EssayTopicSelection(BaseIntelligenceType):
    """Essay Topic Selection Intelligence"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-034",
            name="Essay Topic Selection",
            description="Analyzes essay prompts and student stories to recommend optimal topics"
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute essay topic selection

        Args:
            context: {
                "essay_prompt": {
                    "prompt_text": str,
                    "word_limit": int,
                    "prompt_type": str (personal_statement, supplemental, why_school, etc.),
                    "school": str (optional),
                    "prompt_keywords": List[str] (optional)
                },
                "student_stories": List[{
                    "story_title": str,
                    "story_summary": str,
                    "category": str (challenge, achievement, identity, growth, passion, etc.),
                    "emotional_impact": str (high, medium, low),
                    "uniqueness": str (very_unique, unique, common, cliche),
                    "details_available": bool,
                    "time_period": str (recent, high_school, childhood, etc.)
                }],
                "student_context": {
                    "intended_major": str (optional),
                    "career_goals": str (optional),
                    "application_theme": str (optional),
                    "other_essays_topics": List[str] (optional)
                }
            }

        Returns:
            {
                "triggered": bool,
                "data": {
                    "recommended_topics": List[{
                        "story_title": str,
                        "overall_score": float,
                        "recommendation_strength": str,
                        "criteria_scores": Dict[str, float],
                        "rationale": str,
                        "potential_angle": str,
                        "opening_hook_ideas": List[str]
                    }],
                    "prompt_analysis": {
                        "prompt_type": str,
                        "key_requirements": List[str],
                        "implicit_questions": List[str],
                        "success_criteria": List[str]
                    },
                    "topic_rankings": {
                        "excellent_fit": List[str],
                        "good_fit": List[str],
                        "possible_fit": List[str],
                        "not_recommended": List[str]
                    },
                    "strategic_insights": List[str],
                    "red_flags": List[{
                        "story_title": str,
                        "flag_type": str,
                        "description": str
                    }],
                    "alternative_angles": List[{
                        "story_title": str,
                        "alternative_approach": str,
                        "rationale": str
                    }]
                }
            }
        """
        try:
            essay_prompt = context.get("essay_prompt", {})
            student_stories = context.get("student_stories", [])
            student_context = context.get("student_context", {})

            # Analyze the prompt
            prompt_analysis = self._analyze_prompt(essay_prompt)

            # Score each story against the prompt
            scored_topics = []
            for story in student_stories:
                score_data = self._score_topic(story, essay_prompt, student_context, prompt_analysis)
                scored_topics.append(score_data)

            # Sort by overall score
            scored_topics.sort(key=lambda x: x["overall_score"], reverse=True)

            # Categorize topics by recommendation strength
            topic_rankings = self._categorize_topics(scored_topics)

            # Identify red flags
            red_flags = self._identify_red_flags(student_stories, essay_prompt)

            # Generate alternative angles
            alternative_angles = self._generate_alternative_angles(scored_topics)

            # Strategic insights
            strategic_insights = self._generate_strategic_insights(
                scored_topics, prompt_analysis, student_context
            )

            result = {
                "triggered": True,
                "data": {
                    "recommended_topics": scored_topics,
                    "prompt_analysis": prompt_analysis,
                    "topic_rankings": topic_rankings,
                    "strategic_insights": strategic_insights,
                    "red_flags": red_flags,
                    "alternative_angles": alternative_angles
                }
            }

            intelligence_logger.info(
                f"TYPE-034 Essay Topic Selection completed: "
                f"{len(scored_topics)} topics analyzed, "
                f"{len(topic_rankings['excellent_fit'])} excellent fits"
            )

            return result

        except Exception as e:
            intelligence_logger.error(f"TYPE-034 execution failed: {str(e)}")
            return {"triggered": False, "data": {}, "error": str(e)}

    def _analyze_prompt(self, essay_prompt: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze essay prompt to extract requirements"""
        prompt_text = essay_prompt.get("prompt_text", "")
        prompt_type = essay_prompt.get("prompt_type", "personal_statement")

        # Extract key requirements from prompt
        key_requirements = []
        implicit_questions = []
        success_criteria = []

        # Common prompt patterns
        if "challenge" in prompt_text.lower() or "obstacle" in prompt_text.lower():
            key_requirements.append("Describe a specific challenge or obstacle")
            implicit_questions.append("What did you learn from this experience?")
            success_criteria.append("Demonstrates resilience and growth")

        if "achievement" in prompt_text.lower() or "accomplishment" in prompt_text.lower():
            key_requirements.append("Highlight a significant achievement")
            implicit_questions.append("Why is this meaningful to you?")
            success_criteria.append("Shows impact and personal significance")

        if "identity" in prompt_text.lower() or "background" in prompt_text.lower():
            key_requirements.append("Explore aspect of your identity or background")
            implicit_questions.append("How has this shaped who you are?")
            success_criteria.append("Reveals authentic self and values")

        if "passion" in prompt_text.lower() or "interest" in prompt_text.lower():
            key_requirements.append("Demonstrate genuine passion or interest")
            implicit_questions.append("What drives this passion?")
            success_criteria.append("Shows depth of engagement")

        if "why" in prompt_text.lower() and ("school" in prompt_text.lower() or "college" in prompt_text.lower()):
            key_requirements.append("Explain fit with specific institution")
            implicit_questions.append("What specific resources/opportunities attract you?")
            success_criteria.append("Demonstrates research and genuine interest")

        # Default requirements if none detected
        if not key_requirements:
            key_requirements.append("Tell a meaningful story about yourself")
            implicit_questions.append("What does this reveal about you?")
            success_criteria.append("Authenticity and self-awareness")

        return {
            "prompt_type": prompt_type,
            "key_requirements": key_requirements,
            "implicit_questions": implicit_questions,
            "success_criteria": success_criteria
        }

    def _score_topic(
        self,
        story: Dict[str, Any],
        essay_prompt: Dict[str, Any],
        student_context: Dict[str, Any],
        prompt_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Score a topic against the essay prompt using 6 criteria"""

        # Criteria weights
        WEIGHTS = {
            "prompt_alignment": 0.25,
            "uniqueness": 0.25,
            "impact": 0.20,
            "authenticity": 0.15,
            "development_potential": 0.10,
            "strategic_value": 0.05
        }

        # Score each criterion (0-1 scale)
        scores = {}

        # 1. Prompt Alignment (25%)
        scores["prompt_alignment"] = self._score_prompt_alignment(story, essay_prompt, prompt_analysis)

        # 2. Uniqueness (25%)
        uniqueness_map = {
            "very_unique": 1.0,
            "unique": 0.75,
            "common": 0.50,
            "cliche": 0.25
        }
        scores["uniqueness"] = uniqueness_map.get(story.get("uniqueness", "common"), 0.50)

        # 3. Impact (20%)
        impact_map = {
            "high": 1.0,
            "medium": 0.65,
            "low": 0.35
        }
        scores["impact"] = impact_map.get(story.get("emotional_impact", "medium"), 0.65)

        # 4. Authenticity (15%)
        scores["authenticity"] = self._score_authenticity(story)

        # 5. Development Potential (10%)
        scores["development_potential"] = 1.0 if story.get("details_available", False) else 0.50

        # 6. Strategic Value (5%)
        scores["strategic_value"] = self._score_strategic_value(story, student_context)

        # Calculate overall score
        overall_score = sum(scores[criterion] * WEIGHTS[criterion] for criterion in WEIGHTS)

        # Determine recommendation strength
        if overall_score >= 0.80:
            recommendation_strength = "excellent_fit"
        elif overall_score >= 0.65:
            recommendation_strength = "good_fit"
        elif overall_score >= 0.50:
            recommendation_strength = "possible_fit"
        else:
            recommendation_strength = "not_recommended"

        # Generate rationale
        rationale = self._generate_rationale(scores, story, essay_prompt)

        # Generate potential angle
        potential_angle = self._generate_potential_angle(story, essay_prompt)

        # Generate opening hook ideas
        opening_hook_ideas = self._generate_opening_hooks(story)

        return {
            "story_title": story.get("story_title", "Untitled"),
            "overall_score": round(overall_score, 3),
            "recommendation_strength": recommendation_strength,
            "criteria_scores": {k: round(v, 3) for k, v in scores.items()},
            "rationale": rationale,
            "potential_angle": potential_angle,
            "opening_hook_ideas": opening_hook_ideas
        }

    def _score_prompt_alignment(
        self,
        story: Dict[str, Any],
        essay_prompt: Dict[str, Any],
        prompt_analysis: Dict[str, Any]
    ) -> float:
        """Score how well story aligns with prompt requirements"""
        prompt_text = essay_prompt.get("prompt_text", "").lower()
        story_category = story.get("category", "").lower()

        alignment_score = 0.50  # Base score

        # Check category alignment
        category_matches = {
            "challenge": ["challenge", "obstacle", "setback", "difficulty"],
            "achievement": ["achievement", "accomplishment", "success", "proud"],
            "identity": ["identity", "background", "culture", "community"],
            "growth": ["growth", "development", "learning", "change"],
            "passion": ["passion", "interest", "love", "engage"],
            "leadership": ["leadership", "lead", "initiative", "organize"]
        }

        for category, keywords in category_matches.items():
            if story_category == category:
                if any(keyword in prompt_text for keyword in keywords):
                    alignment_score = 0.90
                    break

        # If no specific match, check general fit
        if alignment_score == 0.50:
            if story.get("emotional_impact") == "high":
                alignment_score = 0.70

        return alignment_score

    def _score_authenticity(self, story: Dict[str, Any]) -> float:
        """Score authenticity of the story"""
        authenticity_score = 0.70  # Base score

        # Recent stories tend to have more authentic details
        time_period = story.get("time_period", "")
        if time_period in ["recent", "high_school"]:
            authenticity_score += 0.15

        # High emotional impact suggests authentic connection
        if story.get("emotional_impact") == "high":
            authenticity_score += 0.15

        return min(authenticity_score, 1.0)

    def _score_strategic_value(self, story: Dict[str, Any], student_context: Dict[str, Any]) -> float:
        """Score strategic value relative to application strategy"""
        strategic_score = 0.50  # Base score

        story_category = story.get("category", "").lower()
        intended_major = student_context.get("intended_major", "").lower()
        application_theme = student_context.get("application_theme", "").lower()

        # Check alignment with major
        if intended_major:
            if story_category == "passion" and intended_major in story.get("story_summary", "").lower():
                strategic_score += 0.25

        # Check alignment with application theme
        if application_theme:
            if application_theme in story.get("story_summary", "").lower():
                strategic_score += 0.25

        return min(strategic_score, 1.0)

    def _generate_rationale(
        self,
        scores: Dict[str, float],
        story: Dict[str, Any],
        essay_prompt: Dict[str, Any]
    ) -> str:
        """Generate rationale for topic recommendation"""
        strengths = []

        if scores["prompt_alignment"] >= 0.80:
            strengths.append("strong alignment with prompt requirements")
        if scores["uniqueness"] >= 0.75:
            strengths.append("unique and memorable story")
        if scores["impact"] >= 0.80:
            strengths.append("high emotional impact")
        if scores["development_potential"] >= 0.90:
            strengths.append("rich details available")

        if strengths:
            return f"This topic offers {', '.join(strengths)}."
        else:
            return "This topic has potential but may need careful development."

    def _generate_potential_angle(self, story: Dict[str, Any], essay_prompt: Dict[str, Any]) -> str:
        """Generate potential angle for approaching the topic"""
        category = story.get("category", "")

        angles = {
            "challenge": "Focus on specific obstacles faced and lessons learned through overcoming them",
            "achievement": "Emphasize the journey and personal growth rather than just the outcome",
            "identity": "Explore how this aspect of identity shapes your perspective and values",
            "growth": "Highlight specific moments of realization and transformation",
            "passion": "Show depth of engagement and how this passion drives your actions",
            "leadership": "Demonstrate impact on others and your leadership philosophy"
        }

        return angles.get(category, "Tell the story with vivid details and reflection on personal significance")

    def _generate_opening_hooks(self, story: Dict[str, Any]) -> List[str]:
        """Generate potential opening hook ideas"""
        category = story.get("category", "")

        hooks = []

        if category == "challenge":
            hooks.append("Start with the moment you faced the challenge")
            hooks.append("Begin with a vivid scene showing the obstacle")
            hooks.append("Open with dialogue or internal thought at critical moment")
        elif category == "achievement":
            hooks.append("Begin at the culmination of the achievement")
            hooks.append("Start with unexpected difficulty during the journey")
            hooks.append("Open with what motivated you to pursue this")
        elif category == "identity":
            hooks.append("Start with a defining moment that revealed this identity")
            hooks.append("Begin with contrast between two worlds/perspectives")
            hooks.append("Open with sensory details that capture the essence")
        else:
            hooks.append("Begin in the middle of action")
            hooks.append("Start with a powerful statement or question")
            hooks.append("Open with vivid sensory details")

        return hooks[:3]

    def _categorize_topics(self, scored_topics: List[Dict[str, Any]]) -> Dict[str, List[str]]:
        """Categorize topics by recommendation strength"""
        categories = {
            "excellent_fit": [],
            "good_fit": [],
            "possible_fit": [],
            "not_recommended": []
        }

        for topic in scored_topics:
            strength = topic["recommendation_strength"]
            categories[strength].append(topic["story_title"])

        return categories

    def _identify_red_flags(
        self,
        student_stories: List[Dict[str, Any]],
        essay_prompt: Dict[str, Any]
    ) -> List[Dict[str, str]]:
        """Identify potential red flags in topic selection"""
        red_flags = []

        for story in student_stories:
            # Cliché topics
            if story.get("uniqueness") == "cliche":
                red_flags.append({
                    "story_title": story.get("story_title", ""),
                    "flag_type": "cliche",
                    "description": "This topic is commonly used and may not stand out"
                })

            # Low detail availability
            if not story.get("details_available", False):
                red_flags.append({
                    "story_title": story.get("story_title", ""),
                    "flag_type": "insufficient_detail",
                    "description": "May be difficult to develop with specific examples and details"
                })

            # Low emotional impact
            if story.get("emotional_impact") == "low":
                red_flags.append({
                    "story_title": story.get("story_title", ""),
                    "flag_type": "low_impact",
                    "description": "Story may not create strong emotional connection with reader"
                })

        return red_flags

    def _generate_alternative_angles(self, scored_topics: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Generate alternative angles for topics that need different approaches"""
        alternatives = []

        for topic in scored_topics:
            # If score is moderate, suggest alternative angle
            if 0.50 <= topic["overall_score"] < 0.65:
                alternatives.append({
                    "story_title": topic["story_title"],
                    "alternative_approach": "Focus on a specific moment or scene rather than the entire experience",
                    "rationale": "Narrowing the scope can add depth and allow for more vivid storytelling"
                })

            # If uniqueness is low but other scores are good
            if topic["criteria_scores"]["uniqueness"] < 0.60 and topic["overall_score"] >= 0.60:
                alternatives.append({
                    "story_title": topic["story_title"],
                    "alternative_approach": "Find an unexpected angle or less obvious aspect of the story",
                    "rationale": "A fresh perspective can make a common topic feel unique"
                })

        return alternatives[:3]  # Return top 3

    def _generate_strategic_insights(
        self,
        scored_topics: List[Dict[str, Any]],
        prompt_analysis: Dict[str, Any],
        student_context: Dict[str, Any]
    ) -> List[str]:
        """Generate strategic insights for topic selection"""
        insights = []

        # Check if top topics align with application theme
        if scored_topics and student_context.get("application_theme"):
            top_topic = scored_topics[0]
            if top_topic["criteria_scores"]["strategic_value"] >= 0.70:
                insights.append(
                    f"Top topic '{top_topic['story_title']}' aligns well with your overall application theme"
                )

        # Check for topic diversity
        other_topics = student_context.get("other_essays_topics", [])
        if other_topics and scored_topics:
            insights.append(
                "Consider how this essay complements your other application essays to show different facets"
            )

        # Prompt-specific insights
        if prompt_analysis["prompt_type"] == "why_school":
            insights.append(
                "For 'Why School' essays, connect personal stories to specific institutional offerings"
            )

        # General insights
        if scored_topics:
            avg_uniqueness = sum(t["criteria_scores"]["uniqueness"] for t in scored_topics) / len(scored_topics)
            if avg_uniqueness < 0.60:
                insights.append(
                    "Consider finding less common angles or moments within your stories to increase uniqueness"
                )

        return insights
