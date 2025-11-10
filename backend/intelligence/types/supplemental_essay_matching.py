"""TYPE-043: Supplemental Essay Matching

Matches existing essays to new prompts for reuse optimization.
"""

import logging
from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType

intelligence_logger = logging.getLogger('intelligence')


class SupplementalEssayMatching(BaseIntelligenceType):
    """Supplemental Essay Matching Intelligence"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-043",
            name="Supplemental Essay Matching",
            description="Matches existing essays to new prompts"
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute supplemental essay matching

        Args:
            context: {
                "existing_essays": List[Dict],
                "new_prompts": List[Dict],
                "student_id": str
            }

        Returns:
            {
                "triggered": bool,
                "data": {
                    "matching_overview": Dict,
                    "essay_matches": List[Dict],
                    "reuse_recommendations": List[Dict],
                    "new_essays_needed": List[Dict],
                    "time_savings_estimate": Dict
                }
            }
        """
        try:
            existing_essays = context.get("existing_essays", [])
            new_prompts = context.get("new_prompts", [])

            # Create matching overview
            matching_overview = self._create_matching_overview(existing_essays, new_prompts)

            # Match essays to prompts
            essay_matches = self._match_essays_to_prompts(existing_essays, new_prompts)

            # Generate reuse recommendations
            reuse_recommendations = self._generate_reuse_recommendations(essay_matches)

            # Identify new essays needed
            new_essays_needed = self._identify_new_essays_needed(new_prompts, essay_matches)

            # Estimate time savings
            time_savings_estimate = self._estimate_time_savings(reuse_recommendations, new_essays_needed)

            result = {
                "triggered": True,
                "data": {
                    "matching_overview": matching_overview,
                    "essay_matches": essay_matches,
                    "reuse_recommendations": reuse_recommendations,
                    "new_essays_needed": new_essays_needed,
                    "time_savings_estimate": time_savings_estimate
                }
            }

            intelligence_logger.info(
                f"TYPE-043 Supplemental Essay Matching completed: {len(essay_matches)} matches found"
            )

            return result

        except Exception as e:
            intelligence_logger.error(f"TYPE-043 execution failed: {str(e)}")
            return {"triggered": False, "data": {}, "error": str(e)}

    def _create_matching_overview(self, existing_essays: List[Dict], new_prompts: List[Dict]) -> Dict:
        """Create matching overview"""
        return {
            "total_existing_essays": len(existing_essays),
            "total_new_prompts": len(new_prompts),
            "essays_by_category": self._count_by_category(existing_essays),
            "prompts_by_category": self._count_by_category(new_prompts),
            "matching_potential": self._assess_matching_potential(existing_essays, new_prompts)
        }

    def _count_by_category(self, items: List[Dict]) -> Dict:
        """Count items by category"""
        counts = {}
        for item in items:
            category = item.get("category", "general")
            counts[category] = counts.get(category, 0) + 1
        return counts

    def _assess_matching_potential(self, existing_essays: List[Dict], new_prompts: List[Dict]) -> str:
        """Assess matching potential"""
        if not existing_essays or not new_prompts:
            return "none"

        potential_matches = 0
        for prompt in new_prompts:
            for essay in existing_essays:
                if self._calculate_match_score(essay, prompt) > 0.5:
                    potential_matches += 1
                    break

        match_rate = potential_matches / len(new_prompts) if new_prompts else 0

        if match_rate >= 0.7:
            return "excellent"
        elif match_rate >= 0.5:
            return "good"
        elif match_rate >= 0.3:
            return "moderate"
        else:
            return "limited"

    def _match_essays_to_prompts(self, existing_essays: List[Dict], new_prompts: List[Dict]) -> List[Dict]:
        """Match existing essays to new prompts"""
        matches = []

        for prompt in new_prompts:
            prompt_matches = []

            for essay in existing_essays:
                match_score = self._calculate_match_score(essay, prompt)

                if match_score > 0.3:  # Minimum threshold for consideration
                    prompt_matches.append({
                        "essay_id": essay.get("essay_id", ""),
                        "essay_title": essay.get("title", ""),
                        "essay_category": essay.get("category", ""),
                        "essay_word_count": essay.get("word_count", 0),
                        "match_score": match_score,
                        "match_quality": self._determine_match_quality(match_score),
                        "adaptation_needed": self._assess_adaptation_needed(essay, prompt, match_score)
                    })

            # Sort by match score
            prompt_matches.sort(key=lambda x: x["match_score"], reverse=True)

            matches.append({
                "prompt_id": prompt.get("prompt_id", ""),
                "school_name": prompt.get("school_name", ""),
                "prompt_text": prompt.get("prompt_text", ""),
                "prompt_category": prompt.get("category", ""),
                "word_limit": prompt.get("word_limit", 0),
                "matched_essays": prompt_matches[:3],  # Top 3 matches
                "best_match_score": prompt_matches[0]["match_score"] if prompt_matches else 0
            })

        return matches

    def _calculate_match_score(self, essay: Dict, prompt: Dict) -> float:
        """Calculate match score between essay and prompt"""
        score = 0.0

        # Category match (40% weight)
        essay_category = essay.get("category", "").lower()
        prompt_category = prompt.get("category", "").lower()

        if essay_category == prompt_category:
            score += 0.40
        elif self._categories_similar(essay_category, prompt_category):
            score += 0.20

        # Word count compatibility (30% weight)
        essay_words = essay.get("word_count", 0)
        prompt_limit = prompt.get("word_limit", 0)

        if prompt_limit > 0:
            word_ratio = min(essay_words / prompt_limit, prompt_limit / essay_words) if essay_words > 0 else 0
            if word_ratio >= 0.8:
                score += 0.30
            elif word_ratio >= 0.6:
                score += 0.20
            elif word_ratio >= 0.4:
                score += 0.10

        # Quality score (30% weight)
        essay_quality = essay.get("quality_score", 0)
        if essay_quality >= 8:
            score += 0.30
        elif essay_quality >= 6:
            score += 0.20
        elif essay_quality >= 4:
            score += 0.10

        return min(1.0, score)

    def _categories_similar(self, cat1: str, cat2: str) -> bool:
        """Check if categories are similar"""
        similar_groups = [
            {"extracurricular", "activities", "leadership"},
            {"community", "service", "volunteer"},
            {"academic", "intellectual", "research"},
            {"personal", "background", "identity"},
            {"why_school", "why_major", "fit"}
        ]

        for group in similar_groups:
            if cat1 in group and cat2 in group:
                return True

        return False

    def _determine_match_quality(self, score: float) -> str:
        """Determine match quality level"""
        if score >= 0.80:
            return "excellent"
        elif score >= 0.65:
            return "good"
        elif score >= 0.50:
            return "fair"
        else:
            return "poor"

    def _assess_adaptation_needed(self, essay: Dict, prompt: Dict, match_score: float) -> str:
        """Assess level of adaptation needed"""
        if match_score >= 0.85:
            return "minimal"
        elif match_score >= 0.70:
            return "light"
        elif match_score >= 0.55:
            return "moderate"
        else:
            return "substantial"

    def _generate_reuse_recommendations(self, essay_matches: List[Dict]) -> List[Dict]:
        """Generate reuse recommendations"""
        recommendations = []

        for match in essay_matches:
            if not match.get("matched_essays"):
                continue

            best_match = match["matched_essays"][0]
            match_score = best_match["match_score"]

            recommendation_type = self._determine_recommendation_type(match_score)

            recommendations.append({
                "prompt_id": match.get("prompt_id", ""),
                "school_name": match.get("school_name", ""),
                "recommendation_type": recommendation_type,
                "recommended_essay_id": best_match["essay_id"],
                "recommended_essay_title": best_match["essay_title"],
                "match_score": match_score,
                "estimated_hours_to_adapt": self._estimate_adaptation_hours(recommendation_type),
                "key_changes_needed": self._identify_key_changes(match, best_match),
                "confidence": self._calculate_recommendation_confidence(match_score)
            })

        return recommendations

    def _determine_recommendation_type(self, match_score: float) -> str:
        """Determine recommendation type"""
        if match_score >= 0.85:
            return "direct_reuse"
        elif match_score >= 0.70:
            return "light_adaptation"
        elif match_score >= 0.55:
            return "moderate_adaptation"
        elif match_score >= 0.40:
            return "heavy_adaptation"
        else:
            return "new_essay_recommended"

    def _estimate_adaptation_hours(self, recommendation_type: str) -> float:
        """Estimate hours needed for adaptation"""
        hours_map = {
            "direct_reuse": 0.5,
            "light_adaptation": 2.0,
            "moderate_adaptation": 4.0,
            "heavy_adaptation": 6.0,
            "new_essay_recommended": 8.0
        }
        return hours_map.get(recommendation_type, 8.0)

    def _identify_key_changes(self, match: Dict, best_match: Dict) -> List[str]:
        """Identify key changes needed"""
        changes = []

        # Word count adjustment
        essay_words = best_match.get("essay_word_count", 0)
        prompt_limit = match.get("word_limit", 0)

        if essay_words > prompt_limit * 1.1:
            changes.append("Reduce word count")
        elif essay_words < prompt_limit * 0.8:
            changes.append("Expand content")

        # Category-specific changes
        if match.get("prompt_category") != best_match.get("essay_category"):
            changes.append("Adjust focus to match prompt category")

        # School-specific customization
        if match.get("school_name"):
            changes.append(f"Customize for {match.get('school_name')}")

        return changes if changes else ["Minor refinements only"]

    def _calculate_recommendation_confidence(self, match_score: float) -> str:
        """Calculate confidence in recommendation"""
        if match_score >= 0.80:
            return "high"
        elif match_score >= 0.60:
            return "medium"
        else:
            return "low"

    def _identify_new_essays_needed(self, new_prompts: List[Dict], essay_matches: List[Dict]) -> List[Dict]:
        """Identify prompts that need new essays"""
        new_essays = []

        for i, prompt in enumerate(new_prompts):
            match = essay_matches[i] if i < len(essay_matches) else {}
            best_match_score = match.get("best_match_score", 0)

            if best_match_score < 0.40:  # Threshold for new essay
                new_essays.append({
                    "prompt_id": prompt.get("prompt_id", ""),
                    "school_name": prompt.get("school_name", ""),
                    "prompt_text": prompt.get("prompt_text", ""),
                    "category": prompt.get("category", ""),
                    "word_limit": prompt.get("word_limit", 0),
                    "estimated_hours": 8.0,
                    "priority": self._calculate_new_essay_priority(prompt),
                    "reason": "No suitable existing essay found for adaptation"
                })

        return new_essays

    def _calculate_new_essay_priority(self, prompt: Dict) -> str:
        """Calculate priority for new essay"""
        # Could be enhanced with deadline information
        return "high"

    def _estimate_time_savings(self, reuse_recommendations: List[Dict], new_essays_needed: List[Dict]) -> Dict:
        """Estimate time savings from essay reuse"""
        total_prompts = len(reuse_recommendations) + len(new_essays_needed)

        reuse_hours = sum(rec.get("estimated_hours_to_adapt", 0) for rec in reuse_recommendations)
        new_essay_hours = sum(essay.get("estimated_hours", 0) for essay in new_essays_needed)
        total_hours = reuse_hours + new_essay_hours

        # If all were new essays
        baseline_hours = total_prompts * 8.0
        hours_saved = baseline_hours - total_hours

        return {
            "total_prompts": total_prompts,
            "essays_being_reused": len(reuse_recommendations),
            "new_essays_needed": len(new_essays_needed),
            "total_estimated_hours": total_hours,
            "baseline_hours_if_all_new": baseline_hours,
            "hours_saved": hours_saved,
            "time_savings_percentage": (hours_saved / baseline_hours * 100) if baseline_hours > 0 else 0
        }
