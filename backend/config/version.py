"""
IvyLevel Platform Version Configuration

Single source of truth for all version information across the platform.

Usage:
    from config.version import PLATFORM_VERSION, AGENT_VERSION, get_version_info

    # Get current version
    version = PLATFORM_VERSION  # "2.4.0"

    # Get full version info
    info = get_version_info()
    # {
    #     "platform": "2.4.0",
    #     "agent": "2.4.0",
    #     "eq_service": "2.3.0",
    #     "primitives": "2.0.0"
    # }
"""

# ============================================================================
# PLATFORM VERSION (v2.4.0)
# ============================================================================

PLATFORM_VERSION = "2.5.3"
PLATFORM_CODENAME = "Multi-Intelligence Orchestration (Verified Working)"
RELEASE_DATE = "2025-11-16"

# ============================================================================
# COMPONENT VERSIONS
# ============================================================================

AGENT_VERSION = "2.5.3"  # All agents (assessment, gameplan, execution, etc.)
EQ_SERVICE_VERSION = "2.3.0"  # EQ Enhancement service
PRIMITIVES_VERSION = "2.0.0"  # BaseAgent, FactStore, IntelligenceRegistry
API_VERSION = "2.0.0"  # FastAPI v2.0 universal endpoint

# ============================================================================
# FEATURE VERSIONS (for tracking when features were added)
# ============================================================================

FEATURE_VERSIONS = {
    "type_082_gap_dict_attributes_fix": "2.5.3",  # TYPE-082 _gap_to_dict() uses correct Gap attributes (BUG #018 fix)
    "type_082_gap_list_fix": "2.5.2-DEPRECATED",  # DEPRECATED - contained AttributeError bug
    "orchestrator_active_integration": "2.5.1",  # Orchestrator wired into generate_response()
    "multi_intelligence_orchestration": "2.5.0",  # TYPE-080 through TYPE-085 orchestration
    "priority_question_selection": "2.5.0",  # P0 > P1 > P2 prioritization
    "hybrid_architecture": "2.4.0",  # Database + Python + LLM + EQ
    "eq_enhancement": "2.3.0",  # Coaching quality enhancement
    "question_loop_prevention": "2.1.3",  # 70% similarity threshold
    "citation_display": "2.1.2",  # Intelligence type citations
    "base_agent_refactor": "2.0.0",  # Primitives architecture
}

# ============================================================================
# VERSION INFO HELPER
# ============================================================================

def get_version_info() -> dict:
    """
    Get complete version information for all components.

    Returns:
        dict: Version info dictionary

    Example:
        >>> get_version_info()
        {
            "platform": "2.4.0",
            "agent": "2.4.0",
            "eq_service": "2.3.0",
            "primitives": "2.0.0",
            "api": "2.0.0",
            "codename": "Hybrid Architecture + Clean Foundation",
            "release_date": "2025-11-16"
        }
    """
    return {
        "platform": PLATFORM_VERSION,
        "agent": AGENT_VERSION,
        "eq_service": EQ_SERVICE_VERSION,
        "primitives": PRIMITIVES_VERSION,
        "api": API_VERSION,
        "codename": PLATFORM_CODENAME,
        "release_date": RELEASE_DATE,
        "features": FEATURE_VERSIONS
    }


def get_agent_display_version() -> str:
    """
    Get display version string for agents.

    Returns:
        str: Display version (e.g., "v2.4.0")
    """
    return f"v{AGENT_VERSION}"


def get_platform_title() -> str:
    """
    Get platform title with version for API.

    Returns:
        str: Platform title (e.g., "IvyLevel v2.4.0")
    """
    return f"IvyLevel v{PLATFORM_VERSION}"
