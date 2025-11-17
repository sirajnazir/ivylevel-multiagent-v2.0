"""
V2 Agent API Routes
Universal endpoints for all 7 agents (Assessment, GamePlan, Execution, Awards, EC, Programs, Scholarships)
Zero UI/UX changes - surgical backend integration only
"""
from typing import Dict, Optional, Any
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database.session import get_db
from v2.agents import (
    AssessmentAgentV2,
    GamePlanAgentV2,
    ExecutionAgentV2,
    AwardsAgentV2,
    ExtracurricularsAgentV2,
    ProgramsAgentV2,
    ScholarshipsAgentV2
)
from v2.primitives import FactStore, IntelligenceRegistry

router = APIRouter(prefix="/api/agents/v2", tags=["agents-v2"])

# Singleton instances for dependency injection
_fact_store = None
_intelligence_registry = None

# Agent instance cache (keyed by student_id + agent_type)
agent_cache: Dict[str, Any] = {}


def get_fact_store():
    """Get or create singleton FactStore instance"""
    global _fact_store
    if _fact_store is None:
        _fact_store = FactStore()
    return _fact_store


def get_intelligence_registry():
    """Get or create singleton IntelligenceRegistry instance"""
    global _intelligence_registry
    if _intelligence_registry is None:
        _intelligence_registry = IntelligenceRegistry()
    return _intelligence_registry


# Request/Response Models
class ChatRequest(BaseModel):
    agent_type: str  # assessment, gameplan, execution, awards, extracurriculars, programs, scholarships
    student_id: str
    message: str
    student_name: Optional[str] = "there"


class ChatResponse(BaseModel):
    response: str
    agent_type: str
    student_id: str
    phase: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class HandoffRequest(BaseModel):
    from_agent: str
    to_agent: str
    student_id: str
    context: Optional[Dict[str, Any]] = None


class HandoffResponse(BaseModel):
    success: bool
    welcome_message: str
    to_agent: str
    phase: str


class AgentMetadata(BaseModel):
    agent_type: str
    intelligence_types: list[str]
    phases: list[str]
    description: str


class AgentStatus(BaseModel):
    agent_type: str
    student_id: str
    current_phase: str
    facts_extracted: int
    conversation_turns: int


# Agent factory function
def get_agent(agent_type: str, student_id: str, student_name: str = "there", db: Session = None):
    """
    Get or create agent instance from cache.

    v2 agents don't take student_id/student_name in __init__ - they receive
    student context via AgentQuery when handling queries.

    Args:
        agent_type: One of: assessment, gameplan, execution, awards, extracurriculars, programs, scholarships
        student_id: Student UUID (used for caching only)
        student_name: Student first name (not used for v2 agents)
        db: Database session (passed for future use)

    Returns:
        Agent instance (ready to use)

    Raises:
        HTTPException: If agent_type is invalid
    """
    cache_key = f"{student_id}:{agent_type}"

    # Return cached instance if exists
    if cache_key in agent_cache:
        return agent_cache[cache_key]

    # Create new agent instance
    agent_map = {
        "assessment": AssessmentAgentV2,
        "gameplan": GamePlanAgentV2,
        "execution": ExecutionAgentV2,
        "awards": AwardsAgentV2,
        "extracurriculars": ExtracurricularsAgentV2,
        "programs": ProgramsAgentV2,
        "scholarships": ScholarshipsAgentV2
    }

    if agent_type not in agent_map:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid agent_type: {agent_type}. Must be one of: {', '.join(agent_map.keys())}"
        )

    agent_class = agent_map[agent_type]
    # v2 agents take NO parameters in __init__
    agent = agent_class()

    # Inject dependencies (FactStore and IntelligenceRegistry)
    fact_store = get_fact_store()
    intelligence_registry = get_intelligence_registry()
    agent.set_dependencies(fact_store, intelligence_registry)

    # Cache the instance (ready to use immediately)
    agent_cache[cache_key] = agent

    return agent


