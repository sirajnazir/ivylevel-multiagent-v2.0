"""Assessment Agent API endpoints"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
from backend.agents.assessment_agent import AssessmentAgent

router = APIRouter(prefix="/api/assessment", tags=["assessment"])

class MessageRequest(BaseModel):
    student_id: str
    message: str

class MessageResponse(BaseModel):
    response: str
    agent: str
    facts_collected: int

@router.post("/message", response_model=MessageResponse)
async def send_message(request: MessageRequest):
    """Send message to assessment agent"""
    try:
        # Create agent
        agent = AssessmentAgent(request.student_id)

        # Run
        result = await agent.run(request.message)

        # Cleanup
        await agent.cleanup()

        return MessageResponse(**result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status/{student_id}")
async def get_status(student_id: str):
    """Get assessment status"""
    return {
        "student_id": student_id,
        "status": "in_progress",
        "facts_collected": 0  # TODO: Query from database
    }
