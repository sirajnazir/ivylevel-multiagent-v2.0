"""
EQChipLoader - Loads Jenny's Coaching DNA (102 EQ files)

Data Source: v10-data/v10-kb-and-eq-chips/eq-layers/
Format: JSON files with utterance-level emotional intelligence analysis

Each EQ file contains:
- Utterance Spans (turn-by-turn dialogue with emotional cues)
- Speech Patterns (warmth, normalization, celebration, etc.)
- Coaching Intelligence (tactics like rejection_sandwich, celebration_explosion, etc.)
- Move Types (credibility_establishment, connection_synthesis, challenge_question)

CRITICAL: This is Jenny's tone, style, and coaching personality.
Without this, IvyLevel sounds like generic ChatGPT.
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from collections import Counter

logger = logging.getLogger(__name__)


@dataclass
class EmotionalCues:
    """Emotional intelligence signals in a single utterance"""
    warmth: bool = False
    normalization: bool = False
    future_pacing: bool = False
    permissioning: bool = False
    celebration: bool = False
    specificity: bool = False
    identity_reinforcement: bool = False


@dataclass
class Utterance:
    """A single turn in a coaching conversation"""
    turn: int
    speaker: str
    text: str
    cues: EmotionalCues
    move_type: str
    evidence_anchor: str
    provenance: List[str] = field(default_factory=list)


@dataclass
class SpeechPattern:
    """Aggregate speech patterns across a conversation"""
    pattern_name: str
    count: int
    percentage: float
    exemplars: List[str] = field(default_factory=list)


@dataclass
class CoachingTactic:
    """A specific coaching tactic used in a session"""
    tactic_name: str
    description: str
    frequency: int
    exemplars: List[str] = field(default_factory=list)


@dataclass
class EQChip:
    """Complete EQ analysis for a single session"""
    doc_id: str
    week: int
    phase: str
    date: str
    source_path: str
    conversation_summary: Dict[str, Any]
    utterances: List[Utterance]
    speech_patterns: List[SpeechPattern]
    coaching_tactics: List[CoachingTactic]
    raw_data: Dict[str, Any]


class EQChipLoader:
    """
    Loads and parses 102 EQ coaching DNA files

    Usage:
        loader = EQChipLoader()
        loader.load_all_eq_chips()

        # Get Jenny's warmth patterns
        warmth_patterns = loader.get_pattern_exemplars("warmth")

        # Get celebration tactics
        celebration = loader.get_coaching_tactic("celebration_explosion_peak")

        # Get all utterances with specific cue
        warmth_utterances = loader.get_utterances_with_cue("warmth")
    """

    def __init__(self, data_dir: Optional[Path] = None):
        """
        Initialize EQ chip loader

        Args:
            data_dir: Path to v10-data/v10-kb-and-eq-chips/eq-layers/
                     If None, auto-detects from project structure
        """
        if data_dir is None:
            # Auto-detect from project structure
            project_root = Path(__file__).parent.parent.parent.parent
            data_dir = project_root / "v10-data" / "v10-kb-and-eq-chips" / "eq-layers"

        self.data_dir = Path(data_dir)
        self.eq_chips: Dict[int, EQChip] = {}
        self.all_utterances: List[Utterance] = []
        self.aggregate_patterns: Dict[str, SpeechPattern] = {}
        self.aggregate_tactics: Dict[str, CoachingTactic] = {}
        self._loaded = False

        logger.info(f"[EQ_LOADER] Initialized with data_dir: {self.data_dir}")

    def load_all_eq_chips(self) -> int:
        """
        Load all EQ chip files from disk

        Returns:
            Number of EQ chips loaded
        """
        if self._loaded:
            logger.warning("[EQ_LOADER] Already loaded, skipping")
            return len(self.eq_chips)

        if not self.data_dir.exists():
            logger.error(f"[EQ_LOADER] Data directory not found: {self.data_dir}")
            return 0

        logger.info(f"[EQ_LOADER] Loading EQ chips from {self.data_dir}")

        # Load from sessions directory
        sessions_dir = self.data_dir / "sessions"
        if sessions_dir.exists():
            self._load_directory(sessions_dir)

        # Load from imsg directory
        imsg_dir = self.data_dir / "imsg"
        if imsg_dir.exists():
            self._load_directory(imsg_dir)

        # Aggregate patterns and tactics
        self._aggregate_patterns()
        self._aggregate_tactics()

        self._loaded = True

        logger.info(f"""[EQ_LOADER] ✓ Load complete
  EQ chips loaded: {len(self.eq_chips)}
  Total utterances: {len(self.all_utterances)}
  Unique patterns: {len(self.aggregate_patterns)}
  Unique tactics: {len(self.aggregate_tactics)}