# Route 1: Universal Chat Endpoint
@router.post("/chat", response_model=ChatResponse)
async def chat_with_agent(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    """
    Universal chat endpoint for all 7 agents

    Flow:
    1. Get/create agent instance
    2. Process message
    3. Return response with metadata

    Used by: All 7 agent pages in frontend
    """
    try:
        # Get agent instance (initialized and ready)
        agent = get_agent(
            agent_type=request.agent_type,
            student_id=request.student_id,
            student_name=request.student_name,
            db=db
        )

        # Create query object for v2 agents
        from v2.primitives import AgentQuery
        query = AgentQuery(
            query_id=f"{request.student_id}_{request.agent_type}",
            student_id=request.student_id,
            message=request.message
        )

        # Process message using v2 agent pattern
        agent_response = await agent.handle_query(query)

        # Extract response text from AgentResponse object
        if hasattr(agent_response, 'response_text'):
            response_text = agent_response.response_text
        elif hasattr(agent_response, 'response'):
            response_text = agent_response.response
        else:
            response_text = str(agent_response)

        # Get current phase (convert to string if it's an integer)
        current_phase = getattr(agent, 'current_phase', None)
        if current_phase is not None and isinstance(current_phase, int):
            current_phase = str(current_phase)

        # Prepare metadata
        metadata = {
            "agent_id": getattr(agent, 'agent_id', request.agent_type),
            "agent_name": getattr(agent, 'agent_name', 'Unknown')
        }

        return ChatResponse(
            response=response_text,
            agent_type=request.agent_type,
            student_id=request.student_id,
            phase=current_phase,
            metadata=metadata
        )

    except Exception as e:
        import traceback
        error_detail = f"Chat error: {str(e)}\n{traceback.format_exc()}"
        raise HTTPException(status_code=500, detail=error_detail)


# Route 2: Agent Metadata Endpoint
@router.get("/{agent_type}/metadata", response_model=AgentMetadata)
async def get_agent_metadata(agent_type: str):
    """
    Get agent metadata (intelligence types, phases, description)

    Used by: Frontend agent cards, debug viewer
    """
    metadata_map = {
        "assessment": {
            "intelligence_types": ["TYPE-005", "TYPE-010", "TYPE-011", "TYPE-012", "TYPE-018", "TYPE-020", "TYPE-021",
                                 "TYPE-001", "TYPE-002", "TYPE-003", "TYPE-004", "TYPE-006", "TYPE-007"],
            "phases": ["foundation", "academics", "activities", "synthesis"],
            "description": "Comprehensive student assessment across 27 intelligence layers"
        },
        "gameplan": {
            "intelligence_types": ["TYPE-005", "TYPE-010", "TYPE-011", "TYPE-012", "TYPE-018", "TYPE-020", "TYPE-021",
                                 "TYPE-008", "TYPE-009", "TYPE-013", "TYPE-047", "TYPE-048", "TYPE-049"],
            "phases": ["discovery", "architecture", "validation", "execution", "optimization"],
            "description": "Strategic college application roadmap development"
        },
        "execution": {
            "intelligence_types": ["TYPE-005", "TYPE-010", "TYPE-011", "TYPE-012", "TYPE-018", "TYPE-020", "TYPE-021",
                                 "TYPE-037", "TYPE-038", "TYPE-039", "TYPE-040", "TYPE-041", "TYPE-042"],
            "phases": ["discovery", "planning", "tracking", "accountability", "optimizing"],
            "description": "Weekly execution tracking and accountability"
        },
        "awards": {
            "intelligence_types": ["TYPE-005", "TYPE-010", "TYPE-011", "TYPE-012", "TYPE-018", "TYPE-020", "TYPE-021",
                                 "TYPE-014", "TYPE-015", "TYPE-016", "TYPE-017", "TYPE-019", "TYPE-043"],
            "phases": ["discovery", "strategy", "application", "interview", "portfolio"],
            "description": "Strategic award identification and application"
        },
        "extracurriculars": {
            "intelligence_types": ["TYPE-005", "TYPE-010", "TYPE-011", "TYPE-012", "TYPE-018", "TYPE-020", "TYPE-021",
                                 "TYPE-022", "TYPE-023", "TYPE-024", "TYPE-025", "TYPE-026", "TYPE-044"],
            "phases": ["selection", "leadership", "impact", "optimization", "narrative"],
            "description": "Strategic extracurricular development and optimization"
        },
        "programs": {
            "intelligence_types": ["TYPE-005", "TYPE-010", "TYPE-011", "TYPE-012", "TYPE-018", "TYPE-020", "TYPE-021",
                                 "TYPE-027", "TYPE-028", "TYPE-029", "TYPE-030", "TYPE-031", "TYPE-045"],
            "phases": ["discovery", "application", "maximization", "leverage", "portfolio"],
            "description": "Summer program strategy and maximization"
        },
        "scholarships": {
            "intelligence_types": ["TYPE-005", "TYPE-010", "TYPE-011", "TYPE-012", "TYPE-018", "TYPE-020", "TYPE-021",
                                 "TYPE-032", "TYPE-033", "TYPE-034", "TYPE-035", "TYPE-036", "TYPE-046"],
            "phases": ["discovery", "strategy", "application", "tracking", "local"],
            "description": "Scholarship strategy and application tracking"
        }
    }

    if agent_type not in metadata_map:
        raise HTTPException(
            status_code=404,
            detail=f"Agent type '{agent_type}' not found"
        )

    return AgentMetadata(
        agent_type=agent_type,
        **metadata_map[agent_type]
    )


# Route 3: Agent Status Endpoint
@router.get("/{agent_type}/status/{student_id}", response_model=AgentStatus)
async def get_agent_status(
    agent_type: str,
    student_id: str,
    db: Session = Depends(get_db)
):
    """
    Get current agent status for a student

    Used by: Frontend dashboard, agent cards
    """
    try:
        # Get agent instance (will create and initialize if doesn't exist)
        agent = get_agent(
            agent_type=agent_type,
            student_id=student_id,
            db=db
        )

        # Get status
        current_phase = getattr(agent, 'current_phase', 'unknown')
        facts_extracted = len(agent.intelligence_tracer.facts) if hasattr(agent, 'intelligence_tracer') else 0
        conversation_turns = len(agent.conversation_history) if hasattr(agent, 'conversation_history') else 0

        return AgentStatus(
            agent_type=agent_type,
            student_id=student_id,
            current_phase=current_phase,
            facts_extracted=facts_extracted,
            conversation_turns=conversation_turns
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Status error: {str(e)}")


# Route 4: Agent Handoff Endpoint
@router.post("/handoff", response_model=HandoffResponse)
async def handoff_between_agents(
    request: HandoffRequest,
    db: Session = Depends(get_db)
):
    """
    Handle agent-to-agent handoff

    Flow:
    1. Export data from source agent
    2. Create target agent
    3. Return welcome message from target agent

    Used by: Orchestrator, agent completion flows
    """
    try:
        # Get source agent
        from_agent = get_agent(
            agent_type=request.from_agent,
            student_id=request.student_id,
            db=db
        )

        # Export data from source agent
        export_data = from_agent.export_data() if hasattr(from_agent, 'export_data') else {}

        # Get target agent
        to_agent = get_agent(
            agent_type=request.to_agent,
            student_id=request.student_id,
            db=db
        )

        # Get welcome message
        welcome_message = to_agent.get_welcome_message()
        current_phase = getattr(to_agent, 'current_phase', 'discovery')

        return HandoffResponse(
            success=True,
            welcome_message=welcome_message,
            to_agent=request.to_agent,
            phase=current_phase
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Handoff error: {str(e)}")


# Health check endpoint
@router.get("/health")
async def health_check():
    """V2 agents health check"""
    return {
        "status": "healthy",
        "version": "v2.0",
        "agents": ["assessment", "gameplan", "execution", "awards", "extracurriculars", "programs", "scholarships"],
        "cached_instances": len(agent_cache)
    }
