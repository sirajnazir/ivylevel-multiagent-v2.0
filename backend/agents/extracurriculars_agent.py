"""Extracurriculars Agent - EC Activity Recommendations

Uses intelligence types TYPE-013-016, TYPE-018-019 for:
- EC opportunity discovery
- Impact assessment
- Leadership development
- Spike creation
"""

from typing import Dict, Any, List
import time
from backend.agents.base_agent import BaseAgent
from backend.utils.logger import intelligence_logger

class ExtracurricularsAgent(BaseAgent):
    """Extracurriculars Agent - Recommends and optimizes EC activities"""

    def __init__(self, student_id: str, db_session=None):
        super().__init__(student_id, "ecs", db_session)

        intelligence_logger.agent_logger.info(
            f"Extracurriculars Agent initialized for student {student_id}"
        )

    async def run(self, user_message: str) -> Dict[str, Any]:
        """Run ECs agent"""
        start_time = time.time()

        intelligence_logger.agent_logger.info(
            f"\n{'='*60}\n"
            f"EXTRACURRICULARS AGENT - EC Discovery & Optimization\n"
            f"{'='*60}"
        )

        # Load student profile
        all_facts = await self.memory.warm.get_all_facts()

        # Extract interests and current ECs
        interests = self._extract_interests(all_facts)
        current_ecs = self._extract_current_ecs(all_facts)

        # Generate recommendations
        recommendations = self._generate_ec_recommendations(interests, current_ecs)

        response = self._format_recommendations(recommendations, current_ecs)

        # Store recommendations
        await self._store_recommendations(recommendations)

        return {
            "response": response,
            "agent": "ecs",
            "recommendations": recommendations,
            "current_ecs": current_ecs,
            "intelligence_used": [],
            "execution_time": time.time() - start_time
        }

    def _extract_interests(self, facts: List[Dict[str, Any]]) -> List[str]:
        """Extract student interests"""
        interests = []
        for fact in facts:
            if fact.get("category") == "interests":
                value = fact.get("value")
                if isinstance(value, str):
                    interests.append(value)
        return interests or ["leadership", "community service"]

    def _extract_current_ecs(self, facts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract current EC activities"""
        ecs = []
        for fact in facts:
            if fact.get("category") == "extracurriculars":
                value = fact.get("value")
                if isinstance(value, dict):
                    ecs.append(value)
        return ecs

    def _generate_ec_recommendations(
        self,
        interests: List[str],
        current_ecs: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Generate EC recommendations based on interests"""

        ec_database = [
            {
                "name": "Student Government",
                "category": "Leadership",
                "commitment": "5-10 hours/week",
                "impact_potential": "high",
                "leadership_opportunity": True,
                "spike_builder": "Leadership & Politics",
                "keywords": ["leadership", "government", "politics"]
            },
            {
                "name": "Science Research Program",
                "category": "Academic",
                "commitment": "8-12 hours/week",
                "impact_potential": "very_high",
                "leadership_opportunity": False,
                "spike_builder": "STEM Research",
                "keywords": ["science", "research", "stem"]
            },
            {
                "name": "Debate Team",
                "category": "Academic Competition",
                "commitment": "6-10 hours/week",
                "impact_potential": "high",
                "leadership_opportunity": True,
                "spike_builder": "Communication & Critical Thinking",
                "keywords": ["debate", "speech", "communication"]
            },
            {
                "name": "Community Service Organization",
                "category": "Service",
                "commitment": "3-5 hours/week",
                "impact_potential": "medium",
                "leadership_opportunity": True,
                "spike_builder": "Social Impact",
                "keywords": ["service", "volunteer", "community"]
            },
            {
                "name": "School Newspaper/Yearbook",
                "category": "Media & Arts",
                "commitment": "4-8 hours/week",
                "impact_potential": "medium",
                "leadership_opportunity": True,
                "spike_builder": "Journalism & Writing",
                "keywords": ["writing", "journalism", "media"]
            }
        ]

        # Match recommendations to interests
        matched = []
        for ec in ec_database:
            interest_match = any(
                keyword in interest.lower()
                for interest in interests
                for keyword in ec["keywords"]
            )
            if interest_match:
                matched.append(ec)

        return matched[:4]  # Top 4

    def _format_recommendations(
        self,
        recommendations: List[Dict[str, Any]],
        current_ecs: List[Dict[str, Any]]
    ) -> str:
        """Format EC recommendations"""

        response = f"**Extracurricular Recommendations**\n\n"

        if current_ecs:
            response += f"Current activities: {len(current_ecs)}\n\n"

        response += "Recommended activities to strengthen your profile:\n\n"

        for i, ec in enumerate(recommendations, 1):
            response += f"{i}. **{ec['name']}** ({ec['category']})\n"
            response += f"   • Time: {ec['commitment']}\n"
            response += f"   • Impact: {ec['impact_potential']}\n"
            response += f"   • Spike: {ec['spike_builder']}\n\n"

        response += "Focus on depth over breadth - pick 2-3 and excel in them!"

        return response

    async def _store_recommendations(self, recommendations: List[Dict[str, Any]]):
        """Store EC recommendations"""
        try:
            await self.memory.warm.store_fact(
                tier=2,
                category="ecs",
                fact_type="recommendations",
                value={"recommendations": recommendations},
                confidence=0.85,
                evidence="Generated by ECs Agent",
                source_message="EC discovery"
            )
        except Exception as e:
            intelligence_logger.agent_logger.error(f"Failed to store: {e}")

    async def cleanup(self):
        """Cleanup"""
        await super().cleanup()
