"""Tests for TYPE-028 Program Discovery"""

import pytest
from backend.intelligence.types.program_discovery import ProgramDiscovery

@pytest.mark.asyncio
async def test_basic_program_discovery():
    """Test basic program discovery"""
    intel = ProgramDiscovery()
    
    result = await intel.execute({
        "student_profile": {
            "interests": ["computer science"],
            "academic_strengths": ["math"],
            "target_schools": ["MIT"],
            "grade": 10,
            "budget": 5000,
            "available_summer_weeks": 8,
            "ivyscore": 0.75
        },
        "program_database": [
            {
                "name": "CS Research Program",
                "category": "research",
                "selectivity_tier": "highly_selective",
                "subjects": ["computer science"],
                "keywords": ["research", "coding"],
                "prestige_value": 0.85,
                "cost": 3000,
                "financial_aid_available": True,
                "duration_weeks": 6,
                "college_credit": False,
                "location_type": "residential"
            }
        ],
        "discovery_focus": "all",
        "max_recommendations": 10,
        "student_id": "test"
    })
    
    assert result["triggered"] == True
    assert "recommended_programs" in result["data"]
    assert len(result["data"]["recommended_programs"]) > 0

@pytest.mark.asyncio
async def test_interest_alignment():
    """Test interest alignment scoring"""
    intel = ProgramDiscovery()
    
    result = await intel.execute({
        "student_profile": {
            "interests": ["biology", "research"],
            "academic_strengths": ["science"],
            "target_schools": [],
            "grade": 11,
            "budget": 8000,
            "available_summer_weeks": 10,
            "ivyscore": 0.80
        },
        "program_database": [
            {
                "name": "Biology Research Lab",
                "category": "research",
                "selectivity_tier": "selective",
                "subjects": ["biology", "research"],
                "keywords": ["lab", "science"],
                "prestige_value": 0.75,
                "cost": 4000,
                "financial_aid_available": True,
                "duration_weeks": 8
            },
            {
                "name": "Art Program",
                "category": "arts",
                "selectivity_tier": "accessible",
                "subjects": ["art", "painting"],
                "keywords": ["creative"],
                "prestige_value": 0.50,
                "cost": 2000,
                "financial_aid_available": False,
                "duration_weeks": 4
            }
        ],
        "discovery_focus": "all",
        "max_recommendations": 10,
        "student_id": "test"
    })
    
    recommendations = result["data"]["recommended_programs"]
    bio_rec = next((r for r in recommendations if "Biology" in r["program_name"]), None)
    assert bio_rec is not None
    assert bio_rec["scoring_breakdown"]["interest_alignment"] >= 0.6

@pytest.mark.asyncio
async def test_research_focus():
    """Test research-focused discovery"""
    intel = ProgramDiscovery()
    
    result = await intel.execute({
        "student_profile": {
            "interests": ["science"],
            "academic_strengths": ["research"],
            "target_schools": ["Stanford"],
            "grade": 11,
            "budget": 10000,
            "available_summer_weeks": 12,
            "ivyscore": 0.85
        },
        "program_database": [
            {
                "name": "Research Internship",
                "category": "research",
                "selectivity_tier": "elite",
                "subjects": ["science"],
                "keywords": ["research"],
                "prestige_value": 0.95,
                "cost": 0,
                "financial_aid_available": True,
                "duration_weeks": 8
            },
            {
                "name": "Leadership Camp",
                "category": "leadership",
                "selectivity_tier": "accessible",
                "subjects": ["leadership"],
                "keywords": ["team"],
                "prestige_value": 0.60,
                "cost": 3000,
                "financial_aid_available": False,
                "duration_weeks": 2
            }
        ],
        "discovery_focus": "research",
        "max_recommendations": 10,
        "student_id": "test"
    })
    
    recommendations = result["data"]["recommended_programs"]
    assert any("Research" in r["program_name"] for r in recommendations)

@pytest.mark.asyncio
async def test_financial_feasibility():
    """Test financial feasibility calculation"""
    intel = ProgramDiscovery()
    
    result = await intel.execute({
        "student_profile": {
            "interests": ["writing"],
            "academic_strengths": ["english"],
            "target_schools": [],
            "grade": 10,
            "budget": 2000,
            "available_summer_weeks": 8,
            "ivyscore": 0.65
        },
        "program_database": [
            {
                "name": "Expensive Program",
                "category": "academic_enrichment",
                "selectivity_tier": "selective",
                "subjects": ["writing"],
                "keywords": ["creative"],
                "prestige_value": 0.70,
                "cost": 8000,
                "financial_aid_available": False,
                "duration_weeks": 6
            },
            {
                "name": "Affordable Program",
                "category": "academic_enrichment",
                "selectivity_tier": "accessible",
                "subjects": ["writing"],
                "keywords": ["workshop"],
                "prestige_value": 0.60,
                "cost": 1500,
                "financial_aid_available": False,
                "duration_weeks": 4
            }
        ],
        "discovery_focus": "affordable",
        "max_recommendations": 10,
        "student_id": "test"
    })
    
    recommendations = result["data"]["recommended_programs"]
    if recommendations:
        assert any(r["cost"] <= 2000 for r in recommendations)

