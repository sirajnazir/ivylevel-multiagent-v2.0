"""Tests for TYPE-030 Program Impact Assessment"""

import pytest
from backend.intelligence.types.program_impact_assessment import ProgramImpactAssessment


@pytest.mark.asyncio
async def test_basic_impact_assessment():
    """Test basic impact assessment"""
    intel = ProgramImpactAssessment()

    result = await intel.execute({
        "program_experience": {
            "program_name": "Summer Research Program",
            "program_category": "research",
            "selectivity_tier": "selective",
            "completion_status": "completed",
            "duration_weeks": 6,
            "cost": 3000,
            "financial_aid_received": 1000,
            "skills_learned": ["data analysis", "lab techniques", "scientific writing"],
            "subjects_explored": ["biology"],
            "academic_achievements": ["Completed research project"],
            "college_credit_earned": 3,
            "research_conducted": True,
            "projects_completed": ["Lab research"],
            "publications_presentations": [],
            "leadership_roles": [],
            "people_impacted": 0,
            "community_outcomes": [],
            "mentors_gained": ["Dr. Smith"],
            "peer_connections": 15,
            "institutional_connections": ["University Lab"],
            "awards_recognition": [],
            "recommendations_received": 1,
            "challenges_overcome": ["Complex experiments"],
            "personal_insights": ["Career clarity"],
            "career_clarity_gained": True,
            "confidence_growth": "high"
        },
        "student_context": {
            "target_schools": ["Stanford"],
            "intended_major": "Biology",
            "career_interests": ["research"],
            "academic_profile": {},
            "other_activities": []
        },
        "assessment_timing": "post",
        "student_id": "test"
    })

    assert result["triggered"] == True
    assert "overall_impact_score" in result["data"]
    assert "impact_level" in result["data"]
    assert "dimension_scores" in result["data"]
    assert len(result["data"]["dimension_scores"]) == 6


@pytest.mark.asyncio
async def test_academic_impact():
    """Test academic impact dimension"""
    intel = ProgramImpactAssessment()

    result = await intel.execute({
        "program_experience": {
            "program_name": "Advanced CS Program",
            "program_category": "academic_enrichment",
            "selectivity_tier": "highly_selective",
            "completion_status": "completed",
            "duration_weeks": 8,
            "cost": 5000,
            "financial_aid_received": 2000,
            "skills_learned": ["machine learning", "python", "data structures", "algorithms", "neural networks"],
            "subjects_explored": ["computer science", "artificial intelligence"],
            "academic_achievements": ["Top project award", "Perfect attendance"],
            "college_credit_earned": 6,
            "research_conducted": True,
            "projects_completed": ["AI chatbot", "Image classifier"],
            "publications_presentations": ["Conference presentation"],
            "leadership_roles": [],
            "people_impacted": 0,
            "community_outcomes": [],
            "mentors_gained": ["Prof. Johnson"],
            "peer_connections": 20,
            "institutional_connections": ["MIT Lab"],
            "awards_recognition": [],
            "recommendations_received": 1,
            "challenges_overcome": ["Complex algorithms"],
            "personal_insights": ["Love for AI"],
            "career_clarity_gained": True,
            "confidence_growth": "high"
        },
        "student_context": {
            "intended_major": "Computer Science"
        },
        "assessment_timing": "post",
        "student_id": "test"
    })

    academic_score = result["data"]["dimension_scores"]["academic_impact"]
    assert academic_score >= 0.70


@pytest.mark.asyncio
async def test_admissions_impact():
    """Test admissions impact dimension"""
    intel = ProgramImpactAssessment()

    result = await intel.execute({
        "program_experience": {
            "program_name": "Elite Research Institute",
            "program_category": "research",
            "selectivity_tier": "elite",
            "completion_status": "completed",
            "duration_weeks": 8,
            "cost": 0,
            "financial_aid_received": 0,
            "skills_learned": ["research methods"],
            "subjects_explored": ["physics"],
            "academic_achievements": [],
            "college_credit_earned": 0,
            "research_conducted": True,
            "projects_completed": ["Quantum research"],
            "publications_presentations": ["Published paper", "Conference talk"],
            "leadership_roles": ["Team lead"],
            "people_impacted": 100,
            "community_outcomes": ["Outreach event"],
            "mentors_gained": ["Nobel laureate"],
            "peer_connections": 30,
            "institutional_connections": ["Research lab"],
            "awards_recognition": ["Best Research Award", "Innovation Prize"],
            "recommendations_received": 2,
            "challenges_overcome": ["Complex theory"],
            "personal_insights": ["Research passion"],
            "career_clarity_gained": True,
            "confidence_growth": "high"
        },
        "student_context": {},
        "assessment_timing": "post",
        "student_id": "test"
    })

    admissions_score = result["data"]["dimension_scores"]["admissions_impact"]
    assert admissions_score >= 0.75


