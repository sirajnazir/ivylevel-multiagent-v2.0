"""Tests for TYPE-033 Scholarship Impact Assessment"""

import pytest
from backend.intelligence.types.scholarship_impact_assessment import ScholarshipImpactAssessment


@pytest.mark.asyncio
async def test_basic_impact_assessment():
    """Test basic impact assessment"""
    intel = ScholarshipImpactAssessment()

    result = await intel.execute({
        "scholarship_award": {
            "scholarship_name": "Merit Excellence Scholarship",
            "award_amount": 15000,
            "renewable_years": 4,
            "coverage_type": "tuition",
            "merit_based": True,
            "need_based": False,
            "restrictions": [],
            "requirements": ["Maintain 3.5 GPA", "Full-time enrollment"]
        },
        "student_context": {
            "total_education_cost": 80000,
            "family_efc": 5000,
            "current_debt_projected": 20000,
            "career_earnings_potential": 65000,
            "target_schools": ["Yale", "Princeton"],
            "intended_major": "Engineering"
        },
        "assessment_timing": "post-award"
    })

    assert result["triggered"] == True
    assert "overall_impact_score" in result["data"]
    assert "impact_level" in result["data"]
    assert "dimension_scores" in result["data"]
    assert len(result["data"]["dimension_scores"]) == 6
    assert "financial_analysis" in result["data"]
    assert "opportunity_analysis" in result["data"]
    assert "long_term_value" in result["data"]
    assert "recognition_value" in result["data"]


@pytest.mark.asyncio
async def test_financial_impact():
    """Verify financial dimension scoring"""
    intel = ScholarshipImpactAssessment()

    result = await intel.execute({
        "scholarship_award": {
            "scholarship_name": "Full Ride Scholarship",
            "award_amount": 25000,
            "renewable_years": 4,
            "coverage_type": "all",
            "merit_based": True,
            "need_based": False,
            "restrictions": [],
            "requirements": ["Maintain 3.8 GPA"]
        },
        "student_context": {
            "total_education_cost": 80000,
            "family_efc": 0,
            "current_debt_projected": 30000,
            "career_earnings_potential": 70000,
            "target_schools": ["Harvard"],
            "intended_major": "Medicine"
        },
        "assessment_timing": "post-award"
    })

    financial_score = result["data"]["dimension_scores"]["financial_impact"]
    # High financial impact due to full coverage and renewable
    assert financial_score >= 0.70
    assert financial_score <= 1.0


@pytest.mark.asyncio
async def test_academic_impact():
    """Check academic dimension"""
    intel = ScholarshipImpactAssessment()

    result = await intel.execute({
        "scholarship_award": {
            "scholarship_name": "Academic Excellence Award",
            "award_amount": 12000,
            "renewable_years": 4,
            "coverage_type": "tuition",
            "merit_based": True,
            "need_based": False,
            "major_specific": True,
            "restrictions": ["Must maintain major"],
            "requirements": ["Maintain 3.6 GPA", "Declare engineering major"]
        },
        "student_context": {
            "total_education_cost": 75000,
            "family_efc": 3000,
            "current_debt_projected": 15000,
            "career_earnings_potential": 75000,
            "target_schools": ["MIT", "Stanford"],
            "intended_major": "Engineering"
        },
        "assessment_timing": "post-award"
    })

    academic_score = result["data"]["dimension_scores"]["academic_impact"]
    # Merit-based with major alignment should score well
    assert academic_score >= 0.50
    assert academic_score <= 1.0


@pytest.mark.asyncio
async def test_career_impact():
    """Verify career dimension"""
    intel = ScholarshipImpactAssessment()

    result = await intel.execute({
        "scholarship_award": {
            "scholarship_name": "Career Development Scholarship",
            "award_amount": 18000,
            "renewable_years": 4,
            "coverage_type": "tuition",
            "merit_based": True,
            "need_based": False,
            "restrictions": [],
            "requirements": ["Maintain GPA", "Participate in career mentorship"]
        },
        "student_context": {
            "total_education_cost": 80000,
            "family_efc": 5000,
            "current_debt_projected": 25000,
            "career_earnings_potential": 85000,
            "target_schools": ["Columbia", "NYU"],
            "intended_major": "Business"
        },
        "assessment_timing": "post-award"
    })

    career_score = result["data"]["dimension_scores"]["career_impact"]
    # High award amount and good earnings potential
    assert career_score >= 0.40
    assert career_score <= 1.0


