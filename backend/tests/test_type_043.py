"""Tests for TYPE-043 Supplemental Essay Matching"""

import pytest
from backend.intelligence.types.supplemental_essay_matching import SupplementalEssayMatching

@pytest.mark.asyncio
async def test_basic_essay_matching():
    """Test basic essay matching"""
    intel = SupplementalEssayMatching()
    
    result = await intel.execute({
        "existing_essays": [
            {
                "essay_id": "essay_001",
                "title": "Leadership Experience",
                "category": "leadership",
                "word_count": 500,
                "quality_score": 8
            }
        ],
        "new_prompts": [
            {
                "prompt_id": "prompt_001",
                "school_name": "Duke",
                "prompt_text": "Describe a leadership role",
                "category": "leadership",
                "word_limit": 500
            }
        ],
        "student_id": "test"
    })
    
    assert result["triggered"] == True
    assert "essay_matches" in result["data"]
    assert len(result["data"]["essay_matches"]) > 0

@pytest.mark.asyncio
async def test_reuse_recommendations():
    """Test reuse recommendations"""
    intel = SupplementalEssayMatching()
    
    result = await intel.execute({
        "existing_essays": [
            {
                "essay_id": "essay_002",
                "category": "community",
                "word_count": 400,
                "quality_score": 9
            }
        ],
        "new_prompts": [
            {
                "prompt_id": "prompt_002",
                "category": "community",
                "word_limit": 450
            }
        ],
        "student_id": "test"
    })
    
    recommendations = result["data"]["reuse_recommendations"]
    assert isinstance(recommendations, list)

@pytest.mark.asyncio
async def test_time_savings_estimate():
    """Test time savings estimation"""
    intel = SupplementalEssayMatching()
    
    result = await intel.execute({
        "existing_essays": [
            {"essay_id": "e1", "category": "academic", "word_count": 500, "quality_score": 8}
        ],
        "new_prompts": [
            {"prompt_id": "p1", "category": "academic", "word_limit": 500},
            {"prompt_id": "p2", "category": "personal", "word_limit": 300}
        ],
        "student_id": "test"
    })
    
    time_savings = result["data"]["time_savings_estimate"]
    assert "hours_saved" in time_savings
    assert "time_savings_percentage" in time_savings