""")

        return len(self.eq_chips)

    def _load_directory(self, directory: Path):
        """Load all JSON files from a directory"""
        json_files = sorted(directory.glob("*.json"))
        logger.info(f"[EQ_LOADER] Found {len(json_files)} files in {directory.name}/")

        for json_file in json_files:
            try:
                chip = self._parse_eq_file(json_file)
                if chip:
                    self.eq_chips[chip.week] = chip
                    self.all_utterances.extend(chip.utterances)
            except Exception as e:
                logger.error(f"[EQ_LOADER] Error loading {json_file.name}: {e}")

    def _parse_eq_file(self, file_path: Path) -> Optional[EQChip]:
        """
        Parse a single EQ JSON file

        Expected format:
        {
          "doc_id": "2023-06-21_W001_P1-FOUNDATION...",
          "source": {
            "week": "001",
            "phase": "P1-FOUNDATION",
            "date": "2023-06-21"
          },
          "conversation_summary": {...},
          "utterance_spans": [...],
          "speech_patterns": {...},
          "coaching_intelligence": {...}
        }
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Extract metadata
            doc_id = data.get("doc_id", "")
            source = data.get("source", {})

            week_str = source.get("week", "0")
            week = int(week_str) if week_str.isdigit() else 0

            phase = source.get("phase", "UNKNOWN")
            date = source.get("date", "Unknown")
            source_path = source.get("path", file_path.name)

            # Parse conversation summary
            conversation_summary = data.get("conversation_summary", {})

            # Parse utterances
            utterances = self._parse_utterances(data.get("utterance_spans", []))

            # Parse speech patterns
            speech_patterns = self._parse_speech_patterns(data.get("speech_patterns", {}))

            # Parse coaching tactics
            coaching_tactics = self._parse_coaching_tactics(data.get("coaching_intelligence", {}))

            chip = EQChip(
                doc_id=doc_id,
                week=week,
                phase=phase,
                date=date,
                source_path=source_path,
                conversation_summary=conversation_summary,
                utterances=utterances,
                speech_patterns=speech_patterns,
                coaching_tactics=coaching_tactics,
                raw_data=data
            )

            logger.debug(f"[EQ_LOADER] ✓ Parsed w{week:03d}: {len(utterances)} utterances")

            return chip

        except Exception as e:
            logger.error(f"[EQ_LOADER] Error parsing {file_path.name}: {e}")
            return None

    def _parse_utterances(self, utterance_data: List[Dict]) -> List[Utterance]:
        """Parse utterance spans into Utterance objects"""
        utterances = []

        for utt_data in utterance_data:
            cues_data = utt_data.get("cues", {})
            cues = EmotionalCues(
                warmth=cues_data.get("warmth", False),
                normalization=cues_data.get("normalization", False),
                future_pacing=cues_data.get("future_pacing", False),
                permissioning=cues_data.get("permissioning", False),
                celebration=cues_data.get("celebration", False),
                specificity=cues_data.get("specificity", False),
                identity_reinforcement=cues_data.get("identity_reinforcement", False)
            )

            utterance = Utterance(
                turn=utt_data.get("turn", 0),
                speaker=utt_data.get("speaker", ""),
                text=utt_data.get("text", ""),
                cues=cues,
                move_type=utt_data.get("move_type", ""),
                evidence_anchor=utt_data.get("evidence_anchor", ""),
                provenance=utt_data.get("provenance", [])
            )

            utterances.append(utterance)

        return utterances

    def _parse_speech_patterns(self, patterns_data: Dict) -> List[SpeechPattern]:
        """Parse speech patterns from EQ data"""
        patterns = []

        for pattern_name, pattern_info in patterns_data.items():
            if isinstance(pattern_info, dict):
                pattern = SpeechPattern(
                    pattern_name=pattern_name,
                    count=pattern_info.get("count", 0),
                    percentage=pattern_info.get("percentage", 0.0),
                    exemplars=pattern_info.get("exemplars", [])
                )
                patterns.append(pattern)

        return patterns

    def _parse_coaching_tactics(self, tactics_data: Dict) -> List[CoachingTactic]:
        """Parse coaching tactics from EQ data"""
        tactics = []

        for tactic_name, tactic_info in tactics_data.items():
            if isinstance(tactic_info, dict):
                tactic = CoachingTactic(
                    tactic_name=tactic_name,
                    description=tactic_info.get("description", ""),
                    frequency=tactic_info.get("frequency", 0),
                    exemplars=tactic_info.get("exemplars", [])
                )
                tactics.append(tactic)

        return tactics

    def _aggregate_patterns(self):
        """Aggregate speech patterns across all chips"""
        pattern_counts: Dict[str, List[SpeechPattern]] = {}

        for chip in self.eq_chips.values():
            for pattern in chip.speech_patterns:
                if pattern.pattern_name not in pattern_counts:
                    pattern_counts[pattern.pattern_name] = []
                pattern_counts[pattern.pattern_name].append(pattern)

        # Create aggregate patterns
        for pattern_name, patterns in pattern_counts.items():
            total_count = sum(p.count for p in patterns)
            all_exemplars = []
            for p in patterns:
                all_exemplars.extend(p.exemplars)

            self.aggregate_patterns[pattern_name] = SpeechPattern(
                pattern_name=pattern_name,
                count=total_count,
                percentage=0.0,  # Can calculate from total utterances
                exemplars=all_exemplars[:10]  # Keep top 10
            )

    def _aggregate_tactics(self):
        """Aggregate coaching tactics across all chips"""
        tactic_counts: Dict[str, List[CoachingTactic]] = {}

        for chip in self.eq_chips.values():
            for tactic in chip.coaching_tactics:
                if tactic.tactic_name not in tactic_counts:
                    tactic_counts[tactic.tactic_name] = []
                tactic_counts[tactic.tactic_name].append(tactic)

        # Create aggregate tactics
        for tactic_name, tactics in tactic_counts.items():
            total_frequency = sum(t.frequency for t in tactics)
            all_exemplars = []
            for t in tactics:
                all_exemplars.extend(t.exemplars)

            self.aggregate_tactics[tactic_name] = CoachingTactic(
                tactic_name=tactic_name,
                description=tactics[0].description if tactics else "",
                frequency=total_frequency,
                exemplars=all_exemplars[:10]  # Keep top 10
            )

    def get_pattern_exemplars(self, pattern_name: str) -> List[str]:
        """Get example utterances for a specific pattern (e.g., 'warmth')"""
        if not self._loaded:
            self.load_all_eq_chips()

        pattern = self.aggregate_patterns.get(pattern_name)
        return pattern.exemplars if pattern else []

    def get_coaching_tactic(self, tactic_name: str) -> Optional[CoachingTactic]:
        """Get a specific coaching tactic"""
        if not self._loaded:
            self.load_all_eq_chips()

        return self.aggregate_tactics.get(tactic_name)

    def get_utterances_with_cue(self, cue_name: str) -> List[Utterance]:
        """Get all utterances that have a specific emotional cue"""
        if not self._loaded:
            self.load_all_eq_chips()

        results = []
        for utterance in self.all_utterances:
            if hasattr(utterance.cues, cue_name) and getattr(utterance.cues, cue_name):
                results.append(utterance)

        return results

    def get_utterances_by_move_type(self, move_type: str) -> List[Utterance]:
        """Get all utterances of a specific move type"""
        if not self._loaded:
            self.load_all_eq_chips()

        return [u for u in self.all_utterances if u.move_type == move_type]

    def get_jenny_tone_profile(self) -> Dict[str, Any]:
        """
        Get Jenny's aggregate tone profile

        Returns:
            Dictionary with:
            - warmth_frequency: % of utterances with warmth
            - celebration_frequency: % with celebration
            - specificity_frequency: % with specificity
            - top_move_types: Most common coaching moves
            - top_tactics: Most used coaching tactics
        """
        if not self._loaded:
            self.load_all_eq_chips()

        total_utterances = len(self.all_utterances)
        if total_utterances == 0:
            return {}

        # Count cue frequencies
        warmth_count = len(self.get_utterances_with_cue("warmth"))
        celebration_count = len(self.get_utterances_with_cue("celebration"))
        specificity_count = len(self.get_utterances_with_cue("specificity"))
        normalization_count = len(self.get_utterances_with_cue("normalization"))

        # Count move types
        move_types = Counter(u.move_type for u in self.all_utterances)

        # Top tactics
        top_tactics = sorted(
            self.aggregate_tactics.values(),
            key=lambda t: t.frequency,
            reverse=True
        )[:10]

        return {
            "total_utterances": total_utterances,
            "warmth_frequency": warmth_count / total_utterances,
            "celebration_frequency": celebration_count / total_utterances,
            "specificity_frequency": specificity_count / total_utterances,
            "normalization_frequency": normalization_count / total_utterances,
            "top_move_types": [(mt, count) for mt, count in move_types.most_common(10)],
            "top_tactics": [(t.tactic_name, t.frequency) for t in top_tactics],
            "pattern_summary": {
                name: {
                    "count": pattern.count,
                    "exemplars": pattern.exemplars[:3]
                }
                for name, pattern in self.aggregate_patterns.items()
            }
        }

    def get_stats(self) -> Dict[str, Any]:
        """Get loader statistics"""
        if not self._loaded:
            self.load_all_eq_chips()

        return {
            "eq_chips_loaded": len(self.eq_chips),
            "total_utterances": len(self.all_utterances),
            "unique_patterns": len(self.aggregate_patterns),
            "unique_tactics": len(self.aggregate_tactics),
            "weeks_covered": sorted(self.eq_chips.keys()),
            "phases": list(set(c.phase for c in self.eq_chips.values())),
        }


# Global singleton
_eq_chip_loader: Optional[EQChipLoader] = None


def get_eq_chip_loader() -> EQChipLoader:
    """Get global EQChipLoader singleton"""
    global _eq_chip_loader
    if _eq_chip_loader is None:
        _eq_chip_loader = EQChipLoader()
        _eq_chip_loader.load_all_eq_chips()
    return _eq_chip_loader