@pytest.mark.asyncio
async def test_selectivity_fit():
    """Test selectivity fit calculation"""
    intel = ProgramDiscovery()
    
    result_high = await intel.execute({
        "student_profile": {
            "interests": ["science"],
            "academic_strengths": ["physics"],
            "target_schools": ["MIT"],
            "grade": 11,
            "budget": 10000,
            "available_summer_weeks": 10,
            "ivyscore": 0.90
        },
        "program_database": [
            {
                "name": "Elite Program",
                "category": "research",
                "selectivity_tier": "elite",
                "subjects": ["physics"],
                "keywords": ["research"],
                "prestige_value": 0.95,
                "cost": 0,
                "financial_aid_available": True,
                "duration_weeks": 8
            }
        ],
        "discovery_focus": "all",
        "max_recommendations": 10,
        "student_id": "test"
    })
    
    recommendations = result_high["data"]["recommended_programs"]
    if recommendations:
        assert recommendations[0]["scoring_breakdown"]["selectivity_fit"] >= 0.7

@pytest.mark.asyncio
async def test_tier_distribution():
    """Test tier distribution analysis"""
    intel = ProgramDiscovery()
    
    result = await intel.execute({
        "student_profile": {
            "interests": ["engineering"],
            "academic_strengths": ["math"],
            "target_schools": [],
            "grade": 10,
            "budget": 5000,
            "available_summer_weeks": 8,
            "ivyscore": 0.70
        },
        "program_database": [
            {
                "name": f"Program {i}",
                "category": "academic_enrichment",
                "selectivity_tier": ["elite", "highly_selective", "selective", "accessible"][i % 4],
                "subjects": ["engineering"],
                "keywords": ["stem"],
                "prestige_value": 0.70,
                "cost": 3000,
                "financial_aid_available": True,
                "duration_weeks": 6
            }
            for i in range(8)
        ],
        "discovery_focus": "all",
        "max_recommendations": 10,
        "student_id": "test"
    })
    
    tier_dist = result["data"]["tier_distribution"]
    assert "counts" in tier_dist
    assert "percentages" in tier_dist
    assert "distribution_quality" in tier_dist

@pytest.mark.asyncio
async def test_reach_target_safety_categorization():
    """Test reach/target/safety categorization"""
    intel = ProgramDiscovery()
    
    result = await intel.execute({
        "student_profile": {
            "interests": ["science"],
            "academic_strengths": ["biology"],
            "target_schools": ["Harvard"],
            "grade": 11,
            "budget": 8000,
            "available_summer_weeks": 10,
            "ivyscore": 0.75
        },
        "program_database": [
            {
                "name": "Elite Research Program",
                "category": "research",
                "selectivity_tier": "elite",
                "subjects": ["biology"],
                "keywords": ["research"],
                "prestige_value": 0.95,
                "cost": 0,
                "financial_aid_available": True,
                "duration_weeks": 8
            },
            {
                "name": "Selective Program",
                "category": "academic_enrichment",
                "selectivity_tier": "selective",
                "subjects": ["biology"],
                "keywords": ["lab"],
                "prestige_value": 0.75,
                "cost": 4000,
                "financial_aid_available": True,
                "duration_weeks": 6
            },
            {
                "name": "Accessible Program",
                "category": "academic_enrichment",
                "selectivity_tier": "accessible",
                "subjects": ["biology"],
                "keywords": ["workshop"],
                "prestige_value": 0.60,
                "cost": 2000,
                "financial_aid_available": False,
                "duration_weeks": 4
            }
        ],
        "discovery_focus": "all",
        "max_recommendations": 10,
        "student_id": "test"
    })
    
    reach = result["data"]["reach_programs"]
    target = result["data"]["target_programs"]
    safety = result["data"]["safety_programs"]
    
    assert isinstance(reach, list)
    assert isinstance(target, list)
    assert isinstance(safety, list)

@pytest.mark.asyncio
async def test_financial_summary():
    """Test financial summary creation"""
    intel = ProgramDiscovery()
    
    result = await intel.execute({
        "student_profile": {
            "interests": ["arts"],
            "academic_strengths": ["music"],
            "target_schools": [],
            "grade": 10,
            "budget": 4000,
            "available_summer_weeks": 8,
            "ivyscore": 0.65
        },
        "program_database": [
            {
                "name": "Free Program",
                "category": "arts",
                "selectivity_tier": "selective",
                "subjects": ["music"],
                "keywords": ["performance"],
                "prestige_value": 0.75,
                "cost": 0,
                "financial_aid_available": False,
                "duration_weeks": 4
            },
            {
                "name": "Paid Program",
                "category": "arts",
                "selectivity_tier": "accessible",
                "subjects": ["music"],
                "keywords": ["workshop"],
                "prestige_value": 0.60,
                "cost": 3000,
                "financial_aid_available": True,
                "duration_weeks": 6
            }
        ],
        "discovery_focus": "all",
        "max_recommendations": 10,
        "student_id": "test"
    })
    
    financial = result["data"]["financial_summary"]
    assert "total_cost_all_programs" in financial
    assert "student_budget" in financial
    assert "affordable_programs_count" in financial
