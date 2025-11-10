#!/usr/bin/env python3
"""
IvyLevel - Create Test Student Script

Creates a test student account "new-huda" for development and testing.
This student has a basic profile structure that can be used to test
all frontend and backend features.

Usage:
    python scripts/create_test_student.py
"""

import sys
import os
import asyncio
from datetime import datetime, date, timezone
import uuid

# Add parent directory to path to import app modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import asyncpg
from dotenv import load_dotenv

load_dotenv()


async def create_test_student():
    """Create a comprehensive test student profile."""

    # Get database URL from environment
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        print("❌ DATABASE_URL not found in environment variables")
        print("   Make sure backend/.env exists with DATABASE_URL set")
        return False

    # Convert PostgreSQL URL for asyncpg
    if database_url.startswith("postgresql://"):
        database_url = database_url.replace("postgresql://", "postgresql+asyncpg://", 1)

    # Extract connection params
    # Format: postgresql://user:password@host:port/database
    parts = database_url.replace("postgresql://", "").replace("postgresql+asyncpg://", "")
    if "@" in parts:
        auth, host_db = parts.split("@")
        user, password = auth.split(":")
        host_port, database = host_db.split("/")
        host, port = host_port.split(":") if ":" in host_port else (host_port, "5432")
    else:
        print("❌ Invalid DATABASE_URL format")
        return False

    print("Creating test student 'new-huda'...")
    print(f"Connecting to database: {host}:{port}/{database}")

    try:
        # Connect to database
        conn = await asyncpg.connect(
            user=user,
            password=password,
            database=database,
            host=host,
            port=port
        )

        # Check if student already exists
        existing = await conn.fetchrow(
            "SELECT * FROM students WHERE student_id = $1 OR email = $2",
            "new-huda",
            "new-huda@test.ivylevel.com"
        )

        if existing:
            print("✅ Test student 'new-huda' already exists")
            print(f"   Name: {existing['full_name']}")
            print(f"   Email: {existing['email']}")
            print(f"   ID: {existing['student_id']}")
            print(f"   Graduation Year: {existing.get('grad_year', 'Not set')}")
            await conn.close()
            return True

        # Create student record using actual schema
        await conn.execute("""
            INSERT INTO students (
                student_id, email, full_name, grad_year,
                graduation_year, created_ts, updated_at
            ) VALUES ($1, $2, $3, $4, $5, $6, $7)
        """,
            "new-huda",
            "new-huda@test.ivylevel.com",
            "Huda Test",
            2027,  # grad_year (legacy field)
            2027,  # graduation_year
            datetime.now(timezone.utc),
            datetime.now(timezone.utc)
        )

        print("✅ Created test student:")
        print(f"   ID: new-huda")
        print(f"   Name: Huda Test")
        print(f"   Email: new-huda@test.ivylevel.com")
        print(f"   Graduation Year: 2027")

        # Note: Facts and goals creation removed as these tables may have different schemas
        # or may not exist yet. The student record is sufficient for API testing.
        print("\nNote: Student created successfully. Additional profile data can be added via agents.")

        await conn.close()

        print("\n" + "=" * 60)
        print("✅ Test student setup complete!")
        print("=" * 60)
        print("\nYou can now:")
        print("  1. Start the backend: cd backend && uvicorn main:app --reload --port 8000")
        print("  2. Start the frontend: cd frontend && npm run dev")
        print("  3. Use student ID in API calls: new-huda")
        print("  4. Run API tests: cd backend && ./scripts/test_all_agents.sh")
        print()

        return True

    except Exception as e:
        print(f"❌ Error creating test student: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main entry point."""

    print("=" * 60)
    print("IvyLevel - Test Student Creation")
    print("=" * 60)
    print()

    # Run async function
    success = asyncio.run(create_test_student())

    if not success:
        sys.exit(1)


if __name__ == "__main__":
    main()
