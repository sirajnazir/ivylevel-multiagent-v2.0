"""Scholarships Agent API endpoints"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
from agents.scholarships_agent import ScholarshipsAgent

router = APIRouter(prefix="/api/scholarships", tags=["scholarships"])

class MessageRequest(BaseModel):
    student_id: str
    message: str

class ScholarshipsResponse(BaseModel):
    response: str
    agent: str
    recommendations: Optional[List[Dict[str, Any]]] = None
    total_potential: Optional[int] = None
    intelligence_used: List[str] = []
    execution_time: Optional[float] = None

@router.post("/discover", response_model=ScholarshipsResponse)
async def discover_scholarships(request: MessageRequest):
    """Discover and recommend scholarships for student"""
    try:
        # Create agent
        agent = ScholarshipsAgent(request.student_id)

        # Run scholarship discovery
        result = await agent.run(request.message)

        # Cleanup
        await agent.cleanup()

        return ScholarshipsResponse(**result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{student_id}")
async def get_recommendations(student_id: str):
    """Retrieve existing scholarship recommendations for student"""
    try:
        # Create agent to access memory
        agent = ScholarshipsAgent(student_id)

        # Get scholarship recommendations from memory
        all_facts = await agent.memory.warm.get_facts_by_category("scholarships")

        await agent.cleanup()

        if not all_facts:
            raise HTTPException(status_code=404, detail="No scholarship recommendations found")

        # Extract most recent recommendations
        scholarships_fact = max(all_facts, key=lambda f: f.get("id", 0))
        scholarships_data = scholarships_fact.get("value", {})
        recommendations = scholarships_data.get("recommendations", [])

        # Calculate total potential
        total_potential = sum(r.get("amount_max", 0) for r in recommendations)

        return {
            "student_id": student_id,
            "recommendations": recommendations,
            "total_potential": total_potential,
            "created_at": scholarships_fact.get("created_at"),
            "status": "active"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{student_id}/status")
async def get_status(student_id: str):
    """Get scholarship recommendation status"""
    try:
        # Create agent to check if recommendations exist
        agent = ScholarshipsAgent(student_id)

        # Check if recommendations exist
        all_facts = await agent.memory.warm.get_facts_by_category("scholarships")

        await agent.cleanup()

        has_recommendations = len(all_facts) > 0

        recommendation_count = 0
        total_potential = 0
        if has_recommendations:
            latest_fact = max(all_facts, key=lambda f: f.get("id", 0))
            scholarships_data = latest_fact.get("value", {})
            recommendations = scholarships_data.get("recommendations", [])
            recommendation_count = len(recommendations)
            total_potential = sum(r.get("amount_max", 0) for r in recommendations)

        return {
            "student_id": student_id,
            "has_recommendations": has_recommendations,
            "recommendation_count": recommendation_count,
            "total_potential": total_potential
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
