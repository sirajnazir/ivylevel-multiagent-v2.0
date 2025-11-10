"""TYPE-023: Award Essay Guidance

Helps students write compelling, winning award essays by:
- Analyzing essay prompts and identifying evaluation focus
- Generating structured outlines with word allocations
- Providing opening hooks and identifying key anecdotes
- Generating paragraph-by-paragraph guidance
- Assessing essay quality using multi-criterion rubric
- Generating prioritized revision suggestions
- Providing example excerpts (strong vs weak)
"""

from typing import Dict, List, Any, Optional
from backend.intelligence.types.base import BaseIntelligenceType


class AwardEssayGuidance(BaseIntelligenceType):
    """TYPE-023: Award Essay Guidance

    Provides comprehensive essay writing guidance for award applications.
    """

    def __init__(self):
        super().__init__(
            type_code="TYPE-023",
            name="Award Essay Guidance",
            description="Helps students write compelling award essays"
        )

        # Quality rubric weights
        self.quality_rubric = {
            "authenticity": {"weight": 0.25, "description": "Voice sounds genuine, not manufactured"},
            "specificity": {"weight": 0.20, "description": "Concrete details, not vague generalities"},
            "impact": {"weight": 0.20, "description": "Shows meaningful outcomes and growth"},
            "insight": {"weight": 0.20, "description": "Demonstrates self-awareness and reflection"},
            "craft": {"weight": 0.15, "description": "Strong writing mechanics and structure"}
        }

        # Prompt type patterns
        self.prompt_types = {
            "challenge_overcome": {
                "keywords": ["challenge", "obstacle", "difficulty", "setback", "adversity"],
                "evaluation_focus": ["resilience", "problem_solving", "growth_mindset", "persistence"]
            },
            "leadership_impact": {
                "keywords": ["leadership", "led", "organized", "initiative", "team"],
                "evaluation_focus": ["influence", "collaboration", "vision", "responsibility"]
            },
            "passion_exploration": {
                "keywords": ["passion", "interest", "curiosity", "explore", "discover"],
                "evaluation_focus": ["intellectual_curiosity", "depth", "commitment", "authenticity"]
            },
            "community_impact": {
                "keywords": ["community", "service", "volunteer", "help", "contribute"],
                "evaluation_focus": ["empathy", "civic_engagement", "impact", "sustained_commitment"]
            },
            "significant_achievement": {
                "keywords": ["achievement", "accomplishment", "success", "proud", "excellence"],
                "evaluation_focus": ["excellence", "dedication", "skill_development", "impact"]
            },
            "learning_growth": {
                "keywords": ["learned", "grew", "developed", "changed", "realized"],
                "evaluation_focus": ["self_awareness", "adaptability", "intellectual_growth", "maturity"]
            }
        }

        # Essay structure template (word allocations for 650-word essay)
        self.structure_template = {
            "opening": {"percentage": 0.10, "words": 65, "purpose": "Hook reader, establish stakes"},
            "context": {"percentage": 0.20, "words": 130, "purpose": "Set scene, provide background"},
            "development": {"percentage": 0.40, "words": 260, "purpose": "Show action, demonstrate qualities"},
            "resolution": {"percentage": 0.20, "words": 130, "purpose": "Show outcome, impact"},
            "reflection": {"percentage": 0.10, "words": 65, "purpose": "Demonstrate insight, growth"}
        }

        # Voice and tone recommendations
        self.voice_profiles = {
            "analytical": "Thoughtful, introspective, demonstrates deep thinking",
            "narrative": "Story-driven, vivid imagery, shows rather than tells",
            "conversational": "Natural, authentic, sounds like the student",
            "professional": "Polished, mature, demonstrates sophistication"
        }

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive essay guidance

        Args:
            context: {
                "essay_prompt": str,
                "word_limit": int,
                "student_profile": {
                    "achievements": List[str],
                    "interests": List[str],
                    "experiences": List[Dict],
                    "grade": int
                },
                "award_context": {
                    "name": str,
                    "category": str,
                    "evaluation_criteria": List[str]
                },
                "existing_draft": Optional[str],  # For revision guidance
                "student_id": str
            }

        Returns:
            {
                "triggered": bool,
                "data": {
                    "prompt_analysis": {...},
                    "essay_outline": {...},
                    "opening_hooks": [...],
                    "key_anecdotes": [...],
                    "paragraph_guidance": {...},
                    "voice_tone_recommendation": {...},
                    "common_mistakes": [...],
                    "essay_quality_assessment": {...},  # If existing_draft provided
                    "revision_suggestions": [...],      # If existing_draft provided
                    "example_excerpts": {...}
                }
            }
        """

        # Extract inputs
        essay_prompt = context.get("essay_prompt", "")
        word_limit = context.get("word_limit", 650)
        student_profile = context.get("student_profile", {})
        award_context = context.get("award_context", {})
        existing_draft = context.get("existing_draft")

        # Analyze prompt
        prompt_analysis = self._analyze_prompt(essay_prompt, award_context)

        # Generate outline
        essay_outline = self._generate_outline(
            prompt_analysis,
            word_limit,
            student_profile
        )

        # Generate opening hooks
        opening_hooks = self._generate_opening_hooks(
            prompt_analysis,
            student_profile
        )

        # Identify key anecdotes
        key_anecdotes = self._identify_key_anecdotes(
            prompt_analysis,
            student_profile
        )

        # Generate paragraph guidance
        paragraph_guidance = self._generate_paragraph_guidance(
            essay_outline,
            prompt_analysis,
            student_profile
        )

        # Recommend voice and tone
        voice_tone_recommendation = self._recommend_voice_tone(
            prompt_analysis,
            award_context,
            student_profile
        )

        # List common mistakes
        common_mistakes = self._list_common_mistakes(prompt_analysis)

        # Generate example excerpts
        example_excerpts = self._generate_example_excerpts(prompt_analysis)

        result_data = {
            "prompt_analysis": prompt_analysis,
            "essay_outline": essay_outline,
            "opening_hooks": opening_hooks,
            "key_anecdotes": key_anecdotes,
            "paragraph_guidance": paragraph_guidance,
            "voice_tone_recommendation": voice_tone_recommendation,
            "common_mistakes": common_mistakes,
            "example_excerpts": example_excerpts
        }

        # If existing draft provided, assess quality and generate revisions
        if existing_draft:
            essay_quality = self._assess_essay_quality(
                existing_draft,
                prompt_analysis,
                word_limit
            )
            revision_suggestions = self._generate_revision_suggestions(
                existing_draft,
                essay_quality,
                prompt_analysis
            )
            result_data["essay_quality_assessment"] = essay_quality
            result_data["revision_suggestions"] = revision_suggestions

        return {
            "triggered": True,
            "data": result_data
        }

    def _analyze_prompt(
        self,
        prompt: str,
        award_context: Dict
    ) -> Dict:
        """Analyze essay prompt to identify type and evaluation focus

        Args:
            prompt: Essay prompt text
            award_context: Award information

        Returns:
            {
                "prompt_type": str,
                "evaluation_focus": List[str],
                "key_themes": List[str],
                "recommended_approach": str
            }
        """
        prompt_lower = prompt.lower()

        # Identify prompt type by keyword matching
        prompt_type = "general"
        max_matches = 0

        for ptype, config in self.prompt_types.items():
            keywords = config["keywords"]
            matches = sum(1 for kw in keywords if kw in prompt_lower)
            if matches > max_matches:
                max_matches = matches
                prompt_type = ptype

        # Get evaluation focus
        evaluation_focus = self.prompt_types.get(
            prompt_type,
            {"evaluation_focus": ["character", "achievement", "potential"]}
        )["evaluation_focus"]

        # Extract key themes from award criteria
        award_criteria = award_context.get("evaluation_criteria", [])
        key_themes = award_criteria if award_criteria else evaluation_focus

        # Determine recommended approach
        approach_map = {
            "challenge_overcome": "narrative_arc",
            "leadership_impact": "impact_focused",
            "passion_exploration": "journey_based",
            "community_impact": "outcome_driven",
            "significant_achievement": "achievement_showcase",
            "learning_growth": "reflective_analysis"
        }
        recommended_approach = approach_map.get(prompt_type, "balanced_narrative")

        return {
            "prompt_type": prompt_type,
            "evaluation_focus": evaluation_focus,
            "key_themes": key_themes,
            "recommended_approach": recommended_approach
        }

    def _generate_outline(
        self,
        prompt_analysis: Dict,
        word_limit: int,
        student_profile: Dict
    ) -> Dict:
        """Generate essay outline with word allocations

        Args:
            prompt_analysis: Result from _analyze_prompt
            word_limit: Maximum word count
            student_profile: Student information

        Returns:
            {
                "total_words": int,
                "sections": [
                    {
                        "section": str,
                        "word_allocation": int,
                        "percentage": float,
                        "purpose": str,
                        "key_elements": List[str]
                    }
                ]
            }
        """
        sections = []
        prompt_type = prompt_analysis["prompt_type"]

        # Adjust structure based on prompt type
        if prompt_type == "challenge_overcome":
            # More weight on development (showing the struggle)
            structure = {
                "opening": {"percentage": 0.08, "purpose": "Introduce the challenge"},
                "context": {"percentage": 0.15, "purpose": "Explain why it mattered"},
                "development": {"percentage": 0.45, "purpose": "Show the struggle and actions"},
                "resolution": {"percentage": 0.20, "purpose": "Demonstrate the outcome"},
                "reflection": {"percentage": 0.12, "purpose": "Show growth and insight"}
            }
        elif prompt_type == "leadership_impact":
            # More weight on impact
            structure = {
                "opening": {"percentage": 0.10, "purpose": "Establish the opportunity"},
                "context": {"percentage": 0.18, "purpose": "Set the scene"},
                "development": {"percentage": 0.35, "purpose": "Show leadership actions"},
                "resolution": {"percentage": 0.25, "purpose": "Demonstrate tangible impact"},
                "reflection": {"percentage": 0.12, "purpose": "Show leadership lessons"}
            }
        elif prompt_type == "passion_exploration":
            # More weight on journey and reflection
            structure = {
                "opening": {"percentage": 0.12, "purpose": "Capture the spark of interest"},
                "context": {"percentage": 0.18, "purpose": "Show early exploration"},
                "development": {"percentage": 0.38, "purpose": "Deepen the journey"},
                "resolution": {"percentage": 0.18, "purpose": "Show where you are now"},
                "reflection": {"percentage": 0.14, "purpose": "Demonstrate intellectual growth"}
            }
        else:
            # Default balanced structure
            structure = self.structure_template

        for section_name, config in structure.items():
            word_allocation = int(word_limit * config["percentage"])

            # Generate key elements based on section and prompt type
            key_elements = self._generate_section_elements(
                section_name,
                prompt_type,
                student_profile
            )

            sections.append({
                "section": section_name.capitalize(),
                "word_allocation": word_allocation,
                "percentage": config["percentage"],
                "purpose": config["purpose"],
                "key_elements": key_elements
            })

        return {
            "total_words": word_limit,
            "sections": sections
        }

    def _generate_section_elements(
        self,
        section: str,
        prompt_type: str,
        student_profile: Dict
    ) -> List[str]:
        """Generate key elements for each essay section"""

        element_map = {
            "opening": {
                "challenge_overcome": [
                    "Start with a vivid moment from the challenge",
                    "Establish emotional stakes immediately",
                    "Use sensory details to draw reader in"
                ],
                "leadership_impact": [
                    "Open with the moment you recognized the need",
                    "Establish scope of the problem",
                    "Hint at your unique approach"
                ],
                "passion_exploration": [
                    "Capture the spark moment vividly",
                    "Show genuine curiosity",
                    "Make the reader feel your excitement"
                ]
            },
            "context": {
                "challenge_overcome": [
                    "Explain why this challenge was significant",
                    "Show what was at stake personally",
                    "Provide just enough background"
                ],
                "leadership_impact": [
                    "Describe the situation before your involvement",
                    "Show what others had tried or why no one had acted",
                    "Establish your credibility to lead"
                ],
                "passion_exploration": [
                    "Show early signs of this interest",
                    "Explain what drew you deeper",
                    "Connect to personal values or experiences"
                ]
            },
            "development": {
                "challenge_overcome": [
                    "Show specific actions you took",
                    "Include moments of doubt or setback",
                    "Demonstrate problem-solving and persistence",
                    "Use dialogue or internal thoughts"
                ],
                "leadership_impact": [
                    "Detail your specific leadership actions",
                    "Show how you influenced and collaborated",
                    "Include challenges you navigated",
                    "Demonstrate growth in leadership skills"
                ],
                "passion_exploration": [
                    "Show deepening engagement over time",
                    "Include specific projects or learning moments",
                    "Demonstrate independent initiative",
                    "Show evolution of understanding"
                ]
            },
            "resolution": {
                "challenge_overcome": [
                    "Show the tangible outcome",
                    "Quantify impact where possible",
                    "Connect to personal growth"
                ],
                "leadership_impact": [
                    "Demonstrate measurable impact",
                    "Show effect on others/community",
                    "Include lasting changes you created"
                ],
                "passion_exploration": [
                    "Show current level of engagement",
                    "Demonstrate depth of knowledge/skill",
                    "Connect to future aspirations"
                ]
            },
            "reflection": {
                "challenge_overcome": [
                    "Articulate key lessons learned",
                    "Show how you've applied these lessons since",
                    "Demonstrate mature self-awareness"
                ],
                "leadership_impact": [
                    "Reflect on leadership philosophy developed",
                    "Show understanding of broader implications",
                    "Connect to future leadership goals"
                ],
                "passion_exploration": [
                    "Articulate why this passion matters deeply",
                    "Show intellectual maturity gained",
                    "Connect to academic/career trajectory"
                ]
            }
        }

        # Get default elements
        default_elements = {
            "opening": ["Create a strong hook", "Establish the topic", "Draw reader in"],
            "context": ["Provide necessary background", "Set the scene", "Establish stakes"],
            "development": ["Show specific actions", "Include details", "Demonstrate qualities"],
            "resolution": ["Show outcomes", "Demonstrate impact", "Connect to growth"],
            "reflection": ["Show self-awareness", "Articulate lessons", "Demonstrate maturity"]
        }

        return element_map.get(section, {}).get(
            prompt_type,
            default_elements.get(section, [])
        )

    def _generate_opening_hooks(
        self,
        prompt_analysis: Dict,
        student_profile: Dict
    ) -> List[Dict]:
        """Generate multiple opening hook options

        Returns:
            [
                {
                    "hook_type": str,
                    "example": str,
                    "why_effective": str
                }
            ]
        """
        prompt_type = prompt_analysis["prompt_type"]

        hooks = []

        # Action hook
        hooks.append({
            "hook_type": "action",
            "example": "I was three equations into the proof when I realized my entire approach was wrong.",
            "why_effective": "Drops reader into a tense moment, creates immediate engagement"
        })

        # Sensory detail hook
        hooks.append({
            "hook_type": "sensory",
            "example": "The smell of solder and the hum of 3D printers had become my favorite soundtrack.",
            "why_effective": "Uses vivid sensory details to create atmosphere and establish passion"
        })

        # Dialogue hook
        hooks.append({
            "hook_type": "dialogue",
            "example": "\"You can't actually be serious about this,\" my lab partner said, staring at my proposal.",
            "why_effective": "Creates intrigue through conflict and shows stakes through others' reactions"
        })

        # Surprising statement hook
        hooks.append({
            "hook_type": "surprising_statement",
            "example": "I learned more from my biggest research failure than from any success.",
            "why_effective": "Challenges expectations and promises an interesting story"
        })

        # Reflection hook (for more mature essays)
        if student_profile.get("grade", 9) >= 11:
            hooks.append({
                "hook_type": "reflection",
                "example": "Looking back, I realize that moment of doubt was actually the beginning of my transformation.",
                "why_effective": "Shows maturity and hints at significant personal growth"
            })

        return hooks

    def _identify_key_anecdotes(
        self,
        prompt_analysis: Dict,
        student_profile: Dict
    ) -> List[Dict]:
        """Identify key anecdotes from student achievements

        Returns:
            [
                {
                    "anecdote_source": str,
                    "relevance_to_prompt": str,
                    "how_to_use": str,
                    "key_details_to_include": List[str]
                }
            ]
        """
        anecdotes = []
        achievements = student_profile.get("achievements", [])
        experiences = student_profile.get("experiences", [])
        evaluation_focus = prompt_analysis["evaluation_focus"]

        # Match achievements to prompt focus
        for achievement in achievements[:5]:  # Top 5 achievements
            # Simple relevance scoring
            relevance_score = self._score_anecdote_relevance(
                achievement,
                evaluation_focus
            )

            if relevance_score > 0.3:
                anecdotes.append({
                    "anecdote_source": achievement,
                    "relevance_to_prompt": f"Demonstrates {evaluation_focus[0] if evaluation_focus else 'achievement'}",
                    "how_to_use": "Use as primary narrative arc in development section",
                    "key_details_to_include": [
                        "Specific actions you took",
                        "Challenges you overcame",
                        "Measurable outcomes",
                        "What you learned"
                    ]
                })

        # Add experiences
        for exp in experiences[:3]:
            anecdotes.append({
                "anecdote_source": exp.get("title", "Experience"),
                "relevance_to_prompt": f"Provides context for {prompt_analysis['prompt_type']}",
                "how_to_use": "Use as supporting detail or context",
                "key_details_to_include": [
                    "Your specific role",
                    "What made it challenging or significant",
                    "Skills or insights gained"
                ]
            })

        # If no anecdotes found, provide guidance
        if not anecdotes:
            anecdotes.append({
                "anecdote_source": "General guidance",
                "relevance_to_prompt": "Focus on meaningful personal experiences",
                "how_to_use": "Choose a specific moment that shows growth or impact",
                "key_details_to_include": [
                    "Make it personal and specific",
                    "Include emotional or intellectual stakes",
                    "Show concrete actions and outcomes",
                    "Demonstrate self-awareness"
                ]
            })

        return anecdotes

    def _score_anecdote_relevance(
        self,
        achievement: str,
        evaluation_focus: List[str]
    ) -> float:
        """Score how relevant an achievement is to the prompt"""
        achievement_lower = achievement.lower()

        # Count focus keyword matches
        matches = sum(
            1 for focus in evaluation_focus
            if focus.replace("_", " ") in achievement_lower
        )

        return min(1.0, matches / max(len(evaluation_focus), 1))

    def _generate_paragraph_guidance(
        self,
        essay_outline: Dict,
        prompt_analysis: Dict,
        student_profile: Dict
    ) -> Dict:
        """Generate section-by-section writing guidance

        Returns:
            {
                "section_name": {
                    "word_target": int,
                    "key_goals": List[str],
                    "writing_tips": List[str],
                    "what_to_avoid": List[str]
                }
            }
        """
        guidance = {}

        for section_info in essay_outline["sections"]:
            section_name = section_info["section"].lower()

            # Default tips
            tips = {
                "opening": [
                    "Start with a specific moment, not a general statement",
                    "Use vivid, concrete details",
                    "Avoid clichés and overused phrases",
                    "Make it personal from the first sentence"
                ],
                "context": [
                    "Provide only necessary background",
                    "Avoid lengthy explanations",
                    "Connect to the main narrative",
                    "Keep focus on what's relevant to the prompt"
                ],
                "development": [
                    "Show, don't tell - use specific examples",
                    "Include dialogue or internal thoughts",
                    "Vary sentence structure for rhythm",
                    "Focus on what you did and thought, not just what happened"
                ],
                "resolution": [
                    "Quantify impact where possible",
                    "Show tangible outcomes",
                    "Avoid exaggeration",
                    "Connect outcome to personal growth"
                ],
                "reflection": [
                    "Go beyond surface-level observations",
                    "Show genuine insight and self-awareness",
                    "Avoid clichéd life lessons",
                    "Connect to future goals or values"
                ]
            }

            # Default avoidances
            avoid = {
                "opening": [
                    "Dictionary definitions",
                    "Overly broad statements",
                    "Quotes from famous people",
                    "\"I've always wanted to...\""
                ],
                "context": [
                    "Too much background information",
                    "Listing achievements",
                    "Explaining obvious things",
                    "Losing focus on the main story"
                ],
                "development": [
                    "Vague generalities",
                    "Passive voice",
                    "Merely summarizing events",
                    "Repetitive sentence structures"
                ],
                "resolution": [
                    "Unsubstantiated claims",
                    "Exaggeration or hyperbole",
                    "Sudden shifts in tone",
                    "Leaving outcomes vague"
                ],
                "reflection": [
                    "Clichéd lessons (\"I learned to never give up\")",
                    "Preaching or moralizing",
                    "Forced connections to the award",
                    "Shallow observations"
                ]
            }

            guidance[section_name] = {
                "word_target": section_info["word_allocation"],
                "key_goals": section_info["key_elements"],
                "writing_tips": tips.get(section_name, []),
                "what_to_avoid": avoid.get(section_name, [])
            }

        return guidance

    def _recommend_voice_tone(
        self,
        prompt_analysis: Dict,
        award_context: Dict,
        student_profile: Dict
    ) -> Dict:
        """Recommend appropriate voice and tone

        Returns:
            {
                "recommended_voice": str,
                "tone_characteristics": List[str],
                "rationale": str,
                "examples": Dict
            }
        """
        prompt_type = prompt_analysis["prompt_type"]
        award_category = award_context.get("category", "")

        # Match voice to prompt and award
        voice_map = {
            "challenge_overcome": "narrative",
            "leadership_impact": "professional",
            "passion_exploration": "conversational",
            "community_impact": "professional",
            "significant_achievement": "analytical",
            "learning_growth": "conversational"
        }

        recommended_voice = voice_map.get(prompt_type, "conversational")

        # Adjust for award category
        if "research" in award_category or "science" in award_category:
            if recommended_voice == "conversational":
                recommended_voice = "analytical"

        # Define tone characteristics
        tone_map = {
            "narrative": [
                "Descriptive and vivid",
                "Story-driven",
                "Shows rather than tells",
                "Uses sensory details"
            ],
            "professional": [
                "Mature and polished",
                "Clear and direct",
                "Demonstrates sophistication",
                "Balanced and measured"
            ],
            "conversational": [
                "Natural and authentic",
                "Sounds like you",
                "Warm and engaging",
                "Personal without being too casual"
            ],
            "analytical": [
                "Thoughtful and introspective",
                "Demonstrates deep thinking",
                "Logical progression",
                "Intellectually curious"
            ]
        }

        tone_characteristics = tone_map.get(recommended_voice, tone_map["conversational"])

        # Provide rationale
        rationale_map = {
            "narrative": "Your prompt calls for a story-driven approach that shows your experience vividly",
            "professional": "The award and prompt require a mature, polished presentation",
            "conversational": "Authenticity and genuine voice will make your essay stand out",
            "analytical": "The prompt rewards deep reflection and intellectual engagement"
        }

        rationale = rationale_map.get(recommended_voice, "This voice best suits your prompt and audience")

        # Provide examples
        examples = {
            "do": self._get_voice_example(recommended_voice, "good"),
            "dont": self._get_voice_example(recommended_voice, "bad")
        }

        return {
            "recommended_voice": recommended_voice,
            "tone_characteristics": tone_characteristics,
            "rationale": rationale,
            "examples": examples
        }

    def _get_voice_example(self, voice: str, quality: str) -> str:
        """Get example of voice usage"""
        examples = {
            "narrative": {
                "good": "The circuit board sparked, and I jerked my hand back, heart racing. Three months of work, and I'd just fried the main processor.",
                "bad": "When my circuit board broke, I felt disappointed. I had worked hard on it and was upset."
            },
            "professional": {
                "good": "Recognizing the inefficiency in our school's recycling program, I developed a comprehensive audit system that increased participation by 47%.",
                "bad": "I thought our school recycling was bad, so I made it better and lots more people started recycling."
            },
            "conversational": {
                "good": "I'll admit, I wasn't expecting to spend my summer elbow-deep in pond water, but that's exactly where I found my research question.",
                "bad": "Over the summer, I conducted research in a pond environment and identified a research topic."
            },
            "analytical": {
                "good": "The disconnect between my hypothesis and results forced me to reconsider my fundamental assumptions about the relationship between variables.",
                "bad": "When my experiment didn't work, I had to think about why it failed and what I did wrong."
            }
        }

        return examples.get(voice, {}).get(quality, "")

    def _list_common_mistakes(self, prompt_analysis: Dict) -> List[Dict]:
        """List common mistakes to avoid

        Returns:
            [
                {
                    "mistake": str,
                    "why_problematic": str,
                    "how_to_fix": str
                }
            ]
        """
        # Universal mistakes
        mistakes = [
            {
                "mistake": "Starting with a quote or definition",
                "why_problematic": "Feels impersonal and clichéd; wastes precious opening words",
                "how_to_fix": "Start with a specific moment from your own experience"
            },
            {
                "mistake": "Trying to cover too much ground",
                "why_problematic": "Results in superficial treatment; lacks depth and detail",
                "how_to_fix": "Focus on one meaningful experience in detail"
            },
            {
                "mistake": "Writing what you think readers want to hear",
                "why_problematic": "Sounds inauthentic; readers can tell when voice is manufactured",
                "how_to_fix": "Write honestly about what matters to you"
            },
            {
                "mistake": "Using overly complex vocabulary",
                "why_problematic": "Can sound forced; obscures meaning instead of clarifying",
                "how_to_fix": "Use precise, clear language; complexity should come from ideas, not vocabulary"
            },
            {
                "mistake": "Telling instead of showing",
                "why_problematic": "Misses opportunity to engage reader; makes claims without evidence",
                "how_to_fix": "Use specific examples, dialogue, and sensory details"
            },
            {
                "mistake": "Listing accomplishments",
                "why_problematic": "Reads like a resume; doesn't reveal character or insight",
                "how_to_fix": "Choose one accomplishment and explore it deeply"
            },
            {
                "mistake": "Forcing a connection to the award",
                "why_problematic": "Sounds artificial; undermines authenticity",
                "how_to_fix": "Let connection emerge naturally from your genuine story"
            },
            {
                "mistake": "Ending with a clichéd life lesson",
                "why_problematic": "Undermines sophisticated reflection shown earlier",
                "how_to_fix": "Articulate specific, nuanced insights unique to your experience"
            }
        ]

        # Add prompt-specific mistakes
        prompt_type = prompt_analysis["prompt_type"]

        if prompt_type == "challenge_overcome":
            mistakes.append({
                "mistake": "Making the challenge seem insurmountable or yourself seem like a victim",
                "why_problematic": "Essay should emphasize agency and growth, not suffering",
                "how_to_fix": "Focus on your actions and problem-solving, not just the difficulty"
            })

        elif prompt_type == "leadership_impact":
            mistakes.append({
                "mistake": "Taking all the credit or not acknowledging your team",
                "why_problematic": "True leadership involves collaboration and elevating others",
                "how_to_fix": "Show how you influenced and empowered others"
            })

        return mistakes

    def _assess_essay_quality(
        self,
        essay_text: str,
        prompt_analysis: Dict,
        word_limit: int
    ) -> Dict:
        """Assess essay quality using rubric

        Returns:
            {
                "overall_score": float,  # 0.0-1.0
                "overall_level": str,    # excellent/strong/acceptable/weak/needs_work
                "criteria_scores": {
                    "authenticity": {"score": float, "feedback": str},
                    "specificity": {"score": float, "feedback": str},
                    "impact": {"score": float, "feedback": str},
                    "insight": {"score": float, "feedback": str},
                    "craft": {"score": float, "feedback": str}
                }
            }
        """
        criteria_scores = {}

        # Assess each criterion
        criteria_scores["authenticity"] = self._assess_authenticity(essay_text)
        criteria_scores["specificity"] = self._assess_specificity(essay_text)
        criteria_scores["impact"] = self._assess_impact(essay_text, prompt_analysis)
        criteria_scores["insight"] = self._assess_insight(essay_text)
        criteria_scores["craft"] = self._assess_craft(essay_text, word_limit)

        # Calculate overall score
        overall_score = sum(
            criteria_scores[criterion]["score"] * self.quality_rubric[criterion]["weight"]
            for criterion in self.quality_rubric.keys()
        )

        # Determine overall level
        if overall_score >= 0.85:
            overall_level = "excellent"
        elif overall_score >= 0.70:
            overall_level = "strong"
        elif overall_score >= 0.55:
            overall_level = "acceptable"
        elif overall_score >= 0.40:
            overall_level = "weak"
        else:
            overall_level = "needs_work"

        return {
            "overall_score": round(overall_score, 2),
            "overall_level": overall_level,
            "criteria_scores": criteria_scores
        }

    def _assess_authenticity(self, essay_text: str) -> Dict:
        """Assess authenticity (voice sounds genuine)"""
        score = 0.70  # Default moderate score
        feedback_points = []

        # Check for clichés
        cliches = [
            "changed my life", "passion for helping others",
            "make a difference", "give back to the community",
            "learned to never give up", "pushed me outside my comfort zone"
        ]
        cliche_count = sum(1 for cliche in cliches if cliche in essay_text.lower())

        if cliche_count > 2:
            score -= 0.15
            feedback_points.append("Reduce clichéd phrases that undermine authentic voice")
        elif cliche_count == 0:
            score += 0.10
            feedback_points.append("Voice feels genuine and avoids clichés")

        # Check for personal pronouns (good for authenticity)
        personal_pronouns = essay_text.lower().count(" i ") + essay_text.lower().count("my ")
        word_count = len(essay_text.split())
        pronoun_ratio = personal_pronouns / max(word_count, 1)

        if pronoun_ratio > 0.05:  # Good personal voice
            score += 0.05
            feedback_points.append("Strong personal voice throughout")

        # Check for overly formal language
        formal_markers = ["furthermore", "moreover", "in conclusion", "thus", "hence"]
        formal_count = sum(1 for marker in formal_markers if marker in essay_text.lower())

        if formal_count > 3:
            score -= 0.10
            feedback_points.append("Voice feels overly formal; aim for natural, conversational tone")

        if not feedback_points:
            feedback_points.append("Voice is moderately authentic; consider adding more personal details")

        return {
            "score": min(1.0, max(0.0, score)),
            "feedback": " | ".join(feedback_points)
        }

    def _assess_specificity(self, essay_text: str) -> Dict:
        """Assess specificity (concrete details vs vague generalities)"""
        score = 0.70  # Default
        feedback_points = []

        # Check for vague words
        vague_words = [
            "very", "really", "things", "stuff", "many", "some",
            "good", "bad", "nice", "great", "interesting"
        ]
        vague_count = sum(
            essay_text.lower().count(f" {word} ")
            for word in vague_words
        )

        if vague_count > 5:
            score -= 0.20
            feedback_points.append("Replace vague words with specific details")
        elif vague_count < 2:
            score += 0.10
            feedback_points.append("Good use of specific language")

        # Check for numbers (indicates specificity)
        number_count = sum(1 for char in essay_text if char.isdigit())

        if number_count > 5:
            score += 0.10
            feedback_points.append("Effective use of quantitative details")
        elif number_count == 0:
            score -= 0.10
            feedback_points.append("Add specific numbers or metrics where appropriate")

        # Check for sensory details (indicates showing vs telling)
        sensory_words = [
            "saw", "heard", "felt", "smell", "taste",
            "color", "sound", "texture", "temperature"
        ]
        sensory_count = sum(
            1 for word in sensory_words
            if word in essay_text.lower()
        )

        if sensory_count > 3:
            score += 0.05
            feedback_points.append("Strong sensory details bring the story to life")

        if not feedback_points:
            feedback_points.append("Moderate specificity; add more concrete details")

        return {
            "score": min(1.0, max(0.0, score)),
            "feedback": " | ".join(feedback_points)
        }

    def _assess_impact(self, essay_text: str, prompt_analysis: Dict) -> Dict:
        """Assess impact (shows meaningful outcomes and growth)"""
        score = 0.70  # Default
        feedback_points = []

        # Check for outcome language
        outcome_words = [
            "result", "outcome", "impact", "effect", "change",
            "improved", "increased", "created", "developed", "achieved"
        ]
        outcome_count = sum(
            1 for word in outcome_words
            if word in essay_text.lower()
        )

        if outcome_count > 4:
            score += 0.15
            feedback_points.append("Effectively demonstrates tangible outcomes")
        elif outcome_count < 2:
            score -= 0.15
            feedback_points.append("Strengthen by showing specific outcomes and impact")

        # Check for growth language
        growth_words = [
            "learned", "grew", "developed", "realized", "understood",
            "discovered", "gained", "transformed"
        ]
        growth_count = sum(
            1 for word in growth_words
            if word in essay_text.lower()
        )

        if growth_count > 2:
            score += 0.10
            feedback_points.append("Shows clear personal growth")
        elif growth_count == 0:
            score -= 0.10
            feedback_points.append("Add reflection on how you grew from this experience")

        if not feedback_points:
            feedback_points.append("Moderate impact demonstration; quantify outcomes if possible")

        return {
            "score": min(1.0, max(0.0, score)),
            "feedback": " | ".join(feedback_points)
        }

    def _assess_insight(self, essay_text: str) -> Dict:
        """Assess insight (demonstrates self-awareness and reflection)"""
        score = 0.70  # Default
        feedback_points = []

        # Check for reflection language
        reflection_words = [
            "realized", "understood", "recognized", "discovered",
            "learned that", "now i", "looking back"
        ]
        reflection_count = sum(
            1 for word in reflection_words
            if word in essay_text.lower()
        )

        if reflection_count > 3:
            score += 0.15
            feedback_points.append("Strong reflective insights throughout")
        elif reflection_count < 2:
            score -= 0.15
            feedback_points.append("Add deeper reflection on what you learned")

        # Check for superficial reflection (clichéd lessons)
        superficial = [
            "never give up", "believe in yourself", "follow your dreams",
            "anything is possible", "reach for the stars"
        ]
        superficial_count = sum(
            1 for phrase in superficial
            if phrase in essay_text.lower()
        )

        if superficial_count > 0:
            score -= 0.20
            feedback_points.append("Replace clichéd lessons with specific, nuanced insights")

        if not feedback_points:
            feedback_points.append("Moderate insight; go deeper in your reflection")

        return {
            "score": min(1.0, max(0.0, score)),
            "feedback": " | ".join(feedback_points)
        }

    def _assess_craft(self, essay_text: str, word_limit: int) -> Dict:
        """Assess craft (writing mechanics and structure)"""
        score = 0.70  # Default
        feedback_points = []

        # Check word count
        word_count = len(essay_text.split())

        if word_count > word_limit:
            score -= 0.15
            feedback_points.append(f"Over word limit ({word_count}/{word_limit}); cut unnecessary content")
        elif word_count < word_limit * 0.85:
            score -= 0.10
            feedback_points.append(f"Under word limit ({word_count}/{word_limit}); develop ideas more fully")
        else:
            score += 0.05
            feedback_points.append("Appropriate length")

        # Check sentence variety (look at sentence starts)
        sentences = essay_text.split(". ")
        first_words = [s.split()[0].lower() for s in sentences if s.split()]

        # Check for repetitive sentence starts
        if len(first_words) > 5:
            unique_starts = len(set(first_words))
            variety_ratio = unique_starts / len(first_words)

            if variety_ratio > 0.8:
                score += 0.10
                feedback_points.append("Good sentence variety")
            elif variety_ratio < 0.5:
                score -= 0.10
                feedback_points.append("Vary sentence structures and openings")

        # Check paragraph count (estimate)
        paragraph_count = essay_text.count("\n\n") + 1

        if paragraph_count < 3:
            score -= 0.10
            feedback_points.append("Break into more paragraphs for better structure")
        elif paragraph_count > 8:
            score -= 0.05
            feedback_points.append("Consider combining some paragraphs")

        if not feedback_points:
            feedback_points.append("Solid craft; minor polishing needed")

        return {
            "score": min(1.0, max(0.0, score)),
            "feedback": " | ".join(feedback_points)
        }

    def _generate_revision_suggestions(
        self,
        essay_text: str,
        quality_assessment: Dict,
        prompt_analysis: Dict
    ) -> List[Dict]:
        """Generate prioritized revision suggestions

        Returns:
            [
                {
                    "priority": str,  # high/medium/low
                    "category": str,
                    "suggestion": str,
                    "example": str
                }
            ]
        """
        suggestions = []
        criteria_scores = quality_assessment["criteria_scores"]

        # Identify weakest areas
        sorted_criteria = sorted(
            criteria_scores.items(),
            key=lambda x: x[1]["score"]
        )

        # High priority: Lowest scoring criterion
        weakest = sorted_criteria[0]
        suggestions.append({
            "priority": "high",
            "category": weakest[0].capitalize(),
            "suggestion": weakest[1]["feedback"],
            "example": f"Focus on improving {weakest[0]} to strengthen overall impact"
        })

        # Medium priority: Second lowest
        if len(sorted_criteria) > 1:
            second_weakest = sorted_criteria[1]
            if second_weakest[1]["score"] < 0.75:
                suggestions.append({
                    "priority": "medium",
                    "category": second_weakest[0].capitalize(),
                    "suggestion": second_weakest[1]["feedback"],
                    "example": f"Enhance {second_weakest[0]} for more compelling essay"
                })

        # Add structural suggestions
        word_count = len(essay_text.split())
        if essay_text.count(". ") < 5:
            suggestions.append({
                "priority": "high",
                "category": "Structure",
                "suggestion": "Essay needs more development; currently too brief",
                "example": "Expand middle sections with specific details and examples"
            })

        # Add opening/closing suggestions
        opening = essay_text[:100] if len(essay_text) > 100 else essay_text
        if any(phrase in opening.lower() for phrase in ["quote", "definition", "dictionary"]):
            suggestions.append({
                "priority": "high",
                "category": "Opening",
                "suggestion": "Replace generic opening with specific, personal moment",
                "example": "Start with action, dialogue, or vivid sensory detail"
            })

        # Low priority: Polish suggestions
        suggestions.append({
            "priority": "low",
            "category": "Polish",
            "suggestion": "Read aloud to catch awkward phrasing",
            "example": "Listen for sentence rhythm and natural flow"
        })

        suggestions.append({
            "priority": "low",
            "category": "Final review",
            "suggestion": "Check that every sentence serves the main narrative",
            "example": "Cut any tangents or unnecessary background"
        })

        return suggestions

    def _generate_example_excerpts(self, prompt_analysis: Dict) -> Dict:
        """Generate example excerpts (strong vs weak)

        Returns:
            {
                "strong_opening": str,
                "weak_opening": str,
                "strong_body": str,
                "weak_body": str,
                "strong_conclusion": str,
                "weak_conclusion": str
            }
        """
        prompt_type = prompt_analysis["prompt_type"]

        # Generate examples based on prompt type
        if prompt_type == "challenge_overcome":
            return {
                "strong_opening": "The microscope slide slipped from my hand, and three months of bacterial cultures shattered across the lab floor. I stood frozen, watching my entire research project disappear into the drain.",
                "weak_opening": "In my life, I have faced many challenges. One of the biggest challenges was when I had a setback in my science research project. This challenge taught me important lessons.",

                "strong_body": "I spent that night redesigning my entire methodology. If contamination was the problem, I'd need a new sterile protocol. I drafted twelve pages of procedures, ordered supplies with my own money, and convinced my advisor to give me one more chance. The work was exhausting—I arrived at 6 AM daily for two months—but slowly, the cultures began to grow.",
                "weak_body": "After my project failed, I decided to work harder. I came to the lab early and stayed late. I was very dedicated and determined. Eventually, my hard work paid off and I succeeded.",

                "strong_conclusion": "The bacterial cultures never did confirm my original hypothesis. But they revealed something more interesting: a novel strain that metabolized plastic. My failure had accidentally led to my discovery. Now I understand that research isn't about proving yourself right—it's about remaining curious when you're wrong.",
                "weak_conclusion": "In conclusion, this challenge taught me to never give up and that hard work pays off. I learned that obstacles can be overcome with determination. This experience will help me in college and beyond."
            }

        elif prompt_type == "passion_exploration":
            return {
                "strong_opening": "The first time I reverse-engineered a smartphone app, I was supposed to be studying for my biology midterm. Seven hours disappeared as I traced each function call, mapped each data structure. I'd found my obsession.",
                "weak_opening": "I have always been interested in computer science. Ever since I was young, I liked technology. My passion for programming has grown over the years.",

                "strong_body": "I progressed from following tutorials to writing my own code, then to contributing to open-source projects. Last summer, I identified a security vulnerability in a popular library. The maintainers were skeptical—I was just a high school student—but my patch worked. Seeing my code merged into software used by thousands of developers felt like joining a conversation I'd been listening to for years.",
                "weak_body": "Over time, I learned more about programming. I practiced a lot and got better. I worked on many projects and learned new skills. I also contributed to some online projects.",

                "strong_conclusion": "I still spend my nights debugging code when I should be sleeping. But now I understand why: I'm not just interested in programming, I'm interested in how systems work, how they fail, and how to make them better. That curiosity is what I'll bring to computer science.",
                "weak_conclusion": "In conclusion, my passion for computer science is very strong. I want to continue learning and improving my skills in college. Programming will be an important part of my future."
            }

        else:  # Generic examples
            return {
                "strong_opening": "\"You're going to need at least fifty volunteers,\" the food bank director said, studying my proposal. \"Think you can find them?\" I already had a plan.",
                "weak_opening": "I have always wanted to help my community. I believe that service is important and that everyone should give back.",

                "strong_body": "I started with my robotics team, then reached out to student council, then posted in every group chat I could find. Within a week, I had sixty-seven volunteers committed. But recruiting was only the first challenge—coordinating schedules, training volunteers, and managing the logistics of moving 2,000 pounds of food required systems I had to build from scratch.",
                "weak_body": "I recruited many volunteers for my community service project. It was challenging but I worked hard. I organized everything and made sure it ran smoothly. The project was successful.",

                "strong_conclusion": "We distributed food to 340 families that month, but the real impact was seeing my volunteers return week after week. I'd built something that would continue beyond my involvement. That's what leadership means to me: creating systems that empower others.",
                "weak_conclusion": "This experience taught me valuable leadership lessons. I learned how to organize people and manage projects. I will use these skills in college and throughout my life."
            }