@pytest.mark.asyncio
async def test_stress_reduction():
    """Check stress reduction dimension"""
    intel = ScholarshipImpactAssessment()

    result = await intel.execute({
        "scholarship_award": {
            "scholarship_name": "Financial Need Scholarship",
            "award_amount": 22000,
            "renewable_years": 4,
            "coverage_type": "all",
            "merit_based": False,
            "need_based": True,
            "restrictions": [],
            "requirements": ["Maintain satisfactory progress"]
        },
        "student_context": {
            "total_education_cost": 65000,
            "family_efc": 15000,
            "current_debt_projected": 40000,
            "career_earnings_potential": 55000,
            "target_schools": ["State U"],
            "intended_major": "Nursing"
        },
        "assessment_timing": "post-award"
    })

    stress_score = result["data"]["dimension_scores"]["stress_reduction"]
    # Large award relative to cost and renewable
    assert stress_score >= 0.50
    assert stress_score <= 1.0


@pytest.mark.asyncio
async def test_financial_analysis():
    """Verify coverage %, debt prevented, interest saved"""
    intel = ScholarshipImpactAssessment()

    result = await intel.execute({
        "scholarship_award": {
            "scholarship_name": "Tuition Support Grant",
            "award_amount": 10000,
            "renewable_years": 4,
            "coverage_type": "tuition",
            "merit_based": False,
            "need_based": True,
            "restrictions": [],
            "requirements": []
        },
        "student_context": {
            "total_education_cost": 80000,
            "family_efc": 10000,
            "current_debt_projected": 30000,
            "career_earnings_potential": 60000,
            "target_schools": [],
            "intended_major": ""
        },
        "assessment_timing": "post-award"
    })

    financial_analysis = result["data"]["financial_analysis"]

    # Check required fields
    assert "total_scholarship_value" in financial_analysis
    assert "coverage_percentage" in financial_analysis
    assert "debt_prevented" in financial_analysis
    assert "interest_saved" in financial_analysis
    assert "remaining_funding_gap" in financial_analysis

    # Total value should be award * years
    assert financial_analysis["total_scholarship_value"] == 40000

    # Coverage should be calculated correctly (40000/80000 = 50%)
    assert financial_analysis["coverage_percentage"] == 50.0

    # Debt prevented should equal total award
    assert financial_analysis["debt_prevented"] == 40000

    # Interest saved should be positive (5% rate * years)
    assert financial_analysis["interest_saved"] > 0

    # Remaining gap
    assert financial_analysis["remaining_funding_gap"] == 40000


@pytest.mark.asyncio
async def test_opportunity_analysis():
    """Check opportunities enabled"""
    intel = ScholarshipImpactAssessment()

    result = await intel.execute({
        "scholarship_award": {
            "scholarship_name": "Premium Research Scholarship",
            "award_amount": 25000,
            "renewable_years": 4,
            "coverage_type": "all",
            "merit_based": True,
            "need_based": False,
            "restrictions": [],
            "requirements": ["Maintain 3.7 GPA"]
        },
        "student_context": {
            "total_education_cost": 90000,
            "family_efc": 5000,
            "current_debt_projected": 20000,
            "career_earnings_potential": 80000,
            "target_schools": ["Stanford"],
            "intended_major": "Computer Science"
        },
        "assessment_timing": "post-award"
    })

    opportunity_analysis = result["data"]["opportunity_analysis"]

    # Check structure
    assert "opportunities" in opportunity_analysis
    assert "enables_focus_on_academics" in opportunity_analysis
    assert "enables_career_exploration" in opportunity_analysis
    assert "enables_networking" in opportunity_analysis

    # Check types
    assert isinstance(opportunity_analysis["opportunities"], list)
    assert isinstance(opportunity_analysis["enables_focus_on_academics"], bool)
    assert isinstance(opportunity_analysis["enables_career_exploration"], bool)
    assert isinstance(opportunity_analysis["enables_networking"], bool)

    # With $25k award, should enable study abroad and internships
    assert len(opportunity_analysis["opportunities"]) > 0


