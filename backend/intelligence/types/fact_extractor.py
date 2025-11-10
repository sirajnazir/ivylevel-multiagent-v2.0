"""TYPE-085: Fact Extractor - THE MOST CRITICAL INTELLIGENCE TYPE

This is where the magic happens. Without this, the system is just a chatbot.
With this, it becomes an intelligent coach that builds a student profile.
"""

from typing import Dict, List, Any
from backend.intelligence.types.base import BaseIntelligenceType
from anthropic import Anthropic
import os
import time
import json
from dotenv import load_dotenv
from backend.utils.logger import intelligence_logger

# Load environment variables
load_dotenv()

class FactExtractor(BaseIntelligenceType):
    """TYPE-085: Extract structured facts from messages"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-085",
            name="Fact Extractor",
            description="Extracts structured facts from student messages"
        )
        self.anthropic = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

        # Fact categories (from Jenny's coaching methodology)
        self.categories = {
            "profile": ["grade", "gpa", "test_scores", "school", "graduation_year"],
            "activities": ["extracurricular", "leadership", "awards", "competitions", "duration", "impact"],
            "context": ["family", "location", "resources", "constraints"],
            "interests": ["academic_interests", "career_goals", "passions"],
            "psychology": ["motivations", "fears", "dreams", "challenges"]
        }

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract facts from message

        Input:
            - message: str
            - conversation_history: List[Dict]
            - student_id: str

        Output:
            - facts: List[Dict]
            - extraction_count: int
        """
        start_time = time.time()

        message = input_data.get("message", "")

        # Build extraction prompt
        prompt = self._build_extraction_prompt(message)

        # Call Claude
        response = self.anthropic.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}]
        )

        # Parse response
        facts = self._parse_extraction_response(response.content[0].text, message)

        execution_time = time.time() - start_time

        # Log extraction
        intelligence_logger.log_fact_extraction(
            student_id=input_data.get("student_id", "unknown"),
            message=message,
            facts_extracted=facts,
            extraction_time=execution_time
        )

        return {
            "facts": facts,
            "extraction_count": len(facts)
        }

    def _build_extraction_prompt(self, message: str) -> str:
        """Build fact extraction prompt"""

        prompt = f"""Extract ALL facts from this student message.

Student message: "{message}"

For each fact, provide:
- category: One of {list(self.categories.keys())}
- tier: Priority (1=highest, 5=lowest)
- fact_type: Specific type
- value: The fact
- confidence: 0.0-1.0
- evidence: Exact quote

TIER RULES:
- Tier 1: Core profile (GPA, test scores, grade level)
- Tier 2: Major activities, leadership roles
- Tier 3: Supporting details, interests
- Tier 4: Context, background
- Tier 5: Soft facts, motivations

Respond with ONLY JSON array:
[
  {{
    "category": "activities",
    "tier": 2,
    "fact_type": "extracurricular",
    "value": "game development",
    "confidence": 0.95,
    "evidence": "Been developing games since middle school"
  }}
]

Extract now:"""

        return prompt

    def _parse_extraction_response(self, response_text: str, original_message: str) -> List[Dict[str, Any]]:
        """Parse Claude's response"""
        try:
            # Remove markdown
            text = response_text.strip()
            if text.startswith("```json"):
                text = text[7:]
            if text.startswith("```"):
                text = text[3:]
            if text.endswith("```"):
                text = text[:-3]
            text = text.strip()

            # Parse JSON
            facts = json.loads(text)

            # Validate
            validated = []
            for fact in facts:
                if self._validate_fact(fact):
                    fact["source_message"] = original_message
                    validated.append(fact)

            return validated

        except Exception as e:
            intelligence_logger.intelligence_logger.error(f"Parse error: {e}")
            return []

    def _validate_fact(self, fact: Dict[str, Any]) -> bool:
        """Validate extracted fact"""
        required = ["category", "tier", "fact_type", "value", "confidence"]

        if not all(field in fact for field in required):
            return False

        if fact["category"] not in self.categories:
            return False

        if not (1 <= fact["tier"] <= 5):
            return False

        if not (0.0 <= fact["confidence"] <= 1.0):
            return False

        return True
