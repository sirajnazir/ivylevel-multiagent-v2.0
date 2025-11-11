"""
ChipLoader - Loads 281 KB Intelligence Chips (930+ intelligence chips, ~280KB)

Data Source: v10-data/v10-kb-and-eq-chips/kb-chips/
Format: Weekly session markdown files (w001_complete.txt through w093_complete.txt)

Each chip file contains:
- Session Overview (date, week, duration, participants, phase)
- Silver Bullets (coaching breakthroughs)
- Coaching Techniques (Jenny's methods)
- Intelligence Signals (patterns, frameworks, rules)
- Student Responses (emotional markers, resistance patterns)
- Phase Transitions (how Jenny moves students through phases)

CRITICAL: This is the core of IvyLevel's competitive moat.
2 years of coaching intelligence extraction.
"""

import re
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class SilverBullet:
    """A coaching breakthrough discovered in a session"""
    bullet_number: int
    title: str
    discovery: str
    situation: str
    rule: str
    why_matters: str
    application_value: str
    psychology: Optional[str] = None
    strategic_reality: Optional[str] = None
    source_week: int = 0
    source_file: str = ""


@dataclass
class CoachingTechnique:
    """A specific coaching method Jenny uses"""
    technique_name: str
    description: str
    when_to_use: str
    example: str
    source_week: int
    source_file: str


@dataclass
class IntelligenceChip:
    """A complete KB chip from a weekly session"""
    week: int
    phase: str
    date: str
    duration: str
    participants: List[str]
    context: str
    silver_bullets: List[SilverBullet]
    coaching_techniques: List[CoachingTechnique]
    raw_content: str
    file_path: str
    file_size: int


