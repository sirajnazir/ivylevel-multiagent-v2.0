"""
Students API Router

Endpoints for student profile management.
"""

from fastapi import APIRouter, HTTPException
import asyncpg
import os

router = APIRouter(prefix="/api/students", tags=["students"])


async def get_db_connection():
    """Get database connection."""
    database_url = os.getenv("DATABASE_URL")
    if database_url.startswith("postgresql://"):
        database_url = database_url.replace("postgresql://", "")

    parts = database_url.split("@")
    if len(parts) != 2:
        raise ValueError("Invalid DATABASE_URL format")

    auth = parts[0]
    host_db = parts[1]

    user, password = auth.split(":")
    host_port, database = host_db.split("/")
    host, port = host_port.split(":") if ":" in host_port else (host_port, "5432")

    conn = await asyncpg.connect(
        user=user,
        password=password,
        database=database,
        host=host,
        port=port
    )
    return conn


@router.get("/{student_id}")
async def get_student_profile(student_id: str):
    """
    Get student profile by ID or email.

    Returns comprehensive student profile with all associated data.
    """
    conn = None
    try:
        conn = await get_db_connection()

        # Try to find student by student_id or email
        if "@" in student_id:
            student = await conn.fetchrow(
                "SELECT * FROM students WHERE email = $1",
                student_id
            )
        else:
            # Try by student_id (primary key)
            student = await conn.fetchrow(
                "SELECT * FROM students WHERE student_id = $1",
                student_id
            )

        if not student:
            raise HTTPException(status_code=404, detail=f"Student not found: {student_id}")

        # Get associated facts
        facts = await conn.fetch(
            "SELECT * FROM student_facts WHERE student_id = $1 ORDER BY fact_key",
            student['student_id']
        )

        # Get goals (if goals table exists)
        try:
            goals = await conn.fetch(
                "SELECT * FROM goals WHERE student_id = $1 ORDER BY target_date",
                student['student_id']
            )
        except Exception:
            # Goals table doesn't exist yet
            goals = []

        # Build profile response
        full_name = student.get('full_name', 'Student')
        name_parts = full_name.split(' ', 1)
        first_name = name_parts[0] if name_parts else 'Student'
        last_name = name_parts[1] if len(name_parts) > 1 else ''

        # Calculate grade from graduation year (if available)
        grade = None
        if student.get('graduation_year'):
            from datetime import datetime
            current_year = datetime.now().year
            grade = 12 - (student['graduation_year'] - current_year)
            if grade < 9 or grade > 12:
                grade = None  # Out of range

        # Get real IvyScore by calling the ivyscore endpoint logic
        ivyscore_data = await get_ivyscore(student['student_id'])

        profile = {
            "id": str(student['student_id']),
            "email": student.get('email', ''),
            "name": full_name,
            "firstName": first_name,
            "lastName": last_name,
            "grade": grade,
            "school": student.get('high_school'),
            "graduationYear": student.get('graduation_year'),
            "ivyScore": ivyscore_data,
            "profile": {
                "gpa": float(student['gpa_unweighted']) if student.get('gpa_unweighted') else None,
                "satScore": student.get('sat_score'),
                "actScore": student.get('act_score'),
                "apCourses": [],  # Would extract from facts
                "honors": [],
                "interests": []  # Would extract from facts
            },
            "timeline": {
                "currentPhase": student.get('current_phase', 'assessment'),
                "nextMilestone": {
                    "title": "Complete Initial Assessment",
                    "date": "2025-12-01",
                    "description": "Finish comprehensive profile evaluation"
                }
            },
            "facts": [
                {
                    "id": str(f['id']),
                    "key": f['fact_key'],
                    "value": f['fact_value'],
                    "when": str(f['fact_when']) if f.get('fact_when') else None,
                    "provenance": f.get('provenance_chip_id')
                }
                for f in facts
            ],
            "goals": [
                {
                    "id": str(g['id']),
                    "type": g['type'],
                    "description": g['description'],
                    "targetDate": str(g['target_date']) if g.get('target_date') else None,
                    "status": g['status'],
                    "progress": g['progress']
                }
                for g in goals
            ]
        }

        return profile

    except HTTPException:
        raise
    except Exception as e:
        print(f"Error fetching student: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if conn:
            await conn.close()


@router.get("/{student_id}/ivyscore")
async def get_ivyscore(student_id: str):
    """Get student's IvyScore - calculated from actual facts using TYPE-081."""
    conn = None
    try:
        conn = await get_db_connection()

        # Get all facts for the student
        facts_query = """
            SELECT kind, value, confidence, numeric_value
            FROM vital_facts
            WHERE student_id = $1
            ORDER BY created_ts DESC
        """
        facts_rows = await conn.fetch(facts_query, student_id)

        # Convert to the format expected by TYPE-081
        facts = [
            {
                "tier": 1,  # Would need to map from fact_kinds table
                "category": row["kind"].split("_")[0] if "_" in row["kind"] else "profile",
                "fact_type": row["kind"],
                "value": row["value"],
                "confidence": 0.9  # Default high confidence
            }
            for row in facts_rows
        ]

        # If no facts, return zero scores
        if len(facts) == 0:
            return {
                "current": 0.0,
                "target": 10.0,
                "history": [],
                "dimensions": {
                    "academic": 0.0,
                    "extracurricular": 0.0,
                    "leadership": 0.0,
                    "awards": 0.0,
                    "essays": 0.0,
                    "recommendations": 0.0
                }
            }

        # Use TYPE-081 to calculate IvyScore
        from intelligence.type_081_quality_scoring import execute as calculate_ivy_score

        result = await calculate_ivy_score({
            "facts": facts,
            "target_facts": 105,
            "student_id": student_id
        })

        ivy_score = result.get("data", {}).get("ivy_score", 0.0)
        components = result.get("data", {}).get("components", {})

        # Get history from database
        history_query = """
            SELECT score, computed_at
            FROM ivyscore_history
            WHERE student_id = $1
            ORDER BY computed_at DESC
            LIMIT 10
        """
        history_rows = await conn.fetch(history_query, student_id)

        history = [
            {
                "date": row["computed_at"].strftime("%Y-%m-%d"),
                "score": float(row["score"]) * 10.0  # Convert 0-1 to 0-10 scale
            }
            for row in history_rows
        ]

        return {
            "current": round(ivy_score, 1),
            "target": 10.0,
            "history": history,
            "dimensions": {
                "academic": round(components.get("fact_count_score", 0.0), 1),
                "extracurricular": round(components.get("tier_distribution_score", 0.0), 1),
                "leadership": round(components.get("category_completeness_score", 0.0), 1),
                "awards": round(components.get("confidence_score", 0.0), 1),
                "essays": 0.0,  # Not yet implemented
                "recommendations": 0.0  # Not yet implemented
            }
        }

    except Exception as e:
        # Return zeros on error rather than failing
        return {
            "current": 0.0,
            "target": 10.0,
            "history": [],
            "dimensions": {
                "academic": 0.0,
                "extracurricular": 0.0,
                "leadership": 0.0,
                "awards": 0.0,
                "essays": 0.0,
                "recommendations": 0.0
            }
        }
    finally:
        if conn:
            await conn.close()


@router.get("/{student_id}/timeline")
async def get_timeline(student_id: str):
    """Get student's timeline and milestones."""
    return {
        "currentPhase": "assessment",
        "milestones": [
            {
                "title": "Complete Initial Assessment",
                "date": "2025-12-01",
                "status": "in_progress",
                "description": "Comprehensive profile evaluation"
            },
            {
                "title": "Strategic Plan Creation",
                "date": "2025-12-15",
                "status": "pending",
                "description": "Develop personalized roadmap"
            }
        ],
        "nextMilestone": {
            "title": "Complete Initial Assessment",
            "date": "2025-12-01",
            "description": "Finish comprehensive profile evaluation"
        }
    }
