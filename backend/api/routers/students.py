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

        # Try to find student by email or UUID
        if "@" in student_id:
            student = await conn.fetchrow(
                "SELECT * FROM students WHERE email = $1",
                student_id
            )
        else:
            # Try UUID
            try:
                import uuid
                uuid_val = uuid.UUID(student_id)
                student = await conn.fetchrow(
                    "SELECT * FROM students WHERE id = $1",
                    uuid_val
                )
            except ValueError:
                # Not a valid UUID, try as email anyway
                student = await conn.fetchrow(
                    "SELECT * FROM students WHERE email = $1",
                    student_id
                )

        if not student:
            raise HTTPException(status_code=404, detail=f"Student not found: {student_id}")

        # Get associated facts
        facts = await conn.fetch(
            "SELECT * FROM facts WHERE student_id = $1 ORDER BY tier, category",
            student['id']
        )

        # Get goals
        goals = await conn.fetch(
            "SELECT * FROM goals WHERE student_id = $1 ORDER BY target_date",
            student['id']
        )

        # Build profile response
        profile = {
            "id": str(student['id']),
            "email": student['email'],
            "name": f"{student['first_name']} {student['last_name']}",
            "firstName": student['first_name'],
            "lastName": student['last_name'],
            "grade": 10,  # Default, would come from student data
            "school": "Test High School",
            "graduationYear": student.get('graduation_year', 2027),
            "ivyScore": {
                "current": 7.2,  # Would calculate from facts/data
                "history": [],
                "dimensions": {
                    "academic": 7.5,
                    "extracurricular": 6.8,
                    "leadership": 7.0,
                    "awards": 6.0,
                    "essays": 7.5,
                    "recommendations": 7.0
                }
            },
            "profile": {
                "gpa": 3.8,  # Would extract from facts
                "satScore": 1450,
                "actScore": None,
                "apCourses": ["AP English", "AP Calculus", "AP Chemistry"],
                "honors": [],
                "interests": ["journalism", "creative writing", "animal welfare"]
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
                    "tier": f['tier'],
                    "category": f['category'],
                    "subcategory": f.get('subcategory'),
                    "value": f['value'],
                    "confidence": float(f['confidence'])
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
    """Get student's IvyScore details."""
    # Simplified - would normally calculate from actual data
    return {
        "current": 7.2,
        "target": 9.0,
        "history": [
            {"date": "2025-10-01", "score": 6.8},
            {"date": "2025-11-01", "score": 7.2}
        ],
        "dimensions": {
            "academic": 7.5,
            "extracurricular": 6.8,
            "leadership": 7.0,
            "awards": 6.0,
            "essays": 7.5,
            "recommendations": 7.0
        }
    }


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
