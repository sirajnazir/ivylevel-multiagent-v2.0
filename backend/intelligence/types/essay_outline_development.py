"""TYPE-035: Essay Outline Development

Creates structured outlines for essay development with narrative structure guidance.
"""

import logging
from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType

intelligence_logger = logging.getLogger('intelligence')


class EssayOutlineDevelopment(BaseIntelligenceType):
    """Essay Outline Development Intelligence"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-035",
            name="Essay Outline Development",
            description="Creates structured outlines for essay development"
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute essay outline development

        Args:
            context: {
                "selected_topic": {
                    "story_title": str,
                    "story_summary": str,
                    "category": str,
                    "key_moments": List[str],
                    "theme": str,
                    "intended_message": str
                },
                "essay_prompt": {
                    "prompt_text": str,
                    "word_limit": int,
                    "prompt_type": str
                },
                "narrative_preference": str (optional: chronological, flashback, montage, auto)
            }

        Returns:
            {
                "triggered": bool,
                "data": {
                    "recommended_structure": str,
                    "structure_rationale": str,
                    "outline": {
                        "opening": {
                            "purpose": str,
                            "word_count": int,
                            "key_elements": List[str],
                            "hook_suggestions": List[str],
                            "guidance": str
                        },
                        "body_sections": List[{
                            "section_number": int,
                            "purpose": str,
                            "word_count": int,
                            "key_points": List[str],
                            "details_to_include": List[str],
                            "guidance": str
                        }],
                        "conclusion": {
                            "purpose": str,
                            "word_count": int,
                            "key_elements": List[str],
                            "guidance": str
                        }
                    },
                    "word_allocation": {
                        "opening": int,
                        "body": int,
                        "conclusion": int,
                        "total": int
                    },
                    "transition_guidance": List[str],
                    "development_tips": List[str],
                    "timeline_suggestions": {
                        "draft_by": str,
                        "revision_cycles": int,
                        "estimated_hours": int
                    }
                }
            }
        """
        try:
            selected_topic = context.get("selected_topic", {})
            essay_prompt = context.get("essay_prompt", {})
            narrative_preference = context.get("narrative_preference", "auto")

            word_limit = essay_prompt.get("word_limit", 650)

            # Determine optimal narrative structure
            recommended_structure = self._determine_narrative_structure(
                selected_topic, essay_prompt, narrative_preference
            )

            structure_rationale = self._explain_structure_choice(
                recommended_structure, selected_topic
            )

            # Allocate word count
            word_allocation = self._allocate_word_count(word_limit, recommended_structure)

            # Create detailed outline
            outline = self._create_outline(
                selected_topic, essay_prompt, recommended_structure, word_allocation
            )

            # Generate transition guidance
            transition_guidance = self._generate_transition_guidance(recommended_structure)

            # Development tips
            development_tips = self._generate_development_tips(selected_topic, recommended_structure)

            # Timeline suggestions
            timeline_suggestions = self._suggest_timeline(word_limit)

            result = {
                "triggered": True,
                "data": {
                    "recommended_structure": recommended_structure,
                    "structure_rationale": structure_rationale,
                    "outline": outline,
                    "word_allocation": word_allocation,
                    "transition_guidance": transition_guidance,
                    "development_tips": development_tips,
                    "timeline_suggestions": timeline_suggestions
                }
            }

            intelligence_logger.info(
                f"TYPE-035 Essay Outline Development completed: "
                f"{recommended_structure} structure, {word_limit} words"
            )

            return result

        except Exception as e:
            intelligence_logger.error(f"TYPE-035 execution failed: {str(e)}")
            return {"triggered": False, "data": {}, "error": str(e)}

    def _determine_narrative_structure(
        self,
        selected_topic: Dict[str, Any],
        essay_prompt: Dict[str, Any],
        narrative_preference: str
    ) -> str:
        """Determine optimal narrative structure"""

        if narrative_preference != "auto":
            return narrative_preference

        category = selected_topic.get("category", "")
        prompt_type = essay_prompt.get("prompt_type", "personal_statement")

        # Chronological works well for growth/challenge stories
        if category in ["challenge", "growth", "achievement"]:
            return "chronological"

        # Flashback works for identity/reflection topics
        if category in ["identity", "passion"]:
            return "flashback"

        # Montage for showing multiple examples
        if category == "leadership" or prompt_type == "why_school":
            return "montage"

        # Default to chronological
        return "chronological"

    def _explain_structure_choice(self, structure: str, selected_topic: Dict[str, Any]) -> str:
        """Explain why this structure was chosen"""

        rationales = {
            "chronological": f"Chronological structure works well for '{selected_topic.get('category', 'this')}' stories, allowing readers to follow your journey and growth naturally from beginning to end.",
            "flashback": f"Flashback structure creates engagement by starting with a compelling moment, then explaining how you got there, perfect for '{selected_topic.get('category', 'this')}' narratives.",
            "montage": f"Montage structure lets you showcase multiple examples and dimensions of '{selected_topic.get('theme', 'your experience')}', building a comprehensive picture."
        }

        return rationales.get(structure, "This structure fits your story well.")

    def _allocate_word_count(self, word_limit: int, structure: str) -> Dict[str, int]:
        """Allocate word count across essay sections"""

        if structure == "chronological":
            # Balanced structure with strong middle
            opening = int(word_limit * 0.15)
            conclusion = int(word_limit * 0.15)
            body = word_limit - opening - conclusion
        elif structure == "flashback":
            # Stronger opening to establish the hook
            opening = int(word_limit * 0.20)
            conclusion = int(word_limit * 0.15)
            body = word_limit - opening - conclusion
        elif structure == "montage":
            # More body to accommodate multiple examples
            opening = int(word_limit * 0.12)
            conclusion = int(word_limit * 0.13)
            body = word_limit - opening - conclusion
        else:
            # Default balanced
            opening = int(word_limit * 0.15)
            conclusion = int(word_limit * 0.15)
            body = word_limit - opening - conclusion

        return {
            "opening": opening,
            "body": body,
            "conclusion": conclusion,
            "total": word_limit
        }

    def _create_outline(
        self,
        selected_topic: Dict[str, Any],
        essay_prompt: Dict[str, Any],
        structure: str,
        word_allocation: Dict[str, int]
    ) -> Dict[str, Any]:
        """Create detailed outline with all sections"""

        # Opening section
        opening = self._create_opening_section(
            selected_topic, structure, word_allocation["opening"]
        )

        # Body sections
        body_sections = self._create_body_sections(
            selected_topic, structure, word_allocation["body"]
        )

        # Conclusion section
        conclusion = self._create_conclusion_section(
            selected_topic, word_allocation["conclusion"]
        )

        return {
            "opening": opening,
            "body_sections": body_sections,
            "conclusion": conclusion
        }

    def _create_opening_section(
        self,
        selected_topic: Dict[str, Any],
        structure: str,
        word_count: int
    ) -> Dict[str, Any]:
        """Create opening section outline"""

        if structure == "chronological":
            purpose = "Set the scene and establish the initial situation"
            key_elements = [
                "Introduce the context",
                "Establish the setting and timeframe",
                "Present the initial challenge or situation"
            ]
            hook_suggestions = [
                "Start with vivid sensory details of the setting",
                "Begin with internal thoughts at the starting moment",
                "Open with dialogue that captures the initial situation"
            ]
            guidance = "Draw readers in with concrete details while establishing what you faced at the beginning."

        elif structure == "flashback":
            purpose = "Hook readers with a compelling moment, then flashback to explain"
            key_elements = [
                "Start at a pivotal or climactic moment",
                "Create intrigue or tension",
                "Then transition to explain how you got there"
            ]
            hook_suggestions = [
                "Start at the moment of highest tension or realization",
                "Begin with an unexpected or surprising scene",
                "Open with a powerful statement that raises questions"
            ]
            guidance = "Capture attention with your most compelling moment, then use transition like 'Three months earlier...' to explain the journey."

        else:  # montage
            purpose = "Introduce the theme or value you'll illustrate through multiple examples"
            key_elements = [
                "State the central theme or quality",
                "Preview that you'll show multiple dimensions",
                "Set up the structure readers should expect"
            ]
            hook_suggestions = [
                "Start with a defining statement about your theme",
                "Begin with a question that your examples will answer",
                "Open with a brief anecdote that embodies the theme"
            ]
            guidance = "Clearly establish the theme, then signal that you'll demonstrate it through varied examples."

        return {
            "purpose": purpose,
            "word_count": word_count,
            "key_elements": key_elements,
            "hook_suggestions": hook_suggestions,
            "guidance": guidance
        }

    def _create_body_sections(
        self,
        selected_topic: Dict[str, Any],
        structure: str,
        total_body_words: int
    ) -> List[Dict[str, Any]]:
        """Create body section outlines"""

        key_moments = selected_topic.get("key_moments", [])
        category = selected_topic.get("category", "")

        if structure == "chronological":
            # 3 sections: situation, action, outcome
            sections = [
                {
                    "section_number": 1,
                    "purpose": "Describe the challenge or situation in detail",
                    "word_count": int(total_body_words * 0.30),
                    "key_points": [
                        "Specific details about what you faced",
                        "Why it was difficult or significant",
                        "Your initial reaction or approach"
                    ],
                    "details_to_include": [
                        "Concrete examples and specifics",
                        "Sensory details to make it vivid",
                        "Internal thoughts and feelings"
                    ],
                    "guidance": "Help readers understand exactly what you were dealing with and why it mattered."
                },
                {
                    "section_number": 2,
                    "purpose": "Explain your actions and the process",
                    "word_count": int(total_body_words * 0.40),
                    "key_points": [
                        "Steps you took to address the situation",
                        "Obstacles encountered along the way",
                        "Key decisions or turning points"
                    ],
                    "details_to_include": [
                        "Specific actions with concrete details",
                        "Moments of doubt or difficulty",
                        "What you learned during the process"
                    ],
                    "guidance": "Show your problem-solving process and personal growth throughout."
                },
                {
                    "section_number": 3,
                    "purpose": "Share the outcome and immediate impact",
                    "word_count": int(total_body_words * 0.30),
                    "key_points": [
                        "What resulted from your efforts",
                        "Immediate changes or achievements",
                        "How you were different at the end"
                    ],
                    "details_to_include": [
                        "Tangible results or outcomes",
                        "Personal transformation",
                        "Bridge to broader significance"
                    ],
                    "guidance": "Demonstrate both external results and internal growth."
                }
            ]

        elif structure == "flashback":
            # 3 sections: hook moment, backstory, resolution
            sections = [
                {
                    "section_number": 1,
                    "purpose": "Develop the opening moment with full detail",
                    "word_count": int(total_body_words * 0.25),
                    "key_points": [
                        "Expand on the compelling opening",
                        "Show why this moment matters",
                        "Create emotional connection"
                    ],
                    "details_to_include": [
                        "Vivid sensory details",
                        "Internal thoughts and feelings",
                        "Stakes of the moment"
                    ],
                    "guidance": "Fully develop the hook moment before flashing back."
                },
                {
                    "section_number": 2,
                    "purpose": "Flash back to explain the journey that led here",
                    "word_count": int(total_body_words * 0.45),
                    "key_points": [
                        "How you got to that opening moment",
                        "Key experiences along the way",
                        "Challenges and growth"
                    ],
                    "details_to_include": [
                        "Clear transition ('Six months earlier...')",
                        "Chronological backstory",
                        "Building toward the opening moment"
                    ],
                    "guidance": "Tell the backstory that gives context and meaning to your opening."
                },
                {
                    "section_number": 3,
                    "purpose": "Return to present and resolve the narrative",
                    "word_count": int(total_body_words * 0.30),
                    "key_points": [
                        "Back to the opening moment",
                        "How you handled it with new understanding",
                        "What it reveals about you now"
                    ],
                    "details_to_include": [
                        "Transition back to present",
                        "Resolution of the moment",
                        "Connection to who you are"
                    ],
                    "guidance": "Bring the narrative full circle, showing growth and understanding."
                }
            ]

        else:  # montage
            # Multiple brief examples
            sections = [
                {
                    "section_number": 1,
                    "purpose": "First example illustrating the theme",
                    "word_count": int(total_body_words * 0.30),
                    "key_points": [
                        "Specific example or moment",
                        "How it demonstrates the theme",
                        "What it reveals about you"
                    ],
                    "details_to_include": [
                        "Concrete scene or example",
                        "Sufficient detail to be vivid",
                        "Clear connection to theme"
                    ],
                    "guidance": "Keep it focused and specific, with enough detail to be memorable."
                },
                {
                    "section_number": 2,
                    "purpose": "Second example from different context",
                    "word_count": int(total_body_words * 0.30),
                    "key_points": [
                        "Different context or setting",
                        "Shows another dimension of theme",
                        "Builds on first example"
                    ],
                    "details_to_include": [
                        "New situation or context",
                        "Contrast or complement to first",
                        "Additional insight"
                    ],
                    "guidance": "Show range by choosing a different context that reveals new dimensions."
                },
                {
                    "section_number": 3,
                    "purpose": "Third example or synthesizing moment",
                    "word_count": int(total_body_words * 0.40),
                    "key_points": [
                        "Final example or culminating moment",
                        "Ties examples together",
                        "Deepest insight or most recent application"
                    ],
                    "details_to_include": [
                        "Most significant or recent example",
                        "Connection between all examples",
                        "What this pattern means"
                    ],
                    "guidance": "Bring examples together to show the full picture and significance."
                }
            ]

        return sections

    def _create_conclusion_section(
        self,
        selected_topic: Dict[str, Any],
        word_count: int
    ) -> Dict[str, Any]:
        """Create conclusion section outline"""

        return {
            "purpose": "Reflect on significance and connect to future",
            "word_count": word_count,
            "key_elements": [
                "Broader reflection on what this experience means",
                "How it has shaped who you are today",
                "Connection to your future goals or college experience"
            ],
            "guidance": "Avoid simply restating what happened. Instead, reflect on lasting impact and look forward to how this understanding will inform your future. End with a memorable final thought that echoes your opening."
        }

    def _generate_transition_guidance(self, structure: str) -> List[str]:
        """Generate guidance for smooth transitions"""

        if structure == "chronological":
            return [
                "Use time markers to show progression ('Over the next few weeks...', 'By the end of summer...')",
                "Show cause and effect between sections ('This setback led me to...', 'As a result...')",
                "Use reflection to bridge sections ('Looking back, I realize...')"
            ]
        elif structure == "flashback":
            return [
                "Use clear time transitions ('Three months earlier...', 'That summer...')",
                "Signal the flashback explicitly so readers aren't confused",
                "When returning to present, make it clear ('Back in that moment...')"
            ]
        else:  # montage
            return [
                "Use parallel structure to connect examples ('In debate class...', 'At my internship...', 'During robotics...')",
                "Link examples thematically ('Similarly...', 'In a different context...')",
                "Build toward synthesis ('These experiences together...')"
            ]

    def _generate_development_tips(
        self,
        selected_topic: Dict[str, Any],
        structure: str
    ) -> List[str]:
        """Generate tips for developing the essay"""

        tips = [
            "Show, don't tell: Use specific scenes and details rather than general statements",
            "Include dialogue where appropriate to make scenes vivid and authentic",
            "Balance narrative with reflection throughout - don't save all reflection for the end"
        ]

        category = selected_topic.get("category", "")

        if category == "challenge":
            tips.append("Focus on your response and growth, not just the difficulty itself")

        if category == "achievement":
            tips.append("Emphasize the journey and what you learned, not just the outcome")

        if structure == "flashback":
            tips.append("Make sure your opening moment is truly compelling enough to earn the flashback structure")

        tips.append("Keep your intended message in mind: " + selected_topic.get("intended_message", "show who you are"))

        return tips

    def _suggest_timeline(self, word_limit: int) -> Dict[str, Any]:
        """Suggest development timeline"""

        # Estimate hours based on word count
        if word_limit <= 300:
            estimated_hours = 6
            revision_cycles = 2
        elif word_limit <= 500:
            estimated_hours = 10
            revision_cycles = 3
        else:
            estimated_hours = 15
            revision_cycles = 3

        return {
            "draft_by": "Complete first draft within 1 week",
            "revision_cycles": revision_cycles,
            "estimated_hours": estimated_hours
        }
