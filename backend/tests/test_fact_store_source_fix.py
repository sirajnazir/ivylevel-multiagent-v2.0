"""
Test suite for BUG #008 fix - Fact Storage Source Creation

Verifies that the _get_or_create_assessment_source() method fixes the
foreign key constraint violation that caused infinite assessment loops.

Tests:
1. New student first fact - source auto-created
2. Multiple facts same student - reuses same source
3. Different students - different sources
4. Source already exists - no duplicate creation
"""

import pytest
import asyncio
from primitives.fact_store import FactStore
from primitives.database import execute_query, execute_update, execute_one


class TestFactStoreSourceFix:
    """Test suite for fact storage source creation fix"""

    @pytest.fixture(autouse=True)
    async def setup_and_teardown(self):
        """Setup and teardown for each test"""
        # Store test student IDs for cleanup
        self.test_student_ids = []

        yield

        # Cleanup test data
        for student_id in self.test_student_ids:
            # Delete facts
            await execute_update(
                "DELETE FROM vital_facts WHERE student_id = $1",
                student_id
            )
            # Delete source
            source_id = f"SRC-ASSESSMENT-{student_id}"
            await execute_update(
                "DELETE FROM sources WHERE source_id = $1",
                source_id
            )

    @pytest.mark.asyncio
    async def test_new_student_first_fact_creates_source(self):
        """
        Test that storing first fact for new student auto-creates source

        This is the key fix - no more FK violations!
        """
        student_id = "test-source-fix-001"
        self.test_student_ids.append(student_id)

        fact_store = FactStore()

        # Verify no source exists yet
        source_id = f"SRC-ASSESSMENT-{student_id}"
        result = await execute_one(
            "SELECT source_id FROM sources WHERE source_id = $1",
            source_id
        )
        assert result is None, "Source should not exist yet"

        # Store first fact - should auto-create source
        fact = await fact_store.store_fact(
            student_id=student_id,
            kind='profile_grade_level',
            value='10',
            confidence=0.95,
            extraction_source='regex'
        )

        # Verify source was created
        result = await execute_one(
            "SELECT source_id, student_id FROM sources WHERE source_id = $1",
            source_id
        )
        assert result is not None, "Source should be auto-created"
        assert result['source_id'] == source_id
        assert result['student_id'] == student_id

        # Verify fact was stored with correct source_id
        fact_result = await execute_one(
            "SELECT source_id FROM vital_facts WHERE fact_id = $1",
            int(fact.fact_id)
        )
        assert fact_result['source_id'] == source_id

        print(f"✅ Test 1 PASSED: Source auto-created for new student")

    @pytest.mark.asyncio
    async def test_multiple_facts_same_student_reuse_source(self):
        """
        Test that multiple facts for same student reuse the same source

        Source should be created once, then reused for all subsequent facts
        """
        student_id = "test-source-fix-002"
        self.test_student_ids.append(student_id)

        fact_store = FactStore()

        # Store 3 facts
        facts_data = [
            {'kind': 'profile_grade_level', 'value': '11', 'confidence': 0.95, 'extraction_source': 'regex'},
            {'kind': 'gpa_unweighted', 'value': '3.8', 'confidence': 0.9, 'extraction_source': 'llm'},
            {'kind': 'sat_total', 'value': '1480', 'confidence': 0.95, 'extraction_source': 'manual'},
        ]

        stored_facts = []
        for fact_data in facts_data:
            fact = await fact_store.store_fact(
                student_id=student_id,
                **fact_data
            )
            stored_facts.append(fact)

        # Verify all 3 facts use the same source_id
        source_id = f"SRC-ASSESSMENT-{student_id}"

        for fact in stored_facts:
            fact_result = await execute_one(
                "SELECT source_id FROM vital_facts WHERE fact_id = $1",
                int(fact.fact_id)
            )
            assert fact_result['source_id'] == source_id, \
                f"All facts should use same source: {source_id}"

        # Verify only ONE source was created
        all_sources = await execute_query(
            "SELECT source_id FROM sources WHERE student_id = $1",
            student_id
        )
        assert len(all_sources) == 1, "Should only create one source per student"
        assert all_sources[0]['source_id'] == source_id

        print(f"✅ Test 2 PASSED: Multiple facts reuse same source")

    @pytest.mark.asyncio
    async def test_different_students_different_sources(self):
        """
        Test that different students get different source IDs

        Each student should have their own SRC-ASSESSMENT-{student_id}
        """
        student_1 = "test-source-fix-003"
        student_2 = "test-source-fix-004"
        self.test_student_ids.extend([student_1, student_2])

        fact_store = FactStore()

        # Store fact for student 1
        fact_1 = await fact_store.store_fact(
            student_id=student_1,
            kind='profile_grade_level',
            value='10',
            confidence=0.95,
            extraction_source='regex'
        )

        # Store fact for student 2
        fact_2 = await fact_store.store_fact(
            student_id=student_2,
            kind='profile_grade_level',
            value='12',
            confidence=0.95,
            extraction_source='regex'
        )

        # Verify different source IDs
        source_1 = f"SRC-ASSESSMENT-{student_1}"
        source_2 = f"SRC-ASSESSMENT-{student_2}"

        fact_1_result = await execute_one(
            "SELECT source_id FROM vital_facts WHERE fact_id = $1",
            int(fact_1.fact_id)
        )
        fact_2_result = await execute_one(
            "SELECT source_id FROM vital_facts WHERE fact_id = $1",
            int(fact_2.fact_id)
        )

        assert fact_1_result['source_id'] == source_1
        assert fact_2_result['source_id'] == source_2
        assert source_1 != source_2

        # Verify both sources exist
        sources = await execute_query(
            "SELECT source_id, student_id FROM sources WHERE source_id IN ($1, $2)",
            source_1, source_2
        )
        assert len(sources) == 2

        print(f"✅ Test 3 PASSED: Different students get different sources")

    @pytest.mark.asyncio
    async def test_source_already_exists_no_duplicate(self):
        """
        Test that if source already exists, no duplicate is created

        This tests the "get or create" pattern - should reuse existing
        """
        student_id = "test-source-fix-005"
        self.test_student_ids.append(student_id)

        fact_store = FactStore()

        # Pre-create the source manually
        source_id = f"SRC-ASSESSMENT-{student_id}"
        await execute_update("""
            INSERT INTO sources (
                source_id, student_id, source_type, title, created_ts
            ) VALUES ($1, $2, 'other', 'Pre-existing Source', NOW())
        """, source_id, student_id)

        # Now store a fact - should use existing source
        fact = await fact_store.store_fact(
            student_id=student_id,
            kind='profile_grade_level',
            value='11',
            confidence=0.95,
            extraction_source='regex'
        )

        # Verify still only ONE source exists
        sources = await execute_query(
            "SELECT source_id FROM sources WHERE student_id = $1",
            student_id
        )
        assert len(sources) == 1, "Should not create duplicate source"
        assert sources[0]['source_id'] == source_id

        # Verify fact uses the existing source
        fact_result = await execute_one(
            "SELECT source_id FROM vital_facts WHERE fact_id = $1",
            int(fact.fact_id)
        )
        assert fact_result['source_id'] == source_id

        print(f"✅ Test 4 PASSED: Existing source reused, no duplicate")


