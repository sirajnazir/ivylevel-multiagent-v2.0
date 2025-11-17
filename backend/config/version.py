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
# PLATFORM VERSION (v3.3.5)
# ============================================================================

PLATFORM_VERSION = "3.3.5"
PLATFORM_CODENAME = "Citation Cards Display Fix - Intel Types Now Visible"
RELEASE_DATE = "2025-11-17"

# ============================================================================
# COMPONENT VERSIONS
# ============================================================================

AGENT_VERSION = "3.3.5"  # All agents (assessment with citation cards fix)
EQ_SERVICE_VERSION = "2.3.0"  # EQ Enhancement service
PRIMITIVES_VERSION = "3.3.3"  # IntelligenceRegistry returns implementation instances, graceful fact validation
API_VERSION = "3.3.5"  # FastAPI v3.3.5 with citation cards display
TYPE_080_VERSION = "3.2.0"  # TYPE-080 with MVA configuration

# ============================================================================
# FEATURE VERSIONS (for tracking when features were added)
# ============================================================================

FEATURE_VERSIONS = {
    # v3.3.5 Citation Cards Display Fix (BUG #022 FIXED)
    "citation_cards_intel_types": "3.3.5",  # Fixed TypeError in _build_intel_types() - use variable not dict access
    "citation_cards_visible": "3.3.5",  # Intel types now display correctly in frontend citation cards

    # v3.3.4 Phase Progression Questions (BUG #021 FIXED)
    "phase_progression_with_questions": "3.3.4",  # Phases 3 & 4 now ask questions instead of "Ready when you are!"
    "phase_transition_announcement": "3.3.4",  # Phase transitions include goal announcement + first question

    # v3.3.3 Universal Architecture Fixes (Infrastructure Consistency)
    "intelligence_registry_implementation_instances": "3.3.3",  # Registry returns implementation classes not data models
    "graceful_invalid_fact_handling": "3.3.3",  # Skip invalid fact kinds instead of crashing
    "execute_method_universal": "3.3.3",  # All intelligence types use execute() not process()
    "no_double_instantiation": "3.3.3",  # Assessment agent uses registry instances directly
    "citation_implementation_metadata": "3.3.3",  # Citations use .metadata attribute from implementations

    # v3.3.2 Question Loop Prevention (BUG #018 FINAL FIX)
    "semantic_coverage_minimum_depth": "3.3.2",  # Require 3 messages + 50 chars before semantic analysis
    "login_reset_conversation_history": "3.3.2",  # Clear conversation_history table on login reset
    "facts_based_hotfix": "3.3.2",  # Use facts_count < 10 instead of message count for hotfix

    # v3.2.0 MVA Optimization Features
    "mva_configuration": "3.2.0",  # 6 MVA facts with priorities and skip thresholds
    "user_friendly_progress": "3.2.0",  # "3 of 6 questions" instead of "Phase 1 Layer 3"
    "escape_hatches": "3.2.0",  # Skip/defer/redirect user control
    "intake_form": "3.2.0",  # 2-3 minute pre-fill form
    "get_next_mva_question": "3.2.0",  # TYPE-080 MVA question selection
    "mva_status_tracking": "3.2.0",  # Real-time MVA completion tracking

    # v3.1.0 Context Features
    "universal_context_utilization": "3.1.0",  # Context used in ALL response generation paths (BUG #019 fix)
    "context_acknowledgment": "3.1.0",  # _generate_context_acknowledgment() prevents "you didn't share" errors
    "orchestration_context_aware": "3.1.0",  # _select_response_from_orchestration() uses conversation context
    "conversational_memory": "3.0.0",  # Three-layer memory (session + episodic + semantic)
    "conversation_context_injection": "3.0.0",  # BaseAgent injects context into RequestStateManager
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
