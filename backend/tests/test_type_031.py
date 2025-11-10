"""Tests for TYPE-031 Scholarship Discovery"""

import pytest
from backend.intelligence.types.scholarship_discovery import ScholarshipDiscovery

@pytest.mark.asyncio
async def test_basic_scholarship_discovery():
    """Test basic scholarship discovery"""
    intel = ScholarshipDiscovery()

    result = await intel.execute({
        "student_profile": {
            "gpa": 3.8,
            "test_scores": {"sat": 1450},
            "demographics": {"state": "California"},
            "intended_major": "Computer Science",
            "talents": ["coding"],
            "service_hours": 150,
            "financial_need": "moderate",
            "parent_employers": [],
            "geographic_location": "California",
            "target_schools": ["Stanford"]
        },
        "scholarship_database": [
            {
                "name": "Tech Scholarship",
                "category": "academic_merit",
                "award_amount": 5000,
                "renewable": True,
                "renewable_years": 4,
                "competition_level": "moderate",
                "eligibility_requirements": {
                    "min_gpa": 3.5,
                    "major": "Computer Science"
                },
                "application_requirements": {
                    "essay": True,
                    "essay_count": 1
                },
                "deadline": "March 1"
            }
        ],
        "discovery_focus": "all",
        "max_recommendations": 10,
        "student_id": "test"
    })

    assert result["triggered"] == True
    assert "recommended_scholarships" in result["data"]
    assert len(result["data"]["recommended_scholarships"]) > 0

@pytest.mark.asyncio
async def test_eligibility_filtering():
    """Test eligibility filtering"""
    intel = ScholarshipDiscovery()

    result = await intel.execute({
        "student_profile": {
            "gpa": 3.2,
            "test_scores": {"sat": 1200},
            "demographics": {},
            "intended_major": "Biology",
            "service_hours": 50,
            "geographic_location": "Texas"
        },
        "scholarship_database": [
            {
                "name": "High GPA Scholarship",
                "category": "academic_merit",
                "award_amount": 10000,
                "renewable": False,
                "competition_level": "high",
                "eligibility_requirements": {
                    "min_gpa": 3.7
                },
                "application_requirements": {}
            }
        ],
        "discovery_focus": "all",
        "max_recommendations": 10,
        "student_id": "test"
    })

    assert len(result["data"]["recommended_scholarships"]) == 0

@pytest.mark.asyncio
async def test_high_value_focus():
    """Test high-value discovery focus"""
    intel = ScholarshipDiscovery()

    result = await intel.execute({
        "student_profile": {
            "gpa": 3.9,
            "test_scores": {"sat": 1500},
            "demographics": {},
            "intended_major": "Engineering",
            "service_hours": 100,
            "geographic_location": "New York"
        },
        "scholarship_database": [
            {
                "name": "Large Scholarship",
                "category": "academic_merit",
                "award_amount": 20000,
                "renewable": True,
                "renewable_years": 4,
                "competition_level": "high",
                "eligibility_requirements": {"min_gpa": 3.5},
                "application_requirements": {}
            },
            {
                "name": "Small Scholarship",
                "category": "academic_merit",
                "award_amount": 500,
                "renewable": False,
                "competition_level": "low",
                "eligibility_requirements": {"min_gpa": 3.0},
                "application_requirements": {}
            }
        ],
        "discovery_focus": "high_value",
        "max_recommendations": 10,
        "student_id": "test"
    })

    recommendations = result["data"]["recommended_scholarships"]
    if recommendations:
        assert recommendations[0]["award_amount"] >= 10000

@pytest.mark.asyncio
async def test_easy_win_focus():
    """Test easy-win discovery focus"""
    intel = ScholarshipDiscovery()

    result = await intel.execute({
        "student_profile": {
            "gpa": 3.5,
            "test_scores": {"sat": 1300},
            "demographics": {},
            "intended_major": "Business",
            "service_hours": 75,
            "geographic_location": "Florida"
        },
        "scholarship_database": [
            {
                "name": "Easy Scholarship",
                "category": "essay_competition",
                "award_amount": 1000,
                "renewable": False,
                "competition_level": "low",
                "eligibility_requirements": {"min_gpa": 3.0},
                "application_requirements": {
                    "essay": True,
                    "essay_count": 1
                }
            }
        ],
        "discovery_focus": "easy_win",
        "max_recommendations": 10,
        "student_id": "test"
    })

    recommendations = result["data"]["recommended_scholarships"]
    assert len(recommendations) > 0

