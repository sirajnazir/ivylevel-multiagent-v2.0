"""TYPE-019: EC Narrative Development

Develops compelling narratives from EC experiences.
"""

from typing import Any, Dict, List
from backend.intelligence.types.base import BaseIntelligenceType
import logging

intelligence_logger = logging.getLogger('intelligence')


class ECNarrativeDevelopment(BaseIntelligenceType):
    """EC Narrative Development - creates compelling EC narratives"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-019",
            name="EC Narrative Development",
            description="Develops compelling narratives from EC experiences"
        )

        # Narrative elements
        self.narrative_elements = [
            "challenge",
            "action",
            "impact",
            "growth",
            "leadership",
            "innovation"
        ]

        # Story archetypes
        self.story_archetypes = {
            "overcomer": "Overcame challenges to achieve success",
            "innovator": "Created something new or novel",
            "leader": "Led others to achieve collective goals",
            "contributor": "Made meaningful contributions to community",
            "explorer": "Pursued passion through deep exploration"
        }

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Develop EC narrative"""
        ec_activity = context.get("ec_activity", {})
        student_background = context.get("student_background", {})
        target_audience = context.get("target_audience", "college_admissions")

        intelligence_logger.info(f"EC Narrative Development - Activity: {ec_activity.get('name')}")

        # Extract narrative elements
        elements = self._extract_narrative_elements(ec_activity)

        # Identify story archetype
        archetype = self._identify_archetype(ec_activity, elements)

        # Develop core narrative
        core_narrative = self._develop_core_narrative(
            ec_activity,
            elements,
            archetype
        )

        # Create compelling hooks
        hooks = self._create_hooks(ec_activity, elements)

        # Quantify impact
        quantified_impact = self._quantify_impact(ec_activity)

        # Identify unique angles
        unique_angles = self._identify_unique_angles(
            ec_activity,
            student_background
        )

        # Generate narrative variants
        narrative_variants = self._generate_narrative_variants(
            core_narrative,
            target_audience
        )

        # Extract key themes
        themes = self._extract_themes(ec_activity, elements)

        # Create soundbites
        soundbites = self._create_soundbites(
            ec_activity,
            quantified_impact,
            hooks
        )

        # Assess narrative strength
        narrative_strength = self._assess_narrative_strength(
            elements,
            quantified_impact,
            unique_angles
        )

        return {
            "triggered": True,
            "data": {
                "activity_name": ec_activity.get("name"),
                "narrative_elements": elements,
                "story_archetype": archetype,
                "core_narrative": core_narrative,
                "hooks": hooks,
                "quantified_impact": quantified_impact,
                "unique_angles": unique_angles,
                "narrative_variants": narrative_variants,
                "themes": themes,
                "soundbites": soundbites,
                "narrative_strength": narrative_strength
            }
        }

    def _extract_narrative_elements(self, ec_activity: Dict) -> Dict:
        """Extract key narrative elements"""
        elements = {}

        # Challenge
        challenges = ec_activity.get("challenges_overcome", [])
        if challenges:
            elements["challenge"] = challenges[0]
        else:
            elements["challenge"] = "No specific challenges documented"

        # Action
        role = ec_activity.get("role", "Member")
        time_commitment = ec_activity.get("time_commitment_hours", 0)
        duration = ec_activity.get("duration_months", 0)
        elements["action"] = {
            "role": role,
            "commitment": f"{time_commitment} hours/week for {duration} months",
            "key_activities": ec_activity.get("key_activities", [])
        }

        # Impact
        elements["impact"] = {
            "people_impacted": ec_activity.get("people_impacted", 0),
            "outcomes": ec_activity.get("outcomes", []),
            "recognition": ec_activity.get("awards", [])
        }

        # Growth
        elements["growth"] = {
            "skills_developed": ec_activity.get("skills_developed", []),
            "personal_development": ec_activity.get("personal_growth", "")
        }

        # Leadership
        elements["leadership"] = {
            "has_role": ec_activity.get("leadership_role", False),
            "team_size": ec_activity.get("team_size_led", 0),
            "leadership_impact": ec_activity.get("leadership_outcomes", [])
        }

        # Innovation
        elements["innovation"] = {
            "novel_approach": ec_activity.get("novel_approach", False),
            "created_new": ec_activity.get("founded_organization", False),
            "innovations": ec_activity.get("innovations", [])
        }

        return elements

    def _identify_archetype(self, ec_activity: Dict, elements: Dict) -> str:
        """Identify primary story archetype"""
        # Score each archetype
        scores = {}

        # Overcomer - has significant challenges
        if elements["challenge"] != "No specific challenges documented":
            scores["overcomer"] = 0.8
        else:
            scores["overcomer"] = 0.2

        # Innovator - created something new
        if elements["innovation"]["created_new"] or elements["innovation"]["novel_approach"]:
            scores["innovator"] = 0.9
        else:
            scores["innovator"] = 0.3

        # Leader - has leadership role
        if elements["leadership"]["has_role"] and elements["leadership"]["team_size"] > 0:
            scores["leader"] = 0.9
        else:
            scores["leader"] = 0.3

        # Contributor - measurable community impact
        if elements["impact"]["people_impacted"] > 50:
            scores["contributor"] = 0.8
        else:
            scores["contributor"] = 0.4

        # Explorer - long-term deep commitment
        duration = ec_activity.get("duration_months", 0)
        if duration >= 24:
            scores["explorer"] = 0.8
        else:
            scores["explorer"] = 0.4

        # Return highest scoring archetype
        return max(scores.items(), key=lambda x: x[1])[0]

    def _develop_core_narrative(
        self,
        ec_activity: Dict,
        elements: Dict,
        archetype: str
    ) -> str:
        """Develop core narrative based on archetype"""
        name = ec_activity.get("name", "Activity")
        role = elements["action"]["role"]

        if archetype == "overcomer":
            narrative = f"As {role} of {name}, I faced {elements['challenge']} and overcame it through {elements['action']['commitment']}, ultimately achieving {', '.join(elements['impact']['outcomes'][:2]) if elements['impact']['outcomes'] else 'significant impact'}."

        elif archetype == "innovator":
            narrative = f"I founded/developed {name} with a novel approach, creating {', '.join(elements['innovation']['innovations'][:2]) if elements['innovation']['innovations'] else 'innovative solutions'} that impacted {elements['impact']['people_impacted']} people."

        elif archetype == "leader":
            team_size = elements["leadership"]["team_size"]
            narrative = f"Leading a team of {team_size} in {name}, I {', '.join(elements['leadership']['leadership_impact'][:2]) if elements['leadership']['leadership_impact'] else 'guided the organization to success'}."

        elif archetype == "contributor":
            people = elements["impact"]["people_impacted"]
            narrative = f"Through {name}, I contributed to the community by {', '.join(elements['impact']['outcomes'][:2]) if elements['impact']['outcomes'] else 'making meaningful impact'}, reaching {people}+ individuals."

        else:  # explorer
            duration = ec_activity.get("duration_months", 0) // 12
            narrative = f"Over {duration}+ years in {name}, I deeply explored {ec_activity.get('category', 'my passion')}, developing {', '.join(elements['growth']['skills_developed'][:3]) if elements['growth']['skills_developed'] else 'valuable skills'}."

        return narrative

    def _create_hooks(self, ec_activity: Dict, elements: Dict) -> List[str]:
        """Create compelling opening hooks"""
        hooks = []

        # Impact hook
        if elements["impact"]["people_impacted"] > 0:
            hooks.append(f"Impacted {elements['impact']['people_impacted']}+ lives through {ec_activity.get('name')}")

        # Achievement hook
        awards = elements["impact"]["recognition"]
        if awards:
            hooks.append(f"{awards[0]} winner in {ec_activity.get('name')}")

        # Innovation hook
        if elements["innovation"]["created_new"]:
            hooks.append(f"Founded {ec_activity.get('name')} to address {ec_activity.get('purpose', 'a critical need')}")

        # Leadership hook
        if elements["leadership"]["has_role"] and elements["leadership"]["team_size"] > 10:
            hooks.append(f"Led team of {elements['leadership']['team_size']}+ in {ec_activity.get('name')}")

        # Challenge hook
        if elements["challenge"] != "No specific challenges documented":
            hooks.append(f"Overcame {elements['challenge']} to succeed in {ec_activity.get('name')}")

        return hooks[:5]  # Top 5 hooks

    def _quantify_impact(self, ec_activity: Dict) -> Dict:
        """Quantify measurable impact"""
        return {
            "people_reached": ec_activity.get("people_impacted", 0),
            "hours_invested": ec_activity.get("duration_months", 0) * 4 * ec_activity.get("time_commitment_hours", 0),
            "team_size_led": ec_activity.get("team_size_led", 0),
            "funds_raised": ec_activity.get("budget_managed", 0),
            "awards_won": len(ec_activity.get("awards", [])),
            "years_committed": round(ec_activity.get("duration_months", 0) / 12, 1),
            "quantified_outcomes": [
                outcome for outcome in ec_activity.get("outcomes", [])
                if any(char.isdigit() for char in outcome)
            ]
        }

    def _identify_unique_angles(
        self,
        ec_activity: Dict,
        student_background: Dict
    ) -> List[str]:
        """Identify unique narrative angles"""
        angles = []

        # First-gen/underrepresented angle
        if student_background.get("first_generation"):
            angles.append("First-generation perspective brings unique insights")

        # Geographic uniqueness
        if student_background.get("rural") or student_background.get("underserved_area"):
            angles.append("Created opportunity in resource-limited environment")

        # Self-started
        if ec_activity.get("founded_organization"):
            angles.append("Entrepreneurial initiative to address unmet need")

        # Interdisciplinary
        category = ec_activity.get("category", "")
        if "research" in category or "innovation" in category:
            angles.append("Interdisciplinary approach combining multiple fields")

        # Long-term commitment
        if ec_activity.get("duration_months", 0) >= 36:
            angles.append("Sustained commitment demonstrating deep passion")

        # Overcoming adversity
        if ec_activity.get("challenges_overcome"):
            angles.append("Perseverance through significant challenges")

        return angles

    def _generate_narrative_variants(
        self,
        core_narrative: str,
        target_audience: str
    ) -> Dict[str, str]:
        """Generate narrative variants for different contexts"""
        variants = {}

        # Short version (150 chars - Common App activity description)
        variants["short"] = core_narrative[:150]

        # Medium version (650 chars - additional info)
        variants["medium"] = core_narrative

        # Long version (essay-style)
        variants["long"] = f"{core_narrative} This experience shaped my perspective and demonstrated my commitment to making meaningful impact."

        # Resume bullet
        variants["resume_bullet"] = f"• {core_narrative.split(',')[0]}"

        return variants

    def _extract_themes(self, ec_activity: Dict, elements: Dict) -> List[str]:
        """Extract overarching themes"""
        themes = []

        if elements["leadership"]["has_role"]:
            themes.append("Leadership and Initiative")

        if elements["impact"]["people_impacted"] > 50:
            themes.append("Community Impact")

        if elements["innovation"]["created_new"]:
            themes.append("Innovation and Entrepreneurship")

        if elements["challenge"] != "No specific challenges documented":
            themes.append("Resilience and Problem-Solving")

        if len(elements["growth"]["skills_developed"]) >= 3:
            themes.append("Continuous Learning and Growth")

        if ec_activity.get("duration_months", 0) >= 24:
            themes.append("Commitment and Passion")

        return themes

    def _create_soundbites(
        self,
        ec_activity: Dict,
        quantified_impact: Dict,
        hooks: List[str]
    ) -> List[str]:
        """Create memorable soundbites"""
        soundbites = []

        # Use hooks as base
        soundbites.extend(hooks[:3])

        # Add quantified soundbites
        if quantified_impact["people_reached"] > 0:
            soundbites.append(
                f"{quantified_impact['people_reached']}+ lives impacted"
            )

        if quantified_impact["hours_invested"] > 500:
            soundbites.append(
                f"{quantified_impact['hours_invested']}+ hours dedicated"
            )

        if quantified_impact["years_committed"] >= 2:
            soundbites.append(
                f"{quantified_impact['years_committed']} years of commitment"
            )

        return soundbites[:6]  # Top 6

    def _assess_narrative_strength(
        self,
        elements: Dict,
        quantified_impact: Dict,
        unique_angles: List[str]
    ) -> Dict:
        """Assess overall narrative strength"""
        score = 0.0

        # Has clear challenge/action/impact? (+0.2)
        if elements["challenge"] != "No specific challenges documented":
            score += 0.2

        # Has quantifiable impact? (+0.2)
        if quantified_impact["people_reached"] > 0 or quantified_impact["quantified_outcomes"]:
            score += 0.2

        # Has leadership? (+0.2)
        if elements["leadership"]["has_role"]:
            score += 0.2

        # Has unique angle? (+0.2)
        if unique_angles:
            score += 0.2

        # Long-term commitment? (+0.2)
        if quantified_impact["years_committed"] >= 2:
            score += 0.2

        # Determine strength level
        if score >= 0.8:
            strength = "exceptional"
        elif score >= 0.6:
            strength = "strong"
        elif score >= 0.4:
            strength = "moderate"
        else:
            strength = "developing"

        return {
            "strength_score": round(score, 2),
            "strength_level": strength,
            "has_clear_arc": elements["challenge"] != "No specific challenges documented",
            "has_quantified_impact": len(quantified_impact["quantified_outcomes"]) > 0,
            "has_unique_angle": len(unique_angles) > 0
        }
