"""Direct Database Write Test

Tests that facts can be written to and read from the database.
This validates the core data persistence without relying on API calls.
"""

import sys
from pathlib import Path
import asyncio
import asyncpg
import os
import uuid
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.memory.warm_memory import WarmMemory

# Load environment variables
load_dotenv()

async def test_database_operations():
    """Test database write and read operations"""

    print("\n" + "="*80)
    print("DATABASE PERSISTENCE TEST")
    print("="*80 + "\n")

    # Use proper UUID for student_id
    student_id = str(uuid.uuid4())

    # Test 1: Initialize WarmMemory
    print("[TEST 1] Initialize WarmMemory")
    warm = WarmMemory(student_id)
    print("✅ WarmMemory initialized\n")

    # Test 2: Connect to database
    print("[TEST 2] Connect to database")
    await warm.connect()
    print("✅ Connected to PostgreSQL\n")

    # Test 3: Create test student and clear existing data
    print("[TEST 3] Create test student and clear existing data")
    conn = await asyncpg.connect(os.getenv("DATABASE_URL"))

    # Create student if not exists
    await conn.execute("""
        INSERT INTO students (id, email, first_name, last_name, graduation_year, created_at)
        VALUES ($1, $2, $3, $4, $5, NOW())
        ON CONFLICT (id) DO NOTHING
    """, student_id, f"test_{student_id[:8]}@test.com", "Test", "Student", 2026)

    # Clear any existing facts
    await conn.execute("DELETE FROM facts WHERE student_id = $1", student_id)
    initial_count = await conn.fetchval(
        "SELECT COUNT(*) FROM facts WHERE student_id = $1",
        student_id
    )
    await conn.close()
    print(f"✅ Test student created and data cleared (initial count: {initial_count})\n")

    # Test 4: Store multiple facts
    print("[TEST 4] Store multiple facts")
    test_facts = [
        {
            "tier": 1,
            "category": "profile",
            "fact_type": "grade",
            "value": "junior",
            "confidence": 0.95,
            "evidence": "I'm a junior",
            "source_message": "Hi! I'm a junior in high school."
        },
        {
            "tier": 1,
            "category": "profile",
            "fact_type": "gpa",
            "value": "3.9 unweighted",
            "confidence": 0.99,
            "evidence": "My GPA is 3.9 unweighted",
            "source_message": "My GPA is 3.9 unweighted and 4.3 weighted."
        },
        {
            "tier": 2,
            "category": "activities",
            "fact_type": "extracurricular",
            "value": "competitive robotics",
            "confidence": 0.98,
            "evidence": "I've been doing competitive robotics",
            "source_message": "I've been doing competitive robotics since freshman year."
        }
    ]

    fact_ids = []
    for i, fact in enumerate(test_facts, 1):
        fact_id = await warm.store_fact(
            tier=fact["tier"],
            category=fact["category"],
            fact_type=fact["fact_type"],
            value=fact["value"],
            confidence=fact["confidence"],
            evidence=fact.get("evidence"),
            source_message=fact.get("source_message")
        )
        fact_ids.append(fact_id)
        print(f"  ✅ Fact {i} stored: {fact_id} ({fact['category']}.{fact['fact_type']})")

    print(f"\n✅ Stored {len(test_facts)} facts\n")

    # Test 5: Get fact count
    print("[TEST 5] Get fact count")
    count = await warm.get_fact_count()
    print(f"  Memory system count: {count}")

    if count == len(test_facts):
        print("✅ Fact count matches\n")
    else:
        print(f"❌ Count mismatch: expected {len(test_facts)}, got {count}\n")
        await warm.disconnect()
        return False

    # Test 6: Verify in database directly
    print("[TEST 6] Verify in database directly")
    conn = await asyncpg.connect(os.getenv("DATABASE_URL"))
    db_count = await conn.fetchval(
        "SELECT COUNT(*) FROM facts WHERE student_id = $1",
        student_id
    )
    rows = await conn.fetch(
        "SELECT tier, category, subcategory, value, confidence FROM facts WHERE student_id = $1 ORDER BY tier",
        student_id
    )
    await conn.close()

    print(f"  Database count: {db_count}")
    print(f"  Facts in database:")
    for row in rows:
        print(f"    - Tier {row['tier']} | {row['category']}.{row['subcategory']}: {row['value']} (confidence: {row['confidence']})")

    if db_count == len(test_facts):
        print("\n✅ Database persistence verified\n")
    else:
        print(f"\n❌ Database count mismatch: expected {len(test_facts)}, got {db_count}\n")
        await warm.disconnect()
        return False

    # Test 7: Retrieve facts by tier
    print("[TEST 7] Retrieve facts by tier")
    tier1_facts = await warm.get_facts_by_tier(1)
    tier2_facts = await warm.get_facts_by_tier(2)
    print(f"  Tier 1 facts: {len(tier1_facts)}")
    print(f"  Tier 2 facts: {len(tier2_facts)}")

    if len(tier1_facts) == 2 and len(tier2_facts) == 1:
        print("✅ Tier filtering works\n")
    else:
        print("❌ Tier filtering failed\n")
        await warm.disconnect()
        return False

    # Test 8: Retrieve facts by category
    print("[TEST 8] Retrieve facts by category")
    profile_facts = await warm.get_facts_by_category("profile")
    activity_facts = await warm.get_facts_by_category("activities")
    print(f"  Profile facts: {len(profile_facts)}")
    print(f"  Activity facts: {len(activity_facts)}")

    if len(profile_facts) == 2 and len(activity_facts) == 1:
        print("✅ Category filtering works\n")
    else:
        print("❌ Category filtering failed\n")
        await warm.disconnect()
        return False

    # Test 9: Get all facts
    print("[TEST 9] Get all facts")
    all_facts = await warm.get_all_facts()
    print(f"  Total facts retrieved: {len(all_facts)}")
    print(f"  Facts:")
    for fact in all_facts:
        print(f"    - {fact['id'][:8]}... | Tier {fact['tier']} | {fact['category']}.{fact['fact_type']}: {fact['value']}")

    if len(all_facts) == len(test_facts):
        print("\n✅ All facts retrieved correctly\n")
    else:
        print(f"\n❌ Fact retrieval failed: expected {len(test_facts)}, got {len(all_facts)}\n")
        await warm.disconnect()
        return False

    # Cleanup
    await warm.disconnect()

    # Final verification
    print("="*80)
    print("ALL TESTS PASSED ✅")
    print("="*80 + "\n")

    print("Summary:")
    print("  ✅ WarmMemory initialization: WORKING")
    print("  ✅ Database connection: WORKING")
    print("  ✅ store_fact(): WORKING")
    print("  ✅ get_fact_count(): WORKING")
    print("  ✅ get_facts_by_tier(): WORKING")
    print("  ✅ get_facts_by_category(): WORKING")
    print("  ✅ get_all_facts(): WORKING")
    print("  ✅ Database persistence: VERIFIED")

    print("\n🎯 Database layer is fully functional!")

    return True

if __name__ == "__main__":
    try:
        success = asyncio.run(test_database_operations())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
