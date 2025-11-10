"""TYPE-017: Award Opportunity Detection

Identifies relevant award opportunities for students based on profile matching.

Award Database Categories:
1. Academic Excellence: Math, science, writing, language, overall achievement
2. Subject-Specific: STEM, humanities, arts, social sciences
3. Extracurricular: Leadership, service, athletics, arts performance
4. Identity-Based: Gender, ethnicity, first-gen, geographic, socioeconomic
5. Project-Based: Research, entrepreneurship, creative work, innovation
6. Essay Competitions: Writing contests, scholarship essays
7. Competitions: Math contests, science fairs, debate, robotics

Matching Criteria:
- Interests/Spike: Student's primary academic/EC interests
- Achievements: Existing accomplishments that qualify
- Demographics: Gender, ethnicity, location, first-gen status
- Grade Level: Eligibility windows (9th-12th grade)
- GPA/Test Scores: Minimum requirements
- Skills: Required competencies (writing, math, coding, etc.)

Scoring Factors:
- Fit Score: How well student matches opportunity (0.0-1.0)
- Prestige Score: Award recognition level (0.0-1.0)
- Win Probability: Realistic chance of winning (0.0-1.0)
- Strategic Value: Impact on college admissions (0.0-1.0)
- Time Investment: Hours required to apply (lower = better)

Output Recommendations:
- Tier 1 (Reach): High prestige, lower probability (10-30%)
- Tier 2 (Target): Good prestige, moderate probability (30-60%)
- Tier 3 (Safety): Moderate prestige, high probability (60%+)
"""

from typing import Dict, Any, List, Tuple
from backend.intelligence.types.base import BaseIntelligenceType
import time
from backend.utils.logger import intelligence_logger
from datetime import datetime, timedelta

