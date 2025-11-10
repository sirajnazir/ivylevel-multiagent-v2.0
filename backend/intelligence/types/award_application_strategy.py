"""TYPE-022: Award Application Strategy

Develops winning application strategies for specific awards.

Strategy Components:
1. Requirement Analysis: What the award actually wants
2. Strength Assessment: Student's advantages for this award
3. Gap Analysis: What's missing or weak
4. Positioning Strategy: How to differentiate from competitors
5. Application Timeline: Week-by-week preparation plan
6. Content Strategy: Essay themes, project direction, portfolio selection
7. Quality Framework: Evaluation criteria for self-assessment
8. Submission Readiness: Go/no-go decision framework

Application Quality Factors:
- Alignment: How well student matches award criteria
- Differentiation: What makes this application unique
- Evidence: Strength of supporting materials
- Narrative: Coherence of story being told
- Technical Quality: Writing, formatting, completeness
- Strategic Fit: Is this the right award for this student

Positioning Strategies:
- Spike Emphasis: Double down on one exceptional area
- Well-Rounded: Demonstrate breadth across multiple areas
- Underdog: Overcome adversity narrative
- Innovator: Novel approach or unique perspective
- Impact: Scale and significance of work
- Growth: Trajectory showing rapid improvement

Timeline Phases:
1. Research (weeks 1-2): Understand award deeply
2. Planning (weeks 3-4): Develop strategy and outline
3. Drafting (weeks 5-8): Create application materials
4. Refinement (weeks 9-10): Polish and improve
5. Review (weeks 11-12): External feedback
6. Finalization (week 13): Submit confidently
"""

from typing import Dict, Any, List, Tuple
from backend.intelligence.types.base import BaseIntelligenceType
import time
from backend.utils.logger import intelligence_logger
from datetime import datetime, timedelta

