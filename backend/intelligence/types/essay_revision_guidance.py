"""TYPE-037: Essay Revision Guidance

Provides specific, actionable revision guidance based on draft review feedback.
"""

import logging
from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType

intelligence_logger = logging.getLogger('intelligence')


class EssayRevisionGuidance(BaseIntelligenceType):
    """Essay Revision Guidance Intelligence"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-037",
            name="Essay Revision Guidance",
            description="Provides specific, actionable revision guidance"
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute essay revision guidance

        Args:
            context: {
                "draft_text": str,
                "review_feedback": {
                    "overall_score": float,
                    "dimension_scores": Dict[str, float],
                    "areas_for_improvement": List[Dict],
                    "strengths": List[str]
                },
                "essay_prompt": {
                    "prompt_text": str,
                    "word_limit": int
                },
                "revision_focus": str (optional: comprehensive, targeted, quick_polish)
            }

        Returns:
            {
                "triggered": bool,
                "data": {
                    "revision_strategy": str,
                    "revision_priorities": List[{
                        "priority_level": int,
                        "area": str,
                        "current_issue": str,
                        "specific_guidance": str,
                        "example": str (optional)
                    }],
                    "structural_changes": List[{
                        "change_type": str,
                        "location": str,
                        "current_state": str,
                        "recommended_change": str,
                        "rationale": str
                    }],
                    "content_improvements": List[{
                        "section": str,
                        "improvement_type": str,
                        "current_weakness": str,
                        "suggested_enhancement": str,
                        "examples": List[str]
                    }],
                    "voice_refinements": List[{
                        "issue": str,
                        "current_example": str,
                        "improved_example": str,
                        "explanation": str
                    }],
                    "before_after_examples": List[{
                        "category": str,
                        "before": str,
                        "after": str,
                        "why_better": str
                    }],
                    "revision_checklist": List[{
                        "task": str,
                        "completed": bool
                    }],
                    "estimated_revision_time": str
                }
            }
        """
        try:
            draft_text = context.get("draft_text", "")
            review_feedback = context.get("review_feedback", {})
            essay_prompt = context.get("essay_prompt", {})
            revision_focus = context.get("revision_focus", "comprehensive")

            overall_score = review_feedback.get("overall_score", 0.50)
            dimension_scores = review_feedback.get("dimension_scores", {})
            areas_for_improvement = review_feedback.get("areas_for_improvement", [])

            # Determine revision strategy
            revision_strategy = self._determine_revision_strategy(overall_score, revision_focus)

            # Generate revision priorities
            revision_priorities = self._generate_revision_priorities(
                areas_for_improvement, dimension_scores, revision_focus
            )

            # Identify structural changes needed
            structural_changes = self._identify_structural_changes(
                draft_text, dimension_scores, essay_prompt
            )

            # Generate content improvements
            content_improvements = self._generate_content_improvements(
                draft_text, dimension_scores, essay_prompt
            )

            # Generate voice refinements
            voice_refinements = self._generate_voice_refinements(
                draft_text, dimension_scores.get("voice", 0.50)
            )

            # Create before/after examples
            before_after_examples = self._create_before_after_examples(
                areas_for_improvement, dimension_scores
            )

            # Create revision checklist
            revision_checklist = self._create_revision_checklist(revision_priorities)

            # Estimate revision time
            estimated_revision_time = self._estimate_revision_time(revision_strategy, len(revision_priorities))

            result = {
                "triggered": True,
                "data": {
                    "revision_strategy": revision_strategy,
                    "revision_priorities": revision_priorities,
                    "structural_changes": structural_changes,
                    "content_improvements": content_improvements,
                    "voice_refinements": voice_refinements,
                    "before_after_examples": before_after_examples,
                    "revision_checklist": revision_checklist,
                    "estimated_revision_time": estimated_revision_time
                }
            }

            intelligence_logger.info(
                f"TYPE-037 Essay Revision Guidance completed: "
                f"{revision_strategy} strategy, {len(revision_priorities)} priorities"
            )

            return result

        except Exception as e:
            intelligence_logger.error(f"TYPE-037 execution failed: {str(e)}")
            return {"triggered": False, "data": {}, "error": str(e)}

    def _determine_revision_strategy(self, overall_score: float, revision_focus: str) -> str:
        """Determine appropriate revision strategy"""

        if revision_focus != "comprehensive":
            return revision_focus

        if overall_score < 0.60:
            return "major_overhaul"
        elif overall_score < 0.75:
            return "substantial_revision"
        elif overall_score < 0.85:
            return "moderate_refinement"
        else:
            return "light_polish"

    def _generate_revision_priorities(
        self,
        areas_for_improvement: List[Dict[str, Any]],
        dimension_scores: Dict[str, float],
        revision_focus: str
    ) -> List[Dict[str, Any]]:
        """Generate prioritized list of revision tasks"""

        priorities = []

        # Priority 1: Address high-severity issues
        high_severity = [area for area in areas_for_improvement if area.get("severity") == "high"]

        for i, area in enumerate(high_severity[:3]):  # Top 3 high-severity
            priorities.append({
                "priority_level": 1,
                "area": area.get("dimension", "General"),
                "current_issue": area.get("issue", ""),
                "specific_guidance": area.get("suggestion", ""),
                "example": self._get_example_for_dimension(area.get("dimension", ""))
            })

        # Priority 2: Address medium-severity issues or low-scoring dimensions
        for dimension, score in dimension_scores.items():
            if score < 0.65 and not any(p["area"] == dimension for p in priorities):
                priorities.append({
                    "priority_level": 2,
                    "area": dimension.replace("_", " ").title(),
                    "current_issue": f"This dimension scored {score:.2f}, below target",
                    "specific_guidance": self._get_guidance_for_dimension(dimension),
                    "example": self._get_example_for_dimension(dimension)
                })

        # Priority 3: Polish and enhance strengths
        if len(priorities) < 5:
            priorities.append({
                "priority_level": 3,
                "area": "Overall Polish",
                "current_issue": "Essay can be further refined",
                "specific_guidance": "Read aloud for flow, check word choice, strengthen transitions",
                "example": "Replace generic words with specific, vivid language"
            })

        return priorities[:6]  # Top 6 priorities

    def _get_guidance_for_dimension(self, dimension: str) -> str:
        """Get specific guidance for improving a dimension"""

        guidance_map = {
            "content_quality": "Add specific details: exact numbers, names, dates, sensory descriptions. Show don't tell.",
            "structure": "Ensure clear paragraphing. Add transitions. Check that opening hooks, body develops, conclusion reflects.",
            "voice": "Write as you naturally speak. Include your thoughts and feelings. Be authentic and personal.",
            "prompt_response": "Reread the prompt. Make sure every part is answered. Add explicit connections to prompt language.",
            "technical_writing": "Proofread for grammar and mechanics. Read aloud to catch awkward phrasing. Check sentence variety.",
            "impact": "Add reflection on significance. Include emotional moments. End with memorable insight."
        }

        return guidance_map.get(dimension, "Review and strengthen this area")

    def _get_example_for_dimension(self, dimension: str) -> str:
        """Get example for dimension improvement"""

        examples = {
            "content_quality": "Instead of 'I worked hard', write 'I practiced chess tactics for two hours every morning before school'",
            "structure": "Use transitions: 'However', 'As a result', 'Three months later'",
            "voice": "Instead of 'One realizes', write 'I realized'",
            "prompt_response": "If prompt asks 'what did you learn?', explicitly state 'I learned that...'",
            "technical_writing": "Break up long sentences. Vary sentence structure.",
            "impact": "Instead of 'It was meaningful', explain 'This taught me that perseverance matters more than talent'"
        }

        return examples.get(dimension, "")

    def _identify_structural_changes(
        self,
        draft_text: str,
        dimension_scores: Dict[str, float],
        essay_prompt: Dict[str, Any]
    ) -> List[Dict[str, str]]:
        """Identify needed structural changes"""

        changes = []

        structure_score = dimension_scores.get("structure", 0.70)

        if structure_score < 0.70:
            # Check opening
            paragraphs = draft_text.split("\n\n")
            if paragraphs and len(paragraphs[0]) < 100:
                changes.append({
                    "change_type": "opening",
                    "location": "First paragraph",
                    "current_state": "Opening is weak or too brief",
                    "recommended_change": "Start with a compelling hook: vivid scene, surprising statement, or meaningful moment",
                    "rationale": "Strong openings grab reader attention and set up your story"
                })

            # Check paragraph structure
            if len(paragraphs) < 3:
                changes.append({
                    "change_type": "body_organization",
                    "location": "Body paragraphs",
                    "current_state": "Essay lacks clear paragraph structure",
                    "recommended_change": "Break into 3-5 focused paragraphs, each with a clear purpose",
                    "rationale": "Clear paragraphing helps readers follow your narrative"
                })

            # Check conclusion
            if paragraphs and len(paragraphs[-1]) < 50:
                changes.append({
                    "change_type": "conclusion",
                    "location": "Final paragraph",
                    "current_state": "Conclusion is abrupt or underdeveloped",
                    "recommended_change": "Add reflection on significance and connection to future",
                    "rationale": "Strong conclusions leave lasting impressions"
                })

        return changes

    def _generate_content_improvements(
        self,
        draft_text: str,
        dimension_scores: Dict[str, float],
        essay_prompt: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generate specific content improvement suggestions"""

        improvements = []

        content_score = dimension_scores.get("content_quality", 0.70)

        if content_score < 0.75:
            improvements.append({
                "section": "Throughout essay",
                "improvement_type": "add_specificity",
                "current_weakness": "Too many general statements without concrete details",
                "suggested_enhancement": "Replace vague descriptions with specific examples, numbers, names, and sensory details",
                "examples": [
                    "Instead of 'I studied a lot', write 'I spent three hours each night reviewing organic chemistry mechanisms'",
                    "Instead of 'The room was crowded', write 'Forty debaters filled the small classroom, their voices overlapping in nervous chatter'",
                    "Instead of 'I felt proud', write 'My hands trembled as I held the first-place trophy, still warm from the stage lights'"
                ]
            })

        impact_score = dimension_scores.get("impact", 0.70)

        if impact_score < 0.70:
            improvements.append({
                "section": "Body and conclusion",
                "improvement_type": "add_reflection",
                "current_weakness": "Essay tells what happened but doesn't explain why it matters",
                "suggested_enhancement": "After describing events, reflect on their significance and what you learned",
                "examples": [
                    "Add: 'That moment taught me that vulnerability isn't weakness—it's the foundation of genuine connection'",
                    "Add: 'I realized that leadership means empowering others, not directing them'",
                    "Add: 'This experience showed me that failure is data, not defeat'"
                ]
            })

        prompt_score = dimension_scores.get("prompt_response", 0.70)

        if prompt_score < 0.75:
            improvements.append({
                "section": "Body paragraphs",
                "improvement_type": "strengthen_prompt_connection",
                "current_weakness": "Essay doesn't explicitly address all parts of the prompt",
                "suggested_enhancement": "Directly reference prompt language and ensure all questions are answered",
                "examples": [
                    "If prompt asks about a challenge, use the word 'challenge' explicitly",
                    "If prompt asks 'what did you learn?', include a sentence starting 'I learned...'",
                    "If prompt asks 'why does this matter?', add explicit explanation of significance"
                ]
            })

        return improvements

    def _generate_voice_refinements(self, draft_text: str, voice_score: float) -> List[Dict[str, str]]:
        """Generate voice refinement suggestions"""

        refinements = []

        if voice_score < 0.75:
            # Check for authenticity
            if draft_text.lower().count("i ") < 3:
                refinements.append({
                    "issue": "Essay sounds distant or impersonal",
                    "current_example": "One must work hard to succeed",
                    "improved_example": "I learned that success requires consistent effort, even when progress feels invisible",
                    "explanation": "Use first person and include your personal thoughts and feelings"
                })

            # Check for natural tone
            refinements.append({
                "issue": "Language feels too formal or stiff",
                "current_example": "Upon arriving at the aforementioned location, the individual proceeded to...",
                "improved_example": "When I walked into the lab, I immediately...",
                "explanation": "Write as you naturally speak. College essays should be conversational, not academic"
            })

            # Check for showing vs telling
            refinements.append({
                "issue": "Too much telling, not enough showing",
                "current_example": "I was very nervous",
                "improved_example": "My hands shook as I walked to the podium, and I could feel my heart pounding in my throat",
                "explanation": "Show emotions through physical details and actions rather than naming them"
            })

        return refinements

    def _create_before_after_examples(
        self,
        areas_for_improvement: List[Dict[str, Any]],
        dimension_scores: Dict[str, float]
    ) -> List[Dict[str, str]]:
        """Create before/after revision examples"""

        examples = []

        # Generic weak openings
        if dimension_scores.get("structure", 0.70) < 0.75:
            examples.append({
                "category": "Opening Hook",
                "before": "I have always been interested in science. I want to study biology in college.",
                "after": "The microscope revealed a world I'd never seen: paramecia gliding through water, their cilia beating in perfect rhythm. I was eight years old, and I was hooked.",
                "why_better": "Starts with vivid imagery instead of generic statement. Shows passion through specific moment."
            })

        # Vague vs. specific
        if dimension_scores.get("content_quality", 0.70) < 0.75:
            examples.append({
                "category": "Specificity",
                "before": "I worked really hard on this project and learned a lot.",
                "after": "I spent six weeks coding the algorithm, debugging until 2 AM most nights, and learning Python data structures from scratch.",
                "why_better": "Replaces vague words with specific details: timeframe, examples, what was learned."
            })

        # Telling vs. showing
        if dimension_scores.get("impact", 0.70) < 0.70:
            examples.append({
                "category": "Show Don't Tell",
                "before": "I was really nervous about giving the presentation.",
                "after": "My notes shook in my trembling hands as I stood before the judges, my prepared opening line completely vanished from my mind.",
                "why_better": "Shows nervousness through physical details instead of stating it."
            })

        # Weak reflection vs. strong reflection
        examples.append({
            "category": "Reflection",
            "before": "This experience taught me a lot and I will use it in the future.",
            "after": "That night, I learned that leadership isn't about having all the answers—it's about asking the right questions and trusting your team to find solutions together.",
            "why_better": "Specific insight instead of generic statement. Shows what was actually learned."
        })

        return examples

    def _create_revision_checklist(self, revision_priorities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Create revision checklist from priorities"""

        checklist = []

        # Add priority items
        for priority in revision_priorities:
            checklist.append({
                "task": f"[Priority {priority['priority_level']}] {priority['specific_guidance']}",
                "completed": False
            })

        # Add universal revision tasks
        checklist.extend([
            {"task": "Read essay aloud to check flow and rhythm", "completed": False},
            {"task": "Check that opening hooks reader's attention", "completed": False},
            {"task": "Verify all prompt questions are answered", "completed": False},
            {"task": "Ensure concrete details and examples throughout", "completed": False},
            {"task": "Check that voice is authentic and personal", "completed": False},
            {"task": "Verify smooth transitions between paragraphs", "completed": False},
            {"task": "Ensure conclusion reflects on significance", "completed": False},
            {"task": "Proofread for grammar, spelling, punctuation", "completed": False},
            {"task": "Verify word count is within limit", "completed": False}
        ])

        return checklist

    def _estimate_revision_time(self, revision_strategy: str, num_priorities: int) -> str:
        """Estimate time needed for revision"""

        time_map = {
            "major_overhaul": "6-10 hours (may need to substantially rewrite)",
            "substantial_revision": "4-6 hours (significant changes needed)",
            "moderate_refinement": "2-3 hours (targeted improvements)",
            "light_polish": "1-2 hours (fine-tuning)",
            "quick_polish": "30-60 minutes (final touches)",
            "targeted": "1-2 hours (focused on specific areas)"
        }

        return time_map.get(revision_strategy, "2-4 hours")