class AwardOpportunityDetection(BaseIntelligenceType):
    """TYPE-017: Award Opportunity Detection"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-017",
            name="Award Opportunity Detection",
            description="Identifies relevant award opportunities for students"
        )

        # Award database (in production, this would be external database)
        self.award_database = self._initialize_award_database()

        # Scoring weights
        self.scoring_weights = {
            "fit": 0.30,           # How well student matches
            "prestige": 0.25,      # Award recognition level
            "win_probability": 0.20,  # Realistic chance
            "strategic_value": 0.15,  # College admissions impact
            "effort_efficiency": 0.10  # Time investment vs reward
        }

        # Prestige tiers
        self.prestige_tiers = {
            "transformative": 1.0,    # Presidential Scholar, Intel ISEF Grand Prize
            "national": 0.85,         # National Merit, Coca-Cola Scholar
            "regional": 0.65,         # State competitions, regional awards
            "local": 0.45,            # County/school awards
            "participation": 0.25     # Everyone gets something
        }

    def _initialize_award_database(self) -> List[Dict]:
        """Initialize award database (mock data for now)"""

        return [
            # STEM Awards
            {
                "id": "intel-isef",
                "name": "Intel International Science and Engineering Fair",
                "category": "science_research",
                "prestige": "transformative",
                "eligibility": {
                    "grades": [9, 10, 11, 12],
                    "requirements": ["original_research", "regional_fair_winner"]
                },
                "application_requirements": {
                    "research_paper": True,
                    "presentation": True,
                    "abstract": True,
                    "hours_required": 100
                },
                "deadline_month": 5,  # May
                "win_probability_base": 0.15,
                "strategic_value": 1.0,
                "interests": ["science", "research", "biology", "chemistry", "physics", "engineering"],
                "demographics": []  # Open to all
            },
            {
                "id": "regeneron-sts",
                "name": "Regeneron Science Talent Search",
                "category": "science_research",
                "prestige": "transformative",
                "eligibility": {
                    "grades": [12],
                    "requirements": ["original_research", "senior_status"],
                    "gpa_min": 3.5
                },
                "application_requirements": {
                    "research_paper": True,
                    "recommendation_letters": 2,
                    "essays": 3,
                    "hours_required": 80
                },
                "deadline_month": 11,  # November
                "win_probability_base": 0.10,
                "strategic_value": 1.0,
                "interests": ["science", "research", "stem"],
                "demographics": []
            },
            {
                "id": "usa-math-olympiad",
                "name": "USA Mathematical Olympiad",
                "category": "mathematics",
                "prestige": "transformative",
                "eligibility": {
                    "grades": [9, 10, 11, 12],
                    "requirements": ["amc_qualifier"]
                },
                "application_requirements": {
                    "amc_test": True,
                    "hours_required": 200  # Includes prep time
                },
                "deadline_month": 2,  # February
                "win_probability_base": 0.05,
                "strategic_value": 0.95,
                "interests": ["mathematics", "problem_solving", "stem"],
                "demographics": []
            },

            # Writing Awards
            {
                "id": "scholastic-writing",
                "name": "Scholastic Art & Writing Awards",
                "category": "writing",
                "prestige": "national",
                "eligibility": {
                    "grades": [7, 8, 9, 10, 11, 12],
                    "requirements": []
                },
                "application_requirements": {
                    "writing_portfolio": True,
                    "hours_required": 40
                },
                "deadline_month": 12,  # December
                "win_probability_base": 0.30,
                "strategic_value": 0.75,
                "interests": ["writing", "creative_writing", "journalism", "english"],
                "demographics": []
            },

            # Leadership Awards
            {
                "id": "coca-cola-scholar",
                "name": "Coca-Cola Scholars Program",
                "category": "leadership_service",
                "prestige": "national",
                "eligibility": {
                    "grades": [12],
                    "requirements": ["leadership", "community_service"],
                    "gpa_min": 3.0
                },
                "application_requirements": {
                    "essays": 3,
                    "activity_list": True,
                    "recommendation_letters": 1,
                    "hours_required": 30
                },
                "deadline_month": 10,  # October
                "win_probability_base": 0.08,
                "strategic_value": 0.90,
                "interests": ["leadership", "community_service", "extracurriculars"],
                "demographics": []
            },
            {
                "id": "prudential-spirit",
                "name": "Prudential Spirit of Community Awards",
                "category": "community_service",
                "prestige": "national",
                "eligibility": {
                    "grades": [5, 6, 7, 8, 9, 10, 11, 12],
                    "requirements": ["community_service_hours"]
                },
                "application_requirements": {
                    "essay": True,
                    "service_description": True,
                    "hours_required": 20
                },
                "deadline_month": 11,  # November
                "win_probability_base": 0.25,
                "strategic_value": 0.70,
                "interests": ["community_service", "volunteering", "leadership"],
                "demographics": []
            },

            # Identity-Based Awards
            {
                "id": "gates-scholarship",
                "name": "Gates Scholarship",
                "category": "identity_scholarship",
                "prestige": "transformative",
                "eligibility": {
                    "grades": [12],
                    "requirements": ["pell_eligible", "minority_status"],
                    "gpa_min": 3.3
                },
                "application_requirements": {
                    "essays": 5,
                    "recommendation_letters": 2,
                    "financial_info": True,
                    "hours_required": 50
                },
                "deadline_month": 9,  # September
                "win_probability_base": 0.05,
                "strategic_value": 1.0,
                "interests": [],
                "demographics": ["minority", "low_income"]
            },

            # Regional/State Awards
            {
                "id": "state-science-fair",
                "name": "State Science Fair",
                "category": "science_regional",
                "prestige": "regional",
                "eligibility": {
                    "grades": [9, 10, 11, 12],
                    "requirements": ["school_science_project"]
                },
                "application_requirements": {
                    "project": True,
                    "poster": True,
                    "hours_required": 60
                },
                "deadline_month": 3,  # March
                "win_probability_base": 0.40,
                "strategic_value": 0.60,
                "interests": ["science", "research"],
                "demographics": []
            }
        ]

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Detect relevant award opportunities

        Input:
            - student_profile: Dict
                {
                    grade: int,
                    gpa: float,
                    interests: List[str],
                    achievements: List[Dict],
                    demographics: List[str],
                    location: str,
                    skills: List[str],
                    time_available: int (hours per week)
                }
            - filters: Dict
                {
                    min_prestige: str,
                    max_hours: int,
                    min_win_probability: float,
                    categories: List[str]
                }
            - student_id: str

        Output:
            - triggered: bool
            - data: {
                opportunities: List[Dict] - Ranked list of awards,
                recommendations: {
                    reach: List[Dict] - Top prestige, lower probability,
                    target: List[Dict] - Good balance,
                    safety: List[Dict] - High probability
                },
                application_timeline: Dict - When to apply,
                total_opportunities: int,
                strategic_guidance: str
            }
        """
        start_time = time.time()

        student_profile = input_data.get("student_profile", {})
        filters = input_data.get("filters", {})
        student_id = input_data.get("student_id", "unknown")

        # Find eligible awards
        eligible_awards = self._filter_eligible_awards(
            student_profile,
            filters
        )

        # Score each award
        scored_opportunities = []
        for award in eligible_awards:
            score_breakdown = self._score_award(award, student_profile)

            scored_opportunities.append({
                "award": award,
                "overall_score": score_breakdown["overall_score"],
                "score_breakdown": score_breakdown,
                "tier": self._classify_tier(score_breakdown)
            })

        # Sort by overall score
        scored_opportunities.sort(key=lambda x: x["overall_score"], reverse=True)

        # Categorize into reach/target/safety
        recommendations = self._categorize_opportunities(scored_opportunities)

        # Generate application timeline
        application_timeline = self._generate_application_timeline(
            scored_opportunities[:10],  # Top 10
            student_profile
        )

        # Generate strategic guidance
        strategic_guidance = self._generate_strategic_guidance(
            recommendations,
            student_profile
        )

        result = {
            "triggered": len(scored_opportunities) > 0,
            "data": {
                "opportunities": scored_opportunities[:20],  # Top 20
                "recommendations": recommendations,
                "application_timeline": application_timeline,
                "total_opportunities": len(scored_opportunities),
                "strategic_guidance": strategic_guidance,
                "execution_time": time.time() - start_time
            }
        }

        # Log detection
        intelligence_logger.log_intelligence_execution(
            type_code=self.type_code,
            input_data={
                "grade": student_profile.get("grade"),
                "interests": student_profile.get("interests", []),
                "opportunities_found": len(scored_opportunities)
            },
            output_data=result["data"],
            execution_time=time.time() - start_time,
            student_id=student_id
        )

        return result

    def _filter_eligible_awards(
        self,
        student_profile: Dict,
        filters: Dict
    ) -> List[Dict]:
        """Filter awards by eligibility criteria"""

        eligible = []
        grade = student_profile.get("grade", 11)
        gpa = student_profile.get("gpa", 3.5)
        interests = student_profile.get("interests", [])
        demographics = student_profile.get("demographics", [])

        for award in self.award_database:
            # Check grade eligibility
            if grade not in award["eligibility"]["grades"]:
                continue

            # Check GPA requirement
            if "gpa_min" in award["eligibility"]:
                if gpa < award["eligibility"]["gpa_min"]:
                    continue

            # Check interest match (at least one interest should match)
            award_interests = award.get("interests", [])
            if award_interests:  # If award has specific interests
                has_match = any(
                    interest.lower() in " ".join(award_interests).lower()
                    for interest in interests
                )
                if not has_match:
                    continue

            # Check demographic requirements
            award_demographics = award.get("demographics", [])
            if award_demographics:  # If award is identity-specific
                has_demo_match = any(
                    demo in demographics
                    for demo in award_demographics
                )
                if not has_demo_match:
                    continue

            # Apply filters
            if filters.get("min_prestige"):
                prestige_value = self.prestige_tiers.get(award["prestige"], 0)
                min_prestige_value = self.prestige_tiers.get(filters["min_prestige"], 0)
                if prestige_value < min_prestige_value:
                    continue

            if filters.get("max_hours"):
                required_hours = award["application_requirements"].get("hours_required", 0)
                if required_hours > filters["max_hours"]:
                    continue

            eligible.append(award)

        return eligible

    def _score_award(
        self,
        award: Dict,
        student_profile: Dict
    ) -> Dict[str, float]:
        """Score award opportunity for this student"""

        # Fit score: How well does student match?
        fit_score = self._calculate_fit_score(award, student_profile)

        # Prestige score: Recognition level
        prestige_score = self.prestige_tiers.get(award["prestige"], 0.5)

        # Win probability: Realistic chance
        win_probability = self._calculate_win_probability(award, student_profile)

        # Strategic value: College admissions impact
        strategic_value = award.get("strategic_value", 0.7)

        # Effort efficiency: Time vs reward
        effort_efficiency = self._calculate_effort_efficiency(award, prestige_score)

        # Calculate overall weighted score
        overall_score = (
            fit_score * self.scoring_weights["fit"] +
            prestige_score * self.scoring_weights["prestige"] +
            win_probability * self.scoring_weights["win_probability"] +
            strategic_value * self.scoring_weights["strategic_value"] +
            effort_efficiency * self.scoring_weights["effort_efficiency"]
        )

        return {
            "overall_score": round(overall_score, 2),
            "fit_score": round(fit_score, 2),
            "prestige_score": round(prestige_score, 2),
            "win_probability": round(win_probability, 2),
            "strategic_value": round(strategic_value, 2),
            "effort_efficiency": round(effort_efficiency, 2)
        }

    def _calculate_fit_score(
        self,
        award: Dict,
        student_profile: Dict
    ) -> float:
        """Calculate how well student fits award"""

        fit_score = 0.5  # Base score

        # Interest alignment
        interests = student_profile.get("interests", [])
        award_interests = award.get("interests", [])

        if award_interests:
            matches = sum(
                1 for interest in interests
                if any(ai.lower() in interest.lower() for ai in award_interests)
            )
            interest_score = min(1.0, matches / len(award_interests))
            fit_score += interest_score * 0.3

        # Achievement alignment
        achievements = student_profile.get("achievements", [])
        award_reqs = award["eligibility"].get("requirements", [])

        if award_reqs:
            has_reqs = sum(
                1 for req in award_reqs
                if any(req.lower() in str(ach).lower() for ach in achievements)
            )
            req_score = has_reqs / len(award_reqs)
            fit_score += req_score * 0.3

        # GPA fit
        gpa = student_profile.get("gpa", 3.5)
        gpa_min = award["eligibility"].get("gpa_min", 0)
        if gpa_min > 0:
            if gpa >= gpa_min + 0.5:
                fit_score += 0.2  # Comfortably above requirement
            elif gpa >= gpa_min:
                fit_score += 0.1  # Meets requirement

        return min(1.0, fit_score)

    def _calculate_win_probability(
        self,
        award: Dict,
        student_profile: Dict
    ) -> float:
        """Calculate realistic win probability"""

        base_probability = award.get("win_probability_base", 0.3)

        # Adjust based on student strength
        gpa = student_profile.get("gpa", 3.5)
        achievements = student_profile.get("achievements", [])

        # GPA boost
        if gpa >= 3.9:
            base_probability *= 1.3
        elif gpa >= 3.7:
            base_probability *= 1.1

        # Achievement boost
        if len(achievements) >= 5:
            base_probability *= 1.2
        elif len(achievements) >= 3:
            base_probability *= 1.1

        return min(1.0, base_probability)

    def _calculate_effort_efficiency(
        self,
        award: Dict,
        prestige_score: float
    ) -> float:
        """Calculate efficiency (prestige per hour invested)"""

        hours_required = award["application_requirements"].get("hours_required", 50)

        # More prestige per hour = better efficiency
        efficiency = prestige_score / (hours_required / 50)  # Normalize to 50 hours

        return min(1.0, efficiency)

    def _classify_tier(self, score_breakdown: Dict) -> str:
        """Classify opportunity into reach/target/safety"""

        win_prob = score_breakdown["win_probability"]
        prestige = score_breakdown["prestige_score"]

        # Reach: High prestige, lower probability
        if prestige >= 0.80 and win_prob < 0.30:
            return "reach"

        # Safety: High probability
        elif win_prob >= 0.60:
            return "safety"

        # Target: Everything else
        else:
            return "target"

    def _categorize_opportunities(
        self,
        scored_opportunities: List[Dict]
    ) -> Dict[str, List[Dict]]:
        """Categorize into reach/target/safety"""

        reach = []
        target = []
        safety = []

        for opp in scored_opportunities:
            if opp["tier"] == "reach":
                reach.append(opp)
            elif opp["tier"] == "target":
                target.append(opp)
            else:
                safety.append(opp)

        return {
            "reach": reach[:3],     # Top 3 reaches
            "target": target[:5],   # Top 5 targets
            "safety": safety[:3]    # Top 3 safeties
        }

    def _generate_application_timeline(
        self,
        top_opportunities: List[Dict],
        student_profile: Dict
    ) -> Dict[int, List[Dict]]:
        """Generate month-by-month application timeline"""

        timeline = {}
        current_month = datetime.now().month

        for opp in top_opportunities:
            deadline_month = opp["award"]["deadline_month"]

            if deadline_month not in timeline:
                timeline[deadline_month] = []

            timeline[deadline_month].append({
                "award_name": opp["award"]["name"],
                "hours_required": opp["award"]["application_requirements"]["hours_required"],
                "deadline": f"Month {deadline_month}"
            })

        return timeline

    def _generate_strategic_guidance(
        self,
        recommendations: Dict,
        student_profile: Dict
    ) -> str:
        """Generate strategic advice"""

        reach_count = len(recommendations["reach"])
        target_count = len(recommendations["target"])
        safety_count = len(recommendations["safety"])

        guidance = f"Found {reach_count} reach, {target_count} target, and {safety_count} safety opportunities. "

        if reach_count > 0:
            guidance += "Apply to 1-2 reach awards for high-impact wins. "

        if target_count >= 3:
            guidance += "Focus on 3-5 target awards for balanced approach. "

        if safety_count > 0:
            guidance += "Include 1-2 safety awards to build confidence and experience."

        return guidance
