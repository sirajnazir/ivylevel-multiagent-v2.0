"""
Intelligence Integration Layer for Assessment Agent

This module bridges the gap between Assessment Agent and IvyLevel Intelligence:
1. Injects Jenny's tone profile into system prompts
2. Provides phase-specific coaching guidance
3. Supplies silver bullets and frameworks
4. Enhances generic prompts with real coaching intelligence

CRITICAL: This is what transforms generic AI into Jenny's coaching voice.
Without this, Assessment Agent is just ChatGPT with a college admissions prompt.
"""

import logging
from typing import Dict, Any, Optional, List

from intelligence.loaders import (
    get_chip_loader,
    get_eq_chip_loader,
    get_coaching_intelligence_loader
)

logger = logging.getLogger(__name__)


class IntelligenceIntegration:
    """
    Provides intelligence-enhanced prompts and guidance to Assessment Agent

    Usage:
        integration = IntelligenceIntegration()

        # Enhance system prompt with Jenny's tone
        enhanced_prompt = integration.enhance_system_prompt(
            base_prompt="You are Coach Jenny...",
            phase=1,
            layer=3
        )

        # Get coaching guidance for current situation
        guidance = integration.get_coaching_guidance(
            phase=1,
            layer=3,
            facts_collected=15
        )
    """

    def __init__(self):
        """Initialize with intelligence loaders"""
        try:
            self.chip_loader = get_chip_loader()
            self.eq_loader = get_eq_chip_loader()
            self.coaching_loader = get_coaching_intelligence_loader()

            # Get Jenny's tone profile
            self.jenny_tone = self.coaching_loader.get_jenny_tone_profile()

            # Get warmth and celebration examples
            self.warmth_examples = self.coaching_loader.get_warmth_examples()
            self.celebration_examples = self.coaching_loader.get_celebration_examples()

            logger.info("[INTEL_INTEGRATION] ✓ Intelligence integration initialized")
            logger.info(f"[INTEL_INTEGRATION] Jenny tone profile loaded: {len(self.jenny_tone)} keys")
            logger.info(f"[INTEL_INTEGRATION] Warmth examples: {len(self.warmth_examples)}")
            logger.info(f"[INTEL_INTEGRATION] Celebration examples: {len(self.celebration_examples)}")

        except Exception as e:
            logger.error(f"[INTEL_INTEGRATION] Failed to initialize: {e}")
            # Graceful degradation - agent still works without intelligence
            self.chip_loader = None
            self.eq_loader = None
            self.coaching_loader = None
            self.jenny_tone = {}
            self.warmth_examples = []
            self.celebration_examples = []

    def enhance_system_prompt(
        self,
        base_prompt: str,
        phase: int,
        layer: int,
        facts_collected: int = 0,
        tracer: Optional[Any] = None
    ) -> str:
        """
        Enhance base system prompt with Jenny's coaching intelligence

        Args:
            base_prompt: Generic system prompt
            phase: Current phase (1-4)
            layer: Current layer (1-27)
            facts_collected: Number of facts collected so far
            tracer: Optional DebugTracer for intelligence tracking (v1.5)

        Returns:
            Enhanced prompt with Jenny's tone, frameworks, and guidance
        """
        if not self.coaching_loader:
            return base_prompt  # Graceful degradation

        try:
            # Get phase-specific guidance
            phase_map = {
                1: "P1-FOUNDATION",
                2: "P2-NARRATIVE",
                3: "P3-JUNIOR",
                4: "P4-ACTION"
            }

            phase_key = phase_map.get(phase, "P1-FOUNDATION")
            phase_guidance = self.coaching_loader.get_phase_guidance(phase_key)

            # v1.5: Track EQ profile application
            if tracer and self.jenny_tone:
                tracer.log_eq_profile_application(
                    warmth_freq=self.jenny_tone.get("warmth_frequency", 0),
                    celebration_freq=self.jenny_tone.get("celebration_frequency", 0),
                    specificity_freq=self.jenny_tone.get("specificity_frequency", 0)
                )

            # Build Jenny's tone profile section
            tone_section = self._build_tone_section()

            # Build coaching frameworks section (with tracking)
            frameworks_section = self._build_frameworks_section(phase, tracer)

            # Build phase-specific guidance section (with tracking)
            phase_section = self._build_phase_section(phase_guidance, tracer)

            # Combine all sections
            enhanced_prompt = f"""{base_prompt}

═══════════════════════════════════════════════════════════════════════════
JENNY'S COACHING INTELLIGENCE
═══════════════════════════════════════════════════════════════════════════

{tone_section}

{frameworks_section}

{phase_section}

═══════════════════════════════════════════════════════════════════════════

Apply this coaching intelligence to your response. Sound like Jenny, not ChatGPT.
"""

            logger.debug(f"[INTEL_INTEGRATION] ✓ Enhanced prompt: {len(enhanced_prompt)} chars")

            # v1.5: Track intelligence type execution
            if tracer:
                tracer.log_intelligence_type(
                    intel_type="INTEL_INTEGRATION",
                    intel_description="Prompt enhancement with Jenny's coaching intelligence",
                    result_summary=f"Enhanced {len(base_prompt)} char prompt to {len(enhanced_prompt)} chars"
                )

            return enhanced_prompt

        except Exception as e:
            logger.error(f"[INTEL_INTEGRATION] Error enhancing prompt: {e}")
            return base_prompt  # Graceful degradation

    def _build_tone_section(self) -> str:
        """Build Jenny's tone profile section"""
        if not self.jenny_tone:
            return ""

        warmth_freq = self.jenny_tone.get("warmth_frequency", 0)
        celebration_freq = self.jenny_tone.get("celebration_frequency", 0)
        specificity_freq = self.jenny_tone.get("specificity_frequency", 0)

        # Get example phrases
        warmth_ex = self.warmth_examples[:3] if self.warmth_examples else []
        celebration_ex = self.celebration_examples[:3] if self.celebration_examples else []

        tone_section = f"""📊 JENNY'S TONE PROFILE (from 102 EQ analyses, 2 years of coaching):

Emotional Intelligence Frequencies:
- Warmth: {warmth_freq:.1%} of utterances
- Celebration: {celebration_freq:.1%} of utterances
- Specificity: {specificity_freq:.1%} of utterances

Example Warmth Phrases:
"""
        for ex in warmth_ex:
            tone_section += f'  • "{ex}"\n'

        if celebration_ex:
            tone_section += "\nExample Celebration Phrases:\n"
            for ex in celebration_ex:
                tone_section += f'  • "{ex}"\n'

        tone_section += """
KEY TONE RULES:
- Be specific, not generic ("your film project" not "your project")
- Celebrate wins authentically, not performatively
- Use warmth to build rapport, not to manipulate
- Ask questions that show you're listening
- Reference what student shared previously
"""

        return tone_section

    def _build_frameworks_section(self, phase: int, tracer: Optional[Any] = None) -> str:
        """Build coaching frameworks section"""
        if not self.coaching_loader:
            return ""

        # Get frameworks relevant to this phase
        if phase == 1:
            # Phase 1: Assessment frameworks
            frameworks = self.coaching_loader.get_frameworks_by_category("assessment")
        elif phase == 2:
            # Phase 2: Narrative frameworks
            frameworks = self.coaching_loader.get_frameworks_by_category("assessment")
        elif phase == 3:
            # Phase 3: Decision-making frameworks
            frameworks = self.coaching_loader.get_frameworks_by_category("decision_making")
        else:
            # Phase 4: Action planning
            frameworks = []

        if not frameworks:
            return ""

        section = "🎯 AVAILABLE COACHING FRAMEWORKS:\n\n"

        for framework in frameworks[:3]:  # Limit to top 3 to avoid prompt bloat
            # v1.5: Track framework application
            if tracer:
                tracer.log_framework_application(
                    framework_name=framework.framework_name,
                    framework_description=framework.when_to_use
                )

            section += f"**{framework.framework_name}**\n"
            section += f"When to use: {framework.when_to_use}\n"
            section += "Steps:\n"
            for step in framework.steps:
                section += f"  {step}\n"
            section += "\n"

        return section

    def _build_phase_section(self, phase_guidance, tracer: Optional[Any] = None) -> str:
        """Build phase-specific guidance section"""
        if not phase_guidance:
            return ""

        section = f"""🗺️  PHASE GUIDANCE: {phase_guidance.phase_name}

Focus: {phase_guidance.key_focus}

Common Challenges in This Phase:
"""
        for challenge in phase_guidance.common_challenges:
            section += f"  • {challenge}\n"

        section += "\nCoaching Approaches:\n"
        for approach in phase_guidance.coaching_approaches:
            section += f"  • {approach}\n"

        # Add silver bullets if available
        if phase_guidance.silver_bullets:
            section += f"\n💡 {len(phase_guidance.silver_bullets)} Silver Bullets Available:\n"
            for bullet in phase_guidance.silver_bullets[:3]:  # Show top 3
                # v1.5: Track chip usage
                if tracer:
                    tracer.log_chip_usage(
                        chip_id=bullet.chip_id if hasattr(bullet, 'chip_id') else bullet.source_week,
                        silver_bullet_title=bullet.title,
                        source_week=bullet.source_week
                    )
                    tracer.log_provenance(
                        source_type="KB Chip",
                        source_reference=bullet.source_week,
                        content_summary=bullet.title
                    )

                section += f"  • {bullet.title}\n"

        return section

    def get_coaching_for_situation(self, situation: str) -> Dict[str, Any]:
        """
        Get coaching guidance for a specific situation

        Args:
            situation: E.g., "student_stuck_on_essay", "test_retake_decision"

        Returns:
            Dictionary with frameworks, examples, and guidance
        """
        if not self.coaching_loader:
            return {}

        return self.coaching_loader.get_coaching_for_situation(situation)

    def get_silver_bullets_for_phase(self, phase: int) -> List:
        """Get silver bullets relevant to current phase"""
        if not self.chip_loader:
            return []

        phase_map = {
            1: "P1-FOUNDATION",
            2: "P2-NARRATIVE",
            3: "P3-JUNIOR",
            4: "P4-ACTION"
        }

        phase_key = phase_map.get(phase, "P1-FOUNDATION")
        return self.chip_loader.get_silver_bullets_by_phase(phase_key)

    def search_intelligence(self, query: str) -> Dict[str, Any]:
        """
        Search across all intelligence for a query

        Args:
            query: Search term (e.g., "SAT", "essay", "awards")

        Returns:
            Dictionary with matching silver bullets, frameworks, examples
        """
        if not self.coaching_loader:
            return {}

        return self.coaching_loader.search_coaching(query)

    def get_stats(self) -> Dict[str, Any]:
        """Get intelligence integration statistics"""
        if not self.coaching_loader:
            return {"error": "Intelligence not loaded"}

        return self.coaching_loader.get_stats()


# Global singleton
_intelligence_integration: Optional[IntelligenceIntegration] = None


def get_intelligence_integration() -> IntelligenceIntegration:
    """Get global IntelligenceIntegration singleton"""
    global _intelligence_integration
    if _intelligence_integration is None:
        _intelligence_integration = IntelligenceIntegration()
    return _intelligence_integration
