"""TYPE-013: EC Discovery

Discovers EC opportunities aligned with student profile and goals.
"""

from typing import Any, Dict, List
from backend.intelligence.types.base import BaseIntelligenceType
import logging

intelligence_logger = logging.getLogger('intelligence')


class ECDiscovery(BaseIntelligenceType):
    """EC Discovery - finds EC opportunities aligned with student profile"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-013",
            name="EC Discovery",
            description="Discovers EC opportunities aligned with student profile"
        )

        # EC categories
        self.ec_categories = [
            "academic_clubs",
            "leadership",
            "community_service",
            "athletics",
            "arts_performance",
            "research",
            "entrepreneurship",
            "advocacy",
            "stem_competitions",
            "creative_writing"
        ]

        # Recommendation scoring factors
        self.scoring_factors = {
            "interest_alignment": 0.25,
            "strategic_value": 0.20,
            "time_feasibility": 0.15,
            "gap_coverage": 0.20,
            "growth_potential": 0.10,
            "uniqueness": 0.10
        }

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Discover EC opportunities"""
        student_profile = context.get("student_profile", {})
        current_ecs = context.get("current_ecs", [])
        gap_analysis = context.get("gap_analysis", {})
        time_available = context.get("time_available_hours", 10)
        discovery_strategy = context.get("strategy", "all")

        intelligence_logger.info(f"EC Discovery - Strategy: {discovery_strategy}")

        # Analyze current EC portfolio
        portfolio_analysis = self._analyze_current_portfolio(current_ecs)

        # Identify gaps
        identified_gaps = self._identify_gaps(
            portfolio_analysis,
            gap_analysis
        )

        # Generate opportunity recommendations
        opportunities = self._generate_opportunities(
            student_profile,
            identified_gaps,
            time_available,
            discovery_strategy
        )

        # Score and rank opportunities
        scored_opportunities = self._score_opportunities(
            opportunities,
            student_profile,
            identified_gaps,
            time_available
        )

        # Filter by strategy
        filtered_opportunities = self._filter_by_strategy(
            scored_opportunities,
            discovery_strategy
        )

        # Categorize opportunities
        categorized = self._categorize_opportunities(filtered_opportunities)

        # Identify quick wins
        quick_wins = self._identify_quick_wins(filtered_opportunities, time_available)

        # Identify reach opportunities
        reach_opportunities = self._identify_reach_opportunities(filtered_opportunities)

        return {
            "triggered": True,
            "data": {
                "portfolio_analysis": portfolio_analysis,
                "identified_gaps": identified_gaps,
                "total_opportunities": len(filtered_opportunities),
                "opportunities": filtered_opportunities[:20],  # Top 20
                "categorized_opportunities": categorized,
                "quick_wins": quick_wins,
                "reach_opportunities": reach_opportunities,
                "discovery_strategy": discovery_strategy
            }
        }

    def _analyze_current_portfolio(self, current_ecs: List[Dict]) -> Dict:
        """Analyze student's current EC portfolio"""
        if not current_ecs:
            return {
                "total_ecs": 0,
                "categories_represented": [],
                "has_leadership": False,
                "avg_time_commitment": 0,
                "portfolio_strength": "weak"
            }

        # Count categories
        categories = set()
        total_time = 0
        has_leadership = False

        for ec in current_ecs:
            if ec.get("category"):
                categories.add(ec["category"])
            total_time += ec.get("time_commitment_hours", 0)
            if ec.get("leadership_role", False):
                has_leadership = True

        avg_time = total_time / len(current_ecs) if current_ecs else 0

        # Assess strength
        strength = "weak"
        if len(current_ecs) >= 5 and has_leadership and len(categories) >= 3:
            strength = "strong"
        elif len(current_ecs) >= 3 and len(categories) >= 2:
            strength = "moderate"

        return {
            "total_ecs": len(current_ecs),
            "categories_represented": list(categories),
            "has_leadership": has_leadership,
            "avg_time_commitment": round(avg_time, 1),
            "portfolio_strength": strength
        }

    def _identify_gaps(
        self,
        portfolio_analysis: Dict,
        gap_analysis: Dict
    ) -> List[Dict]:
        """Identify gaps in EC portfolio"""
        gaps = []

        # Category gaps
        current_categories = set(portfolio_analysis["categories_represented"])
        for category in self.ec_categories:
            if category not in current_categories:
                gaps.append({
                    "type": "category_gap",
                    "category": category,
                    "priority": "medium",
                    "rationale": f"No activities in {category}"
                })

        # Leadership gap
        if not portfolio_analysis["has_leadership"]:
            gaps.append({
                "type": "leadership_gap",
                "category": "leadership",
                "priority": "high",
                "rationale": "No leadership positions identified"
            })

        # From gap analysis
        for gap_type, gap_data in gap_analysis.items():
            if isinstance(gap_data, dict) and gap_data.get("severity") == "high":
                gaps.append({
                    "type": gap_type,
                    "category": gap_data.get("category", "general"),
                    "priority": "high",
                    "rationale": gap_data.get("description", "High-priority gap")
                })

        return gaps

    def _generate_opportunities(
        self,
        student_profile: Dict,
        gaps: List[Dict],
        time_available: int,
        strategy: str
    ) -> List[Dict]:
        """Generate EC opportunity recommendations"""
        opportunities = []

        # Get student interests
        interests = student_profile.get("interests", [])
        academic_focus = student_profile.get("academic_interests", [])

        # Generate opportunities for each gap
        for gap in gaps:
            category = gap["category"]

            # Generate 2-3 opportunities per gap
            if category == "leadership":
                opportunities.extend([
                    {
                        "name": "Student Government",
                        "category": "leadership",
                        "description": "Run for class officer or student council",
                        "time_commitment_hours": 5,
                        "addresses_gaps": ["leadership_gap"],
                        "difficulty": "medium"
                    },
                    {
                        "name": "Club President/Founder",
                        "category": "leadership",
                        "description": "Lead or found a student organization",
                        "time_commitment_hours": 6,
                        "addresses_gaps": ["leadership_gap"],
                        "difficulty": "medium"
                    }
                ])
            elif category == "community_service":
                opportunities.extend([
                    {
                        "name": "Local Nonprofit Volunteering",
                        "category": "community_service",
                        "description": "Regular volunteering at community organization",
                        "time_commitment_hours": 4,
                        "addresses_gaps": ["category_gap"],
                        "difficulty": "low"
                    },
                    {
                        "name": "Service Project Leadership",
                        "category": "community_service",
                        "description": "Organize and lead a service initiative",
                        "time_commitment_hours": 8,
                        "addresses_gaps": ["category_gap", "leadership_gap"],
                        "difficulty": "high"
                    }
                ])
            elif category == "research":
                opportunities.extend([
                    {
                        "name": "University Research Program",
                        "category": "research",
                        "description": "Summer or academic year research with professor",
                        "time_commitment_hours": 10,
                        "addresses_gaps": ["category_gap"],
                        "difficulty": "high"
                    },
                    {
                        "name": "Independent Research Project",
                        "category": "research",
                        "description": "Conduct independent research with mentor",
                        "time_commitment_hours": 8,
                        "addresses_gaps": ["category_gap"],
                        "difficulty": "medium"
                    }
                ])
            elif category == "stem_competitions":
                opportunities.extend([
                    {
                        "name": "Science Olympiad",
                        "category": "stem_competitions",
                        "description": "Compete in regional/national science competitions",
                        "time_commitment_hours": 6,
                        "addresses_gaps": ["category_gap"],
                        "difficulty": "medium"
                    }
                ])
            else:
                # Generic opportunity for other categories
                opportunities.append({
                    "name": f"{category.replace('_', ' ').title()} Activity",
                    "category": category,
                    "description": f"Participate in {category} activities",
                    "time_commitment_hours": 5,
                    "addresses_gaps": ["category_gap"],
                    "difficulty": "medium"
                })

        # Add interest-aligned opportunities
        for interest in interests[:3]:  # Top 3 interests
            opportunities.append({
                "name": f"{interest}-Related Club",
                "category": "academic_clubs",
                "description": f"Join or start club focused on {interest}",
                "time_commitment_hours": 4,
                "addresses_gaps": [],
                "difficulty": "low",
                "interest_alignment": interest
            })

        return opportunities

    def _score_opportunities(
        self,
        opportunities: List[Dict],
        student_profile: Dict,
        gaps: List[Dict],
        time_available: int
    ) -> List[Dict]:
        """Score opportunities using 6-factor framework"""
        interests = student_profile.get("interests", [])
        high_priority_gaps = [g for g in gaps if g.get("priority") == "high"]

        scored = []
        for opp in opportunities:
            # Interest alignment (0.25 weight)
            interest_score = 0.5  # Default
            if opp.get("interest_alignment") in interests:
                interest_score = 1.0
            elif any(interest.lower() in opp["name"].lower() for interest in interests):
                interest_score = 0.8

            # Strategic value (0.20 weight)
            strategic_score = 0.5
            if opp.get("category") == "leadership":
                strategic_score = 0.9
            if any(gap["type"] in opp.get("addresses_gaps", []) for gap in high_priority_gaps):
                strategic_score = min(1.0, strategic_score + 0.3)

            # Time feasibility (0.15 weight)
            time_required = opp.get("time_commitment_hours", 5)
            time_score = 1.0 if time_required <= time_available else max(0.3, time_available / time_required)

            # Gap coverage (0.20 weight)
            gap_score = len(opp.get("addresses_gaps", [])) * 0.3
            gap_score = min(1.0, gap_score)

            # Growth potential (0.10 weight)
            growth_score = {
                "low": 0.5,
                "medium": 0.7,
                "high": 0.9
            }.get(opp.get("difficulty", "medium"), 0.7)

            # Uniqueness (0.10 weight)
            uniqueness_score = 0.7  # Default
            if opp.get("category") in ["research", "entrepreneurship", "advocacy"]:
                uniqueness_score = 0.9

            # Calculate overall score
            overall_score = (
                interest_score * self.scoring_factors["interest_alignment"] +
                strategic_score * self.scoring_factors["strategic_value"] +
                time_score * self.scoring_factors["time_feasibility"] +
                gap_score * self.scoring_factors["gap_coverage"] +
                growth_score * self.scoring_factors["growth_potential"] +
                uniqueness_score * self.scoring_factors["uniqueness"]
            )

            scored_opp = {
                **opp,
                "recommendation_score": round(overall_score, 2),
                "score_breakdown": {
                    "interest_alignment": round(interest_score, 2),
                    "strategic_value": round(strategic_score, 2),
                    "time_feasibility": round(time_score, 2),
                    "gap_coverage": round(gap_score, 2),
                    "growth_potential": round(growth_score, 2),
                    "uniqueness": round(uniqueness_score, 2)
                }
            }
            scored.append(scored_opp)

        # Sort by score
        scored.sort(key=lambda x: x["recommendation_score"], reverse=True)
        return scored

    def _filter_by_strategy(
        self,
        opportunities: List[Dict],
        strategy: str
    ) -> List[Dict]:
        """Filter opportunities by discovery strategy"""
        if strategy == "all":
            return opportunities

        elif strategy == "gap_filling":
            # Only opportunities that address gaps
            return [opp for opp in opportunities if opp.get("addresses_gaps")]

        elif strategy == "leadership":
            # Focus on leadership opportunities
            return [opp for opp in opportunities if opp.get("category") == "leadership"]

        elif strategy == "unique":
            # Focus on unique/distinctive opportunities
            unique_categories = ["research", "entrepreneurship", "advocacy"]
            return [opp for opp in opportunities if opp.get("category") in unique_categories]

        return opportunities

    def _categorize_opportunities(self, opportunities: List[Dict]) -> Dict:
        """Group opportunities by category"""
        categorized = {}
        for opp in opportunities:
            category = opp.get("category", "other")
            if category not in categorized:
                categorized[category] = []
            categorized[category].append(opp)
        return categorized

    def _identify_quick_wins(
        self,
        opportunities: List[Dict],
        time_available: int
    ) -> List[Dict]:
        """Identify quick win opportunities"""
        quick_wins = [
            opp for opp in opportunities
            if opp.get("time_commitment_hours", 10) <= time_available
            and opp.get("difficulty") == "low"
            and opp.get("recommendation_score", 0) >= 0.6
        ]
        return quick_wins[:5]  # Top 5

    def _identify_reach_opportunities(self, opportunities: List[Dict]) -> List[Dict]:
        """Identify high-impact reach opportunities"""
        reach = [
            opp for opp in opportunities
            if opp.get("difficulty") == "high"
            and opp.get("recommendation_score", 0) >= 0.7
        ]
        return reach[:5]  # Top 5
