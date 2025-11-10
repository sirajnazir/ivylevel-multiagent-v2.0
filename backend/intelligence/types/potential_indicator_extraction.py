"""TYPE-083: Potential Indicator Extraction

Extracts indicators of student's future potential beyond current achievements:
- Intellectual Curiosity: Self-directed learning, deep questions, broad interests
- Growth Trajectory: Rate of improvement, learning velocity, skill acquisition
- Resilience: Response to setbacks, persistence, adaptation
- Leadership Potential: Natural influence, initiative, responsibility
- Authenticity: Genuine vs performative interests, passion depth

This intelligence looks for SIGNALS in conversation and facts that indicate
potential for future success beyond what grades/scores show.
"""

from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType
import time
from backend.utils.logger import intelligence_logger
import re

class PotentialIndicatorExtraction(BaseIntelligenceType):
    """TYPE-083: Potential Indicator Extraction"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-083",
            name="Potential Indicator Extraction",
            description="Extracts indicators of future potential beyond current achievements"
        )

        # Keywords/phrases that signal each indicator type
        self.curiosity_signals = [
            # Self-directed learning
            r"\b(taught myself|self-taught|learned on my own|independently studied)\b",
            r"\b(online course|mooc|coursera|edx|khan academy)\b",
            r"\b(read about|researched|explored|dove into)\b",
            r"\b(fascinated by|curious about|interested in understanding)\b",

            # Deep questions
            r"\b(why does|how does|what if|wondered about)\b",
            r"\b(deep dive|went deeper|wanted to understand)\b",

            # Broad interests
            r"\b(also interested in|additionally|diverse interests)\b",
            r"\b(connects to|relates to|see connections)\b"
        ]

        self.growth_signals = [
            # Improvement trajectory
            r"\b(improved from|went from|started at .+ now)\b",
            r"\b(growth|progress|advanced|developed)\b",
            r"\b(learned|mastered|got better at)\b",

            # Skill acquisition
            r"\b(picked up|acquired|developed skill)\b",
            r"\b(taught myself|self-taught)\b",

            # Rate indicators
            r"\b(quickly|rapidly|fast learner|accelerated)\b",
            r"\b(within .+ months|in just|only took)\b"
        ]

        self.resilience_signals = [
            # Setback mentions
            r"\b(failed|struggled|difficulty|challenge|obstacle)\b",
            r"\b(didn't make|rejected|cut from|lost)\b",
            r"\b(setback|hardship|adversity)\b",

            # Recovery/persistence
            r"\b(but then|however|kept trying|persevered|persisted)\b",
            r"\b(tried again|came back|recovered|bounced back)\b",
            r"\b(learned from|adapted|adjusted|overcame)\b",
            r"\b(didn't give up|kept going|pushed through)\b"
        ]

        self.leadership_signals = [
            # Initiative
            r"\b(started|founded|created|launched|initiated)\b",
            r"\b(organized|coordinated|led|directed)\b",
            r"\b(took charge|stepped up|took initiative)\b",

            # Influence
            r"\b(convinced|persuaded|inspired|motivated)\b",
            r"\b(team followed|people listened|gained support)\b",

            # Responsibility
            r"\b(responsible for|in charge of|managed|oversaw)\b",
            r"\b(mentor|teach|train|guide others)\b"
        ]

        self.authenticity_signals = [
            # Genuine passion
            r"\b(love|passion|excited about|can't stop)\b",
            r"\b(spend hours|lose track of time|wake up thinking)\b",
            r"\b(not for college|not for resume|just because)\b",

            # Depth indicators
            r"\b(since childhood|for years|always been)\b",
            r"\b(deeply|truly|genuinely|authentically)\b",

            # Personal connection
            r"\b(matters to me|care about|important to me)\b",
            r"\b(changed my perspective|opened my eyes)\b"
        ]

        # Anti-signals (indicate performative behavior)
        self.performative_signals = [
            r"\b(for college|for resume|to look good)\b",
            r"\b(my parents wanted|was told to|supposed to)\b",
            r"\b(just joined|only did|briefly tried)\b"
        ]

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract potential indicators from facts and conversation

        Input:
            - facts: List[Dict] - All collected facts
            - conversation_history: List[Dict] - Full conversation
            - student_id: str

        Output:
            - triggered: bool
            - data: {
                overall_potential: float (0.0-1.0),
                indicators: {
                    intellectual_curiosity: {score: float, signals: List[str], evidence: List[str]},
                    growth_trajectory: {...},
                    resilience: {...},
                    leadership_potential: {...},
                    authenticity: {...}
                },
                narrative_hooks: List[str],
                red_flags: List[str],
                confidence: float
            }
        """
        start_time = time.time()

        facts = input_data.get("facts", [])
        conversation_history = input_data.get("conversation_history", [])
        student_id = input_data.get("student_id", "unknown")

        # Combine all text for analysis
        all_text = self._combine_text_sources(facts, conversation_history)

        # Extract each indicator
        curiosity = self._extract_curiosity_indicators(all_text, facts)
        growth = self._extract_growth_indicators(all_text, facts)
        resilience = self._extract_resilience_indicators(all_text, facts)
        leadership = self._extract_leadership_indicators(all_text, facts)
        authenticity = self._extract_authenticity_indicators(all_text, facts)

        # Calculate overall potential (weighted average)
        overall_potential = self._calculate_overall_potential({
            "curiosity": curiosity,
            "growth": growth,
            "resilience": resilience,
            "leadership": leadership,
            "authenticity": authenticity
        })

        # Extract narrative hooks (strong stories for essays)
        narrative_hooks = self._extract_narrative_hooks(
            curiosity, growth, resilience, leadership, authenticity
        )

        # Detect red flags (performative behavior)
        red_flags = self._detect_red_flags(all_text)

        # Calculate confidence based on data availability
        confidence = self._calculate_confidence(facts, conversation_history)

        result = {
            "triggered": True,
            "data": {
                "overall_potential": round(overall_potential, 2),
                "indicators": {
                    "intellectual_curiosity": curiosity,
                    "growth_trajectory": growth,
                    "resilience": resilience,
                    "leadership_potential": leadership,
                    "authenticity": authenticity
                },
                "narrative_hooks": narrative_hooks,
                "red_flags": red_flags,
                "confidence": round(confidence, 2),
                "execution_time": time.time() - start_time
            }
        }

        # Log extraction
        intelligence_logger.log_intelligence_execution(
            type_code=self.type_code,
            input_data={
                "fact_count": len(facts),
                "conversation_turns": len(conversation_history)
            },
            output_data=result["data"],
            execution_time=time.time() - start_time,
            student_id=student_id
        )

        return result

    def _combine_text_sources(
        self,
        facts: List[Dict],
        conversation: List[Dict]
    ) -> str:
        """Combine all text sources for analysis"""
        text_parts = []

        # Add fact values
        for fact in facts:
            if "value" in fact:
                text_parts.append(str(fact["value"]))
            if "evidence" in fact:
                text_parts.append(str(fact["evidence"]))

        # Add conversation messages
        for turn in conversation:
            if "user" in turn:
                text_parts.append(turn["user"])
            if "assistant" in turn:
                text_parts.append(turn["assistant"])

        return " ".join(text_parts).lower()

    def _extract_curiosity_indicators(
        self,
        text: str,
        facts: List[Dict]
    ) -> Dict[str, Any]:
        """Extract intellectual curiosity indicators"""
        signals_found = []
        evidence = []

        # Check for curiosity signal patterns
        for pattern in self.curiosity_signals:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                # Extract context around match (30 chars before/after)
                start = max(0, match.start() - 30)
                end = min(len(text), match.end() + 30)
                context = text[start:end].strip()

                signals_found.append(match.group())
                evidence.append(context)

        # Look for self-directed learning in facts
        self_directed_facts = [
            f for f in facts
            if any(keyword in str(f.get("value", "")).lower()
                   for keyword in ["self-taught", "online course", "independently"])
        ]

        # Calculate score (0.0-1.0)
        signal_count = len(signals_found)
        fact_bonus = len(self_directed_facts) * 0.1

        score = min(1.0, (signal_count * 0.15) + fact_bonus)

        return {
            "score": round(score, 2),
            "signal_count": signal_count,
            "signals": signals_found[:5],  # Top 5 signals
            "evidence": evidence[:3],  # Top 3 evidence snippets
            "facts_supporting": len(self_directed_facts)
        }

    def _extract_growth_indicators(
        self,
        text: str,
        facts: List[Dict]
    ) -> Dict[str, Any]:
        """Extract growth trajectory indicators"""
        signals_found = []
        evidence = []

        for pattern in self.growth_signals:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                start = max(0, match.start() - 30)
                end = min(len(text), match.end() + 30)
                context = text[start:end].strip()

                signals_found.append(match.group())
                evidence.append(context)

        # Look for improvement in facts (GPA trajectory, skill progression)
        improvement_facts = [
            f for f in facts
            if any(keyword in str(f.get("value", "")).lower()
                   for keyword in ["improved", "from", "to", "progress"])
        ]

        signal_count = len(signals_found)
        fact_bonus = len(improvement_facts) * 0.12

        score = min(1.0, (signal_count * 0.15) + fact_bonus)

        return {
            "score": round(score, 2),
            "signal_count": signal_count,
            "signals": signals_found[:5],
            "evidence": evidence[:3],
            "facts_supporting": len(improvement_facts)
        }

    def _extract_resilience_indicators(
        self,
        text: str,
        facts: List[Dict]
    ) -> Dict[str, Any]:
        """Extract resilience indicators"""
        signals_found = []
        evidence = []

        for pattern in self.resilience_signals:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                start = max(0, match.start() - 30)
                end = min(len(text), match.end() + 30)
                context = text[start:end].strip()

                signals_found.append(match.group())
                evidence.append(context)

        # Resilience is about setback + recovery pattern
        setback_words = ["failed", "struggled", "rejected", "didn't make", "cut from", "lost", "setback", "hardship", "adversity", "difficulty", "challenge", "obstacle"]
        recovery_words = ["overcame", "persevered", "kept", "tried again", "came back", "recovered", "bounced back", "learned from", "adapted", "adjusted", "give up", "kept going", "pushed through", "but then", "however"]

        setback_count = sum(1 for s in signals_found
                           if any(word in s.lower() for word in setback_words))
        recovery_count = sum(1 for s in signals_found
                            if any(word in s.lower() for word in recovery_words))

        # High resilience = mentions setbacks AND recovery
        if setback_count > 0 and recovery_count > 0:
            score = min(1.0, 0.4 + (recovery_count * 0.2))
        else:
            score = 0.0

        return {
            "score": round(score, 2),
            "signal_count": len(signals_found),
            "signals": signals_found[:5],
            "evidence": evidence[:3],
            "setback_mentions": setback_count,
            "recovery_mentions": recovery_count
        }

    def _extract_leadership_indicators(
        self,
        text: str,
        facts: List[Dict]
    ) -> Dict[str, Any]:
        """Extract leadership potential indicators"""
        signals_found = []
        evidence = []

        for pattern in self.leadership_signals:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                start = max(0, match.start() - 30)
                end = min(len(text), match.end() + 30)
                context = text[start:end].strip()

                signals_found.append(match.group())
                evidence.append(context)

        # Look for leadership roles in facts
        leadership_facts = [
            f for f in facts
            if f.get("category") == "activities" and
               any(keyword in str(f.get("value", "")).lower()
                   for keyword in ["president", "captain", "founder", "founded", "lead"])
        ]

        signal_count = len(signals_found)
        fact_bonus = len(leadership_facts) * 0.15

        score = min(1.0, (signal_count * 0.12) + fact_bonus)

        return {
            "score": round(score, 2),
            "signal_count": signal_count,
            "signals": signals_found[:5],
            "evidence": evidence[:3],
            "facts_supporting": len(leadership_facts)
        }

    def _extract_authenticity_indicators(
        self,
        text: str,
        facts: List[Dict]
    ) -> Dict[str, Any]:
        """Extract authenticity indicators (genuine vs performative)"""
        genuine_signals = []
        performative_signals = []
        evidence = []

        # Find genuine passion signals
        for pattern in self.authenticity_signals:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                start = max(0, match.start() - 30)
                end = min(len(text), match.end() + 30)
                context = text[start:end].strip()

                genuine_signals.append(match.group())
                evidence.append(context)

        # Find performative signals (red flags)
        for pattern in self.performative_signals:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                performative_signals.append(match.group())

        # Score: genuine signals boost, performative signals penalize
        genuine_count = len(genuine_signals)
        performative_count = len(performative_signals)

        score = max(0.0, min(1.0, (genuine_count * 0.2) - (performative_count * 0.3)))

        return {
            "score": round(score, 2),
            "genuine_signals": genuine_count,
            "performative_signals": performative_count,
            "signals": genuine_signals[:5],
            "evidence": evidence[:3],
            "authenticity_level": "High" if score >= 0.6 else "Medium" if score >= 0.3 else "Low"
        }

    def _calculate_overall_potential(
        self,
        indicators: Dict[str, Dict]
    ) -> float:
        """Calculate overall potential score (weighted average)"""
        weights = {
            "curiosity": 0.25,      # 25% - most important for college success
            "authenticity": 0.25,   # 25% - distinguishes real passion
            "growth": 0.20,         # 20% - shows trajectory
            "resilience": 0.15,     # 15% - predicts persistence
            "leadership": 0.15      # 15% - shows impact potential
        }

        weighted_sum = sum(
            indicators[key]["score"] * weights[key]
            for key in weights.keys()
        )

        return weighted_sum

    def _extract_narrative_hooks(
        self,
        curiosity: Dict,
        growth: Dict,
        resilience: Dict,
        leadership: Dict,
        authenticity: Dict
    ) -> List[str]:
        """Extract strong narrative hooks for essays"""
        hooks = []

        # High curiosity = intellectual journey narrative
        if curiosity["score"] >= 0.6:
            hooks.append("Intellectual journey: Self-directed learning and deep curiosity")

        # Resilience = overcoming obstacles narrative
        if resilience["score"] >= 0.6:
            hooks.append("Overcoming adversity: Setback and recovery story")

        # Leadership = impact narrative
        if leadership["score"] >= 0.6:
            hooks.append("Leadership impact: Initiative and influence on others")

        # Growth = transformation narrative
        if growth["score"] >= 0.6:
            hooks.append("Personal growth: Dramatic improvement trajectory")

        # High authenticity = passion narrative
        if authenticity["score"] >= 0.7:
            hooks.append("Authentic passion: Deep, genuine interest beyond resume")

        return hooks

    def _detect_red_flags(self, text: str) -> List[str]:
        """Detect red flags (performative behavior)"""
        flags = []

        # Check for performative signals
        for pattern in self.performative_signals:
            if re.search(pattern, text, re.IGNORECASE):
                flags.append(f"Possible performative motivation detected")
                break

        # Check for lack of depth
        if "briefly" in text or "only did" in text:
            flags.append("Potential lack of depth in activity engagement")

        # Check for external motivation
        if "parents wanted" in text or "was told to" in text:
            flags.append("External rather than internal motivation")

        return flags

    def _calculate_confidence(
        self,
        facts: List[Dict],
        conversation: List[Dict]
    ) -> float:
        """Calculate confidence in potential assessment"""
        # More data = higher confidence
        fact_factor = min(1.0, len(facts) / 50)  # 50 facts = 100% confidence
        conv_factor = min(1.0, len(conversation) / 20)  # 20 turns = 100% confidence

        # Need both facts and conversation for high confidence
        confidence = (fact_factor * 0.6) + (conv_factor * 0.4)

        return confidence
