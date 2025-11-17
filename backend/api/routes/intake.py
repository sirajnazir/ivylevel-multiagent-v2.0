"""
Intake Form API Routes - v3.2.0 MVA Optimization

Pre-populates MVA facts from a quick 2-3 minute intake form, reducing
assessment friction from 30-45 minutes to 10-15 minutes.

Created: 2025-11-17
Part of: v3.2.0 MVA Optimization
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import logging
from datetime import datetime

from primitives.fact_store import FactStore

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/intake", tags=["intake"])


# ============================================================================
# PYDANTIC MODELS
# ============================================================================

class IntakeFormData(BaseModel):
    """
    Intake form submission data

    6 MVA facts collected via simple form (2-3 minutes):
    - grade: Dropdown (9th, 10th, 11th, 12th)
    - school_name: Text input
    - interests: Text area
    - activities: Text area
    - gpa: Number input (optional)
    - dream_school: Text input (optional)
    """
    student_id: str = Field(..., description="Student ID (e.g., 'new-huda')")
    student_name: str = Field(..., description="Student's first name")

    # P0 Facts (Always asked)
    grade: str = Field(..., description="9th, 10th, 11th, or 12th")
    school_name: str = Field(..., description="High school name")
    interests: str = Field(..., description="Academic interests, passions, hobbies")

    # P1 Facts (Optional but encouraged)
    activities: Optional[str] = Field(None, description="Current activities and projects")
    gpa: Optional[float] = Field(None, description="GPA (unweighted if available)")
    dream_school: Optional[str] = Field(None, description="Dream schools or college preferences")


class IntakeResponse(BaseModel):
    """Response from intake form submission"""
    success: bool
    student_id: str
    facts_stored: int
    mva_completion: Dict[str, Any]
    next_step: str


# ============================================================================
# GRADE MAPPING
# ============================================================================

GRADE_MAP = {
    "9th": "freshman",
    "10th": "sophomore",
    "11th": "junior",
    "12th": "senior",
    "freshman": "freshman",
    "sophomore": "sophomore",
    "junior": "junior",
    "senior": "senior"
}


# ============================================================================
# ROUTES
# ============================================================================

@router.post("/submit", response_model=IntakeResponse)
async def submit_intake_form(data: IntakeFormData) -> IntakeResponse:
    """
    Submit intake form and pre-populate MVA facts

    This endpoint:
    1. Validates intake form data
    2. Maps form fields to fact kinds
    3. Stores facts in vital_facts table
    4. Returns MVA completion status

    Args:
        data: Intake form data

    Returns:
        IntakeResponse with success status and MVA completion
    """
    logger.info(f"[INTAKE] Processing form for student {data.student_id}")

    try:
        fact_store = FactStore()
        facts_to_store = []

        # ====================================================================
        # MAP INTAKE FIELDS TO MVA FACTS
        # ====================================================================

        # MVA Fact 1: Grade (P0)
        if data.grade:
            grade_value = GRADE_MAP.get(data.grade.lower(), data.grade)
            facts_to_store.append({
                "kind": "profile_grade_level",
                "value": grade_value,
                "confidence": 1.0,
                "extraction_source": "intake_form"
            })

        # MVA Fact 2: School (P0)
        if data.school_name:
            facts_to_store.append({
                "kind": "context_educational_setting",
                "value": data.school_name.strip(),
                "confidence": 1.0,
                "extraction_source": "intake_form"
            })

        # MVA Fact 3: Passion/Interests (P0)
        if data.interests:
            facts_to_store.append({
                "kind": "interests_academic_subject",
                "value": data.interests.strip(),
                "confidence": 1.0,
                "extraction_source": "intake_form"
            })

        # MVA Fact 4: Activities (P1)
        if data.activities:
            facts_to_store.append({
                "kind": "activities_project",
                "value": data.activities.strip(),
                "confidence": 1.0,
                "extraction_source": "intake_form"
            })

        # MVA Fact 5: GPA (P1)
        if data.gpa is not None:
            facts_to_store.append({
                "kind": "gpa_unweighted",
                "value": str(data.gpa),
                "confidence": 1.0,
                "extraction_source": "intake_form"
            })

        # MVA Fact 6: Dream School (P1)
        if data.dream_school:
            facts_to_store.append({
                "kind": "context_goal",
                "value": data.dream_school.strip(),
                "confidence": 1.0,
                "extraction_source": "intake_form"
            })

        # ====================================================================
        # STORE FACTS
        # ====================================================================

        for fact_data in facts_to_store:
            await fact_store.store_fact(
                student_id=data.student_id,
                kind=fact_data["kind"],
                value=fact_data["value"],
                confidence=fact_data["confidence"],
                extraction_source=fact_data["extraction_source"]
            )

        logger.info(f"[INTAKE] Stored {len(facts_to_store)} facts for {data.student_id}")

        # ====================================================================
        # CALCULATE MVA COMPLETION
        # ====================================================================

        # Simple calculation without loading TYPE-080 (to avoid import issues)
        # Just count the facts we stored
        mva_status = {
            "count": len(facts_to_store),
            "total": 6,
            "percentage": (len(facts_to_store) / 6) * 100,
            "can_skip_to_strategy": len(facts_to_store) >= 4,
            "collected": [fact_data["kind"] for fact_data in facts_to_store],
            "missing": []
        }

        # ====================================================================
        # DETERMINE NEXT STEP
        # ====================================================================

        if mva_status["can_skip_to_strategy"]:
            next_step = "strategy_discussion"
            message = f"Great! You've completed {mva_status['count']} of 6 questions. Ready to discuss your college strategy?"
        else:
            next_step = "assessment_continuation"
            missing_count = mva_status["total"] - mva_status["count"]
            message = f"Thanks! Just {missing_count} more quick questions and we can start planning your strategy."

        # ====================================================================
        # RETURN RESPONSE
        # ====================================================================

        return IntakeResponse(
            success=True,
            student_id=data.student_id,
            facts_stored=len(facts_to_store),
            mva_completion={
                "count": mva_status["count"],
                "total": mva_status["total"],
                "percentage": mva_status["percentage"],
                "can_skip_to_strategy": mva_status["can_skip_to_strategy"],
                "message": message
            },
            next_step=next_step
        )

    except Exception as e:
        logger.error(f"[INTAKE] Error processing form: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process intake form: {str(e)}"
        )


@router.get("/status/{student_id}")
async def get_intake_status(student_id: str) -> Dict[str, Any]:
    """
    Get intake form completion status for a student

    Args:
        student_id: Student ID

    Returns:
        MVA completion status
    """
    try:
        fact_store = FactStore()

        # Get all facts
        fact_set = await fact_store.get_facts(student_id)
        facts_dict = {fact.kind: fact.value for fact in fact_set.facts}

        # Simple MVA fact checking
        mva_fact_kinds = [
            "profile_grade_level",
            "context_educational_setting",
            "interests_academic_subject",
            "activities_project",
            "gpa_unweighted",
            "context_goal"
        ]

        mva_collected = [kind for kind in mva_fact_kinds if kind in facts_dict]
        mva_count = len(mva_collected)

        mva_status = {
            "count": mva_count,
            "total": 6,
            "percentage": (mva_count / 6) * 100,
            "can_skip_to_strategy": mva_count >= 4,
            "collected": mva_collected,
            "missing": [kind for kind in mva_fact_kinds if kind not in facts_dict]
        }

        return {
            "student_id": student_id,
            "mva_status": mva_status,
            "total_facts": len(fact_set.facts)
        }

    except Exception as e:
        logger.error(f"[INTAKE] Error getting status: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get intake status: {str(e)}"
        )
