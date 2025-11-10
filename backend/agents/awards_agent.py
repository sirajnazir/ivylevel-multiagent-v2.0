"""Awards Agent - Competition & Award Recommendations

Uses intelligence types TYPE-017, TYPE-022-027 for:
- Competition opportunity discovery
- Award matching to student profile
- Application strategy
- Success probability estimation
"""

from typing import Dict, Any, List, Optional
import time
from backend.agents.base_agent import BaseAgent
from backend.utils.logger import intelligence_logger

class AwardsAgent(BaseAgent):
    """Awards Agent - Finds competitions and awards for students"""

    def __init__(self, student_id: str, db_session=None):
        super().__init__(student_id, "awards", db_session)

        # Track awards state
        self.recommendations_generated = False
        self.awards_applied_to = []
        self.awards_won = []

        intelligence_logger.agent_logger.info(
            f"Awards Agent initialized for student {student_id}"
        )

    async def run(self, user_message: str) -> Dict[str, Any]:
        """Run awards agent with intelligence"""
        start_time = time.time()

        intelligence_logger.agent_logger.info(
            f"\n{'='*60}\n"
            f"AWARDS AGENT - Competition & Award Discovery\n"
            f"Student: {self.student_id}\n"
            f"{'='*60}"
        )

        # Determine query type
        query_type = self._determine_query_type(user_message)

        intelligence_logger.agent_logger.info(f"Query type: {query_type}")

        # Route to appropriate handler
        if query_type == "find_awards":
            result = await self._handle_award_discovery(user_message)
        elif query_type == "application_help":
            result = await self._handle_application_strategy(user_message)
        elif query_type == "essay_help":
            result = await self._handle_essay_guidance(user_message)
        else:
            result = await self._handle_general_awards(user_message)

        execution_time = time.time() - start_time
        result["execution_time"] = execution_time

        intelligence_logger.agent_logger.info(
            f"\n✅ Awards query completed in {execution_time:.2f}s"
        )

        return result

    def _determine_query_type(self, message: str) -> str:
        """Determine type of awards query"""
        message_lower = message.lower()

        if any(word in message_lower for word in ["find", "search", "recommend", "show", "competitions"]):
            return "find_awards"
        elif any(word in message_lower for word in ["apply", "application", "strategy", "how to"]):
            return "application_help"
        elif any(word in message_lower for word in ["essay", "write", "prompt"]):
            return "essay_help"
        else:
            return "general"

    async def _handle_award_discovery(self, user_message: str) -> Dict[str, Any]:
        """
        Find and recommend awards/competitions

        Uses student profile to match appropriate opportunities
        """
        intelligence_logger.agent_logger.info("→ Discovering awards and competitions...")

        # STEP 1: Load student profile
        all_facts = await self.memory.warm.get_all_facts()

        # Extract student interests and achievements
        interests = self._extract_interests(all_facts)
        achievements = self._extract_achievements(all_facts)
        grade_level = self._extract_grade_level(all_facts)

        intelligence_logger.agent_logger.info(
            f"  Profile: {len(interests)} interests, {len(achievements)} achievements, grade {grade_level}"
        )

        # STEP 2: Generate award recommendations
        # (Would use TYPE-017: Award Opportunity Detection + TYPE-027: Award Recommendation Engine)
        recommendations = self._generate_award_recommendations(
            interests=interests,
            achievements=achievements,
            grade_level=grade_level
        )

        self.recommendations_generated = True

        # STEP 3: Build response
        response_text = self._format_award_recommendations(recommendations)

        # STEP 4: Store recommendations
        await self._store_recommendations(recommendations)

        return {
            "response": response_text,
            "agent": "awards",
            "recommendations": recommendations,
            "intelligence_used": [],  # Would use TYPE-017, TYPE-027
            "count": len(recommendations)
        }

    def _extract_interests(self, facts: List[Dict[str, Any]]) -> List[str]:
        """Extract student interests from facts"""
        interests = []
        for fact in facts:
            if fact.get("category") == "interests" or fact.get("fact_type") == "interest":
                value = fact.get("value")
                if isinstance(value, str):
                    interests.append(value)
                elif isinstance(value, dict) and "interest" in value:
                    interests.append(value["interest"])
        return interests or ["academic achievement", "leadership"]

    def _extract_achievements(self, facts: List[Dict[str, Any]]) -> List[str]:
        """Extract student achievements from facts"""
        achievements = []
        for fact in facts:
            if fact.get("category") in ["achievements", "academics", "extracurriculars"]:
                value = fact.get("value")
                if isinstance(value, str):
                    achievements.append(value)
        return achievements

    def _extract_grade_level(self, facts: List[Dict[str, Any]]) -> int:
        """Extract student grade level"""
        for fact in facts:
            if fact.get("category") == "demographics":
                value = fact.get("value", {})
                if isinstance(value, dict):
                    return value.get("grade_level", 11)
        return 11  # Default to junior

    def _generate_award_recommendations(
        self,
        interests: List[str],
        achievements: List[str],
        grade_level: int
    ) -> List[Dict[str, Any]]:
        """
        Generate personalized award recommendations

        In production, would use TYPE-017 + TYPE-027
        Currently uses curated database of opportunities
        """

        # Award database (would be from external API/database)
        all_awards = [
            {
                "name": "Regeneron Science Talent Search",
                "category": "STEM Research",
                "level": "national",
                "eligibility": "Grade 12 only",
                "deadline": "November",
                "prize": "$2,000 - $250,000",
                "competitiveness": "very_high",
                "match_score": 0.9,
                "why_match": "Top national competition for original research",
                "application_effort": "very_high",
                "keywords": ["science", "research", "stem"]
            },
            {
                "name": "Scholastic Art & Writing Awards",
                "category": "Arts & Writing",
                "level": "national",
                "eligibility": "Grades 7-12",
                "deadline": "Regional varies (Sept-Jan)",
                "prize": "Scholarships + recognition",
                "competitiveness": "high",
                "match_score": 0.85,
                "why_match": "Prestigious recognition for creative work",
                "application_effort": "medium",
                "keywords": ["writing", "art", "creative"]
            },
            {
                "name": "Congressional App Challenge",
                "category": "Computer Science",
                "level": "national",
                "eligibility": "Grades 6-12",
                "deadline": "November",
                "prize": "Congressional recognition",
                "competitiveness": "medium",
                "match_score": 0.8,
                "why_match": "Showcase coding skills to representatives",
                "application_effort": "high",
                "keywords": ["coding", "programming", "tech", "computer science"]
            },
            {
                "name": "National History Day",
                "category": "History & Social Studies",
                "level": "national",
                "eligibility": "Grades 6-12",
                "deadline": "Regional varies (Jan-Mar)",
                "prize": "Recognition + scholarships",
                "competitiveness": "medium",
                "match_score": 0.75,
                "why_match": "Great for history enthusiasts",
                "application_effort": "high",
                "keywords": ["history", "social studies", "research"]
            },
            {
                "name": "National Speech & Debate Tournament",
                "category": "Speech & Debate",
                "level": "national",
                "eligibility": "Grades 9-12",
                "deadline": "Year-round qualification",
                "prize": "Recognition + college prep",
                "competitiveness": "high",
                "match_score": 0.85,
                "why_match": "Excellent for public speaking development",
                "application_effort": "medium",
                "keywords": ["debate", "speech", "public speaking", "leadership"]
            },
            {
                "name": "USA Mathematical Olympiad (USAMO)",
                "category": "Mathematics",
                "level": "national",
                "eligibility": "High school",
                "deadline": "Qualification required",
                "prize": "Recognition + IMO team selection",
                "competitiveness": "very_high",
                "match_score": 0.95,
                "why_match": "Highest level math competition in USA",
                "application_effort": "very_high",
                "keywords": ["math", "mathematics", "stem"]
            },
            {
                "name": "DECA International Career Development Conference",
                "category": "Business",
                "level": "international",
                "eligibility": "Grades 9-12",
                "deadline": "Qualification required",
                "prize": "Recognition + networking",
                "competitiveness": "medium",
                "match_score": 0.7,
                "why_match": "Perfect for business/entrepreneurship interest",
                "application_effort": "medium",
                "keywords": ["business", "entrepreneurship", "leadership", "marketing"]
            }
        ]

        # Simple matching (would use TYPE-027 in production)
        matched_awards = []

        for award in all_awards:
            # Check if student interests match award keywords
            interest_match = any(
                keyword in interest.lower()
                for interest in interests
                for keyword in award["keywords"]
            )

            # Check grade eligibility
            grade_eligible = self._check_grade_eligibility(award["eligibility"], grade_level)

            if interest_match and grade_eligible:
                matched_awards.append(award)

        # Sort by match score
        matched_awards.sort(key=lambda x: x["match_score"], reverse=True)

        return matched_awards[:5]  # Top 5 recommendations

    def _check_grade_eligibility(self, eligibility: str, grade_level: int) -> bool:
        """Check if student is eligible based on grade"""
        if "12 only" in eligibility.lower() and grade_level != 12:
            return False
        if "9-12" in eligibility or "6-12" in eligibility or "7-12" in eligibility:
            return grade_level >= 9
        return True  # Default to eligible

    def _format_award_recommendations(self, recommendations: List[Dict[str, Any]]) -> str:
        """Format award recommendations into conversational response"""

        if not recommendations:
            return (
                "I couldn't find specific awards matching your profile yet. "
                "Let's talk more about your interests and achievements so I can find better matches!"
            )

        response = f"Great! I found {len(recommendations)} competitions and awards that match your profile:\n\n"

        for i, award in enumerate(recommendations, 1):
            response += f"**{i}. {award['name']}** ({award['level'].upper()})\n"
            response += f"   • Category: {award['category']}\n"
            response += f"   • Why it's a match: {award['why_match']}\n"
            response += f"   • Deadline: {award['deadline']}\n"
            response += f"   • Prize: {award['prize']}\n"
            response += f"   • Competitiveness: {award['competitiveness'].replace('_', ' ').title()}\n"
            response += f"   • Effort required: {award['application_effort'].replace('_', ' ').title()}\n\n"

        response += "Want help with application strategy for any of these?"

        return response

    async def _handle_application_strategy(self, user_message: str) -> Dict[str, Any]:
        """
        Help with award application strategy

        Uses TYPE-022: Award Application Strategy
        """
        intelligence_logger.agent_logger.info("→ Providing application strategy...")

        response = "**Award Application Strategy**\n\n"
        response += "Here's how to maximize your chances:\n\n"
        response += "1. **Start Early**: Most applications take 20-40 hours\n"
        response += "2. **Understand Criteria**: What are judges looking for?\n"
        response += "3. **Showcase Impact**: Don't just describe - show results\n"
        response += "4. **Get Feedback**: Have mentors review before submitting\n"
        response += "5. **Tailor Your Story**: Connect your work to the award's mission\n\n"
        response += "Which award are you preparing for? I can give specific guidance!"

        return {
            "response": response,
            "agent": "awards",
            "intelligence_used": []  # Would use TYPE-022
        }

    async def _handle_essay_guidance(self, user_message: str) -> Dict[str, Any]:
        """
        Help with award essay writing

        Uses TYPE-023: Award Essay Guidance
        """
        intelligence_logger.agent_logger.info("→ Providing essay guidance...")

        response = "**Award Essay Writing Guide**\n\n"
        response += "Strong award essays typically:\n\n"
        response += "• **Hook immediately**: Start with your 'why'\n"
        response += "• **Show, don't tell**: Use specific examples and metrics\n"
        response += "• **Demonstrate passion**: Let your genuine interest shine\n"
        response += "• **Connect to bigger picture**: What impact do you want to make?\n"
        response += "• **Stay authentic**: Be yourself, not who you think they want\n\n"
        response += "What specific essay prompt are you working on?"

        return {
            "response": response,
            "agent": "awards",
            "intelligence_used": []  # Would use TYPE-023
        }

    async def _handle_general_awards(self, user_message: str) -> Dict[str, Any]:
        """Handle general awards queries"""
        intelligence_logger.agent_logger.info("→ Handling general awards query...")

        response = "I help you find and win competitions and awards!\n\n"
        response += "**I can help you:**\n"
        response += "• Find competitions matching your interests\n"
        response += "• Develop application strategies\n"
        response += "• Write compelling essays\n"
        response += "• Track deadlines and requirements\n"
        response += "• Estimate your chances of winning\n\n"
        response += "What would you like to work on?"

        return {
            "response": response,
            "agent": "awards",
            "intelligence_used": []
        }

    async def _store_recommendations(self, recommendations: List[Dict[str, Any]]):
        """Store award recommendations to memory"""
        try:
            await self.memory.warm.store_fact(
                tier=2,
                category="awards",
                fact_type="recommendations",
                value={
                    "recommendations": recommendations,
                    "generated_at": time.time(),
                    "count": len(recommendations)
                },
                confidence=0.9,
                evidence="Generated by Awards Agent",
                source_message="Award discovery"
            )

            intelligence_logger.agent_logger.info("  Award recommendations stored")

        except Exception as e:
            intelligence_logger.agent_logger.error(f"  Failed to store recommendations: {e}")

    async def cleanup(self):
        """Clean up resources"""
        intelligence_logger.agent_logger.info("Awards Agent cleanup")
        await super().cleanup()
