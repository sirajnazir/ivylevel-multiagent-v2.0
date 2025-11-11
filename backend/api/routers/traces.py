"""Trace API Endpoints - Access deep execution traces

Provides endpoints to view:
- Turn-by-turn execution traces
- Pipeline performance analysis
- Intelligence type usage stats
"""

from fastapi import APIRouter, HTTPException
from typing import Optional
from utils.intelligence_tracer import tracer
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/traces", tags=["traces"])

@router.get("/turn/{student_id}")
async def get_all_turns(student_id: str):
    """Get all turn traces for a student"""
    try:
        result = tracer.get_turn_summary(student_id)

        if 'error' in result:
            raise HTTPException(status_code=404, detail=result['error'])

        return result

    except Exception as e:
        logger.error(f"Error getting turns for {student_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/turn/{student_id}/{turn_number}")
async def get_specific_turn(student_id: str, turn_number: int):
    """Get specific turn trace"""
    try:
        result = tracer.get_turn_summary(student_id, turn_number)

        if 'error' in result:
            raise HTTPException(status_code=404, detail=result['error'])

        return result

    except Exception as e:
        logger.error(f"Error getting turn {turn_number} for {student_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/pipeline/{student_id}")
async def get_pipeline_analysis(student_id: str):
    """Get pipeline performance analysis for a student"""
    try:
        result = tracer.get_pipeline_analysis(student_id)

        if 'error' in result:
            raise HTTPException(status_code=404, detail=result['error'])

        return result

    except Exception as e:
        logger.error(f"Error getting pipeline analysis for {student_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/session/{student_id}")
async def get_session_summary(student_id: str):
    """Get overall session intelligence summary"""
    try:
        result = tracer.get_session_summary(student_id)

        if 'error' in result:
            raise HTTPException(status_code=404, detail=result['error'])

        return result

    except Exception as e:
        logger.error(f"Error getting session summary for {student_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    """Check if trace system is operational"""
    return {
        "status": "healthy",
        "tracer_enabled": tracer.enabled,
        "logs_dir": str(tracer.logs_dir)
    }
