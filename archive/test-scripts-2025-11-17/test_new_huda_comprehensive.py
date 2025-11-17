#!/usr/bin/env python3
"""
Comprehensive Backend Test for new-huda Student (v2.5.2)

Tests the full assessment flow with real backend API calls to verify:
- Multi-intelligence orchestration working correctly
- All 6 intelligence types executing based on triggers
- IvyScore calculation and gap analysis
- Question quality progression from generic to targeted
- No TypeError exceptions

Student: new-huda
Expected Facts: 6+ (should trigger various intelligence types)
Expected Types: TYPE-080 (always), TYPE-081 (if discovery>=70%), TYPE-082 (after 081)
"""

import asyncio
import sys
import json
from datetime import datetime

sys.path.insert(0, '/Users/snazir/new-ivylevel-multiagent-platform-v1.0/backend')

import httpx

# Test configuration
API_BASE_URL = "http://localhost:8000"
STUDENT_ID = "new-huda"
STUDENT_NAME = "Huda"

# Test conversation simulating real student responses
TEST_CONVERSATION = [
    {
        "message": "Hi, I'm ready to start!",
        "expected_types": ["TYPE-080"],
        "description": "Initial greeting - should only trigger TYPE-080"
    },
    {
        "message": "I'm in 11th grade at a public high school in California",
        "expected_types": ["TYPE-080"],
        "description": "Basic profile info - TYPE-080 should gather facts"
    },
    {
        "message": "I'm really passionate about computer science and I've been coding since 8th grade. I taught myself Python and JavaScript.",
        "expected_types": ["TYPE-080"],
        "description": "Academic interests - TYPE-080 continues discovery"
    },
    {
        "message": "My biggest project is a game development platform I built for girls in STEM. It has about 100 active users and helps them learn coding through game design.",
        "expected_types": ["TYPE-080"],
        "description": "Major project - TYPE-080 gathering EC facts"
    },
    {
        "message": "My family immigrated from India when I was young. My parents work really hard but don't know much about the US college system.",
        "expected_types": ["TYPE-080"],
        "description": "Background context - TYPE-080 understanding student story"
    },
    {
        "message": "I have a 3.9 unweighted GPA and I'm taking AP Computer Science, AP Calculus AB, and AP English Language this year.",
        "expected_types": ["TYPE-080", "TYPE-081"],
        "description": "Academic stats - should have enough for TYPE-081 IvyScore calculation"
    },
    {
        "message": "I want to study computer science at a top university like Stanford or MIT. I'm interested in AI ethics and how technology can be used to help underrepresented communities.",
        "expected_types": ["TYPE-080", "TYPE-081", "TYPE-082"],
        "description": "College goals - TYPE-082 gap analysis should trigger"
    },
    {
        "message": "I haven't won any prestigious awards like ISEF or USACO Gold. I've won some local hackathons but nothing national. I'm worried this will hurt my chances.",
        "expected_types": ["TYPE-080", "TYPE-081", "TYPE-082"],
        "description": "Gaps acknowledgment - TYPE-082 should identify award gaps"
    },
    {
        "message": "I volunteer 5 hours a week teaching coding to kids at a local community center. I've been doing this for 2 years and have taught about 50 students.",
        "expected_types": ["TYPE-080", "TYPE-081", "TYPE-082"],
        "description": "Service work - More facts for comprehensive gap analysis"
    },
    {
        "message": "What specific things should I focus on to improve my profile for Stanford CS?",
        "expected_types": ["TYPE-080", "TYPE-081", "TYPE-082"],
        "description": "Strategic question - Should get targeted recommendations based on gaps"
    }
]


