"""
TYPE-081: IQ/EQ/Communication Intelligence

Analyzes conversation to score:
- IQ indicators (analytical depth, problem-solving, strategic thinking)
- EQ indicators (self-awareness, empathy, social calibration)
- Communication style (direct/indirect, verbose/concise, formal/casual)

This intelligence type runs every 5-10 messages to continuously assess
the student's cognitive and emotional intelligence patterns.
"""

from typing import Dict, List, Optional
from utils.claude_client import get_claude_client
import json


class IntelligenceScoring:
    """TYPE-081: IQ/EQ/Communication Intelligence"""

    def __init__(self, tracer):
        self.claude = get_claude_client()
        self.tracer = tracer
        self.name = "TYPE-081"
        self.description = "IQ/EQ/Communication Intelligence Scoring"

    async def score_intelligence(
        self,
        conversation_history: List[Dict],
        facts_collected: List[Dict]
    ) -> Optional[Dict]:
        """
        Score IQ, EQ, and Communication style based on conversation analysis

        Args:
            conversation_history: Full conversation between agent and student
            facts_collected: All facts extracted so far

        Returns:
            Dict with iq_score, eq_score, communication_style, or None if error
        """

        self.tracer.log('INTEL', f'Executing {self.name}: {self.description}')

        # Build context from conversation
        conversation_text = self._build_conversation_context(conversation_history)
        facts_text = self._build_facts_context(facts_collected)

        # Skip if not enough data
        if len(conversation_history) < 3:
            self.tracer.log('INTEL', f'✗ {self.name} skipped: Not enough conversation data')
            return None

        try:
            result = self.claude.chat_with_json(
                system="""You are an expert psychologist analyzing student intelligence and communication patterns.

Score the following dimensions on a 0-10 scale based on the conversation:

**IQ INDICATORS:**
- Analytical Depth: How deeply do they think about problems? Do they break things down?
- Problem Solving: Do they show logical reasoning and structured thinking?
- Strategic Thinking: Do they plan ahead, see patterns, connect ideas?

**EQ INDICATORS:**
- Self-Awareness: Do they understand their strengths/weaknesses? Are they reflective?
- Empathy: Do they consider others' perspectives and feelings?
- Social Calibration: Do they read social cues well? Adjust communication style?

**COMMUNICATION STYLE:**
- Directness: Direct/blunt (8-10) vs Indirect/diplomatic (0-3)
- Verbosity: Concise/brief (0-3) vs Verbose/detailed (8-10)
- Formality: Casual/relaxed (0-3) vs Formal/professional (8-10)

**SCORING RULES:**
- Use full 0-10 range
- Provide specific evidence from conversation
- Be objective - high scores are rare
- 7+ = Strong, 5-7 = Moderate, 3-5 = Developing, 0-3 = Limited

Respond with ONLY valid JSON (no markdown):
{
  "iq_score": {
    "overall": 7.5,
    "analytical_depth": {"score": 8.0, "evidence": "Specific quote or behavior"},
    "problem_solving": {"score": 7.5, "evidence": "Specific quote or behavior"},
    "strategic_thinking": {"score": 7.0, "evidence": "Specific quote or behavior"}
  },
  "eq_score": {
    "overall": 6.5,
    "self_awareness": {"score": 7.0, "evidence": "Specific quote or behavior"},
    "empathy": {"score": 6.0, "evidence": "Specific quote or behavior"},
    "social_calibration": {"score": 6.5, "evidence": "Specific quote or behavior"}
  },
  "communication_style": {
    "directness": {"score": 6, "label": "Moderately Direct"},
    "verbosity": {"score": 4, "label": "Balanced"},
    "formality": {"score": 3, "label": "Casual"},
    "summary": "Brief description of communication pattern"
  }
}""",
                messages=[
                    {"role": "user", "content": f"""Analyze this student's intelligence and communication style.

CONVERSATION (recent messages):
{conversation_text}

FACTS COLLECTED ABOUT STUDENT:
{facts_text}

Score their IQ indicators, EQ indicators, and communication style."""}
                ],
                max_tokens=2000
            )

            # Validate result structure
            if not self._validate_result(result):
                raise ValueError("Invalid intelligence scoring result structure")

            # Log scores to debug traces
            iq = result["iq_score"]["overall"]
            eq = result["eq_score"]["overall"]
            comm = result["communication_style"]["summary"]

            self.tracer.log('IQ', f'Overall IQ Score: {iq}/10')
            self.tracer.log('IQ', f'  ├─ Analytical Depth: {result["iq_score"]["analytical_depth"]["score"]}/10')
            self.tracer.log('IQ', f'  ├─ Problem Solving: {result["iq_score"]["problem_solving"]["score"]}/10')
            self.tracer.log('IQ', f'  └─ Strategic Thinking: {result["iq_score"]["strategic_thinking"]["score"]}/10')

            self.tracer.log('EQ', f'Overall EQ Score: {eq}/10')
            self.tracer.log('EQ', f'  ├─ Self-Awareness: {result["eq_score"]["self_awareness"]["score"]}/10')
            self.tracer.log('EQ', f'  ├─ Empathy: {result["eq_score"]["empathy"]["score"]}/10')
            self.tracer.log('EQ', f'  └─ Social Calibration: {result["eq_score"]["social_calibration"]["score"]}/10')

            self.tracer.log('COMM', f'Communication Style: {comm}')
            self.tracer.log('COMM', f'  ├─ Directness: {result["communication_style"]["directness"]["label"]}')
            self.tracer.log('COMM', f'  ├─ Verbosity: {result["communication_style"]["verbosity"]["label"]}')
            self.tracer.log('COMM', f'  └─ Formality: {result["communication_style"]["formality"]["label"]}')

            self.tracer.log('INTEL', f'✓ {self.name} execution complete')

            return result

        except Exception as e:
            self.tracer.log('INTEL', f'✗ {self.name} failed: {str(e)}')
            return None

    def _build_conversation_context(self, conversation_history: List[Dict]) -> str:
        """Build readable conversation context for analysis"""

        # Take last 10 messages to keep context manageable
        recent_messages = conversation_history[-10:] if len(conversation_history) > 10 else conversation_history

        lines = []
        for msg in recent_messages:
            role = "Agent" if msg.get("role") == "assistant" else "Student"
            content = msg.get("content", "")
            lines.append(f"{role}: {content}")

        return "\n\n".join(lines)

    def _build_facts_context(self, facts_collected: List[Dict]) -> str:
        """Build readable facts context"""

        if not facts_collected:
            return "No facts collected yet."

        lines = []
        for fact in facts_collected:
            category = fact.get("category", "unknown")
            fact_type = fact.get("fact_type", "unknown")
            value = fact.get("value", "")
            lines.append(f"- {category}.{fact_type} = {value}")

        return "\n".join(lines)

    def _validate_result(self, result: Dict) -> bool:
        """Validate intelligence scoring result structure"""

        required_keys = ["iq_score", "eq_score", "communication_style"]

        if not all(key in result for key in required_keys):
            return False

        # Validate IQ score structure
        iq_keys = ["overall", "analytical_depth", "problem_solving", "strategic_thinking"]
        if not all(key in result["iq_score"] for key in iq_keys):
            return False

        # Validate EQ score structure
        eq_keys = ["overall", "self_awareness", "empathy", "social_calibration"]
        if not all(key in result["eq_score"] for key in eq_keys):
            return False

        # Validate communication style
        comm_keys = ["directness", "verbosity", "formality", "summary"]
        if not all(key in result["communication_style"] for key in comm_keys):
            return False

        return True


# Factory function for easy integration
def create_intelligence_scoring(tracer):
    """Factory function to create IntelligenceScoring instance"""
    return IntelligenceScoring(tracer)