class ChipLoader:
    """
    Loads and parses 281 KB intelligence chips from v10 data

    Usage:
        loader = ChipLoader()
        loader.load_all_chips()

        # Get chips for a specific phase
        p1_chips = loader.get_chips_by_phase("P1-FOUNDATION")

        # Get silver bullets
        bullets = loader.get_all_silver_bullets()

        # Search for specific technique
        results = loader.search_techniques("SAT")
    """

    def __init__(self, data_dir: Optional[Path] = None):
        """
        Initialize chip loader

        Args:
            data_dir: Path to v10-data/v10-kb-and-eq-chips/kb-chips/
                     If None, auto-detects from project structure
        """
        if data_dir is None:
            # Auto-detect from project structure
            project_root = Path(__file__).parent.parent.parent.parent
            data_dir = project_root / "v10-data" / "v10-kb-and-eq-chips" / "kb-chips"

        self.data_dir = Path(data_dir)
        self.chips: Dict[int, IntelligenceChip] = {}
        self.silver_bullets: List[SilverBullet] = []
        self.coaching_techniques: List[CoachingTechnique] = []
        self._loaded = False

        logger.info(f"[CHIP_LOADER] Initialized with data_dir: {self.data_dir}")

    def load_all_chips(self) -> int:
        """
        Load all KB chip files from disk

        Returns:
            Number of chips loaded
        """
        if self._loaded:
            logger.warning("[CHIP_LOADER] Already loaded, skipping")
            return len(self.chips)

        if not self.data_dir.exists():
            logger.error(f"[CHIP_LOADER] Data directory not found: {self.data_dir}")
            return 0

        logger.info(f"[CHIP_LOADER] Loading chips from {self.data_dir}")

        # Find all chip files
        chip_files = sorted(self.data_dir.glob("w*.txt"))
        logger.info(f"[CHIP_LOADER] Found {len(chip_files)} chip files")

        for chip_file in chip_files:
            try:
                chip = self._parse_chip_file(chip_file)
                if chip:
                    self.chips[chip.week] = chip
                    self.silver_bullets.extend(chip.silver_bullets)
                    self.coaching_techniques.extend(chip.coaching_techniques)
            except Exception as e:
                logger.error(f"[CHIP_LOADER] Error loading {chip_file.name}: {e}")

        self._loaded = True

        logger.info(f"""[CHIP_LOADER] ✓ Load complete
  Chips loaded: {len(self.chips)}
  Silver bullets: {len(self.silver_bullets)}
  Coaching techniques: {len(self.coaching_techniques)}
  Total size: {sum(c.file_size for c in self.chips.values()) / 1024:.1f} KB
""")

        return len(self.chips)

    def _parse_chip_file(self, file_path: Path) -> Optional[IntelligenceChip]:
        """
        Parse a single KB chip file

        Expected format:
        # W044 Complete Intel Package
        ## SAT Victory Celebration (1500) & Strategic Consolidation
        ### IvyLevel KB + Index v5.8+ | Phase: P3-JUNIOR

        ---

        ## 📊 **Session Overview**
        - **Date**: April 17, 2024
        - **Week**: 044 of 093
        ...

        ## 🥈 **Silver Bullets Discovered**
        ### 🎯 **Silver Bullet #1: ...**
        ...
        """
        try:
            content = file_path.read_text(encoding='utf-8')
            file_size = file_path.stat().st_size

            # Extract week number from filename
            week_match = re.search(r'w(\d+)', file_path.name)
            if not week_match:
                logger.warning(f"[CHIP_LOADER] Could not extract week from {file_path.name}")
                return None

            week = int(week_match.group(1))

            # Extract phase
            phase_match = re.search(r'Phase:\s*([A-Z0-9\-]+)', content)
            phase = phase_match.group(1) if phase_match else "UNKNOWN"

            # Extract date
            date_match = re.search(r'\*\*Date\*\*:\s*(.+?)(?:\n|$)', content)
            date = date_match.group(1).strip() if date_match else "Unknown"

            # Extract duration
            duration_match = re.search(r'\*\*Duration\*\*:\s*(.+?)(?:\n|$)', content)
            duration = duration_match.group(1).strip() if duration_match else "Unknown"

            # Extract participants
            participants_match = re.search(r'\*\*Participants\*\*:\s*(.+?)(?:\n|$)', content)
            participants = []
            if participants_match:
                participants = [p.strip() for p in participants_match.group(1).split(',')]

            # Extract context
            context_match = re.search(r'\*\*Context\*\*:\s*(.+?)(?:\n|$)', content)
            context = context_match.group(1).strip() if context_match else ""

            # Parse silver bullets
            silver_bullets = self._parse_silver_bullets(content, week, file_path.name)

            # Parse coaching techniques (future enhancement)
            coaching_techniques = []

            chip = IntelligenceChip(
                week=week,
                phase=phase,
                date=date,
                duration=duration,
                participants=participants,
                context=context,
                silver_bullets=silver_bullets,
                coaching_techniques=coaching_techniques,
                raw_content=content,
                file_path=str(file_path),
                file_size=file_size
            )

            logger.debug(f"[CHIP_LOADER] ✓ Parsed w{week:03d}: {len(silver_bullets)} bullets")

            return chip

        except Exception as e:
            logger.error(f"[CHIP_LOADER] Error parsing {file_path.name}: {e}")
            return None

    def _parse_silver_bullets(self, content: str, week: int, filename: str) -> List[SilverBullet]:
        """
        Extract silver bullets from chip content

        Format:
        ### 🎯 **Silver Bullet #1: The Title**
        ```
        Discovery: ...

        The Data:
        ...

        Why This Matters:
        ...

        Application Value:
        ...

        Psychology: ...
        ```
        """
        bullets = []

        # Find all silver bullet sections
        bullet_pattern = r'###\s*🎯\s*\*\*Silver Bullet #(\d+):\s*(.+?)\*\*\s*```(.+?)```'
        matches = re.finditer(bullet_pattern, content, re.DOTALL)

        for match in matches:
            bullet_num = int(match.group(1))
            title = match.group(2).strip()
            bullet_content = match.group(3).strip()

            # Parse bullet sections
            discovery = self._extract_section(bullet_content, "Discovery")
            situation = self._extract_section(bullet_content, "Situation")
            rule = self._extract_section(bullet_content, "The Rule")
            why_matters = self._extract_section(bullet_content, "Why This Matters")
            application_value = self._extract_section(bullet_content, "Application Value")
            psychology = self._extract_section(bullet_content, "Psychology")
            strategic_reality = self._extract_section(bullet_content, "Strategic Reality Check")

            bullet = SilverBullet(
                bullet_number=bullet_num,
                title=title,
                discovery=discovery,
                situation=situation,
                rule=rule,
                why_matters=why_matters,
                application_value=application_value,
                psychology=psychology,
                strategic_reality=strategic_reality,
                source_week=week,
                source_file=filename
            )

            bullets.append(bullet)

        return bullets

    def _extract_section(self, content: str, section_name: str) -> str:
        """Extract a named section from bullet content"""
        pattern = rf'{section_name}:\s*(.+?)(?:\n\n|\n[A-Z]|$)'
        match = re.search(pattern, content, re.DOTALL)
        return match.group(1).strip() if match else ""

    def get_chip(self, week: int) -> Optional[IntelligenceChip]:
        """Get a specific chip by week number"""
        if not self._loaded:
            self.load_all_chips()
        return self.chips.get(week)

    def get_chips_by_phase(self, phase: str) -> List[IntelligenceChip]:
        """Get all chips for a specific phase"""
        if not self._loaded:
            self.load_all_chips()
        return [chip for chip in self.chips.values() if chip.phase == phase]

    def get_all_silver_bullets(self) -> List[SilverBullet]:
        """Get all silver bullets across all chips"""
        if not self._loaded:
            self.load_all_chips()
        return self.silver_bullets

    def get_silver_bullets_by_phase(self, phase: str) -> List[SilverBullet]:
        """Get silver bullets for a specific phase"""
        if not self._loaded:
            self.load_all_chips()

        phase_weeks = [chip.week for chip in self.chips.values() if chip.phase == phase]
        return [b for b in self.silver_bullets if b.source_week in phase_weeks]

    def search_silver_bullets(self, query: str) -> List[SilverBullet]:
        """Search silver bullets by keyword"""
        if not self._loaded:
            self.load_all_chips()

        query_lower = query.lower()
        results = []

        for bullet in self.silver_bullets:
            if (query_lower in bullet.title.lower() or
                query_lower in bullet.discovery.lower() or
                query_lower in bullet.application_value.lower()):
                results.append(bullet)

        return results

    def search_techniques(self, query: str) -> List[CoachingTechnique]:
        """Search coaching techniques by keyword"""
        if not self._loaded:
            self.load_all_chips()

        query_lower = query.lower()
        results = []

        for technique in self.coaching_techniques:
            if (query_lower in technique.technique_name.lower() or
                query_lower in technique.description.lower()):
                results.append(technique)

        return results

    def get_stats(self) -> Dict[str, Any]:
        """Get loader statistics"""
        if not self._loaded:
            self.load_all_chips()

        return {
            "chips_loaded": len(self.chips),
            "silver_bullets": len(self.silver_bullets),
            "coaching_techniques": len(self.coaching_techniques),
            "total_size_kb": sum(c.file_size for c in self.chips.values()) / 1024,
            "weeks_covered": sorted(self.chips.keys()),
            "phases": list(set(c.phase for c in self.chips.values())),
        }


# Global singleton
_chip_loader: Optional[ChipLoader] = None


def get_chip_loader() -> ChipLoader:
    """Get global ChipLoader singleton"""
    global _chip_loader
    if _chip_loader is None:
        _chip_loader = ChipLoader()
        _chip_loader.load_all_chips()
    return _chip_loader
