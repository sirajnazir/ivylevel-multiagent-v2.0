"""
V2 Agent API Routes
Universal endpoints for all 7 agents (Assessment, GamePlan, Execution, Awards, EC, Programs, Scholarships)
Zero UI/UX changes - surgical backend integration only
"""
from typing import Dict, Optional, Any
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
import logging

from database.session import get_db
from agents import (
    AssessmentAgentV2,
    GamePlanAgentV2,
    ExecutionAgentV2,
    AwardsAgentV2,
    ExtracurricularsAgentV2,
    ProgramsAgentV2,
    ScholarshipsAgentV2
)
from primitives import FactStore, IntelligenceRegistry

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/agents/v2", tags=["agents-v2"])

# Singleton instances for dependency injection
_fact_store = None
_intelligence_registry = None

# Agent instance cache (keyed by student_id + agent_type)
agent_cache: Dict[str, Any] = {}

# Test accounts that can be manually reset
TEST_ACCOUNTS_AUTO_RESET = ['new-huda']

# Session-based welcome tracking (prevents welcome loops)
# Key: student_id, Value: True if welcome sent this session
welcome_sent_tracker: Dict[str, bool] = {}


async def reset_test_account(student_id: str):
    """
    Manually reset test account to clean slate

    Called via /reset endpoint (not on every request)
    Clears all data AND resets session welcome tracker

    Args:
        student_id: Student identifier to reset
    """
    import logging
    logger = logging.getLogger(__name__)
    logger.info(f"[RESET] Resetting test account: {student_id}")

    from primitives.database import execute_update

    # Clean slate: Delete all student data
    reset_queries = [
        ("vital_facts", "DELETE FROM vital_facts WHERE student_id = $1"),
        ("conversation_state", "DELETE FROM conversation_state WHERE student_id = $1"),
        ("question_history", "DELETE FROM question_history WHERE student_id = $1"),
        ("interactions", "DELETE FROM interactions WHERE student_id = $1"),
        ("chat_sessions", "DELETE FROM chat_sessions WHERE student_id = $1"),
        ("multiagent_sessions", "DELETE FROM multiagent_sessions WHERE student_id = $1"),
    ]

    tables_reset = []
    for table_name, query in reset_queries:
        try:
            await execute_update(query, student_id)
            tables_reset.append(table_name)
        except Exception as e:
            logger.warning(f"[RESET] Error resetting {table_name} for {student_id}: {e}")

    # Reset session welcome tracker (allows new welcome message)
    if student_id in welcome_sent_tracker:
        del welcome_sent_tracker[student_id]

    # Clear agent cache for this student
    keys_to_remove = [k for k in agent_cache.keys() if k.startswith(f"{student_id}:")]
    for key in keys_to_remove:
        del agent_cache[key]

    logger.info(f"[RESET] ✓ Complete for {student_id}")
    return tables_reset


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


class ResetRequest(BaseModel):
    student_id: str


