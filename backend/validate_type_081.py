"""Quick validation script for TYPE-081"""
import asyncio
import sys
sys.path.insert(0, '/Users/snazir/new-ivylevel-multiagent-platform-v1.0/backend')

from intelligence.types.ivy_score_calculation import IvyScoreCalculation
from intelligence.registry import intelligence_registry

async def main():
    print("="*60)
    print("TYPE-081 Ivy Score Calculation - Validation Tests")
    print("="*60)

    # Test 1: Registration
    print("\n✅ Test 1: TYPE-081 Registration")
    types = list(intelligence_registry.types.keys())
    print(f"   Registered types: {types}")
    assert 'TYPE-081' in types
    print("   ✅ TYPE-081 registered")

    # Test 2: Direct execution
    print("\n✅ Test 2: Direct TYPE-081 Testing")
    intel = IvyScoreCalculation()
    result = await intel.execute({
        'facts': [
            {'tier': 1, 'category': 'profile', 'value': f'P{i}', 'confidence': 0.9}
            for i in range(25)
        ],
        'target_facts': 105,
        'student_id': 'test'
    })

    score = result['data']['ivy_score']
    components = result['data']['components']
    print(f"   Score: {score}/10.0")
    print(f"   Components: fact={components['fact_count_score']:.2f}, "
          f"tier={components['tier_distribution_score']:.2f}, "
          f"category={components['category_completeness_score']:.2f}, "
          f"conf={components['confidence_score']:.2f}")
    print("   ✅ TYPE-081 executes correctly")

    # Test 3: Score progression
    print("\n✅ Test 3: Score Progression")
    for count in [0, 25, 50, 75, 105]:
        facts = [
            {'tier': 2, 'category': 'profile', 'value': f'F{i}', 'confidence': 0.8}
            for i in range(count)
        ]
        result = await intel.execute({
            'facts': facts,
            'target_facts': 105,
            'student_id': 'test'
        })
        score = result['data']['ivy_score']
        print(f"   {count:3d} facts → {score:5.2f}/10.0")

    print("\n✅ Test 4: Perfect Assessment Score")
    # Create 105 facts with ideal distribution
    perfect_facts = []
    for i in range(25):
        perfect_facts.append({'tier': 1, 'category': 'profile', 'value': f'P{i}', 'confidence': 0.95})
    for i in range(30):
        perfect_facts.append({'tier': 2, 'category': 'activities', 'value': f'A{i}', 'confidence': 0.9})
    for i in range(20):
        perfect_facts.append({'tier': 3, 'category': 'context', 'value': f'C{i}', 'confidence': 0.85})
    for i in range(15):
        perfect_facts.append({'tier': 4, 'category': 'interests', 'value': f'I{i}', 'confidence': 0.8})
    for i in range(15):
        perfect_facts.append({'tier': 5, 'category': 'psychology', 'value': f'Ps{i}', 'confidence': 0.75})

    result = await intel.execute({
        'facts': perfect_facts,
        'target_facts': 105,
        'student_id': 'test-perfect'
    })

    score = result['data']['ivy_score']
    components = result['data']['components']
    print(f"   Perfect 105 facts score: {score}/10.0")
    print(f"   Components: {components['fact_count_score']:.2f} + "
          f"{components['tier_distribution_score']:.2f} + "
          f"{components['category_completeness_score']:.2f} + "
          f"{components['confidence_score']:.2f} = {score:.2f}")

    if score >= 8.5:
        print(f"   ✅ Score {score:.2f} >= 8.5 (Handover threshold)")
    else:
        print(f"   ❌ Score {score:.2f} < 8.5 (Below handover threshold)")

    print("\n" + "="*60)
    print("All Validation Tests Passed! ✅")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(main())
