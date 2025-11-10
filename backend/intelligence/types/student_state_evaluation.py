"""TYPE-002: Student State Evaluation

Continuously evaluates student's current state vs. GamePlan expectations.

Monitors 6 key dimensions:
1. Academic Performance (GPA, test scores, course rigor)
2. Extracurricular Engagement (time commitment, leadership, impact)
3. Award/Competition Progress (applications, wins, rankings)
4. Application Progress (essays, supplements, deadlines)
5. Summer Program Status (applications, acceptances, attendance)
6. Scholarship Status (applications, awards, total funding)

Detects deviations requiring re-planning:
- Major setbacks (GPA drop, rejection from program, missed deadline)
- Unexpected opportunities (major award won, unique opportunity)
- Significant improvement (GPA jump, test score breakthrough)
- Priority shifts (new passion discovered, EC change)
- Timeline compression (accelerated or delayed graduation)

Generates state reports with deviation scores and re-planning triggers.
"""

from typing import Dict, Any, List, Tuple
from backend.intelligence.types.base import BaseIntelligenceType
import time
from backend.utils.logger import intelligence_logger
from datetime import datetime

class StudentStateEvaluation(BaseIntelligenceType):
    """TYPE-002: Student State Evaluation"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-002",
            name="Student State Evaluation",
            description="Monitors current state vs. plan expectations and detects deviations"
        )

        # Dimension weights for overall state score
        self.dimension_weights = {
            "academic": 0.30,           # 30% - Most important
            "extracurriculars": 0.25,   # 25% - Very important
            "awards": 0.15,             # 15% - Important for top schools
            "applications": 0.15,       # 15% - Critical in senior year
            "programs": 0.10,           # 10% - Valuable but not essential
            "scholarships": 0.05        # 5% - Important for funding
        }

        # Deviation thresholds (when to trigger re-planning)
        self.deviation_thresholds = {
            "critical": 0.30,    # ≥30% deviation = immediate re-plan
            "high": 0.20,        # ≥20% deviation = urgent attention
            "medium": 0.10,      # ≥10% deviation = monitor closely
            "low": 0.05          # ≥5% deviation = minor adjustment
        }

        # Expected ranges for key metrics by grade
        self.expected_ranges = {
            9: {  # Freshman
                "gpa": (3.5, 4.0),
                "ec_hours_weekly": (5, 10),
                "activities_count": (2, 4)
            },
            10: {  # Sophomore
                "gpa": (3.6, 4.0),
                "ec_hours_weekly": (8, 15),
                "activities_count": (3, 5),
                "leadership_roles": (0, 1)
            },
            11: {  # Junior
                "gpa": (3.7, 4.0),
                "ec_hours_weekly": (10, 20),
                "activities_count": (3, 5),
                "leadership_roles": (1, 2),
                "test_score_sat": (1300, 1600),
                "summer_program_apps": (5, 10)
            },
            12: {  # Senior
                "gpa": (3.7, 4.0),
                "ec_hours_weekly": (8, 15),
                "activities_count": (3, 5),
                "leadership_roles": (1, 3),
                "test_score_sat": (1350, 1600),
                "college_apps": (8, 20),
                "essays_completed": (5, 15)
            }
        }

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate student's current state vs. expectations

        Input:
            - current_state: Dict - Student's actual current state
                {
                    academic: {gpa, test_scores, course_load},
                    extracurriculars: {activities, hours_weekly, leadership_roles},
                    awards: {applications_submitted, wins, rankings},
                    applications: {apps_submitted, essays_completed, deadlines_met},
                    programs: {apps_submitted, acceptances, attendance},
                    scholarships: {apps_submitted, awards_won, total_funding}
                }
            - expected_state: Dict - What should be happening by now (from GamePlan)
            - gameplan: Dict - The current GamePlan (from TYPE-001)
            - student_id: str

        Output:
            - triggered: bool
            - data: {
                overall_state_score: float (0.0-1.0),
                dimension_scores: {
                    academic: {score, status, deviation, notes},
                    extracurriculars: {...},
                    awards: {...},
                    applications: {...},
                    programs: {...},
                    scholarships: {...}
                },
                deviations: List[Dict] - Significant deviations detected,
                re_planning_required: bool,
                re_planning_urgency: str (low/medium/high/critical),
                state_summary: str,
                recommendations: List[str]
            }
        """
        start_time = time.time()

        current_state = input_data.get("current_state", {})
        expected_state = input_data.get("expected_state", {})
        gameplan = input_data.get("gameplan", {})
        student_id = input_data.get("student_id", "unknown")

        # Extract grade and timeline
        current_grade = current_state.get("grade", 11)
        current_week = gameplan.get("timeline", {}).get("weeks_elapsed", 1)

        # Evaluate each dimension
        academic_eval = self._evaluate_academic_state(
            current_state.get("academic", {}),
            expected_state.get("academic", {}),
            current_grade
        )

        ec_eval = self._evaluate_ec_state(
            current_state.get("extracurriculars", {}),
            expected_state.get("extracurriculars", {}),
            current_grade
        )

        awards_eval = self._evaluate_awards_state(
            current_state.get("awards", {}),
            expected_state.get("awards", {}),
            current_grade
        )

        apps_eval = self._evaluate_applications_state(
            current_state.get("applications", {}),
            expected_state.get("applications", {}),
            current_grade
        )

        programs_eval = self._evaluate_programs_state(
            current_state.get("programs", {}),
            expected_state.get("programs", {}),
            current_grade
        )

        scholarships_eval = self._evaluate_scholarships_state(
            current_state.get("scholarships", {}),
            expected_state.get("scholarships", {}),
            current_grade
        )

        # Calculate overall state score
        overall_score = self._calculate_overall_score({
            "academic": academic_eval,
            "extracurriculars": ec_eval,
            "awards": awards_eval,
            "applications": apps_eval,
            "programs": programs_eval,
            "scholarships": scholarships_eval
        })

        # Detect significant deviations
        deviations = self._detect_deviations({
            "academic": academic_eval,
            "extracurriculars": ec_eval,
            "awards": awards_eval,
            "applications": apps_eval,
            "programs": programs_eval,
            "scholarships": scholarships_eval
        })

        # Determine if re-planning needed
        re_planning_required, urgency = self._assess_re_planning_need(
            deviations,
            overall_score
        )

        # Generate state summary
        state_summary = self._generate_state_summary(
            overall_score,
            deviations,
            current_grade
        )

        # Generate recommendations
        recommendations = self._generate_recommendations(
            deviations,
            current_grade,
            current_week
        )

        result = {
            "triggered": True,
            "data": {
                "overall_state_score": round(overall_score, 2),
                "dimension_scores": {
                    "academic": academic_eval,
                    "extracurriculars": ec_eval,
                    "awards": awards_eval,
                    "applications": apps_eval,
                    "programs": programs_eval,
                    "scholarships": scholarships_eval
                },
                "deviations": deviations,
                "re_planning_required": re_planning_required,
                "re_planning_urgency": urgency,
                "state_summary": state_summary,
                "recommendations": recommendations,
                "evaluation_week": current_week,
                "execution_time": time.time() - start_time
            }
        }

        # Log evaluation
        intelligence_logger.log_intelligence_execution(
            type_code=self.type_code,
            input_data={
                "grade": current_grade,
                "week": current_week,
                "overall_score": overall_score
            },
            output_data=result["data"],
            execution_time=time.time() - start_time,
            student_id=student_id
        )

        return result

    def _evaluate_academic_state(
        self,
        current: Dict[str, Any],
        expected: Dict[str, Any],
        grade: int
    ) -> Dict[str, Any]:
        """Evaluate academic dimension"""

        # Get current metrics
        current_gpa = current.get("gpa", 0.0)
        current_test_score = current.get("test_score_sat", 0)
        current_course_rigor = current.get("ap_courses", 0)

        # Get expected ranges
        expected_ranges = self.expected_ranges.get(grade, {})
        expected_gpa_range = expected_ranges.get("gpa", (3.5, 4.0))
        expected_test_range = expected_ranges.get("test_score_sat", (1200, 1600))

        # Calculate component scores (0.0-1.0)
        gpa_score = self._score_against_range(
            current_gpa,
            expected_gpa_range
        )

        test_score = 0.0
        if grade >= 11 and current_test_score > 0:
            test_score = self._score_against_range(
                current_test_score,
                expected_test_range
            )
        elif grade >= 11:
            test_score = 0.0  # No test score yet (deviation)
        else:
            test_score = 1.0  # Not expected yet

        rigor_score = min(1.0, current_course_rigor / 6)  # 6 APs = max

        # Overall academic score
        academic_score = (gpa_score * 0.5) + (test_score * 0.35) + (rigor_score * 0.15)

        # Calculate deviation
        expected_gpa = expected.get("gpa", expected_gpa_range[1])
        gpa_deviation = abs(current_gpa - expected_gpa) / expected_gpa if expected_gpa > 0 else 0

        # Determine status
        if academic_score >= 0.85:
            status = "excellent"
        elif academic_score >= 0.70:
            status = "on_track"
        elif academic_score >= 0.50:
            status = "needs_attention"
        else:
            status = "critical"

        return {
            "score": round(academic_score, 2),
            "status": status,
            "deviation": round(gpa_deviation, 2),
            "components": {
                "gpa": {
                    "current": current_gpa,
                    "expected": expected_gpa,
                    "score": round(gpa_score, 2)
                },
                "test_score": {
                    "current": current_test_score,
                    "expected": expected_test_range[1],
                    "score": round(test_score, 2)
                },
                "rigor": {
                    "current": current_course_rigor,
                    "score": round(rigor_score, 2)
                }
            },
            "notes": self._generate_academic_notes(
                current_gpa,
                current_test_score,
                status,
                grade
            )
        }

    def _evaluate_ec_state(
        self,
        current: Dict[str, Any],
        expected: Dict[str, Any],
        grade: int
    ) -> Dict[str, Any]:
        """Evaluate extracurricular dimension"""

        current_activities = current.get("activities_count", 0)
        current_hours = current.get("hours_weekly", 0)
        current_leadership = current.get("leadership_roles", 0)
        current_impact = current.get("impact_score", 0.5)  # 0.0-1.0

        # Get expected ranges
        expected_ranges = self.expected_ranges.get(grade, {})
        expected_activities_range = expected_ranges.get("activities_count", (2, 5))
        expected_hours_range = expected_ranges.get("ec_hours_weekly", (5, 15))
        expected_leadership_range = expected_ranges.get("leadership_roles", (0, 2))

        # Calculate scores
        activities_score = self._score_against_range(
            current_activities,
            expected_activities_range
        )

        hours_score = self._score_against_range(
            current_hours,
            expected_hours_range
        )

        leadership_score = self._score_against_range(
            current_leadership,
            expected_leadership_range
        )

        # Overall EC score
        ec_score = (
            activities_score * 0.25 +
            hours_score * 0.25 +
            leadership_score * 0.30 +
            current_impact * 0.20
        )

        # Calculate deviation
        expected_hours = expected.get("hours_weekly", expected_hours_range[1])
        hours_deviation = abs(current_hours - expected_hours) / expected_hours if expected_hours > 0 else 0

        # Status
        if ec_score >= 0.80:
            status = "excellent"
        elif ec_score >= 0.65:
            status = "on_track"
        elif ec_score >= 0.45:
            status = "needs_attention"
        else:
            status = "critical"

        return {
            "score": round(ec_score, 2),
            "status": status,
            "deviation": round(hours_deviation, 2),
            "components": {
                "activities": {
                    "current": current_activities,
                    "expected": expected_activities_range[1],
                    "score": round(activities_score, 2)
                },
                "hours": {
                    "current": current_hours,
                    "expected": expected_hours,
                    "score": round(hours_score, 2)
                },
                "leadership": {
                    "current": current_leadership,
                    "expected": expected_leadership_range[1],
                    "score": round(leadership_score, 2)
                }
            },
            "notes": f"{'Strong' if status == 'excellent' else 'Adequate' if status == 'on_track' else 'Weak'} EC profile"
        }

    def _evaluate_awards_state(
        self,
        current: Dict[str, Any],
        expected: Dict[str, Any],
        grade: int
    ) -> Dict[str, Any]:
        """Evaluate awards/competitions dimension"""

        apps_submitted = current.get("applications_submitted", 0)
        wins = current.get("wins", 0)
        rankings = current.get("rankings", [])  # List of placements

        expected_apps = expected.get("applications_submitted", 3 if grade >= 10 else 0)
        expected_wins = expected.get("wins", 1 if grade >= 11 else 0)

        # Score based on activity
        apps_score = min(1.0, apps_submitted / max(expected_apps, 1))
        wins_score = min(1.0, wins / max(expected_wins, 1)) if expected_wins > 0 else 0.5

        # Bonus for high rankings
        ranking_bonus = len([r for r in rankings if r <= 3]) * 0.1  # Top 3 placements

        awards_score = min(1.0, (apps_score * 0.4) + (wins_score * 0.6) + ranking_bonus)

        deviation = abs(apps_submitted - expected_apps) / max(expected_apps, 1)

        if awards_score >= 0.75:
            status = "excellent"
        elif awards_score >= 0.50:
            status = "on_track"
        elif awards_score >= 0.25:
            status = "needs_attention"
        else:
            status = "critical"

        return {
            "score": round(awards_score, 2),
            "status": status,
            "deviation": round(deviation, 2),
            "components": {
                "applications": {
                    "current": apps_submitted,
                    "expected": expected_apps
                },
                "wins": {
                    "current": wins,
                    "expected": expected_wins
                }
            },
            "notes": f"{wins} award(s) won, {apps_submitted} competition(s) entered"
        }

    def _evaluate_applications_state(
        self,
        current: Dict[str, Any],
        expected: Dict[str, Any],
        grade: int
    ) -> Dict[str, Any]:
        """Evaluate college application progress (seniors only)"""

        if grade < 12:
            return {
                "score": 1.0,
                "status": "not_applicable",
                "deviation": 0.0,
                "notes": "Not in application season yet"
            }

        apps_submitted = current.get("apps_submitted", 0)
        essays_completed = current.get("essays_completed", 0)
        deadlines_met = current.get("deadlines_met", 0)
        deadlines_total = current.get("deadlines_total", 1)

        expected_apps = expected.get("apps_submitted", 12)
        expected_essays = expected.get("essays_completed", 8)

        apps_score = min(1.0, apps_submitted / expected_apps)
        essays_score = min(1.0, essays_completed / expected_essays)
        deadline_score = deadlines_met / deadlines_total if deadlines_total > 0 else 0

        apps_state_score = (apps_score * 0.40) + (essays_score * 0.35) + (deadline_score * 0.25)

        deviation = abs(apps_submitted - expected_apps) / expected_apps

        if apps_state_score >= 0.85:
            status = "excellent"
        elif apps_state_score >= 0.70:
            status = "on_track"
        elif apps_state_score >= 0.50:
            status = "needs_attention"
        else:
            status = "critical"

        return {
            "score": round(apps_state_score, 2),
            "status": status,
            "deviation": round(deviation, 2),
            "components": {
                "apps": {
                    "current": apps_submitted,
                    "expected": expected_apps
                },
                "essays": {
                    "current": essays_completed,
                    "expected": expected_essays
                },
                "deadlines": {
                    "met": deadlines_met,
                    "total": deadlines_total,
                    "percentage": round(deadline_score * 100, 1)
                }
            },
            "notes": f"{apps_submitted}/{expected_apps} apps submitted, {essays_completed}/{expected_essays} essays done"
        }

    def _evaluate_programs_state(
        self,
        current: Dict[str, Any],
        expected: Dict[str, Any],
        grade: int
    ) -> Dict[str, Any]:
        """Evaluate summer program status"""

        if grade >= 12:
            return {
                "score": 1.0,
                "status": "not_applicable",
                "deviation": 0.0,
                "notes": "Past summer program season"
            }

        apps_submitted = current.get("apps_submitted", 0)
        acceptances = current.get("acceptances", 0)
        attending = current.get("attending", False)

        expected_apps = expected.get("apps_submitted", 5 if grade >= 10 else 0)

        apps_score = min(1.0, apps_submitted / max(expected_apps, 1))
        acceptance_score = min(1.0, acceptances / 2)  # 2 acceptances = good
        attending_score = 1.0 if attending else 0.5

        programs_score = (apps_score * 0.4) + (acceptance_score * 0.4) + (attending_score * 0.2)

        deviation = abs(apps_submitted - expected_apps) / max(expected_apps, 1)

        if programs_score >= 0.75:
            status = "excellent"
        elif programs_score >= 0.50:
            status = "on_track"
        else:
            status = "needs_attention"

        return {
            "score": round(programs_score, 2),
            "status": status,
            "deviation": round(deviation, 2),
            "components": {
                "applications": apps_submitted,
                "acceptances": acceptances,
                "attending": attending
            },
            "notes": f"{acceptances} program acceptance(s), {'attending' if attending else 'pending decision'}"
        }

    def _evaluate_scholarships_state(
        self,
        current: Dict[str, Any],
        expected: Dict[str, Any],
        grade: int
    ) -> Dict[str, Any]:
        """Evaluate scholarship application progress"""

        if grade < 11:
            return {
                "score": 1.0,
                "status": "not_applicable",
                "deviation": 0.0,
                "notes": "Not in scholarship season yet"
            }

        apps_submitted = current.get("apps_submitted", 0)
        awards_won = current.get("awards_won", 0)
        total_funding = current.get("total_funding", 0)

        expected_apps = expected.get("apps_submitted", 10 if grade == 12 else 3)

        apps_score = min(1.0, apps_submitted / expected_apps)
        awards_score = min(1.0, awards_won / 3)  # 3 scholarships = good
        funding_score = min(1.0, total_funding / 50000)  # $50k = max score

        scholarships_score = (apps_score * 0.5) + (awards_score * 0.3) + (funding_score * 0.2)

        deviation = abs(apps_submitted - expected_apps) / expected_apps

        if scholarships_score >= 0.70:
            status = "excellent"
        elif scholarships_score >= 0.45:
            status = "on_track"
        else:
            status = "needs_attention"

        return {
            "score": round(scholarships_score, 2),
            "status": status,
            "deviation": round(deviation, 2),
            "components": {
                "applications": apps_submitted,
                "awards": awards_won,
                "total_funding": total_funding
            },
            "notes": f"${total_funding:,} in scholarships won from {awards_won} award(s)"
        }

    def _score_against_range(
        self,
        value: float,
        expected_range: Tuple[float, float]
    ) -> float:
        """Score a value against expected range (0.0-1.0)"""

        min_val, max_val = expected_range

        if value >= max_val:
            return 1.0
        elif value >= min_val:
            # Linear interpolation within range
            return 0.5 + ((value - min_val) / (max_val - min_val)) * 0.5
        elif value >= min_val * 0.8:
            # Slight penalty for being below range
            return 0.3 + ((value - (min_val * 0.8)) / (min_val * 0.2)) * 0.2
        else:
            # Significant penalty for being far below
            return min(0.3, value / (min_val * 0.8))

    def _calculate_overall_score(
        self,
        dimension_evals: Dict[str, Dict]
    ) -> float:
        """Calculate weighted overall state score"""

        weighted_sum = 0.0

        for dimension, weight in self.dimension_weights.items():
            eval_data = dimension_evals.get(dimension, {})
            score = eval_data.get("score", 0.5)
            weighted_sum += score * weight

        return weighted_sum

    def _detect_deviations(
        self,
        dimension_evals: Dict[str, Dict]
    ) -> List[Dict]:
        """Detect significant deviations from expected state"""

        deviations = []

        for dimension, eval_data in dimension_evals.items():
            deviation = eval_data.get("deviation", 0.0)
            status = eval_data.get("status", "on_track")

            # Determine severity
            if deviation >= self.deviation_thresholds["critical"] or status == "critical":
                severity = "critical"
            elif deviation >= self.deviation_thresholds["high"] or status == "needs_attention":
                severity = "high"
            elif deviation >= self.deviation_thresholds["medium"]:
                severity = "medium"
            elif deviation >= self.deviation_thresholds["low"]:
                severity = "low"
            else:
                continue  # No significant deviation

            deviations.append({
                "dimension": dimension,
                "severity": severity,
                "deviation_percentage": round(deviation * 100, 1),
                "status": status,
                "notes": eval_data.get("notes", ""),
                "components": eval_data.get("components", {})
            })

        # Sort by severity
        severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        deviations.sort(key=lambda d: severity_order.get(d["severity"], 4))

        return deviations

    def _assess_re_planning_need(
        self,
        deviations: List[Dict],
        overall_score: float
    ) -> Tuple[bool, str]:
        """Determine if re-planning is needed and urgency level"""

        if not deviations:
            return False, "none"

        # Check for critical deviations
        critical_deviations = [d for d in deviations if d["severity"] == "critical"]
        if critical_deviations or overall_score < 0.50:
            return True, "critical"

        # Check for multiple high deviations
        high_deviations = [d for d in deviations if d["severity"] == "high"]
        if len(high_deviations) >= 2 or overall_score < 0.65:
            return True, "high"

        # Check for many medium deviations
        medium_deviations = [d for d in deviations if d["severity"] in ["high", "medium"]]
        if len(medium_deviations) >= 3 or overall_score < 0.75:
            return True, "medium"

        # Minor deviations - no re-planning needed
        return False, "low"

    def _generate_state_summary(
        self,
        overall_score: float,
        deviations: List[Dict],
        grade: int
    ) -> str:
        """Generate human-readable state summary"""

        if overall_score >= 0.85:
            base = "Student is exceeding expectations across all dimensions."
        elif overall_score >= 0.70:
            base = "Student is on track with the GamePlan."
        elif overall_score >= 0.50:
            base = "Student is falling behind in some areas."
        else:
            base = "Student requires immediate intervention."

        if deviations:
            critical = [d for d in deviations if d["severity"] == "critical"]
            high = [d for d in deviations if d["severity"] == "high"]

            if critical:
                dims = ", ".join([d["dimension"] for d in critical])
                base += f" CRITICAL issues in: {dims}."
            elif high:
                dims = ", ".join([d["dimension"] for d in high])
                base += f" Needs attention in: {dims}."

        return base

    def _generate_recommendations(
        self,
        deviations: List[Dict],
        grade: int,
        week: int
    ) -> List[str]:
        """Generate actionable recommendations"""

        recommendations = []

        # Priority: address critical deviations first
        for deviation in deviations[:3]:  # Top 3 deviations
            dimension = deviation["dimension"]
            severity = deviation["severity"]

            if dimension == "academic" and severity in ["critical", "high"]:
                recommendations.append("Schedule emergency academic intervention: tutoring, study group, or counselor meeting")
            elif dimension == "extracurriculars" and severity in ["critical", "high"]:
                recommendations.append("Increase EC commitment by 5+ hours/week or pursue leadership opportunity")
            elif dimension == "awards" and severity in ["critical", "high"]:
                recommendations.append("Apply to 3-5 competitions in next 2 weeks")
            elif dimension == "applications" and severity in ["critical", "high"]:
                recommendations.append("Dedicate 10+ hours/week to application work, consider essay coach")
            elif dimension == "programs" and severity == "high":
                recommendations.append("Submit 5+ summer program applications this month")
            elif dimension == "scholarships" and severity == "high":
                recommendations.append("Apply to 5+ scholarships immediately")

        # Standard recommendations
        if grade == 12 and week > 8:
            recommendations.append("Focus on completing applications by deadlines")
        elif grade == 11:
            recommendations.append("Prioritize test prep and leadership development")

        return recommendations[:5]  # Max 5 recommendations

    def _generate_academic_notes(
        self,
        gpa: float,
        test_score: int,
        status: str,
        grade: int
    ) -> str:
        """Generate academic-specific notes"""

        notes = []

        if gpa >= 3.9:
            notes.append("Excellent GPA")
        elif gpa >= 3.7:
            notes.append("Strong GPA")
        elif gpa >= 3.5:
            notes.append("Adequate GPA")
        else:
            notes.append("GPA needs improvement")

        if test_score >= 1500:
            notes.append("outstanding test score")
        elif test_score >= 1400:
            notes.append("strong test score")
        elif test_score >= 1300:
            notes.append("solid test score")
        elif test_score > 0:
            notes.append("test score needs improvement")
        elif grade >= 11:
            notes.append("no test score yet")

        return ", ".join(notes)