@pytest.mark.asyncio
async def test_network_impact():
    """Test network impact dimension"""
    intel = ProgramImpactAssessment()

    result = await intel.execute({
        "program_experience": {
            "program_name": "Leadership Institute",
            "program_category": "leadership",
            "selectivity_tier": "selective",
            "completion_status": "completed",
            "duration_weeks": 4,
            "cost": 2000,
            "financial_aid_received": 0,
            "skills_learned": ["leadership"],
            "subjects_explored": ["management"],
            "academic_achievements": [],
            "college_credit_earned": 0,
            "research_conducted": False,
            "projects_completed": [],
            "publications_presentations": [],
            "leadership_roles": ["Group leader"],
            "people_impacted": 50,
            "community_outcomes": [],
            "mentors_gained": ["CEO mentor", "Nonprofit director", "Professor"],
            "peer_connections": 25,
            "institutional_connections": ["Corporation", "University", "NGO"],
            "awards_recognition": [],
            "recommendations_received": 2,
            "challenges_overcome": [],
            "personal_insights": [],
            "career_clarity_gained": False,
            "confidence_growth": "medium"
        },
        "student_context": {},
        "assessment_timing": "post",
        "student_id": "test"
    })

    network_score = result["data"]["dimension_scores"]["network_impact"]
    assert network_score >= 0.70


@pytest.mark.asyncio
async def test_career_impact():
    """Test career impact dimension"""
    intel = ProgramImpactAssessment()

    result = await intel.execute({
        "program_experience": {
            "program_name": "Medical Internship",
            "program_category": "career_exploration",
            "selectivity_tier": "selective",
            "completion_status": "completed",
            "duration_weeks": 6,
            "cost": 1000,
            "financial_aid_received": 500,
            "skills_learned": ["patient care", "medical terminology", "clinical procedures"],
            "subjects_explored": ["medicine"],
            "academic_achievements": [],
            "college_credit_earned": 0,
            "research_conducted": False,
            "projects_completed": ["Clinical rotations", "Patient case studies"],
            "publications_presentations": [],
            "leadership_roles": [],
            "people_impacted": 0,
            "community_outcomes": [],
            "mentors_gained": ["Dr. Williams", "Surgeon"],
            "peer_connections": 10,
            "institutional_connections": ["Hospital"],
            "awards_recognition": [],
            "recommendations_received": 1,
            "challenges_overcome": ["Emotionally difficult cases"],
            "personal_insights": ["Confirmed medical career path"],
            "career_clarity_gained": True,
            "confidence_growth": "high"
        },
        "student_context": {
            "career_interests": ["medicine", "healthcare"]
        },
        "assessment_timing": "post",
        "student_id": "test"
    })

    career_score = result["data"]["dimension_scores"]["career_impact"]
    assert career_score >= 0.65


@pytest.mark.asyncio
async def test_roi_analysis():
    """Test ROI analysis"""
    intel = ProgramImpactAssessment()

    result = await intel.execute({
        "program_experience": {
            "program_name": "College Preview Program",
            "program_category": "academic_enrichment",
            "selectivity_tier": "selective",
            "completion_status": "completed",
            "duration_weeks": 6,
            "cost": 4000,
            "financial_aid_received": 3000,
            "skills_learned": ["critical thinking", "writing"],
            "subjects_explored": ["literature", "philosophy"],
            "academic_achievements": [],
            "college_credit_earned": 6,
            "research_conducted": False,
            "projects_completed": [],
            "publications_presentations": [],
            "leadership_roles": [],
            "people_impacted": 0,
            "community_outcomes": [],
            "mentors_gained": ["Professor"],
            "peer_connections": 15,
            "institutional_connections": ["University"],
            "awards_recognition": [],
            "recommendations_received": 1,
            "challenges_overcome": [],
            "personal_insights": [],
            "career_clarity_gained": True,
            "confidence_growth": "medium"
        },
        "student_context": {},
        "assessment_timing": "post",
        "student_id": "test"
    })

    roi_analysis = result["data"]["roi_analysis"]
    assert "total_investment" in roi_analysis
    assert "tangible_returns" in roi_analysis
    assert "intangible_returns" in roi_analysis
    assert "roi_assessment" in roi_analysis

    # Net cost should be $1000 (4000 - 3000)
    assert roi_analysis["total_investment"] == 1000

    # Should have college credit as tangible return
    assert any("college credit" in ret.lower() for ret in roi_analysis["tangible_returns"])


@pytest.mark.asyncio
async def test_impact_levels():
    """Test impact level determination"""
    intel = ProgramImpactAssessment()

    # High impact program
    result_high = await intel.execute({
        "program_experience": {
            "program_name": "Elite Program",
            "program_category": "research",
            "selectivity_tier": "elite",
            "completion_status": "completed",
            "duration_weeks": 8,
            "cost": 0,
            "financial_aid_received": 0,
            "skills_learned": ["research", "analysis", "writing", "presentation", "coding"],
            "subjects_explored": ["science"],
            "academic_achievements": ["Top student"],
            "college_credit_earned": 6,
            "research_conducted": True,
            "projects_completed": ["Major research"],
            "publications_presentations": ["Published paper"],
            "leadership_roles": ["Team lead"],
            "people_impacted": 200,
            "community_outcomes": ["Outreach"],
            "mentors_gained": ["Renowned professor", "Industry expert"],
            "peer_connections": 30,
            "institutional_connections": ["Top university", "Research lab"],
            "awards_recognition": ["Best research"],
            "recommendations_received": 2,
            "challenges_overcome": ["Complex problems", "Time management"],
            "personal_insights": ["Career clarity", "Research passion"],
            "career_clarity_gained": True,
            "confidence_growth": "high"
        },
        "student_context": {},
        "assessment_timing": "post",
        "student_id": "test"
    })

    assert result_high["data"]["impact_level"] in ["transformative", "significant", "strong"]


