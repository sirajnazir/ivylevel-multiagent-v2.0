"""Assessment Agent API endpoints with stateful conversation management"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
from agents.assessment_agent import EnhancedAssessmentAgent as AssessmentAgent
from utils.intelligence_tracer import tracer
import psycopg2
import os
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/assessment", tags=["assessment"])

# Sync database connection for assessment agent
def get_sync_db():
    """Get synchronous psycopg2 connection for assessment agent"""
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/ivylevel")
    conn = psycopg2.connect(DATABASE_URL)
    try:
        yield conn
    finally:
        conn.close()

class MessageRequest(BaseModel):
    student_id: str
    message: str
    conversation_id: Optional[str] = None

class MessageResponse(BaseModel):
    response: str
    agent: str
    facts_collected: int
    phase: int
    layer: int
    progress: str
    intelligence_traces: List[dict] = []
    facts_extracted: List[str] = []
    next_questions: List[str] = []
    conversation_id: str
    citations: Optional[Dict[str, Any]] = None  # v1.5: Intelligence citations

@router.post("/message", response_model=MessageResponse)
async def send_message(request: MessageRequest, db = Depends(get_sync_db)):
    """Send message to assessment agent with stateful conversation management"""
    try:
        logger.info(f"[API] Assessment message from student {request.student_id}")

        # Configure tracer with database connection and student ID
        tracer.db_conn = db
        tracer.set_student_id(request.student_id)

        # Create agent with database connection and tracer (loads state automatically)
        agent = AssessmentAgent(request.student_id, db, tracer=tracer)

        # Process message (state is persisted automatically)
        # NOTE: process_message is synchronous, not async
        result = agent.process_message(request.message)

        # Get debug traces from database
        recent_traces = []
        try:
            cur = db.cursor()
            cur.execute("""
                SELECT trace_category, message, metadata, timestamp
                FROM assessment_debug_traces
                WHERE student_id = %s
                ORDER BY timestamp DESC
                LIMIT 5
            """, (request.student_id,))
            rows = cur.fetchall()
            for row in rows:
                recent_traces.append({
                    "category": row[0],
                    "message": row[1],
                    "metadata": row[2],
                    "timestamp": row[3].isoformat() if row[3] else None
                })
        except Exception as trace_err:
            logger.warning(f"Could not fetch traces: {trace_err}")

        # Extract facts from result
        facts_extracted = result.get('facts_extracted', [])

        # Get current state from agent
        facts_collected = agent.state.get('facts_collected', 0)
        current_phase = agent.state.get('current_phase', 1)
        current_layer = agent.state.get('current_layer', 1)

        # Get citations, ensure it's a dict (not list)
        citations = result.get('citations', {})
        if not isinstance(citations, dict):
            citations = {}  # Convert non-dict to empty dict

        return MessageResponse(
            response=result.get('response', ''),
            agent='assessment',
            facts_collected=facts_collected,
            phase=current_phase,
            layer=current_layer,
            progress=f"{facts_collected}/105 facts, Layer {current_layer}/27",
            intelligence_traces=recent_traces,
            facts_extracted=facts_extracted,
            next_questions=result.get('next_questions', []),
            conversation_id=request.conversation_id or f"conv_{request.student_id}",
            citations=citations  # v1.5: Pass through citations (guaranteed dict)
        )

    except Exception as e:
        logger.error(f"[API] Assessment error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status/{student_id}")
async def get_status(student_id: str, db = Depends(get_sync_db)):
    """Get assessment status from database"""
    try:
        cur = db.cursor()
        cur.execute("""
            SELECT current_phase, current_layer, facts_collected, welcome_sent, updated_at, state_version,
                   conversation_history
            FROM conversation_state
            WHERE student_id = %s
        """, (student_id,))

        row = cur.fetchone()

        if not row:
            return {
                "student_id": student_id,
                "status": "not_started",
                "message": "No assessment started yet",
                "message_count": 0,
                "conversation_history": []
            }

        # Parse conversation history
        conversation_history = row[6] if row[6] else []
        message_count = len(conversation_history)

        return {
            "student_id": student_id,
            "status": "in_progress",
            "current_phase": row[0],
            "current_layer": row[1],
            "facts_collected": row[2],
            "welcome_sent": row[3],
            "last_updated": row[4].isoformat(),
            "state_version": str(row[5]) if row[5] else None,
            "message_count": message_count,
            "conversation_history": conversation_history
        }
    except Exception as e:
        logger.error(f"Error getting status: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/student/{student_id}/summary")
async def get_assessment_summary(student_id: str, db = Depends(get_sync_db)):
    """Get assessment summary with state and intelligence traces"""
    try:
        # Get state
        cur = db.cursor()
        cur.execute("""
            SELECT current_phase, current_layer, facts_collected, welcome_sent,
                   conversation_history, questions_asked
            FROM conversation_state
            WHERE student_id = %s
        """, (student_id,))

        row = cur.fetchone()

        if not row:
            return {
                "student_id": student_id,
                "status": "no_data",
                "message": "No assessment data yet. Start a conversation to begin."
            }

        # Get intelligence traces summary
        summary = tracer.get_session_summary(student_id)

        return {
            "student_id": student_id,
            "status": "active",
            "current_phase": row[0],
            "current_layer": row[1],
            "facts_collected": row[2],
            "conversation_turns": len(row[4]) if row[4] else 0,
            "questions_asked": len(row[5]) if row[5] else 0,
            "total_intelligences": summary.get('total_intelligences_invoked', 0),
            "unique_types": summary.get('unique_intelligence_types', 0),
            "avg_confidence": summary.get('avg_confidence', 0),
            "intelligence_breakdown": summary.get('intelligence_type_breakdown', {})
        }

    except Exception as e:
        logger.error(f"Error getting assessment summary: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/student/{student_id}/traces")
async def get_debug_traces(student_id: str, db = Depends(get_sync_db), limit: int = 50, category: Optional[str] = None):
    """Get debug traces for a student"""
    try:
        cur = db.cursor()

        if category:
            cur.execute("""
                SELECT trace_category, message, metadata, timestamp
                FROM assessment_debug_traces
                WHERE student_id = %s AND trace_category = %s
                ORDER BY timestamp DESC
                LIMIT %s
            """, (student_id, category, limit))
        else:
            cur.execute("""
                SELECT trace_category, message, metadata, timestamp
                FROM assessment_debug_traces
                WHERE student_id = %s
                ORDER BY timestamp DESC
                LIMIT %s
            """, (student_id, limit))

        rows = cur.fetchall()

        traces = []
        for row in rows:
            traces.append({
                "category": row[0],
                "message": row[1],
                "metadata": row[2],
                "timestamp": row[3].isoformat()
            })

        return {
            "student_id": student_id,
            "total_traces": len(traces),
            "traces": traces
        }

    except Exception as e:
        logger.error(f"Error getting traces: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/student/{student_id}/reset")
async def reset_assessment(student_id: str, db = Depends(get_sync_db)):
    """Reset assessment state for a student"""
    try:
        cur = db.cursor()

        # Delete state
        cur.execute("DELETE FROM conversation_state WHERE student_id = %s", (student_id,))

        # Delete question history
        cur.execute("DELETE FROM question_history WHERE student_id = %s", (student_id,))

        # Delete traces
        cur.execute("DELETE FROM assessment_debug_traces WHERE student_id = %s", (student_id,))

        db.commit()

        return {
            "student_id": student_id,
            "status": "reset",
            "message": "Assessment state reset successfully"
        }

    except Exception as e:
        db.rollback()
        logger.error(f"Error resetting assessment: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