async def run_all_tests():
    """Run all tests and report results"""
    print("\n" + "="*60)
    print("BUG #008 FIX VERIFICATION - Fact Storage Source Creation")
    print("="*60 + "\n")

    test_suite = TestFactStoreSourceFix()

    tests = [
        ("New student first fact", test_suite.test_new_student_first_fact_creates_source),
        ("Multiple facts same student", test_suite.test_multiple_facts_same_student_reuse_source),
        ("Different students", test_suite.test_different_students_different_sources),
        ("Source already exists", test_suite.test_source_already_exists_no_duplicate),
    ]

    passed = 0
    failed = 0

    for test_name, test_func in tests:
        try:
            print(f"\n🧪 Running: {test_name}...")
            await test_suite.setup_and_teardown().__anext__()  # Setup
            await test_func()
            passed += 1
        except Exception as e:
            print(f"❌ FAILED: {test_name}")
            print(f"   Error: {e}")
            failed += 1
        finally:
            try:
                await test_suite.setup_and_teardown().__anext__()  # Teardown
            except StopAsyncIteration:
                pass

    print("\n" + "="*60)
    print(f"RESULTS: {passed}/{len(tests)} tests passed")
    if failed == 0:
        print("✅ ALL TESTS PASSED - FIX VERIFIED!")
    else:
        print(f"❌ {failed} test(s) failed")
    print("="*60 + "\n")

    return failed == 0


if __name__ == "__main__":
    # Run tests
    success = asyncio.run(run_all_tests())
    exit(0 if success else 1)
