"""
Orchestration API Router

Provides endpoints for multi-agent orchestration, handoffs, and conversation management.
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
from datetime import datetime
import logging

# Handle both relative and absolute imports
try:
    from orchestration.orchestrator import AgentOrchestrator, AgentType
    from api.dependencies import get_db_session
except ImportError:
    from backend.orchestration.orchestrator import AgentOrchestrator, AgentType
    from backend.api.dependencies import get_db_session


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/orchestration", tags=["orchestration"])


# Request/Response Models
class MessageRequest(BaseModel):
    """Request for processing a message through orchestration"""
    student_id: str = Field(..., description="Student ID")
    message: str = Field(..., description="User message")
    current_agent: Optional[str] = Field(None, description="Current agent (if any)")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")


class MessageResponse(BaseModel):
    """Response from orchestration message processing"""
    success: bool
    agent: str
    response: str
    metadata: Dict[str, Any]
    handoff: Optional[Dict[str, Any]] = None


class HandoffRequest(BaseModel):
    """Request to accept/decline a handoff"""
    student_id: str
    from_agent: str
    to_agent: str
    handoff_context: Dict[str, Any]
    accepted: bool


class StatusResponse(BaseModel):
    """Response for orchestration status"""
    success: bool
    status: Dict[str, Any]


# In-memory orchestrator instances (in production, use proper session management)
orchestrators: Dict[str, AgentOrchestrator] = {}


def get_orchestrator(student_id: str, db_session=None) -> AgentOrchestrator:
    """Get or create orchestrator for student"""
    if student_id not in orchestrators:
        orchestrators[student_id] = AgentOrchestrator(student_id, db_session)
    return orchestrators[student_id]


@router.post("/message", response_model=MessageResponse)
async def process_message(
    request: MessageRequest,
    db_session=Depends(get_db_session)
):
    """
    Process a message through the orchestration layer

    Flow:
    1. Determine which agent should handle the message
    2. Load context from previous agents
    3. Execute agent with full context
    4. Check if handoff is needed
    5. Update goal tracker
    6. Return response with potential handoff
    """
    try:
        logger.info(f"Processing message for student {request.student_id}")

        # Get orchestrator
        orchestrator = get_orchestrator(request.student_id, db_session)

        # Initialize if needed
        if not hasattr(orchestrator, '_initialized'):
            await orchestrator.initialize()
            orchestrator._initialized = True

        # Convert current_agent string to AgentType if provided
        current_agent_type = None
        if request.current_agent:
            try:
                current_agent_type = AgentType(request.current_agent)
            except ValueError:
                logger.warning(f"Invalid agent type: {request.current_agent}")

        # Process message
        result = await orchestrator.process_message(
            message=request.message,
            current_agent=current_agent_type,
            context=request.context or {}
        )

        # Extract handoff information if present
        handoff_info = None
        if result.get('handoff_decision'):
            handoff_decision = result['handoff_decision']
            handoff_info = {
                'to_agent': handoff_decision.to_agent.value,
                'reason': handoff_decision.reason,
                'context': handoff_decision.context
            }

        return MessageResponse(
            success=True,
            agent=result['agent'].value,
            response=result['response'],
            metadata=result['metadata'],
            handoff=handoff_info
        )

    except Exception as e:
        logger.error(f"Error processing message: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error processing message: {str(e)}"
        )


@router.post("/handoff/accept")
async def accept_handoff(
    request: HandoffRequest,
    db_session=Depends(get_db_session)
):
    """
    Accept a handoff from one agent to another

    This transitions the conversation to the new agent with context.
    """
    try:
        logger.info(
            f"Accepting handoff for student {request.student_id}: "
            f"{request.from_agent} → {request.to_agent}"
        )

        # Get orchestrator
        orchestrator = get_orchestrator(request.student_id, db_session)

        # Initialize if needed
        if not hasattr(orchestrator, '_initialized'):
            await orchestrator.initialize()
            orchestrator._initialized = True

        # Convert agent strings to types
        from_agent = AgentType(request.from_agent)
        to_agent = AgentType(request.to_agent)

        # Accept handoff
        if request.accepted:
            result = await orchestrator.accept_handoff(
                from_agent=from_agent,
                to_agent=to_agent,
                context=request.handoff_context
            )

            return {
                "success": True,
                "message": f"Handoff accepted: {request.from_agent} → {request.to_agent}",
                "new_agent": request.to_agent,
                "greeting": result.get('greeting', '')
            }
        else:
            result = await orchestrator.decline_handoff(
                from_agent=from_agent,
                to_agent=to_agent,
                reason="User declined handoff"
            )

            return {
                "success": True,
                "message": f"Handoff declined: staying with {request.from_agent}",
                "current_agent": request.from_agent
            }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid agent type: {str(e)}")
    except Exception as e:
        logger.error(f"Error handling handoff: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error handling handoff: {str(e)}"
        )


@router.get("/status/{student_id}", response_model=StatusResponse)
async def get_status(
    student_id: str,
    db_session=Depends(get_db_session)
):
    """
    Get orchestration status for a student

    Returns:
    - Current agent
    - Goal progress
    - Coaching phase
    - Recent transfers
    """
    try:
        logger.info(f"Getting orchestration status for student {student_id}")

        # Get orchestrator
        orchestrator = get_orchestrator(student_id, db_session)

        # Initialize if needed
        if not hasattr(orchestrator, '_initialized'):
            await orchestrator.initialize()
            orchestrator._initialized = True

        # Get status
        status = await orchestrator.get_agent_status()

        return StatusResponse(
            success=True,
            status=status
        )

    except Exception as e:
        logger.error(f"Error getting status: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error getting status: {str(e)}"
        )


@router.get("/goals/{student_id}")
async def get_goals(
    student_id: str,
    db_session=Depends(get_db_session)
):
    """
    Get goal tracking status for a student

    Returns:
    - Current goals
    - Progress metrics
    - Milestones
    - Coaching phase
    """
    try:
        logger.info(f"Getting goals for student {student_id}")

        # Get orchestrator
        orchestrator = get_orchestrator(student_id, db_session)

        # Initialize if needed
        if not hasattr(orchestrator, '_initialized'):
            await orchestrator.initialize()
            orchestrator._initialized = True

        # Get goal status
        goals = await orchestrator.goal_tracker.get_status()

        return {
            "success": True,
            "goals": goals
        }

    except Exception as e:
        logger.error(f"Error getting goals: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error getting goals: {str(e)}"
        )


@router.get("/timeline/{student_id}")
async def get_timeline(
    student_id: str,
    db_session=Depends(get_db_session)
):
    """
    Get milestone timeline for a student

    Returns list of milestones with completion status.
    """
    try:
        logger.info(f"Getting timeline for student {student_id}")

        # Get orchestrator
        orchestrator = get_orchestrator(student_id, db_session)

        # Initialize if needed
        if not hasattr(orchestrator, '_initialized'):
            await orchestrator.initialize()
            orchestrator._initialized = True

        # Get timeline
        timeline = orchestrator.goal_tracker.get_milestone_timeline()

        return {
            "success": True,
            "timeline": timeline
        }

    except Exception as e:
        logger.error(f"Error getting timeline: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error getting timeline: {str(e)}"
        )


@router.get("/progress/{student_id}")
async def get_progress(
    student_id: str,
    db_session=Depends(get_db_session)
):
    """
    Get progress summary for a student

    Returns progress metrics across all agents.
    """
    try:
        logger.info(f"Getting progress for student {student_id}")

        # Get orchestrator
        orchestrator = get_orchestrator(student_id, db_session)

        # Initialize if needed
        if not hasattr(orchestrator, '_initialized'):
            await orchestrator.initialize()
            orchestrator._initialized = True

        # Get progress summary
        progress = orchestrator.goal_tracker.get_progress_summary()

        return {
            "success": True,
            "progress": progress
        }

    except Exception as e:
        logger.error(f"Error getting progress: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error getting progress: {str(e)}"
        )


@router.delete("/session/{student_id}")
async def cleanup_session(
    student_id: str,
    db_session=Depends(get_db_session)
):
    """
    Cleanup orchestrator session for a student

    Use this when a session ends to free up resources.
    """
    try:
        logger.info(f"Cleaning up session for student {student_id}")

        if student_id in orchestrators:
            orchestrator = orchestrators[student_id]
            await orchestrator.cleanup()
            del orchestrators[student_id]

        return {
            "success": True,
            "message": f"Session cleaned up for student {student_id}"
        }

    except Exception as e:
        logger.error(f"Error cleaning up session: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error cleaning up session: {str(e)}"
        )
