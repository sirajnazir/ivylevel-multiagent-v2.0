"""
Intelligence Trace API Router
"""

from fastapi import APIRouter, HTTPException
from typing import Dict
from utils.intelligence_tracer import tracer

router = APIRouter(prefix="/api/intelligence", tags=["intelligence-trace"])

@router.get("/trace/{student_id}")
async def get_student_intelligence_trace(student_id: str):
    summary = tracer.get_session_summary(student_id)

    if 'error' in summary:
        raise HTTPException(status_code=404, detail=summary['error'])

    return {
        "student_id": student_id,
        "summary": summary
    }

@router.get("/stats")
async def get_intelligence_stats():
    all_traces = tracer.trace_log

    if not all_traces:
        return {"message": "No traces yet"}

    return {
        'total_invocations': len(all_traces),
        'avg_confidence': sum(t.confidence for t in all_traces) / len(all_traces)
    }

@router.get("/validation")
async def validate_intelligence_usage():
    all_traces = tracer.trace_log

    if not all_traces:
        return {"validation_status": "NO_DATA"}

    traces_with_evidence = sum(1 for t in all_traces if t.evidence)
    validation_status = "PASS" if (traces_with_evidence / len(all_traces) > 0.8) else "FAIL"

    return {
        "validation_status": validation_status,
        "total_traces": len(all_traces),
        "evidence_rate": f"{(traces_with_evidence / len(all_traces)) * 100:.1f}%"
    }
