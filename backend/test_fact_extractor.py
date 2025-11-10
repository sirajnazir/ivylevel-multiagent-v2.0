"""Test TYPE-085 Fact Extractor"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.intelligence.types.fact_extractor import FactExtractor

async def test():
    print("\n" + "="*60)
    print("Testing TYPE-085 Fact Extractor")
    print("="*60 + "\n")

    extractor = FactExtractor()
    result = await extractor.execute({
        "message": "I'm a junior with 3.85 GPA, president of robotics club",
        "conversation_history": [],
        "student_id": "test-123"
    })

    print(f"✅ Extracted {result['extraction_count']} facts\n")
    for fact in result['facts']:
        print(f"  - {fact['category']}.{fact['fact_type']}: {fact['value']}")
        print(f"    Tier: {fact['tier']}, Confidence: {fact['confidence']}")

    assert result['extraction_count'] >= 2, "Should extract at least 2 facts"
    print("\n✅ TYPE-085 works!\n")

if __name__ == "__main__":
    asyncio.run(test())