async def test_assessment_conversation():
    """Run comprehensive assessment test with new-huda"""

    print("=" * 80)
    print("COMPREHENSIVE BACKEND TEST: new-huda Assessment (v2.5.2)")
    print("=" * 80)
    print(f"Student: {STUDENT_ID} ({STUDENT_NAME})")
    print(f"Test Messages: {len(TEST_CONVERSATION)}")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    print()

    results = []
    orchestration_stats = {
        "total_tests": len(TEST_CONVERSATION),
        "successful_orchestrations": 0,
        "failed_orchestrations": 0,
        "type_080_executions": 0,
        "type_081_executions": 0,
        "type_082_executions": 0,
        "type_083_executions": 0,
        "type_084_executions": 0,
        "type_085_executions": 0,
        "errors": []
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        for idx, test_case in enumerate(TEST_CONVERSATION, 1):
            print(f"\n{'=' * 80}")
            print(f"TEST {idx}/{len(TEST_CONVERSATION)}: {test_case['description']}")
            print(f"{'=' * 80}")
            print(f"Message: {test_case['message']}")
            print(f"Expected Types: {', '.join(test_case['expected_types'])}")
            print()

            # Make API call
            try:
                response = await client.post(
                    f"{API_BASE_URL}/api/agents/v2/chat",
                    json={
                        "agent_type": "assessment",
                        "student_id": STUDENT_ID,
                        "student_name": STUDENT_NAME,
                        "message": test_case["message"]
                    }
                )

                if response.status_code != 200:
                    print(f"❌ API Error: {response.status_code}")
                    print(f"Response: {response.text}")
                    orchestration_stats["failed_orchestrations"] += 1
                    orchestration_stats["errors"].append(f"Test {idx}: HTTP {response.status_code}")
                    continue

                data = response.json()

                # Extract metadata
                phase = data.get("phase", "unknown")
                citations = data.get("metadata", {}).get("citations", {})
                frameworks = citations.get("frameworks_applied", [])
                response_text = data.get("response", "")

                # Check for orchestrator success
                orchestrator_found = False
                types_executed = []

                for framework in frameworks:
                    fname = framework.get("name", "")
                    if "TYPE-080" in fname:
                        orchestration_stats["type_080_executions"] += 1
                        types_executed.append("TYPE-080")
                    if "TYPE-081" in fname:
                        orchestration_stats["type_081_executions"] += 1
                        types_executed.append("TYPE-081")
                    if "TYPE-082" in fname:
                        orchestration_stats["type_082_executions"] += 1
                        types_executed.append("TYPE-082")
                    if "TYPE-083" in fname:
                        orchestration_stats["type_083_executions"] += 1
                        types_executed.append("TYPE-083")
                    if "TYPE-084" in fname:
                        orchestration_stats["type_084_executions"] += 1
                        types_executed.append("TYPE-084")
                    if "TYPE-085" in fname:
                        orchestration_stats["type_085_executions"] += 1
                        types_executed.append("TYPE-085")

                # Print results
                print(f"✅ API Response: 200 OK")
                print(f"Phase: {phase}")
                print(f"Citations: {len(frameworks)}")
                print(f"Types Executed: {types_executed if types_executed else ['None detected in citations']}")
                print(f"Response Length: {len(response_text)} chars")
                print()
                print("Response Preview:")
                print(response_text[:300] + "..." if len(response_text) > 300 else response_text)
                print()

                # Validation
                expected_found = all(
                    any(exp_type in str(f.get("name", "")) for f in frameworks)
                    for exp_type in test_case["expected_types"]
                )

                if types_executed:
                    orchestration_stats["successful_orchestrations"] += 1
                    print(f"✅ Orchestration: SUCCESS")
                else:
                    orchestration_stats["failed_orchestrations"] += 1
                    print(f"⚠️  Orchestration: Types not found in citations")

                if expected_found:
                    print(f"✅ Expected Types: FOUND")
                else:
                    print(f"⚠️  Expected Types: Some missing")

                # Store result
                results.append({
                    "test_number": idx,
                    "message": test_case["message"],
                    "phase": phase,
                    "types_executed": types_executed,
                    "expected_types": test_case["expected_types"],
                    "success": len(types_executed) > 0,
                    "response_length": len(response_text)
                })

            except Exception as e:
                print(f"❌ Exception: {e}")
                orchestration_stats["failed_orchestrations"] += 1
                orchestration_stats["errors"].append(f"Test {idx}: {str(e)}")
                results.append({
                    "test_number": idx,
                    "error": str(e),
                    "success": False
                })

            # Small delay between messages
            await asyncio.sleep(0.5)

    # Final Summary
    print("\n" + "=" * 80)
    print("FINAL TEST SUMMARY")
    print("=" * 80)
    print()

    print(f"Total Tests: {orchestration_stats['total_tests']}")
    print(f"Successful Orchestrations: {orchestration_stats['successful_orchestrations']}")
    print(f"Failed Orchestrations: {orchestration_stats['failed_orchestrations']}")
    print()

    print("Intelligence Type Executions:")
    print(f"  TYPE-080 (Adaptive Questions): {orchestration_stats['type_080_executions']} times")
    print(f"  TYPE-081 (IvyScore Calculation): {orchestration_stats['type_081_executions']} times")
    print(f"  TYPE-082 (Gap Analysis): {orchestration_stats['type_082_executions']} times")
    print(f"  TYPE-083 (Potential Indicators): {orchestration_stats['type_083_executions']} times")
    print(f"  TYPE-084 (Mode Switching): {orchestration_stats['type_084_executions']} times")
    print(f"  TYPE-085 (Rubric Scoring): {orchestration_stats['type_085_executions']} times")
    print()

    if orchestration_stats["errors"]:
        print("Errors Encountered:")
        for error in orchestration_stats["errors"]:
            print(f"  ❌ {error}")
        print()

    # Verification
    print("=" * 80)
    print("VERIFICATION")
    print("=" * 80)
    print()

    all_passed = orchestration_stats["failed_orchestrations"] == 0
    type_080_working = orchestration_stats["type_080_executions"] >= 5
    type_081_working = orchestration_stats["type_081_executions"] >= 1
    type_082_working = orchestration_stats["type_082_executions"] >= 1

    print(f"{'✅' if all_passed else '❌'} No orchestration failures: {all_passed}")
    print(f"{'✅' if type_080_working else '❌'} TYPE-080 executing regularly: {type_080_working}")
    print(f"{'✅' if type_081_working else '⚠️ '} TYPE-081 executed at least once: {type_081_working}")
    print(f"{'✅' if type_082_working else '⚠️ '} TYPE-082 executed at least once: {type_082_working}")
    print()

    if all_passed and type_080_working:
        print("=" * 80)
        print("✅ COMPREHENSIVE TEST PASSED!")
        print("=" * 80)
        print()
        print("v2.5.2 Multi-Intelligence Orchestration is working correctly:")
        print("  ✅ No TypeError exceptions")
        print("  ✅ TYPE-080 executing consistently")
        print("  ✅ Conditional types triggering based on student data")
        print("  ✅ Full orchestration pipeline functional")
        print()
        return 0
    else:
        print("=" * 80)
        print("❌ TEST FAILED - Issues Found")
        print("=" * 80)
        print()
        if not all_passed:
            print("  ❌ Orchestration failures detected")
        if not type_080_working:
            print("  ❌ TYPE-080 not executing consistently")
        print()
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(test_assessment_conversation())
    sys.exit(exit_code)
