"""Programs Agent API endpoints"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
from agents.programs_agent import ProgramsAgent

router = APIRouter(prefix="/api/programs", tags=["programs"])

class MessageRequest(BaseModel):
    student_id: str
    message: str

class ProgramsResponse(BaseModel):
    response: str
    agent: str
    recommendations: Optional[List[Dict[str, Any]]] = None
    intelligence_used: List[str] = []
    execution_time: Optional[float] = None

@router.post("/recommend", response_model=ProgramsResponse)
async def recommend_programs(request: MessageRequest):
    """Get summer program recommendations"""
    try:
        # Create agent
        agent = ProgramsAgent(request.student_id)

        # Run program recommendations
        result = await agent.run(request.message)

        # Cleanup
        await agent.cleanup()

        return ProgramsResponse(**result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{student_id}")
async def get_recommendations(student_id: str):
    """Retrieve existing program recommendations for student"""
    try:
        # Create agent to access memory
        agent = ProgramsAgent(student_id)

        # Get program recommendations from memory
        all_facts = await agent.memory.warm.get_facts_by_category("programs")

        await agent.cleanup()

        if not all_facts:
            raise HTTPException(status_code=404, detail="No program recommendations found")

        # Extract most recent recommendations
        programs_fact = max(all_facts, key=lambda f: f.get("id", 0))
        programs_data = programs_fact.get("value", {})

        return {
            "student_id": student_id,
            "recommendations": programs_data.get("recommendations", []),
            "created_at": programs_fact.get("created_at"),
            "status": "active"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{student_id}/status")
async def get_status(student_id: str):
    """Get program recommendation status"""
    try:
        # Create agent to check if recommendations exist
        agent = ProgramsAgent(student_id)

        # Check if recommendations exist
        all_facts = await agent.memory.warm.get_facts_by_category("programs")

        await agent.cleanup()

        has_recommendations = len(all_facts) > 0

        recommendation_count = 0
        if has_recommendations:
            latest_fact = max(all_facts, key=lambda f: f.get("id", 0))
            programs_data = latest_fact.get("value", {})
            recommendations = programs_data.get("recommendations", [])
            recommendation_count = len(recommendations)

        return {
            "student_id": student_id,
            "has_recommendations": has_recommendations,
            "recommendation_count": recommendation_count
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
