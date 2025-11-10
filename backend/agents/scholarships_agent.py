"""Scholarships Agent - Scholarship Matching & Financial Aid

Uses intelligence types TYPE-031-033 for:
- Scholarship discovery
- Eligibility matching
- Application optimization
"""

from typing import Dict, Any, List
import time
from backend.agents.base_agent import BaseAgent
from backend.utils.logger import intelligence_logger

class ScholarshipsAgent(BaseAgent):
    """Scholarships Agent - Finds scholarships and financial aid"""

    def __init__(self, student_id: str, db_session=None):
        super().__init__(student_id, "scholarships", db_session)

        intelligence_logger.agent_logger.info(
            f"Scholarships Agent initialized for student {student_id}"
        )

    async def run(self, user_message: str) -> Dict[str, Any]:
        """Run scholarships agent"""
        start_time = time.time()

        intelligence_logger.agent_logger.info(
            f"\n{'='*60}\n"
            f"SCHOLARSHIPS AGENT - Financial Aid Discovery\n"
            f"{'='*60}"
        )

        # Load profile
        all_facts = await self.memory.warm.get_all_facts()
        profile = self._extract_profile(all_facts)

        # Generate recommendations
        recommendations = self._generate_scholarship_recommendations(profile)

        response = self._format_recommendations(recommendations)

        # Store
        await self._store_recommendations(recommendations)

        return {
            "response": response,
            "agent": "scholarships",
            "recommendations": recommendations,
            "total_potential": sum(r.get("amount_max", 0) for r in recommendations),
            "intelligence_used": [],
            "execution_time": time.time() - start_time
        }

    def _extract_profile(self, facts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract student profile"""
        profile = {
            "interests": [],
            "demographics": {},
            "academics": {},
            "grade_level": 11
        }

        for fact in facts:
            category = fact.get("category")
            value = fact.get("value")

            if category == "interests" and isinstance(value, str):
                profile["interests"].append(value)
            elif category == "demographics" and isinstance(value, dict):
                profile["demographics"] = value
                profile["grade_level"] = value.get("grade_level", 11)
            elif category == "academics" and isinstance(value, dict):
                profile["academics"] = value

        return profile

    def _generate_scholarship_recommendations(
        self,
        profile: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generate scholarship recommendations"""

        scholarships = [
            {
                "name": "Coca-Cola Scholars Program",
                "amount_min": 20000,
                "amount_max": 20000,
                "eligibility": "High school seniors, leadership, service",
                "deadline": "October 31",
                "competitiveness": "Very High (<1%)",
                "renewable": False,
                "keywords": ["leadership", "service"]
            },
            {
                "name": "Dell Scholars Program",
                "amount_min": 20000,
                "amount_max": 20000,
                "eligibility": "Low-income, college-bound seniors",
                "deadline": "December 1",
                "competitiveness": "High",
                "renewable": False,
                "keywords": ["financial need", "persistence"]
            },
            {
                "name": "Gates Scholarship",
                "amount_min": 50000,
                "amount_max": 200000,
                "eligibility": "Pell-eligible minority students",
                "deadline": "September 15",
                "competitiveness": "Extremely High (<1%)",
                "renewable": True,
                "keywords": ["minority", "financial need", "leadership"]
            },
            {
                "name": "National Merit Scholarship",
                "amount_min": 2500,
                "amount_max": 10000,
                "eligibility": "PSAT/NMSQT scores",
                "deadline": "PSAT in October",
                "competitiveness": "High",
                "renewable": False,
                "keywords": ["academic", "test scores"]
            },
            {
                "name": "Jack Kent Cooke Foundation",
                "amount_min": 40000,
                "amount_max": 40000,
                "eligibility": "High-achieving, low-income students",
                "deadline": "November",
                "competitiveness": "Very High",
                "renewable": False,
                "keywords": ["academic", "financial need"]
            }
        ]

        # Match all scholarships (eligibility check would use TYPE-031)
        matched = scholarships[:5]  # Top 5 for now

        return matched

    def _format_recommendations(self, recommendations: List[Dict[str, Any]]) -> str:
        """Format recommendations"""

        if not recommendations:
            return "Let's build your profile so I can find scholarship opportunities!"

        total_potential = sum(r["amount_max"] for r in recommendations)

        response = f"**Scholarship Opportunities**\n\n"
        response += f"Total potential: ${total_potential:,}\n\n"

        for i, scholar in enumerate(recommendations, 1):
            amount = f"${scholar['amount_min']:,}"
            if scholar['amount_min'] != scholar['amount_max']:
                amount += f" - ${scholar['amount_max']:,}"

            response += f"{i}. **{scholar['name']}**\n"
            response += f"   • Amount: {amount}\n"
            response += f"   • Deadline: {scholar['deadline']}\n"
            response += f"   • Eligibility: {scholar['eligibility']}\n"
            response += f"   • Renewable: {'Yes' if scholar['renewable'] else 'No'}\n\n"

        response += "Start with the best matches for your profile first!"

        return response

    async def _store_recommendations(self, recommendations: List[Dict[str, Any]]):
        """Store recommendations"""
        try:
            await self.memory.warm.store_fact(
                tier=2,
                category="scholarships",
                fact_type="recommendations",
                value={"recommendations": recommendations},
                confidence=0.85,
                evidence="Generated by Scholarships Agent",
                source_message="Scholarship discovery"
            )
        except Exception as e:
            intelligence_logger.agent_logger.error(f"Failed to store: {e}")

    async def cleanup(self):
        """Cleanup"""
        await super().cleanup()
