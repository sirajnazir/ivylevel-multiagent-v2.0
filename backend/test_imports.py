#!/usr/bin/env python3
"""
Test Import Paths - Clean Backend v2.0
Verifies all agents and primitives import correctly
"""

import sys
import traceback

def test_imports():
    """Test all imports"""
    print("=" * 60)
    print("Testing Import Paths - Clean Backend v2.0")
    print("=" * 60)
    print()

    errors = []

    # Test 1: Import all agents
    print("Test 1: Importing all agents...")
    try:
        from agents import (
            AssessmentAgentV2,
            GamePlanAgentV2,
            ExecutionAgentV2,
            AwardsAgentV2,
            ExtracurricularsAgentV2,
            ProgramsAgentV2,
            ScholarshipsAgentV2
        )
        print("  ✓ All 7 agents imported successfully")
        print(f"    - AssessmentAgentV2: {AssessmentAgentV2}")
        print(f"    - GamePlanAgentV2: {GamePlanAgentV2}")
        print(f"    - ExecutionAgentV2: {ExecutionAgentV2}")
        print(f"    - AwardsAgentV2: {AwardsAgentV2}")
        print(f"    - ExtracurricularsAgentV2: {ExtracurricularsAgentV2}")
        print(f"    - ProgramsAgentV2: {ProgramsAgentV2}")
        print(f"    - ScholarshipsAgentV2: {ScholarshipsAgentV2}")
    except Exception as e:
        errors.append(f"Agent imports failed: {str(e)}")
        print(f"  ✗ Agent imports failed: {str(e)}")
        traceback.print_exc()

    print()

    # Test 2: Import all primitives
    print("Test 2: Importing all primitives...")
    try:
        from primitives import (
            BaseAgent,
            FactStore,
            IntelligenceRegistry,
            IntelligenceType,
            AgentQuery,
            AgentResponse,
            Fact,
            FactSet,
            FactCategory
        )
        print("  ✓ All primitives imported successfully")
        print(f"    - BaseAgent: {BaseAgent}")
        print(f"    - FactStore: {FactStore}")
        print(f"    - IntelligenceRegistry: {IntelligenceRegistry}")
        print(f"    - IntelligenceType: {IntelligenceType}")
        print(f"    - AgentQuery: {AgentQuery}")
        print(f"    - AgentResponse: {AgentResponse}")
        print(f"    - Fact: {Fact}")
        print(f"    - FactSet: {FactSet}")
        print(f"    - FactCategory: {FactCategory}")
    except Exception as e:
        errors.append(f"Primitive imports failed: {str(e)}")
        print(f"  ✗ Primitive imports failed: {str(e)}")
        traceback.print_exc()

    print()

    # Test 3: Create agent instance
    print("Test 3: Creating agent instance...")
    try:
        from agents import AssessmentAgentV2
        from primitives import FactStore, IntelligenceRegistry

        agent = AssessmentAgentV2()
        print(f"  ✓ Agent created: {agent}")

        fact_store = FactStore()
        print(f"  ✓ FactStore created: {fact_store}")

        intelligence_registry = IntelligenceRegistry()
        print(f"  ✓ IntelligenceRegistry created: {intelligence_registry}")

        agent.set_dependencies(fact_store, intelligence_registry)
        print(f"  ✓ Dependencies injected successfully")
    except Exception as e:
        errors.append(f"Agent instantiation failed: {str(e)}")
        print(f"  ✗ Agent instantiation failed: {str(e)}")
        traceback.print_exc()

    print()
    print("=" * 60)

    if errors:
        print("✗ TESTS FAILED")
        print("=" * 60)
        print()
        print("Errors found:")
        for i, error in enumerate(errors, 1):
            print(f"{i}. {error}")
        print()
        print("Next steps:")
        print("1. Review error messages above")
        print("2. Check specific files mentioned in errors")
        print("3. Fix imports manually if needed")
        print("4. Re-run: python3 test_imports.py")
        return 1
    else:
        print("✓ ALL TESTS PASSED!")
        print("=" * 60)
        print()
        print("Your clean backend is ready to use!")
        print()
        print("Next steps:")
        print("1. Copy .env: cp backend-archive-*/. env .env")
        print("2. Start server: uvicorn main:app --reload --port 8000")
        print("3. Test health: curl http://localhost:8000/health")
        print("4. Test agent: curl -X POST http://localhost:8000/api/agents/v2/chat \\")
        print("     -H 'Content-Type: application/json' \\")
        print("     -d '{\"agent_type\":\"assessment\",\"student_id\":\"test\",\"message\":\"\"}'")
        return 0

if __name__ == "__main__":
    sys.exit(test_imports())