@pytest.mark.asyncio
async def test_win_probability_calculation():
    """Test win probability calculation"""
    intel = ScholarshipDiscovery()

    result_high = await intel.execute({
        "student_profile": {
            "gpa": 3.9,
            "test_scores": {"sat": 1550},
            "demographics": {},
            "intended_major": "Mathematics",
            "service_hours": 200,
            "geographic_location": "Illinois"
        },
        "scholarship_database": [
            {
                "name": "Academic Excellence",
                "category": "academic_merit",
                "award_amount": 5000,
                "renewable": False,
                "competition_level": "moderate",
                "eligibility_requirements": {"min_gpa": 3.5},
                "application_requirements": {}
            }
        ],
        "discovery_focus": "all",
        "max_recommendations": 10,
        "student_id": "test"
    })

    if result_high["data"]["recommended_scholarships"]:
        win_prob = result_high["data"]["recommended_scholarships"][0]["scoring_breakdown"]["win_probability"]
        assert win_prob >= 0.5

@pytest.mark.asyncio
async def test_category_breakdown():
    """Test category breakdown"""
    intel = ScholarshipDiscovery()

    result = await intel.execute({
        "student_profile": {
            "gpa": 3.7,
            "test_scores": {"sat": 1400},
            "demographics": {},
            "intended_major": "Chemistry",
            "service_hours": 120,
            "geographic_location": "Oregon"
        },
        "scholarship_database": [
            {
                "name": "Merit Scholarship",
                "category": "academic_merit",
                "award_amount": 3000,
                "renewable": False,
                "competition_level": "moderate",
                "eligibility_requirements": {"min_gpa": 3.5},
                "application_requirements": {}
            },
            {
                "name": "Service Scholarship",
                "category": "community_service",
                "award_amount": 2000,
                "renewable": False,
                "competition_level": "low",
                "eligibility_requirements": {"min_service_hours": 100},
                "application_requirements": {}
            }
        ],
        "discovery_focus": "all",
        "max_recommendations": 10,
        "student_id": "test"
    })

    breakdown = result["data"]["category_breakdown"]
    assert isinstance(breakdown, dict)
    assert len(breakdown) > 0

@pytest.mark.asyncio
async def test_total_potential_value():
    """Test total potential value calculation"""
    intel = ScholarshipDiscovery()

    result = await intel.execute({
        "student_profile": {
            "gpa": 3.8,
            "test_scores": {"sat": 1480},
            "demographics": {},
            "intended_major": "Physics",
            "service_hours": 150,
            "geographic_location": "Massachusetts"
        },
        "scholarship_database": [
            {
                "name": "Scholarship 1",
                "category": "academic_merit",
                "award_amount": 5000,
                "renewable": True,
                "renewable_years": 4,
                "competition_level": "moderate",
                "eligibility_requirements": {"min_gpa": 3.5},
                "application_requirements": {}
            },
            {
                "name": "Scholarship 2",
                "category": "academic_merit",
                "award_amount": 2000,
                "renewable": False,
                "competition_level": "low",
                "eligibility_requirements": {"min_gpa": 3.0},
                "application_requirements": {}
            }
        ],
        "discovery_focus": "all",
        "max_recommendations": 10,
        "student_id": "test"
    })

    total_value = result["data"]["total_potential_value"]
    assert total_value == 22000

@pytest.mark.asyncio
async def test_quick_wins_identification():
    """Test quick wins identification"""
    intel = ScholarshipDiscovery()

    result = await intel.execute({
        "student_profile": {
            "gpa": 3.6,
            "test_scores": {"sat": 1350},
            "demographics": {},
            "intended_major": "English",
            "service_hours": 80,
            "geographic_location": "Washington"
        },
        "scholarship_database": [
            {
                "name": "Quick Win Scholarship",
                "category": "essay_competition",
                "award_amount": 1000,
                "renewable": False,
                "competition_level": "low",
                "eligibility_requirements": {"min_gpa": 3.0},
                "application_requirements": {
                    "essay": True,
                    "essay_count": 1
                }
            }
        ],
        "discovery_focus": "all",
        "max_recommendations": 10,
        "student_id": "test"
    })

    quick_wins = result["data"]["quick_wins"]
    assert isinstance(quick_wins, list)