class ResetResponse(BaseModel):
    success: bool
    message: str
    tables_reset: list[str]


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
    2. Check if welcome should be sent (session-based)
    3. Process message
    4. Return response with metadata (including citations/traces)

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
        from primitives import AgentQuery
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

        # Prepare metadata (include citations and debug traces from agent)
        metadata = {
            "agent_id": getattr(agent, 'agent_id', request.agent_type),
            "agent_name": getattr(agent, 'agent_name', 'Unknown')
        }

        # Extract citations, traces, and v3.0 conversation stats from agent response metadata
        if hasattr(agent_response, 'metadata') and agent_response.metadata:
            # 🔍 DEBUG: Log what's in metadata
            logger.info(f"[API DEBUG] agent_response.metadata keys: {list(agent_response.metadata.keys())}")

            if 'citations' in agent_response.metadata:
                metadata['citations'] = agent_response.metadata['citations']
            if 'debug_traces' in agent_response.metadata:
                metadata['debug_traces'] = agent_response.metadata['debug_traces']
            # ✅ v3.0: Include conversation stats
            if 'conversation_stats' in agent_response.metadata:
                metadata['conversation_stats'] = agent_response.metadata['conversation_stats']
            # ✅ v3.3.0: Include smart response suggestions
            if 'suggested_responses' in agent_response.metadata:
                logger.info(f"[API DEBUG] Found suggested_responses: {agent_response.metadata['suggested_responses']}")
                metadata['suggested_responses'] = agent_response.metadata['suggested_responses']
            else:
                logger.warning(f"[API DEBUG] NO suggested_responses in agent_response.metadata!")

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

        # Get status with safe defaults
        current_phase = getattr(agent, 'current_phase', '1')

        # Safely get facts count
        facts_extracted = 0
        if hasattr(agent, 'intelligence_tracer') and agent.intelligence_tracer:
            if hasattr(agent.intelligence_tracer, 'facts'):
                facts_extracted = len(agent.intelligence_tracer.facts)

        # Safely get conversation turns
        conversation_turns = 0
        if hasattr(agent, 'conversation_history') and agent.conversation_history:
            conversation_turns = len(agent.conversation_history)

        return AgentStatus(
            agent_type=agent_type,
            student_id=student_id,
            current_phase=str(current_phase),
            facts_extracted=facts_extracted,
            conversation_turns=conversation_turns
        )

    except Exception as e:
        # Return default status instead of 500 error
        return AgentStatus(
            agent_type=agent_type,
            student_id=student_id,
            current_phase='1',
            facts_extracted=0,
            conversation_turns=0
        )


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


