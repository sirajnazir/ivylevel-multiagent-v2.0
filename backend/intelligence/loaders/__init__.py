"""
Intelligence Loaders - Single Source of Truth for IvyLevel Coaching Intelligence

This package provides loaders for:
1. KB Chips (281 files, 930+ intelligence chips, ~280KB)
2. EQ Chips (102 files, Jenny's coaching DNA)
3. Coaching Frameworks (74 frameworks extracted from chips)

CRITICAL: All coaching intelligence MUST come from these loaders.
Never hardcode prompts or coaching advice.
"""

from .chip_loader import ChipLoader, get_chip_loader
from .eq_chip_loader import EQChipLoader, get_eq_chip_loader
from .coaching_intelligence_loader import CoachingIntelligenceLoader, get_coaching_intelligence_loader

__all__ = [
    'ChipLoader',
    'EQChipLoader',
    'CoachingIntelligenceLoader',
    'get_chip_loader',
    'get_eq_chip_loader',
    'get_coaching_intelligence_loader',
]
