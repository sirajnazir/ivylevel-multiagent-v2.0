"""
Intelligence Type Configuration - SOURCE OF TRUTH
Location: backend/config/intelligence_config.py

This file defines all TYPE-ID mappings for the IvyLevel platform.
Source: /Users/snazir/.../data/extraction-sources/SOURCE_OF_TRUTH.md

CRITICAL RULES:
1. DO NOT use project knowledge base (outdated)
2. DO NOT modify without updating SOURCE_OF_TRUTH.md
3. USE ONLY types extracted from data/extraction-sources/
"""

from typing import List, Dict

# =============================================================================
# UNIVERSAL INTELLIGENCE TYPES (7 types - ALL agents inherit)
# =============================================================================

UNIVERSAL_INTELLIGENCE_TYPES = [
    'TYPE-005',  # 3R Rejection Protocol (89% fidelity)
    'TYPE-010',  # Permission Field (91% fidelity)
    'TYPE-011',  # Celebration Science (88% fidelity)
    'TYPE-012',  # Rejection Alchemy (86% fidelity)
    'TYPE-018',  # Strategic Pivot Protocol (87% fidelity)
    'TYPE-020',  # Opportunity Pipeline (92% fidelity) ⭐
    'TYPE-021',  # Parent Navigation Matrix (85% fidelity)
]

# =============================================================================
# DOMAIN-SPECIFIC INTELLIGENCE TYPES (by agent)
# =============================================================================

# Assessment Agent (6 types) - COMPLETE ✅
ASSESSMENT_TYPES = [
    'TYPE-080',  # Four Phase Assessment Flow (90% fidelity)
    'TYPE-081',  # IvyScore Calculation (92% fidelity) ⭐
    'TYPE-082',  # Gap Analysis Matrix (88% fidelity)
    'TYPE-083',  # Archetype Classification (87% fidelity)
    'TYPE-084',  # Reality Calibration (86% fidelity)
    'TYPE-085',  # Narrative Coherence Audit (85% fidelity)
]

# GamePlan Agent (6 types) - Week 1 🎯
GAMEPLAN_TYPES = [
    'TYPE-001',  # GamePlan Synthesis (90% fidelity)
    'TYPE-002',  # Weak Spot Prioritization (88% fidelity)
    'TYPE-003',  # Timeline Architecture (89% fidelity)
    'TYPE-004',  # Multi-Path Convergence (87% fidelity)
    'TYPE-006',  # Quarterly Adaptation (86% fidelity)
    'TYPE-007',  # Time Mathematician (91% fidelity) ⭐
]

# Execution Agent (6 types) - COMPLETE ✅
EXECUTION_TYPES = [
    'TYPE-037',  # Weekly Sprint Planning (87% fidelity)
    'TYPE-038',  # Progress Tracking (89% fidelity)
    'TYPE-039',  # Accountability Check-ins (86% fidelity)
    'TYPE-040',  # Deadline Management (88% fidelity)
    'TYPE-041',  # Habit Formation (85% fidelity)
    'TYPE-042',  # Energy Management (87% fidelity)
]

# Awards Agent (6 types) - COMPLETE ✅
AWARDS_TYPES = [
    'TYPE-014',  # Award Discovery (88% fidelity)
    'TYPE-015',  # Application Strategy (86% fidelity)
    'TYPE-016',  # Essay Development (89% fidelity)
    'TYPE-017',  # Recommendation Management (87% fidelity)
    'TYPE-019',  # Award Impact Assessment (85% fidelity)
    'TYPE-043',  # Interview Preparation (87% fidelity)
]

# Extracurriculars Agent (6 types) - COMPLETE ✅
EXTRACURRICULARS_TYPES = [
    'TYPE-022',  # Activity Selection (88% fidelity)
    'TYPE-023',  # Leadership Development (87% fidelity)
    'TYPE-024',  # Impact Amplification (89% fidelity)
    'TYPE-025',  # Time Optimization (86% fidelity)
    'TYPE-026',  # Activity Narrative (87% fidelity)
    'TYPE-044',  # Activity Crisis Management (86% fidelity)
]

# Programs Agent (6 types) - COMPLETE ✅
PROGRAMS_TYPES = [
    'TYPE-027',  # Program Discovery (88% fidelity)
    'TYPE-028',  # Application Preparation (87% fidelity)
    'TYPE-029',  # Program Maximization (89% fidelity)
    'TYPE-030',  # Post-Program Leverage (86% fidelity)
    'TYPE-031',  # Program Portfolio (87% fidelity)
    'TYPE-045',  # Program Rejection Recovery (88% fidelity)
]