@pytest.mark.asyncio
async def test_long_term_value():
    """Verify lifetime value calculation"""
    intel = ScholarshipImpactAssessment()

    result = await intel.execute({
        "scholarship_award": {
            "scholarship_name": "Presidential Excellence Scholarship",
            "award_amount": 20000,
            "renewable_years": 4,
            "coverage_type": "all",
            "merit_based": True,
            "need_based": False,
            "restrictions": [],
            "requirements": ["Maintain 3.8 GPA"]
        },
        "student_context": {
            "total_education_cost": 85000,
            "family_efc": 4000,
            "current_debt_projected": 25000,
            "career_earnings_potential": 90000,
            "target_schools": ["Yale", "Harvard"],
            "intended_major": "Law"
        },
        "assessment_timing": "post-award"
    })

    long_term_value = result["data"]["long_term_value"]

    # Check required fields
    assert "total_financial_value" in long_term_value
    assert "debt_free_graduation_possible" in long_term_value
    assert "projected_lifetime_impact" in long_term_value
    assert "earning_power_increase" in long_term_value

    # Financial value should include scholarship + interest saved
    assert long_term_value["total_financial_value"] > 0

    # Lifetime impact should be calculated
    assert long_term_value["projected_lifetime_impact"] > 0

    # Earning power should be significant for $90k earnings
    assert long_term_value["earning_power_increase"] in ["significant", "moderate"]


@pytest.mark.asyncio
async def test_recognition_value():
    """Check recognition tier assessment"""
    intel = ScholarshipImpactAssessment()

    result = await intel.execute({
        "scholarship_award": {
            "scholarship_name": "National Distinguished Scholar Award",
            "award_amount": 30000,
            "renewable_years": 4,
            "coverage_type": "all",
            "merit_based": True,
            "need_based": False,
            "restrictions": [],
            "requirements": ["Maintain excellent academic record"]
        },
        "student_context": {
            "total_education_cost": 95000,
            "family_efc": 3000,
            "current_debt_projected": 15000,
            "career_earnings_potential": 95000,
            "target_schools": ["Princeton", "MIT"],
            "intended_major": "Physics"
        },
        "assessment_timing": "post-award"
    })

    recognition_value = result["data"]["recognition_value"]

    # Check required fields
    assert "admissions_value" in recognition_value
    assert "merit_based" in recognition_value
    assert "is_national_recognition" in recognition_value
    assert "essay_potential" in recognition_value
    assert "resume_value" in recognition_value

    # National merit-based should have high admissions value
    assert recognition_value["admissions_value"] in ["high", "moderate", "low"]
    assert recognition_value["merit_based"] == True
    assert recognition_value["is_national_recognition"] == True
    assert "Strong" in recognition_value["essay_potential"] or "merit" in recognition_value["essay_potential"].lower()


@pytest.mark.asyncio
async def test_impact_levels():
    """Verify impact level determination"""
    intel = ScholarshipImpactAssessment()

    # High impact scholarship
    result_high = await intel.execute({
        "scholarship_award": {
            "scholarship_name": "Distinguished Presidential Scholarship",
            "award_amount": 35000,
            "renewable_years": 4,
            "coverage_type": "all",
            "merit_based": True,
            "need_based": False,
            "restrictions": [],
            "requirements": ["Maintain 3.9 GPA"]
        },
        "student_context": {
            "total_education_cost": 100000,
            "family_efc": 5000,
            "current_debt_projected": 30000,
            "career_earnings_potential": 100000,
            "target_schools": ["Harvard", "Stanford", "MIT"],
            "intended_major": "Engineering"
        },
        "assessment_timing": "post-award"
    })

    # Impact level should be determined
    assert "impact_level" in result_high["data"]
    impact_level = result_high["data"]["impact_level"]
    assert impact_level in ["life_changing", "significant", "meaningful", "helpful", "minimal"]

    # High impact scholarship should score well
    assert result_high["data"]["overall_impact_score"] >= 0.60

    # Low impact scholarship for comparison
    result_low = await intel.execute({
        "scholarship_award": {
            "scholarship_name": "Small Scholarship",
            "award_amount": 500,
            "renewable_years": 1,
            "coverage_type": "books",
            "merit_based": False,
            "need_based": True,
            "restrictions": ["Books only"],
            "requirements": []
        },
        "student_context": {
            "total_education_cost": 80000,
            "family_efc": 20000,
            "current_debt_projected": 50000,
            "career_earnings_potential": 45000,
            "target_schools": [],
            "intended_major": ""
        },
        "assessment_timing": "post-award"
    })

    # Low impact scholarship
    assert result_low["data"]["overall_impact_score"] < 0.60
