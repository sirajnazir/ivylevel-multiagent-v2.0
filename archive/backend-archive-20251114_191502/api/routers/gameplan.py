"""GamePlan Agent API endpoints"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
from agents.gameplan_agent import GamePlanAgent

router = APIRouter(prefix="/api/gameplan", tags=["gameplan"])

class MessageRequest(BaseModel):
    student_id: str
    message: str

class GamePlanResponse(BaseModel):
    response: str
    agent: str
    gameplan_data: Optional[Dict[str, Any]] = None
    intelligence_used: List[str] = []
    handover_to: Optional[str] = None
    ready_for_gameplan: Optional[bool] = None

class QuarterlyReviewResponse(BaseModel):
    response: str
    agent: str
    review_data: Dict[str, Any]
    intelligence_used: List[str]

@router.post("/create", response_model=GamePlanResponse)
async def create_gameplan(request: MessageRequest):
    """Create strategic GamePlan for student"""
    try:
        # Create agent
        agent = GamePlanAgent(request.student_id)

        # Run gameplan generation
        result = await agent.run(request.message)

        # Cleanup
        await agent.cleanup()

        return GamePlanResponse(**result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{student_id}")
async def get_gameplan(student_id: str):
    """Retrieve existing GamePlan for student"""
    try:
        # Create agent to access memory
        agent = GamePlanAgent(student_id)

        # Get gameplan from memory
        all_facts = await agent.memory.warm.get_facts_by_category("gameplan")

        await agent.cleanup()

        if not all_facts:
            raise HTTPException(status_code=404, detail="GamePlan not found")

        # Extract most recent gameplan
        gameplan_fact = max(all_facts, key=lambda f: f.get("id", 0))
        gameplan_data = gameplan_fact.get("value", {})

        return {
            "student_id": student_id,
            "gameplan": gameplan_data,
            "created_at": gameplan_fact.get("created_at"),
            "status": "active"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{student_id}/quarterly-review", response_model=QuarterlyReviewResponse)
async def quarterly_review(student_id: str):
    """Trigger quarterly GamePlan review and adaptation"""
    try:
        # Create agent
        agent = GamePlanAgent(student_id)

        # Run quarterly review
        result = await agent.quarterly_review()

        # Cleanup
        await agent.cleanup()

        return QuarterlyReviewResponse(**result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{student_id}/status")
async def get_status(student_id: str):
    """Get gameplan creation status"""
    try:
        # Create agent to check if gameplan exists
        agent = GamePlanAgent(student_id)

        # Check if gameplan exists
        all_facts = await agent.memory.warm.get_facts_by_category("gameplan")

        await agent.cleanup()

        has_gameplan = len(all_facts) > 0

        return {
            "student_id": student_id,
            "has_gameplan": has_gameplan,
            "quarterly_reviews": 0  # TODO: Track review count
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
