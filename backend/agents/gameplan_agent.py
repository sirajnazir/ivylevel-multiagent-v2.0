"""GamePlan Agent - Strategic Planning Agent

Uses intelligence types TYPE-001 through TYPE-007 for strategic roadmap generation.
Creates dynamic timelines based on student's current grade (not hardcoded 93 weeks).
"""

from typing import Dict, Any, List
import time
from backend.agents.base_agent import BaseAgent
from backend.utils.logger import intelligence_logger

class GamePlanAgent(BaseAgent):
    """GamePlan Agent - Creates strategic roadmaps for college prep"""

    def __init__(self, student_id: str, db_session=None):
        super().__init__(student_id, "gameplan", db_session)

        # Track gameplan state
        self.gameplan_created = False
        self.quarterly_reviews_completed = 0
        self.last_review_date = None

        intelligence_logger.agent_logger.info(
            f"GamePlan Agent initialized for student {student_id}"
        )

    async def run(self, user_message: str) -> Dict[str, Any]:
        """Run gameplan generation with full intelligence"""
        start_time = time.time()

        intelligence_logger.agent_logger.info(
            f"\n{'='*60}\n"
            f"GAMEPLAN AGENT - Strategic Planning\n"
            f"Student: {self.student_id}\n"
            f"{'='*60}"
        )

        # STEP 1: Load student facts from assessment
        intelligence_logger.agent_logger.info("→ Loading student assessment data...")

        all_facts = await self.memory.warm.get_all_facts()

        if not all_facts or len(all_facts) < 10:
            return {
                "response": "I need more information from your assessment first. Let's complete that together before creating your strategic plan.",
                "agent": "gameplan",
                "handover_to": "assessment",
                "ready_for_gameplan": False
            }

        intelligence_logger.agent_logger.info(
            f"  Loaded: {len(all_facts)} facts from assessment"
        )

        # STEP 2: Use TYPE-002 (Student State Evaluation) to determine readiness
        intelligence_logger.agent_logger.info("→ Evaluating student state...")

        state_result = await self.use_intelligence("TYPE-002", {
            "facts": all_facts,
            "student_id": self.student_id
        })

        state_data = state_result.get("data", {})
        is_ready = state_data.get("ready_for_gameplan", False)

        if not is_ready:
            missing_info = state_data.get("missing_info", [])
            return {
                "response": f"Before creating your strategic plan, I need: {', '.join(missing_info)}. Let's gather that information first.",
                "agent": "gameplan",
                "ready_for_gameplan": False,
                "missing_info": missing_info
            }

        # STEP 3: Use TYPE-001 (GamePlan Synthesis) to generate roadmap
        intelligence_logger.agent_logger.info("→ Synthesizing strategic roadmap...")

        gameplan_result = await self.use_intelligence("TYPE-001", {
            "facts": all_facts,
            "student_id": self.student_id,
            "message": user_message
        })

        gameplan_data = gameplan_result.get("data", {})

        # STEP 4: Use TYPE-003 (Gap Closing Orchestrator) to prioritize actions
        intelligence_logger.agent_logger.info("→ Prioritizing gap-closing actions...")

        gap_result = await self.use_intelligence("TYPE-003", {
            "facts": all_facts,
            "gameplan": gameplan_data,
            "student_id": self.student_id
        })

        priority_actions = gap_result.get("data", {}).get("priority_actions", [])

        # STEP 5: Use TYPE-004 (Decision Intelligence) for strategic choices
        intelligence_logger.agent_logger.info("→ Analyzing strategic decisions...")

        decision_result = await self.use_intelligence("TYPE-004", {
            "facts": all_facts,
            "gameplan": gameplan_data,
            "student_id": self.student_id
        })

        strategic_decisions = decision_result.get("data", {})

        # STEP 6: Build comprehensive response
        intelligence_logger.agent_logger.info("→ Building strategic plan response...")

        student_name = next(
            (f.get("value", {}).get("first_name", "there")
             for f in all_facts if f.get("category") == "demographics"),
            "there"
        )

        current_grade = next(
            (f.get("value", {}).get("grade_level", 11)
             for f in all_facts if f.get("category") == "demographics"),
            11
        )

        # Calculate timeline
        timeline_data = gameplan_data.get("timeline", {})
        total_weeks = timeline_data.get("total_weeks", 52)
        quarters = timeline_data.get("quarters", [])

        # Build narrative response
        response_text = self._build_gameplan_narrative(
            student_name=student_name,
            current_grade=current_grade,
            total_weeks=total_weeks,
            quarters=quarters,
            priority_actions=priority_actions[:5],  # Top 5
            strategic_decisions=strategic_decisions
        )

        # STEP 7: Store gameplan to database
        intelligence_logger.agent_logger.info("→ Storing gameplan to database...")

        await self._store_gameplan(gameplan_data, priority_actions, strategic_decisions)

        # Mark gameplan as created
        self.gameplan_created = True

        execution_time = time.time() - start_time
        intelligence_logger.agent_logger.info(
            f"\n✅ GamePlan generated in {execution_time:.2f}s\n"
            f"   Timeline: {total_weeks} weeks, {len(quarters)} quarters\n"
            f"   Priority Actions: {len(priority_actions)}\n"
        )

        return {
            "response": response_text,
            "agent": "gameplan",
            "gameplan_data": {
                "timeline": timeline_data,
                "priority_actions": priority_actions,
                "strategic_decisions": strategic_decisions,
                "quarters": quarters,
                "total_weeks": total_weeks
            },
            "intelligence_used": ["TYPE-001", "TYPE-002", "TYPE-003", "TYPE-004"],
            "handover_to": "execution",  # Ready for execution planning
            "handoff_reason": "Strategic roadmap complete. Ready for weekly execution planning.",
            "handoff_context": {
                "roadmap": gameplan_data.get("timeline", {}),
                "current_quarter_goals": quarters[0] if quarters else {},
                "upcoming_deadlines": self._extract_deadlines_from_quarters(quarters),
                "priorities": priority_actions[:10],
                "created_at": time.strftime("%Y-%m-%d %H:%M:%S")
            },
            "execution_time": execution_time
        }

    def _extract_deadlines_from_quarters(self, quarters: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract upcoming deadlines from quarterly data"""
        deadlines = []
        for quarter in quarters:
            for milestone in quarter.get("milestones", []):
                if "deadline" in milestone:
                    deadlines.append({
                        "name": milestone.get("name"),
                        "deadline": milestone.get("deadline"),
                        "priority": milestone.get("priority", "medium")
                    })
        return deadlines

    def _build_gameplan_narrative(
        self,
        student_name: str,
        current_grade: int,
        total_weeks: int,
        quarters: List[Dict[str, Any]],
        priority_actions: List[Dict[str, Any]],
        strategic_decisions: Dict[str, Any]
    ) -> str:
        """Build conversational GamePlan presentation"""

        grade_names = {9: "Freshman", 10: "Sophomore", 11: "Junior", 12: "Senior"}
        grade_name = grade_names.get(current_grade, f"Grade {current_grade}")

        intro = f"Perfect, {student_name}! I've created your complete strategic roadmap as a {grade_name}."

        timeline_section = f"\n\n**Your Timeline:**\n"
        timeline_section += f"You have {total_weeks} weeks ({len(quarters)} quarters) until college applications.\n"
        timeline_section += f"This dynamic plan adapts to your {grade_name} year schedule."

        priority_section = "\n\n**Your Top 5 Priority Actions (Start This Week):**\n"
        for i, action in enumerate(priority_actions[:5], 1):
            action_text = action.get("action", "N/A")
            impact = action.get("impact_level", "medium")
            timeline = action.get("timeline", "This month")
            priority_section += f"{i}. {action_text}\n"
            priority_section += f"   Impact: {impact.upper()} | Timeline: {timeline}\n"

        quarterly_section = "\n\n**Quarterly Milestones:**\n"
        for quarter in quarters[:4]:  # Show first 4 quarters
            quarter_name = quarter.get("name", "Quarter")
            quarter_focus = quarter.get("focus", "Academic & EC growth")
            quarterly_section += f"• {quarter_name}: {quarter_focus}\n"

        next_steps = "\n\nReady to start execution? I'll hand you off to the Execution Agent who will break these down into your weekly 168-hour schedule."

        return intro + timeline_section + priority_section + quarterly_section + next_steps

    async def _store_gameplan(
        self,
        gameplan_data: Dict[str, Any],
        priority_actions: List[Dict[str, Any]],
        strategic_decisions: Dict[str, Any]
    ):
        """Store gameplan to database"""
        try:
            # Store as structured data in warm memory
            await self.memory.warm.store_fact(
                tier=1,
                category="gameplan",
                fact_type="strategic_roadmap",
                value={
                    "timeline": gameplan_data.get("timeline"),
                    "priority_actions": priority_actions,
                    "strategic_decisions": strategic_decisions,
                    "created_at": time.time()
                },
                confidence=1.0,
                evidence="Generated by GamePlan Agent using TYPE-001, TYPE-002, TYPE-003, TYPE-004",
                source_message="Strategic gameplan synthesis"
            )

            intelligence_logger.agent_logger.info("  GamePlan stored successfully")

        except Exception as e:
            intelligence_logger.agent_logger.error(f"  Failed to store gameplan: {e}")

    async def quarterly_review(self) -> Dict[str, Any]:
        """Trigger quarterly gameplan review using TYPE-006 and TYPE-007"""

        intelligence_logger.agent_logger.info(
            f"\n{'='*60}\n"
            f"QUARTERLY REVIEW - Gameplan Adaptation\n"
            f"{'='*60}"
        )

        # Load current facts
        all_facts = await self.memory.warm.get_all_facts()

        # TYPE-006: State Change Detector
        intelligence_logger.agent_logger.info("→ Detecting state changes...")

        state_change_result = await self.use_intelligence("TYPE-006", {
            "facts": all_facts,
            "student_id": self.student_id,
            "last_review": self.last_review_date
        })

        changes = state_change_result.get("data", {}).get("changes", [])

        # TYPE-007: Plan Adjustment Engine
        intelligence_logger.agent_logger.info("→ Adjusting strategic plan...")

        adjustment_result = await self.use_intelligence("TYPE-007", {
            "facts": all_facts,
            "changes": changes,
            "student_id": self.student_id
        })

        adjustments = adjustment_result.get("data", {})

        # Update review tracking
        self.quarterly_reviews_completed += 1
        self.last_review_date = time.time()

        intelligence_logger.agent_logger.info(
            f"\n✅ Quarterly review completed\n"
            f"   Changes detected: {len(changes)}\n"
            f"   Adjustments made: {len(adjustments.get('updated_actions', []))}\n"
        )

        return {
            "response": self._build_review_narrative(changes, adjustments),
            "agent": "gameplan",
            "review_data": {
                "changes": changes,
                "adjustments": adjustments,
                "review_number": self.quarterly_reviews_completed
            },
            "intelligence_used": ["TYPE-006", "TYPE-007"]
        }

    def _build_review_narrative(
        self,
        changes: List[Dict[str, Any]],
        adjustments: Dict[str, Any]
    ) -> str:
        """Build narrative for quarterly review"""

        intro = f"**Quarterly Review Complete!**\n\n"

        if len(changes) == 0:
            intro += "You're on track! No major changes detected. Keep up the great work.\n\n"
        else:
            intro += f"I've detected {len(changes)} significant changes since our last review:\n\n"
            for change in changes[:3]:  # Show top 3
                intro += f"• {change.get('description', 'Change detected')}\n"
            intro += "\n"

        updated_actions = adjustments.get("updated_actions", [])
        if len(updated_actions) > 0:
            intro += f"**Updated Priority Actions ({len(updated_actions)}):**\n\n"
            for i, action in enumerate(updated_actions[:5], 1):
                intro += f"{i}. {action.get('action', 'N/A')}\n"

        return intro

    async def cleanup(self):
        """Clean up resources"""
        intelligence_logger.agent_logger.info("GamePlan Agent cleanup")
        await super().cleanup()
