"""TYPE-039: Essay Portfolio Management

Manages portfolio of essays across multiple applications with strategic optimization.
"""

import logging
from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType

intelligence_logger = logging.getLogger('intelligence')


class EssayPortfolioManagement(BaseIntelligenceType):
    """Essay Portfolio Management Intelligence"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-039",
            name="Essay Portfolio Management",
            description="Manages portfolio of essays across applications"
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute essay portfolio management

        Args:
            context: {
                "essays": List[{
                    "essay_id": str,
                    "title": str,
                    "school": str,
                    "prompt_type": str,
                    "word_count": int,
                    "status": str (draft, revision, final, submitted),
                    "deadline": str,
                    "topic": str,
                    "quality_score": float (optional)
                }],
                "application_strategy": {
                    "schools_applying": List[str],
                    "application_theme": str (optional),
                    "target_submission_date": str (optional)
                }
            }

        Returns:
            {
                "triggered": bool,
                "data": {
                    "portfolio_summary": {
                        "total_essays": int,
                        "essays_by_status": Dict[str, int],
                        "essays_by_type": Dict[str, int],
                        "total_word_count": int,
                        "completion_percentage": float
                    },
                    "essay_reuse_opportunities": List[{
                        "base_essay_id": str,
                        "base_essay_title": str,
                        "can_reuse_for": List[{
                            "school": str,
                            "prompt_type": str,
                            "adaptation_needed": str,
                            "time_savings": str
                        }]
                    }],
                    "thematic_consistency": {
                        "overall_coherence": float,
                        "themes_covered": List[str],
                        "theme_distribution": Dict[str, int],
                        "gaps": List[str],
                        "recommendations": List[str]
                    },
                    "deadline_priorities": List[{
                        "essay_id": str,
                        "essay_title": str,
                        "school": str,
                        "deadline": str,
                        "days_until_deadline": int,
                        "status": str,
                        "priority_level": str,
                        "recommended_action": str
                    }],
                    "quality_overview": {
                        "average_quality_score": float,
                        "strongest_essays": List[str],
                        "essays_needing_attention": List[str],
                        "overall_portfolio_strength": str
                    },
                    "gaps_and_needs": {
                        "missing_essay_types": List[str],
                        "schools_without_all_essays": List[str],
                        "estimated_hours_remaining": int
                    },
                    "strategic_recommendations": List[str]
                }
            }
        """
        try:
            essays = context.get("essays", [])
            application_strategy = context.get("application_strategy", {})

            # Generate portfolio summary
            portfolio_summary = self._generate_portfolio_summary(essays)

            # Identify reuse opportunities
            essay_reuse_opportunities = self._identify_reuse_opportunities(essays)

            # Analyze thematic consistency
            thematic_consistency = self._analyze_thematic_consistency(
                essays, application_strategy
            )

            # Prioritize by deadline
            deadline_priorities = self._prioritize_by_deadline(essays)

            # Quality overview
            quality_overview = self._analyze_quality_overview(essays)

            # Identify gaps and needs
            gaps_and_needs = self._identify_gaps_and_needs(essays, application_strategy)

            # Strategic recommendations
            strategic_recommendations = self._generate_strategic_recommendations(
                portfolio_summary, thematic_consistency, deadline_priorities, gaps_and_needs
            )

            result = {
                "triggered": True,
                "data": {
                    "portfolio_summary": portfolio_summary,
                    "essay_reuse_opportunities": essay_reuse_opportunities,
                    "thematic_consistency": thematic_consistency,
                    "deadline_priorities": deadline_priorities,
                    "quality_overview": quality_overview,
                    "gaps_and_needs": gaps_and_needs,
                    "strategic_recommendations": strategic_recommendations
                }
            }

            intelligence_logger.info(
                f"TYPE-039 Essay Portfolio Management completed: "
                f"{len(essays)} essays, {portfolio_summary['completion_percentage']:.1f}% complete"
            )

            return result

        except Exception as e:
            intelligence_logger.error(f"TYPE-039 execution failed: {str(e)}")
            return {"triggered": False, "data": {}, "error": str(e)}

    def _generate_portfolio_summary(self, essays: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate summary of essay portfolio"""

        total_essays = len(essays)

        # Count by status
        essays_by_status = {}
        for essay in essays:
            status = essay.get("status", "draft")
            essays_by_status[status] = essays_by_status.get(status, 0) + 1

        # Count by type
        essays_by_type = {}
        for essay in essays:
            essay_type = essay.get("prompt_type", "general")
            essays_by_type[essay_type] = essays_by_type.get(essay_type, 0) + 1

        # Total word count
        total_word_count = sum(essay.get("word_count", 0) for essay in essays)

        # Completion percentage
        completed_count = essays_by_status.get("final", 0) + essays_by_status.get("submitted", 0)
        completion_percentage = (completed_count / total_essays * 100) if total_essays > 0 else 0

        return {
            "total_essays": total_essays,
            "essays_by_status": essays_by_status,
            "essays_by_type": essays_by_type,
            "total_word_count": total_word_count,
            "completion_percentage": round(completion_percentage, 1)
        }

    def _identify_reuse_opportunities(self, essays: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Identify opportunities to reuse/adapt essays"""

        opportunities = []

        # Group essays by prompt type
        essays_by_type = {}
        for essay in essays:
            prompt_type = essay.get("prompt_type", "general")
            if prompt_type not in essays_by_type:
                essays_by_type[prompt_type] = []
            essays_by_type[prompt_type].append(essay)

        # Look for reuse opportunities
        for prompt_type, essays_of_type in essays_by_type.items():
            if len(essays_of_type) > 1:
                # Find the highest quality essay of this type
                base_essay = max(essays_of_type, key=lambda e: e.get("quality_score", 0.70))

                reuse_for = []
                for other_essay in essays_of_type:
                    if other_essay["essay_id"] != base_essay["essay_id"]:
                        # Same prompt type - can potentially reuse
                        if other_essay.get("status") in ["draft", "revision"]:
                            reuse_for.append({
                                "school": other_essay.get("school", "Unknown"),
                                "prompt_type": other_essay.get("prompt_type", ""),
                                "adaptation_needed": "Minor - adjust school-specific references",
                                "time_savings": "2-3 hours"
                            })

                if reuse_for:
                    opportunities.append({
                        "base_essay_id": base_essay.get("essay_id", ""),
                        "base_essay_title": base_essay.get("title", ""),
                        "can_reuse_for": reuse_for
                    })

        # Look for similar topics that could be adapted
        personal_statement_essays = [e for e in essays if e.get("prompt_type") == "personal_statement"]
        if len(personal_statement_essays) > 1:
            # Personal statements often overlap - identify strongest
            strongest_ps = max(personal_statement_essays, key=lambda e: e.get("quality_score", 0.70))

            can_adapt = []
            for other_ps in personal_statement_essays:
                if other_ps["essay_id"] != strongest_ps["essay_id"] and other_ps.get("status") != "submitted":
                    can_adapt.append({
                        "school": other_ps.get("school", "Unknown"),
                        "prompt_type": "personal_statement",
                        "adaptation_needed": "Moderate - may need to adjust angle or examples",
                        "time_savings": "3-4 hours"
                    })

            if can_adapt and not any(opp["base_essay_id"] == strongest_ps.get("essay_id") for opp in opportunities):
                opportunities.append({
                    "base_essay_id": strongest_ps.get("essay_id", ""),
                    "base_essay_title": strongest_ps.get("title", ""),
                    "can_reuse_for": can_adapt
                })

        return opportunities[:5]  # Top 5 opportunities

    def _analyze_thematic_consistency(
        self,
        essays: List[Dict[str, Any]],
        application_strategy: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze thematic consistency across portfolio"""

        # Extract themes from essay topics
        themes_covered = []
        theme_distribution = {}

        for essay in essays:
            topic = essay.get("topic", "").lower()

            # Identify common themes
            if any(word in topic for word in ["challenge", "obstacle", "difficulty"]):
                theme = "overcoming_challenges"
            elif any(word in topic for word in ["leadership", "lead", "organize"]):
                theme = "leadership"
            elif any(word in topic for word in ["research", "science", "experiment"]):
                theme = "academic_passion"
            elif any(word in topic for word in ["community", "service", "volunteer"]):
                theme = "community_service"
            elif any(word in topic for word in ["identity", "background", "culture"]):
                theme = "identity"
            elif any(word in topic for word in ["creative", "art", "music", "write"]):
                theme = "creativity"
            else:
                theme = "personal_growth"

            if theme not in themes_covered:
                themes_covered.append(theme)

            theme_distribution[theme] = theme_distribution.get(theme, 0) + 1

        # Calculate coherence
        if len(essays) == 0:
            overall_coherence = 0.0
        elif len(themes_covered) <= 3:
            overall_coherence = 0.90  # Focused theme
        elif len(themes_covered) <= 5:
            overall_coherence = 0.75  # Good variety
        else:
            overall_coherence = 0.60  # May be too scattered

        # Identify gaps
        gaps = []
        application_theme = application_strategy.get("application_theme", "").lower()

        if application_theme and application_theme not in str(themes_covered).lower():
            gaps.append(f"Application theme '{application_theme}' not clearly represented in essays")

        common_themes = ["leadership", "academic_passion", "community_service"]
        for theme in common_themes:
            if theme not in themes_covered:
                gaps.append(f"Consider adding essay about {theme.replace('_', ' ')}")

        # Recommendations
        recommendations = []

        if overall_coherence < 0.70:
            recommendations.append("Essays cover too many different themes - consider focusing narrative")

        if len(theme_distribution.values()) > 0 and max(theme_distribution.values()) > len(essays) * 0.5:
            recommendations.append("Multiple essays on same theme - ensure each shows different angle")

        if not gaps:
            recommendations.append("Essay themes show good balance and coherence")

        return {
            "overall_coherence": round(overall_coherence, 2),
            "themes_covered": themes_covered,
            "theme_distribution": theme_distribution,
            "gaps": gaps,
            "recommendations": recommendations
        }

    def _prioritize_by_deadline(self, essays: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Prioritize essays by deadline and status"""

        priorities = []

        for essay in essays:
            # Skip submitted essays
            if essay.get("status") == "submitted":
                continue

            essay_id = essay.get("essay_id", "")
            title = essay.get("title", "Untitled")
            school = essay.get("school", "Unknown")
            deadline = essay.get("deadline", "No deadline set")
            status = essay.get("status", "draft")

            # Simple deadline calculation (would use real dates in production)
            days_until_deadline = 30  # Default

            # Determine priority level
            if days_until_deadline <= 7 and status != "final":
                priority_level = "urgent"
                recommended_action = "IMMEDIATE: Complete within 1-2 days"
            elif days_until_deadline <= 14 and status == "draft":
                priority_level = "high"
                recommended_action = "HIGH PRIORITY: Move to revision within 3-5 days"
            elif days_until_deadline <= 30:
                priority_level = "medium"
                recommended_action = "Work on within next 1-2 weeks"
            else:
                priority_level = "low"
                recommended_action = "Can schedule for later"

            priorities.append({
                "essay_id": essay_id,
                "essay_title": title,
                "school": school,
                "deadline": deadline,
                "days_until_deadline": days_until_deadline,
                "status": status,
                "priority_level": priority_level,
                "recommended_action": recommended_action
            })

        # Sort by priority level then days
        priority_order = {"urgent": 0, "high": 1, "medium": 2, "low": 3}
        priorities.sort(key=lambda x: (priority_order[x["priority_level"]], x["days_until_deadline"]))

        return priorities

    def _analyze_quality_overview(self, essays: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze overall quality of essay portfolio"""

        # Calculate average quality
        quality_scores = [essay.get("quality_score", 0.70) for essay in essays if essay.get("quality_score")]

        if quality_scores:
            average_quality_score = sum(quality_scores) / len(quality_scores)
        else:
            average_quality_score = 0.70  # Default

        # Identify strongest essays
        strongest_essays = []
        for essay in essays:
            if essay.get("quality_score", 0) >= 0.85:
                strongest_essays.append(f"{essay.get('title', 'Untitled')} ({essay.get('school', 'Unknown')})")

        # Identify essays needing attention
        essays_needing_attention = []
        for essay in essays:
            if essay.get("quality_score", 1.0) < 0.70 and essay.get("status") != "submitted":
                essays_needing_attention.append(f"{essay.get('title', 'Untitled')} ({essay.get('school', 'Unknown')})")

        # Overall portfolio strength
        if average_quality_score >= 0.85:
            overall_strength = "excellent"
        elif average_quality_score >= 0.75:
            overall_strength = "strong"
        elif average_quality_score >= 0.65:
            overall_strength = "good"
        else:
            overall_strength = "needs_improvement"

        return {
            "average_quality_score": round(average_quality_score, 2),
            "strongest_essays": strongest_essays[:5],
            "essays_needing_attention": essays_needing_attention,
            "overall_portfolio_strength": overall_strength
        }

    def _identify_gaps_and_needs(
        self,
        essays: List[Dict[str, Any]],
        application_strategy: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Identify gaps and remaining needs"""

        # Common essay types needed
        common_types = ["personal_statement", "why_school", "why_major", "extracurricular", "diversity"]

        # Find missing types
        existing_types = set(essay.get("prompt_type", "") for essay in essays)
        missing_essay_types = [t for t in common_types if t not in existing_types]

        # Schools without all essays
        schools_applying = application_strategy.get("schools_applying", [])
        schools_without_all_essays = []

        for school in schools_applying:
            school_essays = [e for e in essays if e.get("school") == school]
            if len(school_essays) < 3:  # Assuming minimum 3 essays per school
                schools_without_all_essays.append(school)

        # Estimate hours remaining
        draft_count = sum(1 for e in essays if e.get("status") == "draft")
        revision_count = sum(1 for e in essays if e.get("status") == "revision")

        estimated_hours = (draft_count * 8) + (revision_count * 3)

        return {
            "missing_essay_types": missing_essay_types,
            "schools_without_all_essays": schools_without_all_essays,
            "estimated_hours_remaining": estimated_hours
        }

    def _generate_strategic_recommendations(
        self,
        portfolio_summary: Dict[str, Any],
        thematic_consistency: Dict[str, Any],
        deadline_priorities: List[Dict[str, Any]],
        gaps_and_needs: Dict[str, Any]
    ) -> List[str]:
        """Generate strategic recommendations for portfolio"""

        recommendations = []

        # Completion percentage
        completion = portfolio_summary["completion_percentage"]
        if completion < 50:
            recommendations.append(f"Portfolio is {completion:.0f}% complete - prioritize completing drafts")
        elif completion < 75:
            recommendations.append(f"Portfolio is {completion:.0f}% complete - focus on revision and polish")
        else:
            recommendations.append(f"Portfolio is {completion:.0f}% complete - final polish phase")

        # Urgent deadlines
        urgent_essays = [p for p in deadline_priorities if p["priority_level"] == "urgent"]
        if urgent_essays:
            recommendations.append(f"URGENT: {len(urgent_essays)} essays need immediate attention")

        # Theme coherence
        if thematic_consistency["overall_coherence"] < 0.70:
            recommendations.append("Review essay themes for better coherence across applications")

        # Reuse opportunities
        recommendations.append("Consider reuse opportunities to save time on similar prompts")

        # Gaps
        if gaps_and_needs["missing_essay_types"]:
            recommendations.append(
                f"Missing essay types: {', '.join(gaps_and_needs['missing_essay_types'][:3])}"
            )

        # Time estimation
        hours = gaps_and_needs["estimated_hours_remaining"]
        if hours > 40:
            recommendations.append(f"Estimated {hours} hours remaining - allocate 10-15 hours per week")
        elif hours > 0:
            recommendations.append(f"Estimated {hours} hours remaining - final push needed")

        return recommendations