# Scholarships Agent (6 types) - COMPLETE ✅
SCHOLARSHIPS_TYPES = [
    'TYPE-032',  # Scholarship Discovery (88% fidelity)
    'TYPE-033',  # Financial Aid Strategy (87% fidelity)
    'TYPE-034',  # Essay Strategy (89% fidelity)
    'TYPE-035',  # Application Efficiency (86% fidelity)
    'TYPE-036',  # Award Tracking (87% fidelity)
    'TYPE-046',  # Local Scholarship Mining (89% fidelity)
]

# =============================================================================
# AGENT MAPPINGS
# =============================================================================

AGENT_INTELLIGENCE_MAPPINGS: Dict[str, List[str]] = {
    'assessment': ASSESSMENT_TYPES,
    'gameplan': GAMEPLAN_TYPES,
    'execution': EXECUTION_TYPES,
    'awards': AWARDS_TYPES,
    'extracurriculars': EXTRACURRICULARS_TYPES,
    'programs': PROGRAMS_TYPES,
    'scholarships': SCHOLARSHIPS_TYPES,
}

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_agent_types(agent_name: str) -> List[str]:
    """
    Get all intelligence types for an agent (universal + domain-specific)

    Args:
        agent_name: Agent name (e.g., 'gameplan', 'assessment')

    Returns:
        List of TYPE-IDs (e.g., ['TYPE-005', ..., 'TYPE-021', 'TYPE-001', ...])

    Example:
        >>> get_agent_types('gameplan')
        ['TYPE-005', 'TYPE-010', ..., 'TYPE-021', 'TYPE-001', ..., 'TYPE-007']
    """
    if agent_name not in AGENT_INTELLIGENCE_MAPPINGS:
        raise ValueError(
            f"Unknown agent: {agent_name}. "
            f"Valid agents: {list(AGENT_INTELLIGENCE_MAPPINGS.keys())}"
        )

    domain_types = AGENT_INTELLIGENCE_MAPPINGS[agent_name]
    return UNIVERSAL_INTELLIGENCE_TYPES + domain_types


def get_universal_types() -> List[str]:
    """Get universal intelligence types (inherited by all agents)"""
    return UNIVERSAL_INTELLIGENCE_TYPES


def get_domain_types(agent_name: str) -> List[str]:
    """Get domain-specific intelligence types for an agent"""
    if agent_name not in AGENT_INTELLIGENCE_MAPPINGS:
        raise ValueError(
            f"Unknown agent: {agent_name}. "
            f"Valid agents: {list(AGENT_INTELLIGENCE_MAPPINGS.keys())}"
        )

    return AGENT_INTELLIGENCE_MAPPINGS[agent_name]


def validate_type_id(type_id: str) -> bool:
    """
    Validate TYPE-XXX format

    Args:
        type_id: Type ID to validate (e.g., 'TYPE-001')

    Returns:
        True if valid format, False otherwise
    """
    if not type_id.startswith('TYPE-'):
        return False

    suffix = type_id[5:]
    return suffix.isdigit() and len(suffix) == 3


def get_all_types() -> List[str]:
    """Get all intelligence types in the system"""
    all_types = set(UNIVERSAL_INTELLIGENCE_TYPES)

    for domain_types in AGENT_INTELLIGENCE_MAPPINGS.values():
        all_types.update(domain_types)

    return sorted(list(all_types))


# =============================================================================
# METADATA
# =============================================================================

INTELLIGENCE_SCHEMA_VERSION = '2.0.0'
LAST_UPDATED = '2025-11-12'
TOTAL_TYPES = len(get_all_types())

# Agent completion status
AGENT_STATUS = {
    'assessment': 'COMPLETE',      # 92.3% fidelity ✅
    'gameplan': 'COMPLETE',        # 88.5% fidelity ✅
    'execution': 'IN_PROGRESS',    # Migrations complete, agent pending
    'awards': 'IN_PROGRESS',       # Migrations complete, agent pending
    'extracurriculars': 'IN_PROGRESS', # Migrations complete, agent pending
    'programs': 'IN_PROGRESS',     # Migrations complete, agent pending
    'scholarships': 'IN_PROGRESS', # Migrations complete, agent pending
}
