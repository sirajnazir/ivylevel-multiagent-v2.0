"""Extracurriculars Agent API endpoints"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
from agents.extracurriculars_agent import ExtracurricularsAgent

router = APIRouter(prefix="/api/ecs", tags=["extracurriculars"])

class MessageRequest(BaseModel):
    student_id: str
    message: str

class ECSResponse(BaseModel):
    response: str
    agent: str
    recommendations: Optional[List[Dict[str, Any]]] = None
    current_ecs: Optional[List[Dict[str, Any]]] = None
    intelligence_used: List[str] = []
    execution_time: Optional[float] = None

@router.post("/recommend", response_model=ECSResponse)
async def recommend_ecs(request: MessageRequest):
    """Get extracurricular activity recommendations"""
    try:
        # Create agent
        agent = ExtracurricularsAgent(request.student_id)

        # Run EC recommendations
        result = await agent.run(request.message)

        # Cleanup
        await agent.cleanup()

        return ECSResponse(**result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{student_id}")
async def get_recommendations(student_id: str):
    """Retrieve existing EC recommendations for student"""
    try:
        # Create agent to access memory
        agent = ExtracurricularsAgent(student_id)

        # Get EC recommendations from memory
        all_facts = await agent.memory.warm.get_facts_by_category("ecs")

        await agent.cleanup()

        if not all_facts:
            raise HTTPException(status_code=404, detail="No EC recommendations found")

        # Extract most recent recommendations
        ecs_fact = max(all_facts, key=lambda f: f.get("id", 0))
        ecs_data = ecs_fact.get("value", {})

        return {
            "student_id": student_id,
            "recommendations": ecs_data.get("recommendations", []),
            "created_at": ecs_fact.get("created_at"),
            "status": "active"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{student_id}/current")
async def get_current_ecs(student_id: str):
    """Get student's current extracurricular activities"""
    try:
        # Create agent to access memory
        agent = ExtracurricularsAgent(student_id)

        # Get current ECs from memory
        all_facts = await agent.memory.warm.get_facts_by_category("extracurriculars")

        await agent.cleanup()

        current_ecs = []
        for fact in all_facts:
            value = fact.get("value", {})
            if isinstance(value, dict) and "activity" in value:
                current_ecs.append(value)

        return {
            "student_id": student_id,
            "current_ecs": current_ecs,
            "count": len(current_ecs)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{student_id}/status")
async def get_status(student_id: str):
    """Get EC recommendation status"""
    try:
        # Create agent to check if recommendations exist
        agent = ExtracurricularsAgent(student_id)

        # Check if recommendations exist
        all_facts = await agent.memory.warm.get_facts_by_category("ecs")

        await agent.cleanup()

        has_recommendations = len(all_facts) > 0

        recommendation_count = 0
        if has_recommendations:
            latest_fact = max(all_facts, key=lambda f: f.get("id", 0))
            ecs_data = latest_fact.get("value", {})
            recommendations = ecs_data.get("recommendations", [])
            recommendation_count = len(recommendations)

        return {
            "student_id": student_id,
            "has_recommendations": has_recommendations,
            "recommendation_count": recommendation_count
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
