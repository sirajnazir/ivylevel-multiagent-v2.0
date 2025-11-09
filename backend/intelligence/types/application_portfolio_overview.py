"""TYPE-045: Application Portfolio Overview

Provides comprehensive overview of entire application portfolio.
"""

import logging
from typing import Dict, Any, List
from backend.intelligence.types.base import BaseIntelligenceType
from datetime import datetime

intelligence_logger = logging.getLogger('intelligence')


class ApplicationPortfolioOverview(BaseIntelligenceType):
    """Application Portfolio Overview Intelligence"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-045",
            name="Application Portfolio Overview",
            description="Provides comprehensive application portfolio overview"
        )

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute application portfolio overview

        Args:
            context: {
                "applications": List[Dict],
                "student_profile": Dict,
                "current_date": str,
                "student_id": str
            }

        Returns:
            {
                "triggered": bool,
                "data": {
                    "portfolio_summary": Dict,
                    "school_distribution": Dict,
                    "application_progress": Dict,
                    "timeline_health": Dict,
                    "quality_assessment": Dict,
                    "strategic_balance": Dict,
                    "recommendations": List[Dict]
                }
            }
        """
        try:
            applications = context.get("applications", [])
            student_profile = context.get("student_profile", {})
            current_date_str = context.get("current_date", datetime.now().strftime("%Y-%m-%d"))

            try:
                current_date = datetime.strptime(current_date_str, "%Y-%m-%d")
            except:
                current_date = datetime.now()

            # Create portfolio summary
            portfolio_summary = self._create_portfolio_summary(applications, current_date)

            # Analyze school distribution
            school_distribution = self._analyze_school_distribution(applications, student_profile)

            # Track application progress
            application_progress = self._track_application_progress(applications)

            # Assess timeline health
            timeline_health = self._assess_timeline_health(applications, current_date)

            # Assess quality
            quality_assessment = self._assess_quality(applications)

            # Evaluate strategic balance
            strategic_balance = self._evaluate_strategic_balance(applications, student_profile)

            # Generate recommendations
            recommendations = self._generate_recommendations(
                applications, school_distribution, timeline_health, strategic_balance
            )

            result = {
                "triggered": True,
                "data": {
                    "portfolio_summary": portfolio_summary,
                    "school_distribution": school_distribution,
                    "application_progress": application_progress,
                    "timeline_health": timeline_health,
                    "quality_assessment": quality_assessment,
                    "strategic_balance": strategic_balance,
                    "recommendations": recommendations
                }
            }

            intelligence_logger.info(
                f"TYPE-045 Application Portfolio Overview completed: {len(applications)} applications"
            )

            return result

        except Exception as e:
            intelligence_logger.error(f"TYPE-045 execution failed: {str(e)}")
            return {"triggered": False, "data": {}, "error": str(e)}

    def _create_portfolio_summary(self, applications: List[Dict], current_date: datetime) -> Dict:
        """Create portfolio summary"""
        total_apps = len(applications)

        # Application types breakdown
        by_type = {}
        for app in applications:
            app_type = app.get("application_type", "RD")
            by_type[app_type] = by_type.get(app_type, 0) + 1

        # Submission status
        by_status = {}
        for app in applications:
            status = app.get("submission_status", "not_started")
            by_status[status] = by_status.get(status, 0) + 1

        # Decisions
        decisions = {
            "accepted": 0,
            "waitlisted": 0,
            "deferred": 0,
            "denied": 0,
            "pending": 0
        }

        for app in applications:
            decision = app.get("decision", "")
            if decision:
                decisions[decision] = decisions.get(decision, 0) + 1
            else:
                if app.get("submission_status") in ["submitted", "complete", "under_review"]:
                    decisions["pending"] += 1

        # Calculate rates
        submitted_count = sum(
            by_status.get(s, 0) for s in ["submitted", "complete", "under_review", "decision_received"]
        )
        completion_rate = (submitted_count / total_apps * 100) if total_apps > 0 else 0

        total_decisions = sum(decisions[k] for k in ["accepted", "waitlisted", "deferred", "denied"])
        decision_rate = (total_decisions / submitted_count * 100) if submitted_count > 0 else 0

        acceptance_rate = (decisions["accepted"] / total_decisions * 100) if total_decisions > 0 else 0

        return {
            "total_applications": total_apps,
            "by_application_type": by_type,
            "by_submission_status": by_status,
            "completion_rate": completion_rate,
            "decisions": decisions,
            "decision_rate": decision_rate,
            "acceptance_rate": acceptance_rate,
            "portfolio_health": self._calculate_portfolio_health(completion_rate, acceptance_rate)
        }

    def _calculate_portfolio_health(self, completion_rate: float, acceptance_rate: float) -> str:
        """Calculate overall portfolio health"""
        if completion_rate >= 80 and acceptance_rate >= 40:
            return "excellent"
        elif completion_rate >= 60 or acceptance_rate >= 30:
            return "good"
        elif completion_rate >= 40 or acceptance_rate >= 20:
            return "fair"
        else:
            return "needs_attention"

    def _analyze_school_distribution(self, applications: List[Dict], student_profile: Dict) -> Dict:
        """Analyze school distribution by selectivity"""
        distribution = {
            "safety": 0,
            "target": 0,
            "reach": 0,
            "dream": 0
        }

        schools_by_category = {
            "safety": [],
            "target": [],
            "reach": [],
            "dream": []
        }

        for app in applications:
            category = app.get("school_category", "target")
            distribution[category] = distribution.get(category, 0) + 1
            schools_by_category[category].append(app.get("school_name", ""))

        total = sum(distribution.values())

        percentages = {
            cat: (count / total * 100) if total > 0 else 0
            for cat, count in distribution.items()
        }

        balance_quality = self._assess_distribution_balance(percentages)

        return {
            "distribution_counts": distribution,
            "distribution_percentages": percentages,
            "schools_by_category": schools_by_category,
            "total_schools": total,
            "balance_quality": balance_quality,
            "recommended_distribution": {
                "safety": "20-30%",
                "target": "40-50%",
                "reach": "20-30%",
                "dream": "5-10%"
            }
        }

    def _assess_distribution_balance(self, percentages: Dict) -> str:
        """Assess quality of school distribution balance"""
        safety_pct = percentages.get("safety", 0)
        target_pct = percentages.get("target", 0)
        reach_pct = percentages.get("reach", 0)
        dream_pct = percentages.get("dream", 0)

        # Ideal ranges
        ideal_conditions = [
            20 <= safety_pct <= 30,
            40 <= target_pct <= 50,
            20 <= reach_pct <= 30,
            5 <= dream_pct <= 10
        ]

        conditions_met = sum(ideal_conditions)

        if conditions_met >= 3:
            return "well_balanced"
        elif conditions_met >= 2:
            return "moderately_balanced"
        else:
            return "needs_rebalancing"

    def _track_application_progress(self, applications: List[Dict]) -> Dict:
        """Track overall application progress"""
        total = len(applications)

        progress_by_school = []

        for app in applications:
            # Calculate individual application progress
            components = {
                "application_form": app.get("application_form_status") == "complete",
                "essays": app.get("essays_status") == "complete",
                "test_scores": app.get("test_scores_status") == "complete",
                "recommendations": app.get("recommendations_status") == "complete",
                "transcripts": app.get("transcripts_status") == "complete"
            }

            if app.get("requires_financial_aid", False):
                components["financial_aid"] = app.get("financial_aid_status") == "complete"

            completed = sum(1 for c in components.values() if c)
            total_components = len(components)

            progress_pct = (completed / total_components * 100) if total_components > 0 else 0

            progress_by_school.append({
                "school_name": app.get("school_name", ""),
                "progress_percentage": progress_pct,
                "completed_components": completed,
                "total_components": total_components,
                "submission_status": app.get("submission_status", "not_started")
            })

        # Overall progress
        avg_progress = sum(s["progress_percentage"] for s in progress_by_school) / total if total > 0 else 0

        return {
            "average_progress": avg_progress,
            "progress_by_school": progress_by_school,
            "schools_completed": sum(1 for s in progress_by_school if s["progress_percentage"] == 100),
            "schools_in_progress": sum(1 for s in progress_by_school if 0 < s["progress_percentage"] < 100),
            "schools_not_started": sum(1 for s in progress_by_school if s["progress_percentage"] == 0)
        }

    def _assess_timeline_health(self, applications: List[Dict], current_date: datetime) -> Dict:
        """Assess timeline health across portfolio"""
        timeline_status = {
            "on_track": 0,
            "tight": 0,
            "at_risk": 0,
            "overdue": 0
        }

        upcoming_deadlines = []

        for app in applications:
            deadline_str = app.get("deadline", "")
            if not deadline_str:
                continue

            try:
                deadline = datetime.strptime(deadline_str, "%Y-%m-%d")
                days_until = (deadline - current_date).days

                status = app.get("submission_status", "not_started")

                if status in ["submitted", "complete", "under_review"]:
                    timeline_status["on_track"] += 1
                elif days_until < 0:
                    timeline_status["overdue"] += 1
                elif days_until <= 7:
                    timeline_status["at_risk"] += 1
                elif days_until <= 14:
                    timeline_status["tight"] += 1
                else:
                    timeline_status["on_track"] += 1

                if days_until >= 0 and status not in ["submitted", "complete", "under_review"]:
                    upcoming_deadlines.append({
                        "school_name": app.get("school_name", ""),
                        "deadline": deadline_str,
                        "days_until": days_until,
                        "status": status
                    })

            except:
                pass

        # Sort upcoming deadlines
        upcoming_deadlines.sort(key=lambda x: x["days_until"])

        overall_health = self._calculate_timeline_health(timeline_status)

        return {
            "timeline_status": timeline_status,
            "overall_health": overall_health,
            "upcoming_deadlines": upcoming_deadlines[:5],  # Next 5 deadlines
            "critical_attention_needed": timeline_status["at_risk"] + timeline_status["overdue"]
        }

    def _calculate_timeline_health(self, timeline_status: Dict) -> str:
        """Calculate overall timeline health"""
        total = sum(timeline_status.values())
        if total == 0:
            return "unknown"

        at_risk_ratio = (timeline_status["at_risk"] + timeline_status["overdue"]) / total

        if at_risk_ratio == 0:
            return "excellent"
        elif at_risk_ratio < 0.2:
            return "good"
        elif at_risk_ratio < 0.4:
            return "fair"
        else:
            return "critical"

    def _assess_quality(self, applications: List[Dict]) -> Dict:
        """Assess quality across portfolio"""
        essay_quality_scores = []
        application_quality_scores = []

        for app in applications:
            if "essay_quality_score" in app:
                essay_quality_scores.append(app["essay_quality_score"])

            if "application_quality_score" in app:
                application_quality_scores.append(app["application_quality_score"])

        avg_essay_quality = (sum(essay_quality_scores) / len(essay_quality_scores)) if essay_quality_scores else 0
        avg_app_quality = (sum(application_quality_scores) / len(application_quality_scores)) if application_quality_scores else 0

        return {
            "average_essay_quality": avg_essay_quality,
            "average_application_quality": avg_app_quality,
            "essays_rated": len(essay_quality_scores),
            "applications_rated": len(application_quality_scores),
            "quality_level": self._determine_quality_level(avg_essay_quality, avg_app_quality)
        }

    def _determine_quality_level(self, essay_quality: float, app_quality: float) -> str:
        """Determine overall quality level"""
        avg_quality = (essay_quality + app_quality) / 2 if (essay_quality or app_quality) else 0

        if avg_quality >= 8:
            return "exceptional"
        elif avg_quality >= 7:
            return "strong"
        elif avg_quality >= 6:
            return "solid"
        elif avg_quality >= 5:
            return "adequate"
        else:
            return "needs_improvement"

    def _evaluate_strategic_balance(self, applications: List[Dict], student_profile: Dict) -> Dict:
        """Evaluate strategic balance of portfolio"""
        # Geographic diversity
        states = set(app.get("state", "") for app in applications if app.get("state"))
        regions = set(app.get("region", "") for app in applications if app.get("region"))

        # School size diversity
        school_sizes = {}
        for app in applications:
            size = app.get("school_size", "medium")
            school_sizes[size] = school_sizes.get(size, 0) + 1

        # Major diversity
        majors = set(app.get("intended_major", "") for app in applications if app.get("intended_major"))

        # Application type diversity
        app_types = {}
        for app in applications:
            app_type = app.get("application_type", "RD")
            app_types[app_type] = app_types.get(app_type, 0) + 1

        balance_score = self._calculate_balance_score(
            len(states), len(regions), len(school_sizes), len(majors), len(app_types)
        )

        return {
            "geographic_diversity": {
                "states": len(states),
                "regions": len(regions)
            },
            "school_size_distribution": school_sizes,
            "major_diversity": len(majors),
            "application_type_distribution": app_types,
            "balance_score": balance_score,
            "balance_quality": self._assess_balance_quality(balance_score)
        }

    def _calculate_balance_score(self, states: int, regions: int, sizes: int, majors: int, types: int) -> float:
        """Calculate balance score"""
        # Each dimension contributes to balance
        score = 0.0

        # Geographic (0-30 points)
        score += min(30, states * 3 + regions * 2)

        # School size (0-20 points)
        score += min(20, sizes * 7)

        # Major diversity (0-20 points)
        score += min(20, majors * 10)

        # Application types (0-30 points)
        score += min(30, types * 10)

        return score

    def _assess_balance_quality(self, balance_score: float) -> str:
        """Assess balance quality"""
        if balance_score >= 80:
            return "excellent_diversity"
        elif balance_score >= 60:
            return "good_diversity"
        elif balance_score >= 40:
            return "moderate_diversity"
        else:
            return "limited_diversity"

    def _generate_recommendations(self, applications: List[Dict], school_distribution: Dict,
                                  timeline_health: Dict, strategic_balance: Dict) -> List[Dict]:
        """Generate portfolio recommendations"""
        recommendations = []

        # Distribution recommendations
        balance_quality = school_distribution.get("balance_quality", "")
        if balance_quality == "needs_rebalancing":
            dist_pct = school_distribution.get("distribution_percentages", {})

            if dist_pct.get("safety", 0) < 20:
                recommendations.append({
                    "type": "add_schools",
                    "priority": "high",
                    "category": "safety",
                    "recommendation": "Add more safety schools",
                    "reason": "Portfolio lacks sufficient safety schools"
                })

            if dist_pct.get("target", 0) < 40:
                recommendations.append({
                    "type": "add_schools",
                    "priority": "medium",
                    "category": "target",
                    "recommendation": "Add more target schools",
                    "reason": "Portfolio needs more target schools for balanced strategy"
                })

        # Timeline recommendations
        critical_attention = timeline_health.get("critical_attention_needed", 0)
        if critical_attention > 0:
            recommendations.append({
                "type": "timeline",
                "priority": "critical",
                "recommendation": f"Focus on {critical_attention} applications at risk",
                "reason": "Multiple applications have imminent or passed deadlines"
            })

        # Strategic balance recommendations
        balance_quality = strategic_balance.get("balance_quality", "")
        if balance_quality == "limited_diversity":
            recommendations.append({
                "type": "diversity",
                "priority": "medium",
                "recommendation": "Increase portfolio diversity",
                "reason": "Consider schools in different regions, sizes, or majors"
            })

        # Quality recommendations
        if len(applications) < 6:
            recommendations.append({
                "type": "portfolio_size",
                "priority": "medium",
                "recommendation": "Consider applying to more schools",
                "reason": "A larger portfolio (8-12 schools) increases admission chances"
            })

        return recommendations