@pytest.mark.asyncio
async def test_admissions_value_assessment():
    """Test admissions value assessment"""
    intel = ProgramImpactAssessment()

    result = await intel.execute({
        "program_experience": {
            "program_name": "Selective Research Program",
            "program_category": "research",
            "selectivity_tier": "highly_selective",
            "completion_status": "completed",
            "duration_weeks": 8,
            "cost": 3000,
            "financial_aid_received": 1500,
            "skills_learned": ["research methods", "data analysis"],
            "subjects_explored": ["biology"],
            "academic_achievements": [],
            "college_credit_earned": 3,
            "research_conducted": True,
            "projects_completed": ["Research project"],
            "publications_presentations": ["Poster presentation"],
            "leadership_roles": [],
            "people_impacted": 50,
            "community_outcomes": [],
            "mentors_gained": ["Professor"],
            "peer_connections": 20,
            "institutional_connections": ["University"],
            "awards_recognition": [],
            "recommendations_received": 1,
            "challenges_overcome": ["Research setbacks", "Time pressure"],
            "personal_insights": ["Passion for biology", "Research interest"],
            "career_clarity_gained": True,
            "confidence_growth": "high"
        },
        "student_context": {
            "intended_major": "Biology"
        },
        "assessment_timing": "post",
        "student_id": "test"
    })

    admissions_value = result["data"]["admissions_value"]
    assert "narrative_strength" in admissions_value
    assert "uniqueness_factor" in admissions_value
    assert "spike_contribution" in admissions_value
    assert "essay_potential" in admissions_value
    assert "recommendation_value" in admissions_value

    # Should have good essay potential due to challenges and insights
    assert admissions_value["essay_potential"] in ["excellent", "good"]


@pytest.mark.asyncio
async def test_narrative_potential():
    """Test impact narrative generation"""
    intel = ProgramImpactAssessment()

    result = await intel.execute({
        "program_experience": {
            "program_name": "Entrepreneurship Program",
            "program_category": "leadership",
            "selectivity_tier": "selective",
            "completion_status": "completed",
            "duration_weeks": 6,
            "cost": 2500,
            "financial_aid_received": 0,
            "skills_learned": ["business planning", "marketing", "finance"],
            "subjects_explored": ["entrepreneurship"],
            "academic_achievements": [],
            "college_credit_earned": 3,
            "research_conducted": False,
            "projects_completed": ["Business plan"],
            "publications_presentations": ["Pitch presentation"],
            "leadership_roles": ["Team leader"],
            "people_impacted": 0,
            "community_outcomes": [],
            "mentors_gained": ["Entrepreneur", "VC investor"],
            "peer_connections": 15,
            "institutional_connections": ["Startup incubator"],
            "awards_recognition": [],
            "recommendations_received": 1,
            "challenges_overcome": ["Product development"],
            "personal_insights": ["Business interest"],
            "career_clarity_gained": True,
            "confidence_growth": "high"
        },
        "student_context": {},
        "assessment_timing": "post",
        "student_id": "test"
    })

    narrative = result["data"]["impact_narrative"]
    assert isinstance(narrative, str)
    assert len(narrative) > 0
    assert "Entrepreneurship Program" in narrative


@pytest.mark.asyncio
async def test_during_program_assessment():
    """Test assessment during program (in-progress)"""
    intel = ProgramImpactAssessment()

    result = await intel.execute({
        "program_experience": {
            "program_name": "Summer Program",
            "program_category": "academic_enrichment",
            "selectivity_tier": "selective",
            "completion_status": "in_progress",
            "duration_weeks": 6,
            "cost": 3000,
            "financial_aid_received": 1000,
            "skills_learned": ["programming"],
            "subjects_explored": ["computer science"],
            "academic_achievements": [],
            "college_credit_earned": 0,
            "research_conducted": False,
            "projects_completed": [],
            "publications_presentations": [],
            "leadership_roles": [],
            "people_impacted": 0,
            "community_outcomes": [],
            "mentors_gained": [],
            "peer_connections": 10,
            "institutional_connections": [],
            "awards_recognition": [],
            "recommendations_received": 0,
            "challenges_overcome": [],
            "personal_insights": [],
            "career_clarity_gained": False,
            "confidence_growth": "medium"
        },
        "student_context": {},
        "assessment_timing": "during",
        "student_id": "test"
    })

    assert result["triggered"] == True
    assert "recommendations" in result["data"]

    # Should have recommendations for ongoing program
    recommendations = result["data"]["recommendations"]
    assert len(recommendations) > 0