# Route 5: Manual Reset Endpoint
@router.post("/reset", response_model=ResetResponse)
async def reset_test_account_endpoint(request: ResetRequest):
    """
    Manually reset a test account to clean slate

    Flow:
    1. Delete all student data from database
    2. Clear session welcome tracker
    3. Clear agent cache for student

    Used by: Frontend on login/page load for test accounts
    """
    try:
        tables_reset = await reset_test_account(request.student_id)

        return ResetResponse(
            success=True,
            message=f"Reset complete for {request.student_id}",
            tables_reset=tables_reset
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Reset error: {str(e)}")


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


# =========================================================================
# V3.0 UNIVERSAL CONVERSATIONAL MEMORY API ENDPOINTS
# =========================================================================


class ConversationMessage(BaseModel):
    """Single conversation message"""
    role: str
    content: str
    metadata: Optional[Dict[str, Any]] = None
    created_at: str


class ConversationHistoryResponse(BaseModel):
    """Response for conversation history"""
    conversation_id: Optional[str]
    student_id: str
    agent_type: str
    messages: list[ConversationMessage]
    total_messages: int
    started_at: Optional[str]
    last_message_at: Optional[str]


class ConversationStatsResponse(BaseModel):
    """Response for conversation stats"""
    conversation_id: Optional[str]
    student_id: str
    agent_type: str
    total_messages: int
    user_messages: int
    assistant_messages: int
    total_facts_extracted: int
    started_at: Optional[str]
    last_message_at: Optional[str]
    status: str


@router.get("/conversation/{student_id}/history", response_model=ConversationHistoryResponse)
async def get_conversation_history(
    student_id: str,
    agent_type: str = "assessment",
    limit: Optional[int] = 50,
    db: Session = Depends(get_db)
):
    """
    Get conversation history for a student

    v3.0: Returns full conversation context including all messages

    Args:
        student_id: Student ID
        agent_type: Agent type (default: assessment)
        limit: Max messages to return (default: 50)
        db: Database session

    Returns:
        ConversationHistoryResponse with messages and metadata
    """
    try:
        # Use asyncpg connection pool from memory module
        from memory import ConversationMemory
        import asyncpg

        # Get database connection string
        from core.env_config import DATABASE_URL

        # Query conversation history using asyncpg
        conn = await asyncpg.connect(DATABASE_URL)
        try:
            result = await conn.fetch("""
                SELECT
                    ch.conversation_id,
                    ch.role,
                    ch.content,
                    ch.facts_extracted,
                    ch.intelligence_used,
                    ch.created_at,
                    cs.agent_type,
                    cs.started_at,
                    cs.last_message_at
                FROM conversation_history ch
                JOIN conversation_sessions cs ON ch.conversation_id = cs.conversation_id
                WHERE ch.student_id = $1 AND cs.agent_type = $2
                ORDER BY ch.created_at ASC
                LIMIT $3
            """, student_id, agent_type, limit)
        finally:
            await conn.close()

        if not result:
            return ConversationHistoryResponse(
                conversation_id=None,
                student_id=student_id,
                agent_type=agent_type,
                messages=[],
                total_messages=0,
                started_at=None,
                last_message_at=None
            )

        # Build messages list (already in chronological order)
        messages = []
        conversation_id = None
        started_at = None
        last_message_at = None

        for row in result:
            conversation_id = str(row['conversation_id'])
            started_at = row['started_at'].isoformat() if row['started_at'] else None
            last_message_at = row['last_message_at'].isoformat() if row['last_message_at'] else None

            # Build metadata from separate columns
            metadata = {}
            if row['facts_extracted']:
                metadata['facts_extracted'] = row['facts_extracted']
            if row['intelligence_used']:
                metadata['intelligence_used'] = row['intelligence_used']

            messages.append(ConversationMessage(
                role=row['role'],
                content=row['content'],
                metadata=metadata if metadata else None,
                created_at=row['created_at'].isoformat()
            ))

        return ConversationHistoryResponse(
            conversation_id=conversation_id,
            student_id=student_id,
            agent_type=agent_type,
            messages=messages,
            total_messages=len(messages),
            started_at=started_at,
            last_message_at=last_message_at
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get conversation history: {str(e)}")


@router.get("/conversation/{student_id}/stats", response_model=ConversationStatsResponse)
async def get_conversation_stats(
    student_id: str,
    agent_type: str = "assessment",
    db: Session = Depends(get_db)
):
    """
    Get conversation statistics for a student

    v3.0: Returns conversation metrics and metadata

    Args:
        student_id: Student ID
        agent_type: Agent type (default: assessment)
        db: Database session

    Returns:
        ConversationStatsResponse with statistics
    """
    try:
        # Use asyncpg connection pool
        import asyncpg
        from core.env_config import DATABASE_URL

        # Query conversation stats using asyncpg
        conn = await asyncpg.connect(DATABASE_URL)
        try:
            result = await conn.fetchrow("""
                SELECT
                    cs.conversation_id,
                    cs.agent_type,
                    cs.status,
                    cs.started_at,
                    cs.last_message_at,
                    COUNT(ch.message_id) as total_messages,
                    COUNT(ch.message_id) FILTER (WHERE ch.role = 'user') as user_messages,
                    COUNT(ch.message_id) FILTER (WHERE ch.role = 'assistant') as assistant_messages,
                    COALESCE(SUM(ch.facts_extracted), 0) as total_facts
                FROM conversation_sessions cs
                LEFT JOIN conversation_history ch ON cs.conversation_id = ch.conversation_id
                WHERE cs.student_id = $1 AND cs.agent_type = $2
                GROUP BY cs.conversation_id, cs.agent_type, cs.status, cs.started_at, cs.last_message_at
                ORDER BY cs.started_at DESC
                LIMIT 1
            """, student_id, agent_type)
        finally:
            await conn.close()

        if not result:
            return ConversationStatsResponse(
                conversation_id=None,
                student_id=student_id,
                agent_type=agent_type,
                total_messages=0,
                user_messages=0,
                assistant_messages=0,
                total_facts_extracted=0,
                started_at=None,
                last_message_at=None,
                status="none"
            )

        return ConversationStatsResponse(
            conversation_id=str(result['conversation_id']),
            student_id=student_id,
            agent_type=agent_type,
            total_messages=result['total_messages'] or 0,
            user_messages=result['user_messages'] or 0,
            assistant_messages=result['assistant_messages'] or 0,
            total_facts_extracted=result['total_facts'] or 0,
            started_at=result['started_at'].isoformat() if result['started_at'] else None,
            last_message_at=result['last_message_at'].isoformat() if result['last_message_at'] else None,
            status=result['status'] or "unknown"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get conversation stats: {str(e)}")
