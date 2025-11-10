"""Tests for TYPE-004 Decision Intelligence"""

import pytest
from backend.intelligence.types.decision_intelligence import DecisionIntelligence

@pytest.mark.asyncio
async def test_program_selection():
    """Test summer program selection decision"""
    intel = DecisionIntelligence()

    options = [
        {
            "name": "MIT Launch",
            "description": "Entrepreneurship program at MIT",
            "attributes": {
                "prestige_level": "very_high",
                "addresses_dimensions": ["activities", "awards"],
                "probability": 0.3,
                "cost": 8000,
                "hours_per_week": 40,
                "area": "entrepreneurship",
                "weeks_required": 4
            }
        },
        {
            "name": "Local Research Internship",
            "description": "Research with local university",
            "attributes": {
                "prestige_level": "medium",
                "addresses_dimensions": ["activities"],
                "probability": 0.8,
                "cost": 0,
                "hours_per_week": 20,
                "area": "research biology",
                "weeks_required": 8
            }
        }
    ]

    result = await intel.execute({
        "decision_type": "program_selection",
        "decision_question": "Which summer program?",
        "options": options,
        "context": {
            "gaps": [{"dimension": "activities", "priority": "P0"}],
            "strengths": ["biology", "research"],
            "timeline": {"weeks_remaining": 50}
        },
        "constraints": {"budget": 5000},
        "student_id": "test"
    })

    assert result["data"]["recommendation"]["top_choice"]["name"] == "Local Research Internship"
    assert result["data"]["recommendation"]["confidence"] > 0.5

@pytest.mark.asyncio
async def test_confidence_calculation():
    """Test confidence calculation with clear winner"""
    intel = DecisionIntelligence()

    options = [
        {
            "name": "Option A",
            "attributes": {
                "prestige_level": "very_high",
                "addresses_dimensions": ["awards"],
                "probability": 0.8,
                "cost": 1000
            }
        },
        {
            "name": "Option B",
            "attributes": {
                "prestige_level": "low",
                "addresses_dimensions": [],
                "probability": 0.3,
                "cost": 8000
            }
        }
    ]

    result = await intel.execute({
        "decision_type": "competition_choice",
        "options": options,
        "context": {"gaps": [{"dimension": "awards", "priority": "P0"}]},
        "constraints": {"budget": 5000},
        "student_id": "test"
    })

    # Clear winner should have high confidence
    assert result["data"]["recommendation"]["confidence"] >= 0.70
    assert result["data"]["recommendation"]["confidence_level"] in ["high", "very_high"]

@pytest.mark.asyncio
async def test_trade_off_analysis():
    """Test trade-off analysis between close options"""
    intel = DecisionIntelligence()

    options = [
        {
            "name": "High Prestige, Low Probability",
            "attributes": {
                "prestige_level": "very_high",
                "probability": 0.2,
                "addresses_dimensions": ["awards"]
            }
        },
        {
            "name": "Medium Prestige, High Probability",
            "attributes": {
                "prestige_level": "medium",
                "probability": 0.8,
                "addresses_dimensions": ["awards"]
            }
        }
    ]

    result = await intel.execute({
        "decision_type": "competition_choice",
        "options": options,
        "context": {"gaps": []},
        "constraints": {},
        "student_id": "test"
    })

    trade_offs = result["data"]["trade_off_analysis"]["trade_offs"]
    assert len(trade_offs) > 0
    # Should identify prestige vs probability trade-off
    assert any("prestige" in t["criterion"].lower() or "probability" in t["criterion"].lower()
               for t in trade_offs)

@pytest.mark.asyncio
async def test_gap_impact_scoring():
    """Test that options addressing P0 gaps score higher"""
    intel = DecisionIntelligence()

    options = [
        {
            "name": "Addresses P0 Gap",
            "attributes": {
                "addresses_dimensions": ["awards"],
                "prestige_level": "medium",
                "probability": 0.6
            }
        },
        {
            "name": "Doesn't Address Gaps",
            "attributes": {
                "addresses_dimensions": ["unrelated"],
                "prestige_level": "high",
                "probability": 0.8
            }
        }
    ]

    result = await intel.execute({
        "decision_type": "activity_prioritization",
        "options": options,
        "context": {
            "gaps": [{"dimension": "awards", "priority": "P0"}]
        },
        "constraints": {},
        "student_id": "test"
    })

    # Option addressing P0 gap should win despite lower prestige
    assert result["data"]["recommendation"]["top_choice"]["name"] == "Addresses P0 Gap"

@pytest.mark.asyncio
async def test_follow_up_actions():
    """Test generation of follow-up actions"""
    intel = DecisionIntelligence()

    options = [
        {
            "name": "Selected Program",
            "attributes": {"prestige_level": "high", "probability": 0.6}
        }
    ]

    result = await intel.execute({
        "decision_type": "program_selection",
        "options": options,
        "context": {},
        "constraints": {},
        "student_id": "test"
    })

    actions = result["data"]["follow_up_actions"]
    assert len(actions) > 0
    assert any("application" in action.lower() for action in actions)

@pytest.mark.asyncio
async def test_risk_identification():
    """Test identification of decision risks"""
    intel = DecisionIntelligence()

    options = [
        {
            "name": "High Risk Option",
            "attributes": {
                "prestige_level": "very_high",
                "probability": 0.15,  # Very low acceptance
                "cost": 15000  # Very high cost
            }
        }
    ]

    result = await intel.execute({
        "decision_type": "program_selection",
        "options": options,
        "context": {},
        "constraints": {"budget": 5000},
        "student_id": "test"
    })

    risks = result["data"]["risks"]
    assert len(risks) > 0
    # Should identify low acceptance and/or budget risk
    assert any("probability" in risk["risk"].lower() or "budget" in risk["risk"].lower()
               for risk in risks)

@pytest.mark.asyncio
async def test_test_strategy_decision():
    """Test SAT/ACT retake decision"""
    intel = DecisionIntelligence()

    options = [
        {
            "name": "Retake SAT",
            "attributes": {
                "addresses_dimensions": ["academic"],
                "improvement_probability": 0.7,
                "opportunity_cost": "high",
                "weeks_required": 10
            }
        },
        {
            "name": "Focus on Other Areas",
            "attributes": {
                "addresses_dimensions": ["activities", "awards"],
                "improvement_probability": 0.8,
                "opportunity_cost": "low",
                "weeks_required": 12
            }
        }
    ]

    result = await intel.execute({
        "decision_type": "test_strategy",
        "options": options,
        "context": {
            "gaps": [
                {"dimension": "awards", "priority": "P0"},
                {"dimension": "academic", "priority": "P1"}
            ],
            "timeline": {"weeks_remaining": 30}
        },
        "constraints": {},
        "student_id": "test"
    })

    # With P0 awards gap, should recommend focusing on other areas
    assert "Other Areas" in result["data"]["recommendation"]["top_choice"]["name"]
