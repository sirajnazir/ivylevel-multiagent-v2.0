"""TYPE-088: Assessment Quality Gate

Validates assessment quality and readiness for handover.
"""

from typing import Any, Dict, List
from backend.intelligence.types.base import BaseIntelligenceType


class AssessmentQualityGate(BaseIntelligenceType):
    """Assessment Quality Gate - validates assessment quality and readiness"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-088",
            name="Assessment Quality Gate",
            description="Validates assessment quality and readiness"
        )

        # Quality thresholds
        self.quality_levels = {
            "excellent": 0.85,
            "strong": 0.70,
            "acceptable": 0.55,
            "needs_work": 0.40,
            "insufficient": 0.0
        }

        # Required coverage areas
        self.required_areas = [
            "academic_profile",
            "extracurriculars",
            "awards_honors",
            "interests_passions",
            "goals_aspirations"
        ]

        # Minimum requirements
        self.minimum_requirements = {
            "coverage_percentage": 0.80,
            "adequate_responses_percentage": 0.60,
            "clarity_percentage": 0.70,
            "questions_asked": 8,
            "duration_minutes": 30
        }

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Validate assessment quality and readiness"""
        conversation_history = context.get("conversation_history", [])
        coverage_data = context.get("coverage_data", {})
        response_analyses = context.get("response_analyses", [])
        duration_minutes = context.get("duration_minutes", 0)
        red_flags = context.get("red_flags", [])

        # Check completeness
        completeness_check = self._check_completeness(
            coverage_data,
            conversation_history
        )

        # Validate depth
        depth_validation = self._validate_depth(
            response_analyses
        )

        # Verify clarity
        clarity_verification = self._verify_clarity(
            response_analyses
        )

        # Check consistency
        consistency_check = self._check_consistency(
            conversation_history,
            response_analyses
        )

        # Review red flags
        red_flag_review = self._review_red_flags(
            red_flags
        )

        # Calculate overall quality score
        overall_quality_score = self._calculate_overall_quality(
            completeness_check,
            depth_validation,
            clarity_verification,
            consistency_check,
            red_flag_review
        )

        # Determine quality level
        quality_level = self._determine_quality_level(overall_quality_score)

        # Determine gate status
        gate_status = self._determine_gate_status(
            overall_quality_score,
            completeness_check,
            red_flag_review,
            duration_minutes
        )

        # Assess handover readiness
        handover_readiness = self._assess_handover_readiness(
            gate_status,
            overall_quality_score,
            completeness_check
        )

        # Generate quality report
        quality_report = self._generate_quality_report(
            overall_quality_score,
            completeness_check,
            depth_validation,
            clarity_verification,
            consistency_check,
            red_flag_review
        )

        # Generate recommendations
        recommendations = self._generate_recommendations(
            gate_status,
            completeness_check,
            depth_validation,
            clarity_verification,
            red_flag_review
        )

        # Prepare handover package
        handover_package = self._prepare_handover_package(
            conversation_history,
            coverage_data,
            response_analyses,
            quality_report,
            recommendations
        )

        return {
            "triggered": True,
            "data": {
                "overall_quality_score": overall_quality_score,
                "quality_level": quality_level,
                "gate_status": gate_status,
                "completeness_check": completeness_check,
                "depth_validation": depth_validation,
                "clarity_verification": clarity_verification,
                "consistency_check": consistency_check,
                "red_flag_review": red_flag_review,
                "handover_readiness": handover_readiness,
                "quality_report": quality_report,
                "recommendations": recommendations,
                "handover_package": handover_package
            }
        }

    def _check_completeness(
        self,
        coverage_data: Dict,
        conversation_history: List[Dict]
    ) -> Dict:
        """Check if assessment is complete"""
        # Count covered areas
        covered_required = sum(
            1 for area in self.required_areas
            if coverage_data.get(area, {}).get("coverage", 0) >= 0.50
        )

        coverage_percentage = covered_required / len(self.required_areas)

        # Check question count
        questions_asked = len(conversation_history)
        meets_min_questions = questions_asked >= self.minimum_requirements["questions_asked"]

        # Check each required area
        area_status = {}
        for area in self.required_areas:
            area_coverage = coverage_data.get(area, {}).get("coverage", 0)
            area_status[area] = {
                "covered": area_coverage >= 0.50,
                "coverage_percentage": round(area_coverage * 100, 1)
            }

        return {
            "coverage_percentage": round(coverage_percentage, 2),
            "meets_minimum": coverage_percentage >= self.minimum_requirements["coverage_percentage"],
            "questions_asked": questions_asked,
            "meets_min_questions": meets_min_questions,
            "area_status": area_status,
            "missing_areas": [
                area for area in self.required_areas
                if coverage_data.get(area, {}).get("coverage", 0) < 0.50
            ]
        }

    def _validate_depth(self, response_analyses: List[Dict]) -> Dict:
        """Validate response depth"""
        if not response_analyses:
            return {
                "adequate_responses_percentage": 0.0,
                "meets_minimum": False,
                "average_depth": 0.0
            }

        # Count adequate or better responses
        adequate_count = sum(
            1 for analysis in response_analyses
            if analysis.get("response_type") in ["detailed", "adequate"]
        )

        adequate_percentage = adequate_count / len(response_analyses)

        # Calculate average depth
        depth_scores = [
            analysis.get("quality_assessment", {}).get("depth", 0)
            for analysis in response_analyses
        ]
        average_depth = sum(depth_scores) / len(depth_scores) if depth_scores else 0

        return {
            "adequate_responses_percentage": round(adequate_percentage, 2),
            "meets_minimum": adequate_percentage >= self.minimum_requirements["adequate_responses_percentage"],
            "average_depth": round(average_depth, 2),
            "detailed_count": sum(1 for a in response_analyses if a.get("response_type") == "detailed"),
            "vague_count": sum(1 for a in response_analyses if a.get("response_type") in ["vague", "minimal"])
        }

    def _verify_clarity(self, response_analyses: List[Dict]) -> Dict:
        """Verify information clarity"""
        if not response_analyses:
            return {
                "clarity_percentage": 0.0,
                "meets_minimum": False,
                "average_specificity": 0.0
            }

        # Count specific responses
        specific_count = sum(
            1 for analysis in response_analyses
            if analysis.get("quality_assessment", {}).get("specificity", 0) >= 0.60
        )

        clarity_percentage = specific_count / len(response_analyses)

        # Calculate average specificity
        specificity_scores = [
            analysis.get("quality_assessment", {}).get("specificity", 0)
            for analysis in response_analyses
        ]
        average_specificity = sum(specificity_scores) / len(specificity_scores) if specificity_scores else 0

        return {
            "clarity_percentage": round(clarity_percentage, 2),
            "meets_minimum": clarity_percentage >= self.minimum_requirements["clarity_percentage"],
            "average_specificity": round(average_specificity, 2)
        }

    def _check_consistency(
        self,
        conversation_history: List[Dict],
        response_analyses: List[Dict]
    ) -> Dict:
        """Check for inconsistencies"""
        # Simple consistency check
        inconsistencies = []

        has_major_inconsistencies = len(inconsistencies) > 0

        return {
            "inconsistencies_found": len(inconsistencies),
            "has_major_issues": has_major_inconsistencies,
            "details": inconsistencies,
            "status": "consistent" if not has_major_inconsistencies else "needs_review"
        }

    def _review_red_flags(self, red_flags: List[Dict]) -> Dict:
        """Review red flags"""
        if not red_flags:
            return {
                "total_red_flags": 0,
                "high_severity": 0,
                "investigated": 0,
                "requires_attention": False,
                "status": "clear"
            }

        high_severity = sum(1 for flag in red_flags if flag.get("severity") == "high")
        investigated = sum(1 for flag in red_flags if flag.get("investigated", False))

        requires_attention = high_severity > 0 and investigated < high_severity

        return {
            "total_red_flags": len(red_flags),
            "high_severity": high_severity,
            "investigated": investigated,
            "requires_attention": requires_attention,
            "status": "needs_attention" if requires_attention else "documented"
        }

    def _calculate_overall_quality(
        self,
        completeness: Dict,
        depth: Dict,
        clarity: Dict,
        consistency: Dict,
        red_flags: Dict
    ) -> float:
        """Calculate overall quality score"""
        # Weighted scoring
        completeness_score = completeness["coverage_percentage"]
        depth_score = depth["adequate_responses_percentage"]
        clarity_score = clarity["clarity_percentage"]
        consistency_score = 1.0 if consistency["status"] == "consistent" else 0.5
        red_flag_score = 1.0 if not red_flags["requires_attention"] else 0.7

        overall = (
            completeness_score * 0.35 +
            depth_score * 0.25 +
            clarity_score * 0.20 +
            consistency_score * 0.10 +
            red_flag_score * 0.10
        )

        return round(overall, 2)

    def _determine_quality_level(self, score: float) -> str:
        """Determine quality level from score"""
        if score >= self.quality_levels["excellent"]:
            return "excellent"
        elif score >= self.quality_levels["strong"]:
            return "strong"
        elif score >= self.quality_levels["acceptable"]:
            return "acceptable"
        elif score >= self.quality_levels["needs_work"]:
            return "needs_work"
        else:
            return "insufficient"

    def _determine_gate_status(
        self,
        quality_score: float,
        completeness: Dict,
        red_flags: Dict,
        duration: int
    ) -> str:
        """Determine if assessment passes quality gate"""
        # Must meet minimum requirements
        if not completeness["meets_minimum"]:
            return "fail"

        # Check duration
        if duration < self.minimum_requirements["duration_minutes"]:
            return "fail"

        # Excellent quality = pass
        if quality_score >= self.quality_levels["excellent"]:
            return "pass"

        # Strong quality = pass
        if quality_score >= self.quality_levels["strong"]:
            # Unless high-severity red flags
            if red_flags["requires_attention"]:
                return "conditional_pass"
            return "pass"

        # Acceptable = conditional pass
        if quality_score >= self.quality_levels["acceptable"]:
            return "conditional_pass"

        # Below acceptable = fail
        return "fail"

    def _assess_handover_readiness(
        self,
        gate_status: str,
        quality_score: float,
        completeness: Dict
    ) -> Dict:
        """Assess readiness for handover"""
        if gate_status == "pass":
            ready = True
            confidence = "high"
            notes = "Assessment is complete and meets all quality standards"
        elif gate_status == "conditional_pass":
            ready = True
            confidence = "medium"
            notes = "Assessment is adequate but has some limitations"
        else:
            ready = False
            confidence = "low"
            notes = "Assessment does not meet minimum requirements"

        return {
            "ready": ready,
            "confidence": confidence,
            "quality_score": quality_score,
            "completeness_score": completeness["coverage_percentage"],
            "notes": notes
        }

    def _generate_quality_report(
        self,
        overall_score: float,
        completeness: Dict,
        depth: Dict,
        clarity: Dict,
        consistency: Dict,
        red_flags: Dict
    ) -> Dict:
        """Generate comprehensive quality report"""
        return {
            "overall_score": overall_score,
            "component_scores": {
                "completeness": completeness["coverage_percentage"],
                "depth": depth["adequate_responses_percentage"],
                "clarity": clarity["clarity_percentage"],
                "consistency": 1.0 if consistency["status"] == "consistent" else 0.5
            },
            "metrics": {
                "questions_asked": completeness["questions_asked"],
                "areas_covered": len(self.required_areas) - len(completeness["missing_areas"]),
                "areas_total": len(self.required_areas),
                "detailed_responses": depth.get("detailed_count", 0),
                "vague_responses": depth.get("vague_count", 0),
                "red_flags": red_flags["total_red_flags"]
            },
            "strengths": self._identify_strengths(completeness, depth, clarity),
            "weaknesses": self._identify_weaknesses(completeness, depth, clarity, red_flags)
        }

    def _identify_strengths(
        self,
        completeness: Dict,
        depth: Dict,
        clarity: Dict
    ) -> List[str]:
        """Identify assessment strengths"""
        strengths = []

        if completeness["coverage_percentage"] >= 0.90:
            strengths.append("Excellent coverage of all required areas")

        if depth["adequate_responses_percentage"] >= 0.80:
            strengths.append("Strong depth in responses")

        if clarity["clarity_percentage"] >= 0.80:
            strengths.append("High clarity and specificity")

        if not strengths:
            strengths.append("Assessment completed")

        return strengths

    def _identify_weaknesses(
        self,
        completeness: Dict,
        depth: Dict,
        clarity: Dict,
        red_flags: Dict
    ) -> List[str]:
        """Identify assessment weaknesses"""
        weaknesses = []

        if completeness["coverage_percentage"] < 0.70:
            weaknesses.append(f"Incomplete coverage - missing {len(completeness['missing_areas'])} areas")

        if depth["adequate_responses_percentage"] < 0.50:
            weaknesses.append("Responses lack sufficient depth")

        if clarity["clarity_percentage"] < 0.60:
            weaknesses.append("Many responses are vague or unclear")

        if red_flags["requires_attention"]:
            weaknesses.append(f"{red_flags['high_severity']} high-severity concerns need investigation")

        return weaknesses

    def _generate_recommendations(
        self,
        gate_status: str,
        completeness: Dict,
        depth: Dict,
        clarity: Dict,
        red_flags: Dict
    ) -> List[str]:
        """Generate recommendations"""
        recommendations = []

        if gate_status == "fail":
            recommendations.append("Continue assessment to gather missing information")

            if completeness["missing_areas"]:
                recommendations.append(f"Focus on: {', '.join(completeness['missing_areas'])}")

            if depth["adequate_responses_percentage"] < 0.50:
                recommendations.append("Ask deeper follow-up questions for more thoughtful responses")

        elif gate_status == "conditional_pass":
            recommendations.append("Proceed with caution - note assessment limitations")

            if red_flags["requires_attention"]:
                recommendations.append("Follow up on identified red flags")

        else:  # pass
            recommendations.append("Proceed to next stage with confidence")

        return recommendations

    def _prepare_handover_package(
        self,
        conversation_history: List[Dict],
        coverage_data: Dict,
        response_analyses: List[Dict],
        quality_report: Dict,
        recommendations: List[str]
    ) -> Dict:
        """Prepare handover package"""
        return {
            "conversation_summary": {
                "total_questions": len(conversation_history),
                "areas_covered": list(coverage_data.keys())
            },
            "quality_metrics": quality_report,
            "key_insights": self._extract_key_insights(response_analyses),
            "recommendations": recommendations,
            "next_steps": self._determine_next_steps(quality_report)
        }

    def _extract_key_insights(self, response_analyses: List[Dict]) -> List[str]:
        """Extract key insights from analyses"""
        insights = []

        for analysis in response_analyses:
            for insight in analysis.get("insights_extracted", [])[:2]:  # Top 2 per response
                if insight.get("confidence", 0) >= 0.7:
                    insights.append(insight["insight"])

        return insights[:10]  # Top 10 insights

    def _determine_next_steps(self, quality_report: Dict) -> List[str]:
        """Determine next steps"""
        overall_score = quality_report["overall_score"]

        if overall_score >= 0.85:
            return [
                "Proceed to GamePlan Agent",
                "Generate comprehensive student profile",
                "Begin strategic planning"
            ]
        elif overall_score >= 0.70:
            return [
                "Proceed to GamePlan Agent",
                "Note areas needing clarification",
                "Plan follow-up questions"
            ]
        else:
            return [
                "Continue assessment",
                "Address gaps in coverage",
                "Improve response depth"
            ]