class AwardApplicationStrategy(BaseIntelligenceType):
    """TYPE-022: Award Application Strategy"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-022",
            name="Award Application Strategy",
            description="Develops winning application strategies for awards"
        )

        # Quality thresholds
        self.quality_thresholds = {
            "excellent": 0.85,      # Strong finalist potential
            "strong": 0.70,         # Competitive application
            "acceptable": 0.55,     # Worth submitting
            "weak": 0.40,           # Needs major improvement
            "not_ready": 0.0        # Don't submit yet
        }

        # Timeline templates by award type
        self.timeline_templates = {
            "research_intensive": 13,    # weeks (research competitions)
            "essay_intensive": 10,       # weeks (writing competitions)
            "portfolio_based": 12,       # weeks (art, creative work)
            "application_form": 6,       # weeks (scholarship applications)
            "project_demonstration": 14  # weeks (entrepreneurship, invention)
        }

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Develop application strategy for specific award

        Input:
            - award: Dict - Award details from TYPE-017
            - student_profile: Dict - Student's profile
            - weeks_until_deadline: int - Time available
            - existing_materials: Dict - What student already has
            - student_id: str

        Output:
            - triggered: bool
            - data: {
                strategy_overview: Dict - High-level strategy,
                strength_assessment: Dict - Student's advantages,
                gap_analysis: List[Dict] - What's missing,
                positioning_strategy: Dict - How to differentiate,
                content_strategy: Dict - Essay/project direction,
                application_timeline: List[Dict] - Week-by-week plan,
                quality_framework: Dict - Self-assessment criteria,
                submission_readiness: Dict - Current readiness level,
                risk_assessment: Dict - Potential issues,
                success_probability: float - Estimated win chance
            }
        """
        start_time = time.time()

        award = input_data.get("award", {})
        student_profile = input_data.get("student_profile", {})
        weeks_until_deadline = input_data.get("weeks_until_deadline", 12)
        existing_materials = input_data.get("existing_materials", {})
        student_id = input_data.get("student_id", "unknown")

        # Analyze award requirements
        requirement_analysis = self._analyze_requirements(award)

        # Assess student strengths for this award
        strength_assessment = self._assess_strengths(
            award,
            student_profile,
            requirement_analysis
        )

        # Identify gaps
        gap_analysis = self._analyze_gaps(
            requirement_analysis,
            student_profile,
            existing_materials
        )

        # Develop positioning strategy
        positioning_strategy = self._develop_positioning_strategy(
            strength_assessment,
            student_profile,
            award
        )

        # Create content strategy
        content_strategy = self._develop_content_strategy(
            positioning_strategy,
            award,
            student_profile
        )

        # Build application timeline
        application_timeline = self._build_application_timeline(
            award,
            weeks_until_deadline,
            gap_analysis,
            existing_materials
        )

        # Create quality framework
        quality_framework = self._create_quality_framework(
            award,
            requirement_analysis
        )

        # Assess submission readiness
        submission_readiness = self._assess_submission_readiness(
            gap_analysis,
            existing_materials,
            weeks_until_deadline
        )

        # Assess risks
        risk_assessment = self._assess_risks(
            gap_analysis,
            weeks_until_deadline,
            student_profile
        )

        # Calculate success probability
        success_probability = self._calculate_success_probability(
            strength_assessment,
            gap_analysis,
            submission_readiness
        )

        # Generate strategy overview
        strategy_overview = self._generate_strategy_overview(
            positioning_strategy,
            success_probability,
            weeks_until_deadline
        )

        result = {
            "triggered": True,
            "data": {
                "strategy_overview": strategy_overview,
                "strength_assessment": strength_assessment,
                "gap_analysis": gap_analysis,
                "positioning_strategy": positioning_strategy,
                "content_strategy": content_strategy,
                "application_timeline": application_timeline,
                "quality_framework": quality_framework,
                "submission_readiness": submission_readiness,
                "risk_assessment": risk_assessment,
                "success_probability": success_probability,
                "execution_time": time.time() - start_time
            }
        }

        # Log strategy development
        intelligence_logger.log_intelligence_execution(
            type_code=self.type_code,
            input_data={
                "award_name": award.get("name", ""),
                "weeks_available": weeks_until_deadline
            },
            output_data=result["data"],
            execution_time=time.time() - start_time,
            student_id=student_id
        )

        return result

    def _analyze_requirements(self, award: Dict) -> Dict:
        """Analyze what the award actually requires"""

        app_reqs = award.get("application_requirements", {})
        category = award.get("category", "")

        return {
            "required_components": [
                k for k, v in app_reqs.items()
                if isinstance(v, bool) and v
            ],
            "hours_estimate": app_reqs.get("hours_required", 50),
            "category": category,
            "evaluation_criteria": self._infer_evaluation_criteria(category, award),
            "prerequisite_achievements": award.get("eligibility", {}).get("requirements", [])
        }

    def _infer_evaluation_criteria(self, category: str, award: Dict) -> List[str]:
        """Infer what judges will evaluate"""

        criteria_map = {
            "science_research": [
                "originality",
                "scientific_rigor",
                "real_world_impact",
                "presentation_quality",
                "depth_of_understanding"
            ],
            "mathematics": [
                "problem_solving_ability",
                "mathematical_creativity",
                "proof_quality",
                "technical_precision"
            ],
            "writing": [
                "originality",
                "voice",
                "technical_skill",
                "emotional_impact",
                "thematic_depth"
            ],
            "leadership_service": [
                "impact_scale",
                "sustainability",
                "innovation",
                "personal_growth",
                "community_engagement"
            ],
            "community_service": [
                "hours_committed",
                "impact_demonstrated",
                "leadership_shown",
                "passion_evident"
            ],
            "identity_scholarship": [
                "overcoming_adversity",
                "academic_achievement",
                "leadership_potential",
                "financial_need",
                "future_goals"
            ]
        }

        return criteria_map.get(category, [
            "achievement",
            "potential",
            "character",
            "fit"
        ])

    def _assess_strengths(
        self,
        award: Dict,
        student_profile: Dict,
        requirement_analysis: Dict
    ) -> Dict:
        """Assess student's strengths for this award"""

        strengths = []

        # Check interest alignment
        student_interests = student_profile.get("interests", [])
        award_interests = award.get("interests", [])

        interest_matches = [
            interest for interest in student_interests
            if any(ai.lower() in interest.lower() for ai in award_interests)
        ]

        if len(interest_matches) >= 2:
            strengths.append({
                "strength": "Strong interest alignment",
                "evidence": f"Matches in: {', '.join(interest_matches)}",
                "impact": "high"
            })

        # Check achievement alignment
        achievements = student_profile.get("achievements", [])
        prereqs = requirement_analysis.get("prerequisite_achievements", [])

        has_prereqs = [
            prereq for prereq in prereqs
            if any(prereq.lower() in str(ach).lower() for ach in achievements)
        ]

        if len(has_prereqs) > 0:
            strengths.append({
                "strength": "Prerequisite achievements met",
                "evidence": f"Has: {', '.join(has_prereqs)}",
                "impact": "critical"
            })

        # Check GPA strength
        gpa = student_profile.get("gpa", 3.5)
        if gpa >= 3.9:
            strengths.append({
                "strength": "Exceptional academic record",
                "evidence": f"GPA: {gpa}",
                "impact": "medium"
            })

        return {
            "strengths": strengths,
            "strength_count": len(strengths),
            "overall_strength": "strong" if len(strengths) >= 3 else "moderate" if len(strengths) >= 2 else "weak"
        }

    def _analyze_gaps(
        self,
        requirement_analysis: Dict,
        student_profile: Dict,
        existing_materials: Dict
    ) -> List[Dict]:
        """Identify what's missing or weak"""

        gaps = []

        required_components = requirement_analysis.get("required_components", [])

        # Check for missing required components
        for component in required_components:
            if component not in existing_materials or not existing_materials[component]:
                gaps.append({
                    "gap": f"Missing {component}",
                    "severity": "critical",
                    "time_to_address": self._estimate_time_to_fill(component),
                    "actionable": True
                })

        # Check for weak prerequisites
        prereqs = requirement_analysis.get("prerequisite_achievements", [])
        achievements = student_profile.get("achievements", [])

        missing_prereqs = [
            prereq for prereq in prereqs
            if not any(prereq.lower() in str(ach).lower() for ach in achievements)
        ]

        for prereq in missing_prereqs:
            gaps.append({
                "gap": f"Missing prerequisite: {prereq}",
                "severity": "high",
                "time_to_address": "varies",
                "actionable": False  # Can't quickly fix missing prerequisites
            })

        return gaps

    def _estimate_time_to_fill(self, component: str) -> str:
        """Estimate time needed to create component"""

        time_estimates = {
            "research_paper": "6-8 weeks",
            "essay": "3-4 weeks",
            "essays": "4-6 weeks",
            "recommendation_letters": "2-3 weeks",
            "portfolio": "4-6 weeks",
            "project": "8-12 weeks",
            "presentation": "2-3 weeks"
        }

        return time_estimates.get(component, "2-4 weeks")

    def _develop_positioning_strategy(
        self,
        strength_assessment: Dict,
        student_profile: Dict,
        award: Dict
    ) -> Dict:
        """Develop how to differentiate from competitors"""

        strengths = strength_assessment.get("strengths", [])

        # Determine best positioning approach
        positioning_type = self._determine_positioning_type(
            strengths,
            student_profile,
            award
        )

        return {
            "positioning_type": positioning_type,
            "key_message": self._generate_key_message(positioning_type, student_profile),
            "differentiation_points": self._identify_differentiation_points(
                student_profile,
                award
            ),
            "narrative_arc": self._develop_narrative_arc(positioning_type, student_profile)
        }

    def _determine_positioning_type(
        self,
        strengths: List[Dict],
        student_profile: Dict,
        award: Dict
    ) -> str:
        """Determine best positioning strategy"""

        # Count achievements
        achievement_count = len(student_profile.get("achievements", []))

        # Check for spike
        interests = student_profile.get("interests", [])
        has_spike = len(interests) <= 2  # Focused interest

        if has_spike and achievement_count >= 5:
            return "spike_emphasis"  # Deep expertise in one area
        elif achievement_count >= 10:
            return "well_rounded"  # Breadth across areas
        elif "underdog" in str(student_profile.get("demographics", [])).lower():
            return "underdog"  # Overcome adversity
        else:
            return "growth_trajectory"  # Rapid improvement

    def _generate_key_message(self, positioning_type: str, student_profile: Dict) -> str:
        """Generate central message for application"""

        messages = {
            "spike_emphasis": "Deep expertise and exceptional achievement in focused area",
            "well_rounded": "Versatile excellence across multiple domains",
            "underdog": "Exceptional achievement despite significant obstacles",
            "growth_trajectory": "Rapid improvement demonstrating high potential",
            "innovator": "Novel approach solving important problems",
            "impact": "Meaningful difference in community or field"
        }

        return messages.get(positioning_type, "Strong candidate with clear strengths")

    def _identify_differentiation_points(
        self,
        student_profile: Dict,
        award: Dict
    ) -> List[str]:
        """Identify what makes this student unique"""

        points = []

        # Unique demographics
        demographics = student_profile.get("demographics", [])
        if demographics:
            points.append(f"Unique perspective from {demographics[0]} background")

        # Unusual interest combinations
        interests = student_profile.get("interests", [])
        if len(interests) >= 2:
            points.append(f"Interdisciplinary approach combining {interests[0]} and {interests[1]}")

        # Rare achievements
        achievements = student_profile.get("achievements", [])
        if len(achievements) >= 5:
            points.append("Exceptional track record of achievement")

        return points[:3]  # Top 3 differentiation points

    def _develop_narrative_arc(self, positioning_type: str, student_profile: Dict) -> Dict:
        """Develop story arc for application"""

        arcs = {
            "spike_emphasis": {
                "opening": "Introduction to deep passion/expertise",
                "development": "Journey of mastery and achievement",
                "climax": "Major accomplishment or breakthrough",
                "resolution": "Future goals building on this foundation"
            },
            "underdog": {
                "opening": "Obstacles or challenges faced",
                "development": "Perseverance and creative problem-solving",
                "climax": "Achievement despite adversity",
                "resolution": "How this shapes future goals"
            },
            "growth_trajectory": {
                "opening": "Starting point or discovery moment",
                "development": "Rapid learning and improvement",
                "climax": "Recent major achievements",
                "resolution": "Trajectory continuing upward"
            }
        }

        return arcs.get(positioning_type, {
            "opening": "Introduction",
            "development": "Journey",
            "climax": "Achievement",
            "resolution": "Future impact"
        })

    def _develop_content_strategy(
        self,
        positioning_strategy: Dict,
        award: Dict,
        student_profile: Dict
    ) -> Dict:
        """Develop strategy for essays, projects, etc."""

        app_reqs = award.get("application_requirements", {})

        content_strategy = {}

        # Essay strategy
        if app_reqs.get("essay") or app_reqs.get("essays"):
            content_strategy["essay_strategy"] = {
                "themes": self._generate_essay_themes(
                    positioning_strategy,
                    student_profile
                ),
                "tone": self._recommend_tone(award),
                "structure": positioning_strategy.get("narrative_arc", {})
            }

        # Research/project strategy
        if app_reqs.get("research_paper") or app_reqs.get("project"):
            content_strategy["project_strategy"] = {
                "focus_areas": self._identify_project_focus(student_profile),
                "methodology": "Emphasize rigor and originality",
                "presentation": "Clear visuals and compelling narrative"
            }

        # Portfolio strategy
        if app_reqs.get("portfolio") or app_reqs.get("writing_portfolio"):
            content_strategy["portfolio_strategy"] = {
                "selection_criteria": "Showcase range and best work",
                "organization": "Thematic or chronological",
                "pieces_count": "5-10 strongest pieces"
            }

        return content_strategy

    def _generate_essay_themes(
        self,
        positioning_strategy: Dict,
        student_profile: Dict
    ) -> List[str]:
        """Generate potential essay themes"""

        positioning_type = positioning_strategy.get("positioning_type", "")

        themes = {
            "spike_emphasis": [
                "Deep passion for subject area",
                "Journey to expertise",
                "Specific breakthrough or achievement"
            ],
            "underdog": [
                "Overcoming obstacles",
                "Resilience and perseverance",
                "Turning disadvantage into strength"
            ],
            "growth_trajectory": [
                "Discovery and transformation",
                "Rapid learning and adaptation",
                "Future potential"
            ]
        }

        return themes.get(positioning_type, [
            "Personal passion and motivation",
            "Significant achievement",
            "Future goals and impact"
        ])

    def _recommend_tone(self, award: Dict) -> str:
        """Recommend essay tone"""

        category = award.get("category", "")

        if "research" in category or "science" in category:
            return "Professional, analytical, but with personal passion"
        elif "writing" in category or "creative" in category:
            return "Creative, engaging, showing literary skill"
        elif "leadership" in category or "service" in category:
            return "Reflective, humble, demonstrating growth"
        else:
            return "Authentic, compelling, personal"

    def _identify_project_focus(self, student_profile: Dict) -> List[str]:
        """Identify focus areas for project/research"""

        interests = student_profile.get("interests", [])

        return [
            f"Explore novel aspects of {interest}"
            for interest in interests[:2]
        ]

    def _build_application_timeline(
        self,
        award: Dict,
        weeks_until_deadline: int,
        gap_analysis: List[Dict],
        existing_materials: Dict
    ) -> List[Dict]:
        """Build week-by-week application timeline"""

        timeline = []

        # Determine timeline type
        category = award.get("category", "")
        template_weeks = self._get_timeline_template(category)

        # Adjust if less time available
        actual_weeks = min(weeks_until_deadline, template_weeks)

        # Phase 1: Research & Planning (20% of time)
        research_weeks = max(1, int(actual_weeks * 0.20))
        timeline.append({
            "phase": "Research & Planning",
            "weeks": f"1-{research_weeks}",
            "tasks": [
                "Study past winners and their applications",
                "Understand evaluation criteria deeply",
                "Develop application strategy",
                "Create detailed outline"
            ]
        })

        # Phase 2: Drafting (40% of time)
        draft_start = research_weeks + 1
        draft_weeks = max(2, int(actual_weeks * 0.40))
        draft_end = draft_start + draft_weeks - 1
        timeline.append({
            "phase": "Drafting",
            "weeks": f"{draft_start}-{draft_end}",
            "tasks": [
                "Write first drafts of all components",
                "Develop research/project content",
                "Create initial portfolio selections",
                "Draft recommendation letter requests"
            ]
        })

        # Phase 3: Refinement (25% of time)
        refine_start = draft_end + 1
        refine_weeks = max(2, int(actual_weeks * 0.25))
        refine_end = refine_start + refine_weeks - 1
        timeline.append({
            "phase": "Refinement",
            "weeks": f"{refine_start}-{refine_end}",
            "tasks": [
                "Revise and polish all materials",
                "Get feedback from mentors",
                "Strengthen weak areas",
                "Practice presentations if needed"
            ]
        })

        # Phase 4: Finalization (15% of time)
        final_start = refine_end + 1
        final_end = actual_weeks
        timeline.append({
            "phase": "Finalization",
            "weeks": f"{final_start}-{final_end}",
            "tasks": [
                "Final proofreading and formatting",
                "Ensure all requirements met",
                "Submit application",
                "Confirm submission received"
            ]
        })

        return timeline

    def _get_timeline_template(self, category: str) -> int:
        """Get recommended timeline for category"""

        if "research" in category:
            return self.timeline_templates["research_intensive"]
        elif "writing" in category:
            return self.timeline_templates["essay_intensive"]
        elif "portfolio" in category:
            return self.timeline_templates["portfolio_based"]
        elif "project" in category or "entrepreneur" in category:
            return self.timeline_templates["project_demonstration"]
        else:
            return self.timeline_templates["application_form"]

    def _create_quality_framework(
        self,
        award: Dict,
        requirement_analysis: Dict
    ) -> Dict:
        """Create self-assessment framework"""

        criteria = requirement_analysis.get("evaluation_criteria", [])

        framework = {}
        for criterion in criteria:
            framework[criterion] = {
                "excellent": f"{criterion.title()} is exceptional and stands out",
                "good": f"{criterion.title()} is solid and competitive",
                "acceptable": f"{criterion.title()} meets minimum standards",
                "needs_work": f"{criterion.title()} requires improvement"
            }

        framework["overall_checklist"] = [
            "All required components included",
            "Meets all eligibility requirements",
            "Essays are compelling and error-free",
            "Evidence supports all claims",
            "Application tells coherent story",
            "Submission deadline will be met"
        ]

        return framework

    def _assess_submission_readiness(
        self,
        gap_analysis: List[Dict],
        existing_materials: Dict,
        weeks_until_deadline: int
    ) -> Dict:
        """Assess if student is ready to submit"""

        critical_gaps = [g for g in gap_analysis if g.get("severity") == "critical"]
        actionable_gaps = [g for g in gap_analysis if g.get("actionable")]

        # Calculate readiness score
        readiness_score = 1.0

        # Deduct for critical gaps
        readiness_score -= len(critical_gaps) * 0.25

        # Deduct for time pressure
        if weeks_until_deadline < 6:
            readiness_score -= 0.15
        elif weeks_until_deadline < 4:
            readiness_score -= 0.30

        readiness_score = max(0.0, readiness_score)

        # Determine readiness level
        if readiness_score >= self.quality_thresholds["excellent"]:
            level = "ready"
            recommendation = "Application is ready to submit"
        elif readiness_score >= self.quality_thresholds["strong"]:
            level = "nearly_ready"
            recommendation = "Minor improvements needed before submission"
        elif readiness_score >= self.quality_thresholds["acceptable"]:
            level = "needs_work"
            recommendation = "Significant work needed before ready"
        else:
            level = "not_ready"
            recommendation = "Not ready to submit, consider skipping if time is short"

        return {
            "readiness_score": round(readiness_score, 2),
            "readiness_level": level,
            "recommendation": recommendation,
            "critical_gaps": len(critical_gaps),
            "actionable_gaps": len(actionable_gaps)
        }

    def _assess_risks(
        self,
        gap_analysis: List[Dict],
        weeks_until_deadline: int,
        student_profile: Dict
    ) -> Dict:
        """Assess risks to successful application"""

        risks = []

        # Time risk
        if weeks_until_deadline < 6:
            risks.append({
                "risk": "Limited time for high-quality application",
                "severity": "high",
                "mitigation": "Focus on strongest components, skip if too rushed"
            })

        # Gap risk
        critical_gaps = [g for g in gap_analysis if g.get("severity") == "critical"]
        if len(critical_gaps) >= 2:
            risks.append({
                "risk": "Multiple critical components missing",
                "severity": "high",
                "mitigation": "Address most important gaps first"
            })

        # Workload risk
        if weeks_until_deadline < 8 and len(gap_analysis) >= 3:
            risks.append({
                "risk": "Workload may overwhelm student",
                "severity": "medium",
                "mitigation": "Get help from mentors, simplify scope"
            })

        return {
            "total_risks": len(risks),
            "risks": risks,
            "overall_risk_level": "high" if len(risks) >= 3 else "medium" if len(risks) >= 2 else "low"
        }

    def _calculate_success_probability(
        self,
        strength_assessment: Dict,
        gap_analysis: List[Dict],
        submission_readiness: Dict
    ) -> float:
        """Calculate estimated success probability"""

        # Start with base probability (assume average applicant)
        probability = 0.30

        # Adjust for strengths
        strength_level = strength_assessment.get("overall_strength", "moderate")
        if strength_level == "strong":
            probability += 0.20
        elif strength_level == "moderate":
            probability += 0.05

        # Adjust for gaps
        critical_gaps = len([g for g in gap_analysis if g.get("severity") == "critical"])
        probability -= critical_gaps * 0.10

        # Adjust for readiness
        readiness_score = submission_readiness.get("readiness_score", 0.5)
        probability += (readiness_score - 0.5) * 0.30

        return max(0.05, min(0.95, round(probability, 2)))

    def _generate_strategy_overview(
        self,
        positioning_strategy: Dict,
        success_probability: float,
        weeks_until_deadline: int
    ) -> Dict:
        """Generate high-level strategy summary"""

        positioning_type = positioning_strategy.get("positioning_type", "")
        key_message = positioning_strategy.get("key_message", "")

        return {
            "positioning": positioning_type,
            "key_message": key_message,
            "estimated_success_probability": success_probability,
            "recommended_timeline": f"{weeks_until_deadline} weeks",
            "recommendation": self._generate_overall_recommendation(
                success_probability,
                weeks_until_deadline
            )
        }

    def _generate_overall_recommendation(
        self,
        success_probability: float,
        weeks_until_deadline: int
    ) -> str:
        """Generate overall recommendation"""

        if success_probability >= 0.50 and weeks_until_deadline >= 8:
            return "Strong candidate - pursue this award with full effort"
        elif success_probability >= 0.30 and weeks_until_deadline >= 6:
            return "Competitive application possible with focused effort"
        elif weeks_until_deadline < 4:
            return "Time is short - only pursue if application is nearly ready"
        elif success_probability < 0.20:
            return "Low probability of success - consider focusing on better-fit awards"
        else:
            return "Moderate potential - pursue if time and resources allow"
