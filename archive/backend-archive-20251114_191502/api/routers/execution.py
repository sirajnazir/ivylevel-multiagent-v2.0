"""Execution Agent API endpoints"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
from agents.execution_agent import ExecutionAgent

router = APIRouter(prefix="/api/execution", tags=["execution"])

class MessageRequest(BaseModel):
    student_id: str
    message: str

class ExecutionResponse(BaseModel):
    response: str
    agent: str
    schedule: Optional[Dict[str, Any]] = None
    todays_tasks: Optional[List[Dict[str, Any]]] = None
    week_summary: Optional[Dict[str, Any]] = None
    intelligence_used: List[str] = []

@router.post("/plan-week", response_model=ExecutionResponse)
async def plan_week(request: MessageRequest):
    """Create 168-hour weekly schedule"""
    try:
        # Create agent
        agent = ExecutionAgent(request.student_id)

        # Run weekly planning
        result = await agent.run("Plan my week")

        # Cleanup
        await agent.cleanup()

        return ExecutionResponse(**result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/daily-checkin", response_model=ExecutionResponse)
async def daily_checkin(request: MessageRequest):
    """Daily progress check-in"""
    try:
        # Create agent
        agent = ExecutionAgent(request.student_id)

        # Run daily check-in
        result = await agent.run("Daily check-in")

        # Cleanup
        await agent.cleanup()

        return ExecutionResponse(**result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/support", response_model=ExecutionResponse)
async def mid_week_support(request: MessageRequest):
    """Mid-week support for blocking issues"""
    try:
        # Create agent
        agent = ExecutionAgent(request.student_id)

        # Run support
        result = await agent.run(request.message)

        # Cleanup
        await agent.cleanup()

        return ExecutionResponse(**result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/weekly-review", response_model=ExecutionResponse)
async def weekly_review(request: MessageRequest):
    """End-of-week review"""
    try:
        # Create agent
        agent = ExecutionAgent(request.student_id)

        # Run weekly review
        result = await agent.run("Weekly review")

        # Cleanup
        await agent.cleanup()

        return ExecutionResponse(**result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{student_id}/schedule")
async def get_schedule(student_id: str):
    """Get current weekly schedule"""
    try:
        # Create agent
        agent = ExecutionAgent(student_id)

        # Load schedule
        schedule = await agent._load_weekly_schedule()

        await agent.cleanup()

        if not schedule:
            raise HTTPException(status_code=404, detail="No weekly schedule found")

        return {
            "student_id": student_id,
            "schedule": schedule,
            "week_of": schedule.get("week_of")
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{student_id}/status")
async def get_status(student_id: str):
    """Get execution status"""
    try:
        # Create agent
        agent = ExecutionAgent(student_id)

        # Check if schedule exists
        schedule = await agent._load_weekly_schedule()

        await agent.cleanup()

        has_schedule = schedule is not None

        return {
            "student_id": student_id,
            "has_weekly_schedule": has_schedule,
            "current_week": schedule.get("week_of") if schedule else None
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
