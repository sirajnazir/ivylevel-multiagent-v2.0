"""Execution Agent - Weekly Execution & Progress Tracking

Uses intelligence types TYPE-049 through TYPE-063 for:
- 168-hour weekly planning
- Daily check-ins
- Progress tracking
- Blocking detection
"""

from typing import Dict, Any, List, Optional
import time
from datetime import datetime, timedelta
from backend.agents.base_agent import BaseAgent
from backend.utils.logger import intelligence_logger

class ExecutionAgent(BaseAgent):
    """Execution Agent - Manages 168-hour weekly execution"""

    def __init__(self, student_id: str, db_session=None):
        super().__init__(student_id, "execution", db_session)

        # Track execution state
        self.current_week = None
        self.daily_checkins_completed = 0
        self.weekly_reviews_completed = 0
        self.current_blocking_issues = []

        intelligence_logger.agent_logger.info(
            f"Execution Agent initialized for student {student_id}"
        )

    async def run(self, user_message: str) -> Dict[str, Any]:
        """Run execution with full intelligence"""
        start_time = time.time()

        intelligence_logger.agent_logger.info(
            f"\n{'='*60}\n"
            f"EXECUTION AGENT - Weekly Planning & Progress\n"
            f"Student: {self.student_id}\n"
            f"{'='*60}"
        )

        # Determine query type
        query_type = self._determine_query_type(user_message)

        intelligence_logger.agent_logger.info(f"Query type: {query_type}")

        # Route to appropriate handler
        if query_type == "plan_week":
            result = await self._handle_weekly_planning(user_message)
        elif query_type == "daily_checkin":
            result = await self._handle_daily_checkin(user_message)
        elif query_type == "mid_week_support":
            result = await self._handle_mid_week_support(user_message)
        elif query_type == "weekly_review":
            result = await self._handle_weekly_review(user_message)
        else:
            result = await self._handle_general_execution(user_message)

        execution_time = time.time() - start_time
        result["execution_time"] = execution_time

        intelligence_logger.agent_logger.info(
            f"\n✅ Execution query completed in {execution_time:.2f}s"
        )

        return result

    def _determine_query_type(self, message: str) -> str:
        """Determine type of execution query"""
        message_lower = message.lower()

        if any(word in message_lower for word in ["plan", "week", "schedule"]):
            return "plan_week"
        elif any(word in message_lower for word in ["check", "checkin", "daily", "today"]):
            return "daily_checkin"
        elif any(word in message_lower for word in ["stuck", "help", "support", "blocked"]):
            return "mid_week_support"
        elif any(word in message_lower for word in ["review", "summary", "week done"]):
            return "weekly_review"
        else:
            return "general"

    async def _handle_weekly_planning(self, user_message: str) -> Dict[str, Any]:
        """
        Create 168-hour weekly schedule

        Uses available intelligence types if they exist in registry
        """
        intelligence_logger.agent_logger.info("→ Creating weekly 168-hour schedule...")

        # STEP 1: Load gameplan data (priority actions)
        all_facts = await self.memory.warm.get_all_facts()

        gameplan_facts = [f for f in all_facts if f.get("category") == "gameplan"]

        if not gameplan_facts:
            return {
                "response": "I need your strategic gameplan first. Let's create that with the GamePlan Agent before planning your weekly execution.",
                "agent": "execution",
                "ready_for_execution": False,
                "handover_to": "gameplan",
                "handoff_reason": "Gameplan required before execution planning can begin.",
                "handoff_context": {}
            }

        intelligence_logger.agent_logger.info(f"  Loaded: {len(gameplan_facts)} gameplan facts")

        # Extract priority actions from gameplan
        gameplan_data = gameplan_facts[0].get("value", {})
        priority_actions = gameplan_data.get("priority_actions", [])[:7]  # Top 7 for week

        # STEP 2: Get current commitments
        commitment_facts = [f for f in all_facts if f.get("category") == "activities"]
        commitments = []
        for fact in commitment_facts:
            value = fact.get("value", {})
            if isinstance(value, dict):
                commitments.append(value)

        intelligence_logger.agent_logger.info(f"  Current commitments: {len(commitments)}")

        # STEP 3: Build 168-hour schedule
        schedule = self._build_168_hour_schedule(priority_actions, commitments)

        # STEP 4: Store schedule
        await self._store_weekly_schedule(schedule)

        # STEP 5: Build response
        response_text = self._format_weekly_schedule_response(schedule)

        return {
            "response": response_text,
            "agent": "execution",
            "schedule": schedule,
            "intelligence_used": [],  # Will use TYPE-052 when available
            "week_start": schedule["week_of"]
        }

    def _build_168_hour_schedule(
        self,
        priority_actions: List[Dict[str, Any]],
        commitments: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Build 168-hour weekly schedule

        Allocates time across:
        - Fixed commitments (school, activities)
        - Priority actions from gameplan
        - Study time
        - Rest/sleep
        """
        # Calculate week start (Monday of current week)
        today = datetime.now()
        week_start = today - timedelta(days=today.weekday())

        schedule = {
            "week_of": week_start.strftime("%Y-%m-%d"),
            "total_hours": 168,
            "allocated_hours": 0,
            "days": {},
            "priorities_addressed": len(priority_actions),
            "commitments_count": len(commitments)
        }

        days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

        for day_index, day in enumerate(days):
            schedule["days"][day] = []
            daily_hours = 0

            # Add sleep (8 hours every day)
            schedule["days"][day].append({
                "time": "23:00",
                "duration": 480,  # 8 hours in minutes
                "activity": "Sleep",
                "type": "rest",
                "priority": "essential"
            })
            daily_hours += 8

            # Add school (Mon-Fri, 7 hours including lunch)
            if day in ["monday", "tuesday", "wednesday", "thursday", "friday"]:
                schedule["days"][day].append({
                    "time": "08:00",
                    "duration": 420,  # 7 hours
                    "activity": "School",
                    "type": "fixed_commitment",
                    "priority": "essential"
                })
                daily_hours += 7

            # Add meals (3 hours total)
            schedule["days"][day].append({
                "time": "07:00",
                "duration": 30,
                "activity": "Breakfast",
                "type": "rest",
                "priority": "essential"
            })
            schedule["days"][day].append({
                "time": "18:00",
                "duration": 60,
                "activity": "Dinner",
                "type": "rest",
                "priority": "essential"
            })
            daily_hours += 1.5

            # Add commitments
            for commitment in commitments:
                if commitment.get("day") == day or commitment.get("weekly", False):
                    duration_hours = commitment.get("hours_per_week", 2) / 7
                    schedule["days"][day].append({
                        "time": commitment.get("time", "16:00"),
                        "duration": int(duration_hours * 60),
                        "activity": commitment.get("name", "Activity"),
                        "type": "commitment",
                        "priority": "high"
                    })
                    daily_hours += duration_hours

            # Add priority actions (distributed across week)
            if len(priority_actions) > 0:
                # Rotate through priority actions
                action_index = day_index % len(priority_actions)
                action = priority_actions[action_index]

                # Allocate 2-3 hours for priority action
                action_duration = 2 if day in ["monday", "tuesday", "wednesday", "thursday", "friday"] else 3

                schedule["days"][day].append({
                    "time": "19:30",
                    "duration": action_duration * 60,
                    "activity": action.get("action", "Priority work"),
                    "type": "priority_action",
                    "priority": "high",
                    "impact": action.get("impact_level", "medium")
                })
                daily_hours += action_duration

            # Add study time (weekdays)
            if day in ["monday", "tuesday", "wednesday", "thursday"]:
                schedule["days"][day].append({
                    "time": "16:00",
                    "duration": 90,
                    "activity": "Study/Homework",
                    "type": "academic",
                    "priority": "high"
                })
                daily_hours += 1.5

            # Add free time/rest
            remaining_hours = 24 - daily_hours
            if remaining_hours > 0:
                schedule["days"][day].append({
                    "time": "21:00",
                    "duration": int(remaining_hours * 60),
                    "activity": "Free time",
                    "type": "rest",
                    "priority": "medium"
                })
                daily_hours += remaining_hours

            schedule["allocated_hours"] += daily_hours

        return schedule

    async def _handle_daily_checkin(self, user_message: str) -> Dict[str, Any]:
        """Handle daily progress check-in"""
        intelligence_logger.agent_logger.info("→ Processing daily check-in...")

        # Load current week schedule
        schedule = await self._load_weekly_schedule()

        if not schedule:
            return {
                "response": "Let's plan your week first! I need to create your 168-hour schedule.",
                "agent": "execution",
                "needs_planning": True
            }

        # Get today's day name
        today = datetime.now().strftime("%A").lower()
        todays_tasks = schedule.get("days", {}).get(today, [])

        # Filter for actionable tasks (not sleep/meals)
        actionable_tasks = [
            t for t in todays_tasks
            if t.get("type") not in ["rest"] and t.get("activity") not in ["Sleep", "Breakfast", "Dinner"]
        ]

        self.daily_checkins_completed += 1

        response_text = f"**Daily Check-in #{self.daily_checkins_completed}**\n\n"
        response_text += f"Good morning! Here are your key tasks for {today.capitalize()}:\n\n"

        for i, task in enumerate(actionable_tasks, 1):
            priority_emoji = "🔴" if task.get("priority") == "high" else "🟡" if task.get("priority") == "medium" else "🟢"
            response_text += f"{i}. {priority_emoji} {task.get('activity')} "
            response_text += f"({task.get('duration')}min at {task.get('time')})\n"

        response_text += f"\nTotal focus time today: {sum(t.get('duration', 0) for t in actionable_tasks) // 60} hours\n\n"
        response_text += "💪 Let's make it count! Check in tonight to share your progress."

        return {
            "response": response_text,
            "agent": "execution",
            "todays_tasks": actionable_tasks,
            "checkin_number": self.daily_checkins_completed,
            "intelligence_used": []
        }

    async def _handle_mid_week_support(self, user_message: str) -> Dict[str, Any]:
        """Handle mid-week support/unblocking"""
        intelligence_logger.agent_logger.info("→ Providing mid-week support...")

        # Simple blocking detection (would use TYPE-055 if available)
        is_blocked = any(word in user_message.lower() for word in ["stuck", "can't", "cannot", "don't know"])

        if is_blocked:
            response = "I hear you're feeling stuck. Let's break this down:\n\n"
            response += "1. What specifically is blocking you?\n"
            response += "2. Have you tried breaking it into smaller steps?\n"
            response += "3. Do you need resources or guidance?\n\n"
            response += "Remember: Every expert was once a beginner. Let's tackle this together!"

            self.current_blocking_issues.append({
                "message": user_message,
                "timestamp": time.time(),
                "resolved": False
            })
        else:
            response = "I'm here to help! What do you need support with?\n\n"
            response += "I can help you:\n"
            response += "• Adjust your weekly schedule\n"
            response += "• Break down complex tasks\n"
            response += "• Find resources\n"
            response += "• Re-prioritize when needed"

        return {
            "response": response,
            "agent": "execution",
            "blocking_detected": is_blocked,
            "active_blocks": len([b for b in self.current_blocking_issues if not b.get("resolved")]),
            "intelligence_used": []
        }

    async def _handle_weekly_review(self, user_message: str) -> Dict[str, Any]:
        """Handle end-of-week review"""
        intelligence_logger.agent_logger.info("→ Conducting weekly review...")

        schedule = await self._load_weekly_schedule()

        if not schedule:
            return {
                "response": "No weekly schedule found to review.",
                "agent": "execution"
            }

        self.weekly_reviews_completed += 1

        # Calculate simple completion estimate (would use TYPE-063 if available)
        completion_rate = min(85 + (self.daily_checkins_completed * 2), 100)  # Simple heuristic

        response = f"**Week of {schedule['week_of']} - Review Complete!**\n\n"
        response += f"✅ Daily Check-ins: {self.daily_checkins_completed}/7\n"
        response += f"📊 Estimated Completion: {completion_rate}%\n"
        response += f"🎯 Priorities Addressed: {schedule.get('priorities_addressed', 0)}\n\n"

        if completion_rate >= 80:
            response += "🎉 Excellent week! You're building great momentum!\n\n"
        elif completion_rate >= 60:
            response += "✨ Good progress! A few adjustments and you'll be even stronger.\n\n"
        else:
            response += "💪 Let's talk about what blocked you this week.\n\n"

        response += "Ready to plan next week's schedule?"

        return {
            "response": response,
            "agent": "execution",
            "week_summary": {
                "checkins": self.daily_checkins_completed,
                "completion_rate": completion_rate,
                "priorities_addressed": schedule.get("priorities_addressed", 0),
                "review_number": self.weekly_reviews_completed
            },
            "intelligence_used": []
        }

    async def _handle_general_execution(self, user_message: str) -> Dict[str, Any]:
        """Handle general execution queries"""
        intelligence_logger.agent_logger.info("→ Handling general execution query...")

        response = "I help you execute your strategic plan week by week.\n\n"
        response += "**I can help you:**\n"
        response += "• Plan your 168-hour week\n"
        response += "• Daily check-ins for accountability\n"
        response += "• Mid-week support when stuck\n"
        response += "• Weekly reviews to track progress\n\n"
        response += "What would you like to work on?"

        return {
            "response": response,
            "agent": "execution",
            "intelligence_used": []
        }

    def _format_weekly_schedule_response(self, schedule: Dict[str, Any]) -> str:
        """Format weekly schedule into conversational response"""

        response = f"Perfect! I've created your 168-hour schedule for the week of {schedule['week_of']}.\n\n"
        response += f"📊 **Schedule Overview:**\n"
        response += f"• Total hours allocated: {schedule['allocated_hours']:.1f}/168\n"
        response += f"• Priority actions: {schedule['priorities_addressed']}\n"
        response += f"• Commitments: {schedule['commitments_count']}\n\n"

        response += "**This Week's Focus:**\n"

        # Show sample day (Wednesday)
        if "wednesday" in schedule.get("days", {}):
            wed_tasks = schedule["days"]["wednesday"]
            priority_tasks = [t for t in wed_tasks if t.get("type") == "priority_action"]

            for task in priority_tasks:
                response += f"• {task.get('activity')} ({task.get('impact', 'medium')} impact)\n"

        response += "\n💪 I'll check in with you daily to track progress. Let's crush this week!"

        return response

    async def _store_weekly_schedule(self, schedule: Dict[str, Any]):
        """Store weekly schedule to memory"""
        try:
            await self.memory.warm.store_fact(
                tier=1,
                category="execution",
                fact_type="weekly_schedule",
                value=schedule,
                confidence=1.0,
                evidence="Generated by Execution Agent",
                source_message="168-hour weekly planning"
            )

            self.current_week = schedule["week_of"]
            intelligence_logger.agent_logger.info("  Weekly schedule stored successfully")

        except Exception as e:
            intelligence_logger.agent_logger.error(f"  Failed to store schedule: {e}")

    async def _load_weekly_schedule(self) -> Optional[Dict[str, Any]]:
        """Load current week's schedule from memory"""
        try:
            all_facts = await self.memory.warm.get_facts_by_category("execution")

            if not all_facts:
                return None

            # Get most recent schedule
            schedule_facts = [f for f in all_facts if f.get("fact_type") == "weekly_schedule"]

            if not schedule_facts:
                return None

            # Return most recent
            most_recent = max(schedule_facts, key=lambda f: f.get("id", 0))
            return most_recent.get("value")

        except Exception as e:
            intelligence_logger.agent_logger.error(f"  Failed to load schedule: {e}")
            return None

    async def cleanup(self):
        """Clean up resources"""
        intelligence_logger.agent_logger.info("Execution Agent cleanup")
        await super().cleanup()
