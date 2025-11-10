"""TYPE-001: GamePlan Synthesis (Dynamic Timeline)

Orchestrates personalized strategic roadmap based on student's current grade and timeline.

DYNAMIC TIMELINE CALCULATION:
- Calculates weeks remaining until college application deadlines
- Adapts quarter structure based on remaining time
- Adjusts milestones to be grade-appropriate
- Supports students starting in any grade (9th-12th)

Timeline Examples:
- Freshman (Grade 9): ~156 weeks (3 years) → 12 quarters
- Sophomore (Grade 10): ~104 weeks (2 years) → 8 quarters
- Junior (Grade 11): ~52 weeks (1 year) → 4 quarters
- Senior (Grade 12): ~16 weeks (1 semester) → 2 quarters
"""

from typing import Dict, Any, List, Tuple
from backend.intelligence.types.base import BaseIntelligenceType
import time
from backend.utils.logger import intelligence_logger
from datetime import datetime, timedelta
import calendar

class GamePlanSynthesis(BaseIntelligenceType):
    """TYPE-001: GamePlan Synthesis (Dynamic Timeline)"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-001",
            name="GamePlan Synthesis",
            description="Orchestrates personalized strategic roadmap based on student timeline"
        )

        # Application deadlines (standard across most schools)
        self.deadlines = {
            "early_decision": (11, 1),   # November 1
            "early_action": (11, 1),     # November 1
            "regular_decision": (1, 1),  # January 1
            "final_deadline": (5, 1)     # May 1 (decision day)
        }

        # Milestone templates by grade (not hardcoded weeks!)
        self.milestone_templates_by_grade = {
            9: {  # Freshman milestones
                "Fall": [
                    "Establish strong academic foundation (target 3.8+ GPA)",
                    "Explore 3-5 potential extracurricular interests",
                    "Build study habits and time management systems",
                    "Research standardized testing timeline (PSAT/SAT/ACT)"
                ],
                "Winter": [
                    "Maintain/improve GPA trajectory",
                    "Commit to 2-3 core extracurriculars",
                    "Identify potential areas of academic passion",
                    "Begin building relationships with teachers"
                ],
                "Spring": [
                    "Take PSAT 8/9 for baseline score",
                    "Deepen involvement in chosen ECs",
                    "Plan meaningful summer activity (program, project, or job)",
                    "Start informal college research (types of schools)"
                ],
                "Summer": [
                    "Attend pre-college program or pursue passion project",
                    "Read widely in area of interest",
                    "Continue EC involvement (summer leagues, camps)",
                    "Reflect on freshman year and set sophomore goals"
                ]
            },
            10: {  # Sophomore milestones
                "Fall": [
                    "Target 4.0 GPA or improvement from freshman year",
                    "Take on leadership roles in 1-2 core ECs",
                    "Begin PSAT/SAT preparation (aim for PSAT 10 in spring)",
                    "Start researching college majors and programs"
                ],
                "Winter": [
                    "Maintain rigorous course load (3-5 AP/Honors classes)",
                    "Demonstrate increasing EC commitment and impact",
                    "Take PSAT 10 for National Merit qualification prep",
                    "Build relationships with potential recommenders"
                ],
                "Spring": [
                    "Take PSAT 10 and review results",
                    "Launch significant project/initiative in main EC",
                    "Research and apply to 5-10 competitive summer programs",
                    "Begin informal college visits (if possible)"
                ],
                "Summer": [
                    "Attend selective summer program or research opportunity",
                    "Work on major project relevant to intended major",
                    "Begin SAT/ACT preparation in earnest",
                    "Create preliminary college list (20-30 schools)"
                ]
            },
            11: {  # Junior milestones (CRITICAL YEAR)
                "Fall": [
                    "Take PSAT for National Merit (October)",
                    "Maintain 3.9+ GPA in rigorous course load",
                    "Demonstrate leadership in 2-3 core activities",
                    "Research 15-20 target colleges (reach/match/safety)"
                ],
                "Winter": [
                    "Take SAT/ACT for first time (December/February)",
                    "Earn/solidify leadership positions in key ECs",
                    "Apply to 5-10 selective summer programs",
                    "Begin relationship building with recommenders"
                ],
                "Spring": [
                    "Achieve target test scores or plan retake (March/May)",
                    "Launch major initiative/project in primary EC",
                    "Visit 5-10 target colleges",
                    "Finalize summer plans (programs, research, internships)"
                ],
                "Summer": [
                    "Attend highly selective summer program/internship",
                    "Begin college essay brainstorming (Common App topics)",
                    "Finalize college list (12-20 schools)",
                    "Start scholarship research"
                ]
            },
            12: {  # Senior milestones (APPLICATION SEASON)
                "Fall": [
                    "Complete Common App and supplements (Aug-Oct)",
                    "Write and refine personal statement and essays",
                    "Request recommendation letters (September)",
                    "Submit Early Decision/Action applications (Nov 1)"
                ],
                "Winter": [
                    "Submit Regular Decision applications (Jan 1)",
                    "Complete FAFSA and CSS Profile",
                    "Interview for top choice schools",
                    "Apply to 15+ scholarships"
                ],
                "Spring": [
                    "Review acceptance letters and financial aid packages",
                    "Visit admitted student days at top choices",
                    "Make matriculation decision (May 1)",
                    "Submit housing deposits and course registration"
                ],
                "Summer": [
                    "Complete college orientation",
                    "Finalize roommate selection",
                    "Purchase dorm supplies",
                    "Prepare for college transition"
                ]
            }
        }

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Synthesize dynamic GamePlan based on student's timeline

        Input:
            - handover_package: Dict - Complete assessment data
                {
                    facts: List[Dict],
                    ivy_score: float,
                    gaps: List[Dict],
                    potential: Dict,
                    current_grade: int (9, 10, 11, or 12),
                    target_tier: str,
                    start_date: str (ISO format, e.g., "2024-09-15")
                }
            - student_id: str

        Output:
            - triggered: bool
            - data: {
                timeline: {
                    total_weeks: int,
                    weeks_elapsed: int,
                    weeks_remaining: int,
                    quarters_total: int,
                    current_quarter: int,
                    start_date: str,
                    ed_deadline: str,
                    rd_deadline: str
                },
                roadmap: {
                    quarters: List[Dict],
                    current_quarter_plan: Dict,
                    next_12_weeks: Dict[int, Dict]
                },
                delegations: Dict,
                priorities: Dict,
                adjustment_triggers: List[Dict],
                execution_handoff: Dict
            }
        """
        start_time = time.time()

        handover = input_data.get("handover_package", {})
        student_id = input_data.get("student_id", "unknown")

        # Extract key data
        facts = handover.get("facts", [])
        ivy_score = handover.get("ivy_score", 0.0)
        gaps = handover.get("gaps", [])
        potential = handover.get("potential", {})
        current_grade = handover.get("current_grade", 11)
        target_tier = handover.get("target_tier", "t20")
        start_date_str = handover.get("start_date", None)

        # Calculate dynamic timeline
        timeline = self._calculate_dynamic_timeline(
            current_grade,
            start_date_str
        )

        # Generate quarter structure (adapts to remaining time)
        quarters_plan = self._generate_dynamic_quarters(
            current_grade,
            timeline,
            gaps,
            target_tier
        )

        # Get current quarter plan
        current_quarter_plan = quarters_plan[timeline["current_quarter"]]

        # Generate next 12 weeks
        next_12_weeks = self._generate_next_12_weeks(
            timeline,
            current_quarter_plan,
            gaps
        )

        # Delegate to specialists
        delegations = await self._delegate_to_specialists(
            facts,
            gaps,
            target_tier,
            current_grade,
            timeline
        )

        # Identify priorities
        priorities = self._identify_priorities(
            gaps,
            timeline["current_quarter"],
            current_quarter_plan,
            timeline
        )

        # Create adjustment triggers
        adjustment_triggers = self._create_adjustment_triggers(
            timeline,
            ivy_score,
            gaps
        )

        # Create execution handoff
        execution_handoff = self._create_execution_handoff(
            next_12_weeks,
            timeline,
            priorities
        )

        result = {
            "triggered": True,
            "data": {
                "timeline": timeline,
                "roadmap": {
                    "quarters": quarters_plan,
                    "current_quarter_plan": current_quarter_plan,
                    "next_12_weeks": next_12_weeks
                },
                "delegations": delegations,
                "priorities": priorities,
                "adjustment_triggers": adjustment_triggers,
                "execution_handoff": execution_handoff,
                "execution_time": time.time() - start_time
            }
        }

        # Log synthesis
        intelligence_logger.log_intelligence_execution(
            type_code=self.type_code,
            input_data={
                "grade": current_grade,
                "weeks_remaining": timeline["weeks_remaining"],
                "quarters_total": timeline["quarters_total"]
            },
            output_data=result["data"],
            execution_time=time.time() - start_time,
            student_id=student_id
        )

        return result

    def _calculate_dynamic_timeline(
        self,
        current_grade: int,
        start_date_str: str = None
    ) -> Dict[str, Any]:
        """Calculate personalized timeline based on grade and start date"""

        # Parse start date or use today
        if start_date_str:
            start_date = datetime.fromisoformat(start_date_str)
        else:
            start_date = datetime.now()

        # Calculate senior year dates
        # Assume student graduates in the spring of their senior year
        # If they're grade 9, they graduate in 3 years
        # If they're grade 10, they graduate in 2 years
        # If they're grade 11, they graduate in 1 year
        # If they're grade 12, they graduate this year

        years_until_senior = 12 - current_grade

        # Senior year starts in September
        senior_year_start = datetime(
            start_date.year + years_until_senior,
            9,
            1
        )

        # Early Decision deadline: November 1 of senior year
        ed_deadline = datetime(
            senior_year_start.year,
            self.deadlines["early_decision"][0],
            self.deadlines["early_decision"][1]
        )

        # Regular Decision deadline: January 1 of senior year + 1
        rd_deadline = datetime(
            senior_year_start.year + 1,
            self.deadlines["regular_decision"][0],
            self.deadlines["regular_decision"][1]
        )

        # Decision day: May 1 of senior year + 1
        decision_day = datetime(
            senior_year_start.year + 1,
            self.deadlines["final_deadline"][0],
            self.deadlines["final_deadline"][1]
        )

        # Calculate weeks from start to RD deadline (this is the "GamePlan" period)
        total_weeks = int((rd_deadline - start_date).days / 7)
        weeks_remaining = total_weeks  # Initially, all weeks remain
        weeks_elapsed = 0

        # Calculate quarters (13 weeks each)
        quarters_total = max(1, int(total_weeks / 13))
        current_quarter = 1

        # Determine current season for milestone selection
        current_season = self._get_season(start_date.month)

        return {
            "total_weeks": total_weeks,
            "weeks_elapsed": weeks_elapsed,
            "weeks_remaining": weeks_remaining,
            "quarters_total": quarters_total,
            "current_quarter": current_quarter,
            "current_season": current_season,
            "start_date": start_date.isoformat(),
            "senior_year_start": senior_year_start.isoformat(),
            "ed_deadline": ed_deadline.isoformat(),
            "rd_deadline": rd_deadline.isoformat(),
            "decision_day": decision_day.isoformat(),
            "current_grade": current_grade
        }

    def _get_season(self, month: int) -> str:
        """Determine academic season from month"""
        if month in [9, 10, 11]:
            return "Fall"
        elif month in [12, 1, 2]:
            return "Winter"
        elif month in [3, 4, 5]:
            return "Spring"
        else:  # 6, 7, 8
            return "Summer"

    def _generate_dynamic_quarters(
        self,
        current_grade: int,
        timeline: Dict[str, Any],
        gaps: List[Dict],
        target_tier: str
    ) -> Dict[int, Dict]:
        """Generate quarter structure that adapts to student's timeline"""

        quarters_total = timeline["quarters_total"]
        current_season = timeline["current_season"]
        weeks_per_quarter = 13

        quarters = {}

        # Get grade-appropriate milestone template
        grade_milestones = self.milestone_templates_by_grade.get(
            current_grade,
            self.milestone_templates_by_grade[11]  # Default to junior
        )

        # Generate quarters
        for q_num in range(1, quarters_total + 1):
            # Calculate week range for this quarter
            week_start = ((q_num - 1) * weeks_per_quarter) + 1
            week_end = min(q_num * weeks_per_quarter, timeline["total_weeks"])

            # Determine season for this quarter
            # This is approximate - could be more precise
            season_index = (q_num - 1) % 4
            season_names = ["Fall", "Winter", "Spring", "Summer"]
            quarter_season = season_names[season_index]

            # If we're starting mid-year, adjust
            seasons_list = ["Fall", "Winter", "Spring", "Summer"]
            start_season_idx = seasons_list.index(current_season)
            adjusted_season_idx = (start_season_idx + (q_num - 1)) % 4
            quarter_season = seasons_list[adjusted_season_idx]

            # Get milestones for this season
            base_milestones = grade_milestones.get(quarter_season, [])

            # Customize based on gaps
            custom_milestones = self._customize_milestones_for_gaps(
                base_milestones,
                gaps,
                current_grade,
                quarter_season
            )

            quarters[q_num] = {
                "quarter_number": q_num,
                "season": quarter_season,
                "grade": current_grade if q_num <= 4 else current_grade + 1,
                "weeks": (week_start, week_end),
                "week_count": week_end - week_start + 1,
                "milestones": custom_milestones,
                "status": "current" if q_num == 1 else "upcoming"
            }

        return quarters

    def _customize_milestones_for_gaps(
        self,
        base_milestones: List[str],
        gaps: List[Dict],
        grade: int,
        season: str
    ) -> List[str]:
        """Customize milestones based on student's specific gaps"""

        custom = list(base_milestones)

        # Add gap-specific milestones
        for gap in gaps:
            if gap.get("priority") not in ["P0", "P1"]:
                continue

            dimension = gap.get("dimension", "")
            gap_type = gap.get("gap_type", "")

            # Add relevant milestones based on gap
            if dimension == "academic" and "test" in gap_type:
                custom.append(f"Address standardized testing gap: {gap.get('description', '')}")
            elif dimension == "academic" and "gpa" in gap_type:
                custom.append(f"Implement GPA improvement plan: {gap.get('description', '')}")
            elif dimension == "activities" and "leadership" in gap_type:
                custom.append(f"Earn leadership position: {gap.get('description', '')}")
            elif dimension == "awards":
                custom.append(f"Target competitions/awards: {gap.get('description', '')}")

        return list(set(custom))[:8]  # Max 8 milestones per quarter

    def _generate_next_12_weeks(
        self,
        timeline: Dict[str, Any],
        current_quarter: Dict[str, Any],
        gaps: List[Dict]
    ) -> Dict[int, Dict]:
        """Generate detailed plan for next 12 weeks"""

        weekly_plan = {}

        milestones = current_quarter["milestones"]

        for i in range(1, 13):  # Next 12 weeks
            week_num = i

            weekly_plan[week_num] = {
                "week_number": week_num,
                "focus": self._determine_weekly_focus(i, milestones, gaps),
                "priority_tasks": self._generate_weekly_tasks(i, gaps),
                "time_allocation": self._calculate_time_allocation(
                    timeline["current_grade"],
                    current_quarter["season"]
                )
            }

        return weekly_plan

    def _determine_weekly_focus(
        self,
        week_in_plan: int,
        milestones: List[str],
        gaps: List[Dict]
    ) -> str:
        """Determine specific focus for this week"""

        if week_in_plan <= 3:
            return "Planning and baseline establishment"
        elif week_in_plan <= 9:
            # Focus on highest priority gap
            p0_gaps = [g for g in gaps if g.get("priority") == "P0"]
            if p0_gaps:
                return f"Primary focus: {p0_gaps[0].get('description', 'Critical priority')}"
            return "Core execution and skill building"
        else:
            return "Progress review and next quarter planning"

    def _generate_weekly_tasks(
        self,
        week_num: int,
        gaps: List[Dict]
    ) -> List[str]:
        """Generate specific tasks for this week"""

        tasks = []

        # Add gap-specific tasks (top 2 P0 gaps)
        p0_gaps = [g for g in gaps if g.get("priority") == "P0"][:2]

        for gap in p0_gaps:
            action_plan = gap.get("action_plan", "")
            if action_plan and "(1)" in action_plan:
                first_action = action_plan.split("(1)")[1].split("(2)")[0].strip()
                tasks.append(first_action[:80])  # Limit length

        # Standard tasks
        tasks.extend([
            "Attend all EC meetings and practices",
            "Maintain 90%+ performance in all classes",
            "Log progress in weekly accountability journal"
        ])

        return tasks[:5]

    def _calculate_time_allocation(
        self,
        grade: int,
        season: str
    ) -> Dict[str, str]:
        """Calculate recommended time allocation"""

        # Senior fall = application heavy
        if grade == 12 and season == "Fall":
            return {
                "academics": "30%",
                "test_prep": "0%",
                "activities": "20%",
                "applications": "40%",
                "scholarships": "10%"
            }

        # Junior/senior test prep
        elif grade >= 11:
            return {
                "academics": "40%",
                "test_prep": "15%",
                "activities": "30%",
                "applications": "10%" if season == "Summer" else "5%",
                "exploration": "0%"
            }

        # Underclassmen (9th/10th)
        else:
            return {
                "academics": "45%",
                "test_prep": "5%" if grade == 10 else "0%",
                "activities": "30%",
                "exploration": "20%",
                "applications": "0%"
            }

    async def _delegate_to_specialists(
        self,
        facts: List[Dict],
        gaps: List[Dict],
        target_tier: str,
        current_grade: int,
        timeline: Dict[str, Any]
    ) -> Dict[str, Dict]:
        """Delegate to specialist agents based on grade and timeline"""

        delegations = {}
        current_season = timeline["current_season"]

        # Awards Agent (all grades)
        awards_gaps = [g for g in gaps if g.get("dimension") == "awards"]
        if awards_gaps or current_grade <= 11:
            delegations["awards_agent"] = {
                "task": "Identify target competitions and awards",
                "context": {
                    "gaps": awards_gaps,
                    "grade": current_grade,
                    "timeline": f"{timeline['weeks_remaining']} weeks remaining"
                }
            }

        # ECs Agent (all grades)
        ec_gaps = [g for g in gaps if g.get("dimension") == "activities"]
        if ec_gaps:
            delegations["ecs_agent"] = {
                "task": "Optimize extracurricular portfolio",
                "context": {
                    "gaps": ec_gaps,
                    "grade": current_grade
                }
            }

        # Programs Agent (only for 9th-11th grade, Fall/Winter seasons)
        if current_grade <= 11 and current_season in ["Fall", "Winter"]:
            delegations["programs_agent"] = {
                "task": "Identify summer program opportunities",
                "context": {
                    "grade": current_grade,
                    "deadline": "February-March"
                }
            }

        # Scholarships Agent (11th grade spring onwards)
        if current_grade >= 11 and current_season in ["Spring", "Summer"] or current_grade == 12:
            delegations["scholarships_agent"] = {
                "task": "Identify scholarship opportunities",
                "context": {
                    "grade": current_grade,
                    "target_tier": target_tier
                }
            }

        return delegations

    def _identify_priorities(
        self,
        gaps: List[Dict],
        current_quarter: int,
        quarter_plan: Dict,
        timeline: Dict
    ) -> Dict[str, List[str]]:
        """Identify priorities for current period"""

        p0_gaps = [g for g in gaps if g.get("priority") == "P0"]
        p1_gaps = [g for g in gaps if g.get("priority") == "P1"]
        quick_wins = [g for g in gaps if g.get("time_required_months", 99) <= 3]

        return {
            "p0_focus": [g.get("description", "Priority") for g in p0_gaps[:3]],
            "p1_focus": [g.get("description", "Secondary priority") for g in p1_gaps[:3]],
            "quick_wins": [g.get("description", "Quick win") for g in quick_wins[:3]],
            "this_quarter_milestones": quarter_plan.get("milestones", [])[:5]
        }

    def _create_adjustment_triggers(
        self,
        timeline: Dict,
        ivy_score: float,
        gaps: List[Dict]
    ) -> List[Dict]:
        """Create triggers for re-planning"""

        return [
            {
                "trigger": "End of each quarter",
                "action": "Full quarterly review and roadmap adjustment",
                "frequency": "Every 13 weeks"
            },
            {
                "trigger": f"Ivy Score drops below {ivy_score - 1.0:.1f}",
                "action": "Emergency assessment and priority adjustment"
            },
            {
                "trigger": "Major milestone achieved (award won, program accepted)",
                "action": "Reassess priorities and timeline"
            }
        ]

    def _create_execution_handoff(
        self,
        next_12_weeks: Dict[int, Dict],
        timeline: Dict,
        priorities: Dict
    ) -> Dict[str, Any]:
        """Create package for Execution Agent"""

        return {
            "weekly_plans": next_12_weeks,
            "current_week": 1,
            "priorities": priorities,
            "timeline_context": {
                "grade": timeline["current_grade"],
                "weeks_remaining": timeline["weeks_remaining"],
                "next_major_deadline": timeline["ed_deadline"]
            },
            "execution_mode": "strategic" if timeline["weeks_remaining"] > 52 else "tactical"
        }
