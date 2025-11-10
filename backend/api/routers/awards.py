"""Awards Agent API endpoints"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
from agents.awards_agent import AwardsAgent

router = APIRouter(prefix="/api/awards", tags=["awards"])

class MessageRequest(BaseModel):
    student_id: str
    message: str

class AwardsResponse(BaseModel):
    response: str
    agent: str
    recommendations: Optional[List[Dict[str, Any]]] = None
    intelligence_used: List[str] = []
    count: Optional[int] = None
    execution_time: Optional[float] = None

@router.post("/discover", response_model=AwardsResponse)
async def discover_awards(request: MessageRequest):
    """Discover and recommend awards/competitions for student"""
    try:
        # Create agent
        agent = AwardsAgent(request.student_id)

        # Run award discovery
        result = await agent.run(request.message)

        # Cleanup
        await agent.cleanup()

        return AwardsResponse(**result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/application-strategy", response_model=AwardsResponse)
async def application_strategy(request: MessageRequest):
    """Get application strategy for specific award"""
    try:
        agent = AwardsAgent(request.student_id)
        result = await agent.run(request.message)
        await agent.cleanup()
        return AwardsResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/essay-help", response_model=AwardsResponse)
async def essay_help(request: MessageRequest):
    """Get help with award essay writing"""
    try:
        agent = AwardsAgent(request.student_id)
        result = await agent.run(request.message)
        await agent.cleanup()
        return AwardsResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{student_id}")
async def get_recommendations(student_id: str):
    """Retrieve existing award recommendations for student"""
    try:
        # Create agent to access memory
        agent = AwardsAgent(student_id)

        # Get award recommendations from memory
        all_facts = await agent.memory.warm.get_facts_by_category("awards")

        await agent.cleanup()

        if not all_facts:
            raise HTTPException(status_code=404, detail="No award recommendations found")

        # Extract most recent recommendations
        awards_fact = max(all_facts, key=lambda f: f.get("id", 0))
        awards_data = awards_fact.get("value", {})

        return {
            "student_id": student_id,
            "recommendations": awards_data.get("recommendations", []),
            "count": awards_data.get("count", 0),
            "created_at": awards_fact.get("created_at"),
            "status": "active"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{student_id}/status")
async def get_status(student_id: str):
    """Get awards recommendation status"""
    try:
        # Create agent to check if recommendations exist
        agent = AwardsAgent(student_id)

        # Check if recommendations exist
        all_facts = await agent.memory.warm.get_facts_by_category("awards")

        await agent.cleanup()

        has_recommendations = len(all_facts) > 0

        recommendation_count = 0
        if has_recommendations:
            latest_fact = max(all_facts, key=lambda f: f.get("id", 0))
            awards_data = latest_fact.get("value", {})
            recommendation_count = awards_data.get("count", 0)

        return {
            "student_id": student_id,
            "has_recommendations": has_recommendations,
            "recommendation_count": recommendation_count
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
