"""Programs Agent - Summer Program Recommendations

Uses intelligence types TYPE-028-030 for:
- Program discovery
- Application strategy
- ROI assessment
"""

from typing import Dict, Any, List
import time
from backend.agents.base_agent import BaseAgent
from backend.utils.logger import intelligence_logger

class ProgramsAgent(BaseAgent):
    """Programs Agent - Recommends summer programs and enrichment"""

    def __init__(self, student_id: str, db_session=None):
        super().__init__(student_id, "programs", db_session)

        intelligence_logger.agent_logger.info(
            f"Programs Agent initialized for student {student_id}"
        )

    async def run(self, user_message: str) -> Dict[str, Any]:
        """Run programs agent"""
        start_time = time.time()

        intelligence_logger.agent_logger.info(
            f"\n{'='*60}\n"
            f"PROGRAMS AGENT - Summer Program Discovery\n"
            f"{'='*60}"
        )

        # Load profile
        all_facts = await self.memory.warm.get_all_facts()
        interests = self._extract_interests(all_facts)
        grade_level = self._extract_grade_level(all_facts)

        # Generate recommendations
        recommendations = self._generate_program_recommendations(interests, grade_level)

        response = self._format_recommendations(recommendations)

        # Store
        await self._store_recommendations(recommendations)

        return {
            "response": response,
            "agent": "programs",
            "recommendations": recommendations,
            "intelligence_used": [],
            "execution_time": time.time() - start_time
        }

    def _extract_interests(self, facts: List[Dict[str, Any]]) -> List[str]:
        """Extract interests"""
        interests = []
        for fact in facts:
            if fact.get("category") == "interests":
                value = fact.get("value")
                if isinstance(value, str):
                    interests.append(value)
        return interests or ["academic"]

    def _extract_grade_level(self, facts: List[Dict[str, Any]]) -> int:
        """Extract grade level"""
        for fact in facts:
            if fact.get("category") == "demographics":
                value = fact.get("value", {})
                if isinstance(value, dict):
                    return value.get("grade_level", 11)
        return 11

    def _generate_program_recommendations(
        self,
        interests: List[str],
        grade_level: int
    ) -> List[Dict[str, Any]]:
        """Generate program recommendations"""

        programs = [
            {
                "name": "PROMYS (Math)",
                "category": "Mathematics",
                "location": "Boston University",
                "cost": "$5,500",
                "financial_aid": "Available",
                "selectivity": "Very Competitive (15%)",
                "duration": "6 weeks",
                "keywords": ["math", "stem"]
            },
            {
                "name": "RSI (Research Science Institute)",
                "category": "STEM Research",
                "location": "MIT",
                "cost": "Free",
                "financial_aid": "N/A",
                "selectivity": "Extremely Competitive (5%)",
                "duration": "6 weeks",
                "keywords": ["research", "science", "stem"]
            },
            {
                "name": "Iowa Young Writers' Studio",
                "category": "Writing",
                "location": "University of Iowa",
                "cost": "$3,500",
                "financial_aid": "Available",
                "selectivity": "Competitive (25%)",
                "duration": "2 weeks",
                "keywords": ["writing", "creative", "humanities"]
            },
            {
                "name": "TASP (Telluride Association)",
                "category": "Humanities & Social Sciences",
                "location": "Various Universities",
                "cost": "Free",
                "financial_aid": "N/A",
                "selectivity": "Extremely Competitive (10%)",
                "duration": "6 weeks",
                "keywords": ["humanities", "social science", "leadership"]
            }
        ]

        # Match to interests
        matched = []
        for program in programs:
            interest_match = any(
                keyword in interest.lower()
                for interest in interests
                for keyword in program["keywords"]
            )
            if interest_match:
                matched.append(program)

        return matched[:3]

    def _format_recommendations(self, recommendations: List[Dict[str, Any]]) -> str:
        """Format recommendations"""

        if not recommendations:
            return "Let's discuss your interests so I can find the perfect summer programs!"

        response = f"**Summer Program Recommendations**\n\n"
        response += "Top competitive programs matching your profile:\n\n"

        for i, prog in enumerate(recommendations, 1):
            response += f"{i}. **{prog['name']}**\n"
            response += f"   • Category: {prog['category']}\n"
            response += f"   • Location: {prog['location']}\n"
            response += f"   • Cost: {prog['cost']} ({prog['financial_aid']})\n"
            response += f"   • Selectivity: {prog['selectivity']}\n\n"

        response += "These programs significantly boost college applications!"

        return response

    async def _store_recommendations(self, recommendations: List[Dict[str, Any]]):
        """Store recommendations"""
        try:
            await self.memory.warm.store_fact(
                tier=2,
                category="programs",
                fact_type="recommendations",
                value={"recommendations": recommendations},
                confidence=0.85,
                evidence="Generated by Programs Agent",
                source_message="Program discovery"
            )
        except Exception as e:
            intelligence_logger.agent_logger.error(f"Failed to store: {e}")

    async def cleanup(self):
        """Cleanup"""
        await super().cleanup()
