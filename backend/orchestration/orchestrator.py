"""
Agent Orchestrator - Multi-Agent Coordination System

This orchestrator routes messages between agents, manages handoffs,
tracks goals, and transfers context. It's the "brain" that makes
individual agents work together as a cohesive coaching system.

File: backend/orchestration/orchestrator.py
Version: 1.0
Date: November 9, 2025

Key Features:
- Routes messages to appropriate agents
- Manages agent handoffs
- Tracks student goals across agents
- Transfers context between agents
- Handles errors gracefully
"""

from typing import Dict, Any, Optional, List
from enum import Enum
import logging
import asyncio
from datetime import datetime

# Agent imports
try:
    from agents.assessment_agent import AssessmentAgent
    from agents.gameplan_agent import GamePlanAgent
    from agents.execution_agent import ExecutionAgent
    from agents.awards_agent import AwardsAgent
    from agents.extracurriculars_agent import ExtracurricularsAgent
    from agents.programs_agent import ProgramsAgent
    from agents.scholarships_agent import ScholarshipsAgent
except ImportError:
    from backend.agents.assessment_agent import AssessmentAgent
    from backend.agents.gameplan_agent import GamePlanAgent
    from backend.agents.execution_agent import ExecutionAgent
    from backend.agents.awards_agent import AwardsAgent
    from backend.agents.extracurriculars_agent import ExtracurricularsAgent
    from backend.agents.programs_agent import ProgramsAgent
    from backend.agents.scholarships_agent import ScholarshipsAgent

# Orchestration imports
try:
    from orchestration.goal_tracker import GoalTracker
    from orchestration.context_transfer import ContextTransfer
except ImportError:
    from .goal_tracker import GoalTracker
    from .context_transfer import ContextTransfer

# Memory imports
try:
    from memory.memory_system import MemorySystem
except ImportError:
    from backend.memory.memory_system import MemorySystem

logger = logging.getLogger(__name__)


class AgentType(Enum):
    """Enum for agent types"""
    ASSESSMENT = "assessment"
    GAMEPLAN = "gameplan"
    EXECUTION = "execution"
    AWARDS = "awards"
    EXTRACURRICULARS = "extracurriculars"
    PROGRAMS = "programs"
    SCHOLARSHIPS = "scholarships"


class HandoffDecision:
    """Represents a handoff decision"""
    def __init__(
        self,
        should_handoff: bool,
        from_agent: AgentType,
        to_agent: Optional[AgentType] = None,
        reason: str = "",
        context: Optional[Dict[str, Any]] = None,
        automatic: bool = True
    ):
        self.should_handoff = should_handoff
        self.from_agent = from_agent
        self.to_agent = to_agent
        self.reason = reason
        self.context = context or {}
        self.automatic = automatic  # True = auto handoff, False = requires user acceptance


class AgentOrchestrator:
    """
    Orchestrates multi-agent interactions

    Responsibilities:
    1. Route messages to appropriate agents
    2. Detect when agent should hand off to another
    3. Transfer context between agents
    4. Track goals across agent interactions
    5. Manage conversation history

    Usage:
        orchestrator = AgentOrchestrator(student_id="huda-2025")
        await orchestrator.initialize()

        response = await orchestrator.process_message(
            message="I want to improve my profile",
            current_agent=AgentType.ASSESSMENT
        )

        if response['handoff']:
            # Handle handoff UI
            pass
    """

    def __init__(self, student_id: str, db_session=None):
        """
        Initialize orchestrator for a student

        Args:
            student_id: Student identifier
            db_session: Optional database session
        """
        self.student_id = student_id
        self.db_session = db_session

        # Initialize memory system
        self.memory = MemorySystem(student_id, db_session)

        # Initialize goal tracker
        self.goal_tracker = GoalTracker(student_id, self.memory)

        # Initialize context transfer
        self.context_transfer = ContextTransfer()

        # Initialize all agents
        self.agents: Dict[AgentType, Any] = {}
        self._initialize_agents()

        # Track current agent
        self.current_agent: Optional[AgentType] = None

        # Conversation history for this session
        self.conversation_history: List[Dict[str, Any]] = []

        # Handoff state
        self.pending_handoff: Optional[HandoffDecision] = None

        logger.info(f"Orchestrator initialized for student {student_id}")

    def _initialize_agents(self):
        """Initialize all agent instances"""
        try:
            self.agents = {
                AgentType.ASSESSMENT: AssessmentAgent(
                    self.student_id,
                    self.db_session
                ),
                AgentType.GAMEPLAN: GamePlanAgent(
                    self.student_id,
                    self.db_session
                ),
                AgentType.EXECUTION: ExecutionAgent(
                    self.student_id,
                    self.db_session
                ),
                AgentType.AWARDS: AwardsAgent(
                    self.student_id,
                    self.db_session
                ),
                AgentType.EXTRACURRICULARS: ExtracurricularsAgent(
                    self.student_id,
                    self.db_session
                ),
                AgentType.PROGRAMS: ProgramsAgent(
                    self.student_id,
                    self.db_session
                ),
                AgentType.SCHOLARSHIPS: ScholarshipsAgent(
                    self.student_id,
                    self.db_session
                ),
            }
            logger.info(f"Initialized {len(self.agents)} agents")
        except Exception as e:
            logger.error(f"Failed to initialize agents: {e}")
            raise

    async def initialize(self):
        """Initialize orchestrator (load goals, etc.)"""
        try:
            await self.goal_tracker.initialize()
            logger.info("Orchestrator initialization complete")
        except Exception as e:
            logger.error(f"Orchestrator initialization failed: {e}")
            raise

    async def process_message(
        self,
        message: str,
        current_agent: Optional[AgentType] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process a message through the orchestration layer

        Flow:
        1. Determine which agent should handle the message
        2. Load context from previous agents
        3. Execute agent with full context
        4. Check if handoff is needed
        5. Update goal tracker
        6. Store conversation
        7. Return response with potential handoff

        Args:
            message: User message
            current_agent: Currently active agent (if any)
            context: Optional additional context

        Returns:
            Response dict with:
            - agent: AgentType that processed message
            - response: Agent response text
            - metadata: Agent metadata
            - handoff: HandoffDecision if handoff needed
            - goal_progress: Current goal status
            - intelligence_used: Intelligence types used
        """
        try:
            logger.info(f"Processing message: {message[:50]}...")

            # 1. Determine active agent
            active_agent = current_agent or await self._determine_agent(message)
            logger.info(f"Active agent: {active_agent.value}")

            # 2. Load context for agent
            agent_context = await self._load_context(active_agent, context)

            # 3. Get agent instance
            agent = self.agents[active_agent]

            # 4. Execute agent with context
            # Note: Agents need to be updated to accept context parameter
            # For now, context is available via memory system
            response = await agent.run(message)

            # 5. Check for handoff
            handoff = await self._check_handoff(active_agent, response)

            # 6. Update goal tracker
            await self.goal_tracker.update_from_interaction(
                agent_type=active_agent.value,
                message=message,
                response=response
            )

            # 7. Store conversation
            interaction = {
                "timestamp": datetime.now().isoformat(),
                "agent": active_agent.value,
                "message": message,
                "response": response.get("response", ""),
                "handoff": handoff.__dict__ if handoff else None
            }
            self.conversation_history.append(interaction)

            # Store to memory
            await self.memory.hot.store_conversation_turn(
                role="user",
                content=message,
                agent=active_agent.value
            )
            await self.memory.hot.store_conversation_turn(
                role="assistant",
                content=response.get("response", ""),
                agent=active_agent.value
            )

            # 8. Extract intelligence used
            intelligence_used = response.get("intelligence_used", [])

            # 9. Prepare final response
            return {
                "agent": active_agent.value,
                "response": response.get("response", ""),
                "metadata": response,
                "handoff": handoff.__dict__ if handoff else None,
                "goal_progress": await self.goal_tracker.get_status(),
                "intelligence_used": intelligence_used,
                "context_available": list(agent_context.keys())
            }

        except Exception as e:
            logger.error(f"Error processing message: {e}", exc_info=True)
            return {
                "agent": current_agent.value if current_agent else "unknown",
                "response": "I encountered an error processing your message. Please try again.",
                "error": str(e),
                "handoff": None,
                "goal_progress": await self.goal_tracker.get_status(),
                "intelligence_used": []
            }

    async def _determine_agent(
        self,
        message: str
    ) -> AgentType:
        """
        Determine which agent should handle this message

        Decision logic:
        1. Check goal tracker for current phase
        2. If no assessment yet, always start with assessment
        3. If assessment complete, check message intent
        4. Route to appropriate agent

        Args:
            message: User message

        Returns:
            AgentType to handle the message
        """
        try:
            # Get current goal status
            goal_status = await self.goal_tracker.get_status()
            current_phase = goal_status.get("current_phase", "assessment")

            logger.info(f"Current phase: {current_phase}")

            # Phase-based routing
            if current_phase == "assessment":
                return AgentType.ASSESSMENT

            elif current_phase == "gameplan":
                return AgentType.GAMEPLAN

            elif current_phase in ["execution", "pre_execution"]:
                # In execution phase, check message intent for specialist keywords
                message_lower = message.lower()

                # Awards keywords
                if any(word in message_lower for word in [
                    "award", "competition", "contest", "prize",
                    "scholarship application", "competition deadline"
                ]):
                    logger.info("Routing to Awards agent (keyword match)")
                    return AgentType.AWARDS

                # Extracurriculars keywords
                if any(word in message_lower for word in [
                    "activity", "extracurricular", "club", "ec", "leadership",
                    "volunteer", "sport", "team"
                ]):
                    logger.info("Routing to Extracurriculars agent (keyword match)")
                    return AgentType.EXTRACURRICULARS

                # Programs keywords
                if any(word in message_lower for word in [
                    "program", "summer", "camp", "internship", "research",
                    "course", "workshop"
                ]):
                    logger.info("Routing to Programs agent (keyword match)")
                    return AgentType.PROGRAMS

                # Scholarships keywords
                if any(word in message_lower for word in [
                    "scholarship", "financial aid", "money", "funding",
                    "grant", "tuition"
                ]):
                    logger.info("Routing to Scholarships agent (keyword match)")
                    return AgentType.SCHOLARSHIPS

                # Default to execution for general execution questions
                return AgentType.EXECUTION

            # Default routing
            logger.info("Using default routing to GamePlan")
            return AgentType.GAMEPLAN

        except Exception as e:
            logger.error(f"Error determining agent: {e}")
            # Safe default
            return AgentType.ASSESSMENT

    async def _load_context(
        self,
        agent: AgentType,
        additional_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Load relevant context for an agent

        Context includes:
        - Goal status (always)
        - Assessment data (for gameplan, execution, specialists)
        - GamePlan data (for execution, specialists)
        - Recent conversation history
        - Additional context passed in

        Args:
            agent: Agent type
            additional_context: Optional additional context

        Returns:
            Context dict
        """
        context = {}

        try:
            # Always load goal status
            context["goal_status"] = await self.goal_tracker.get_status()

            # Load conversation history
            context["recent_conversation"] = self.conversation_history[-5:]

            # Load agent-specific context
            if agent in [AgentType.GAMEPLAN, AgentType.EXECUTION]:
                # Need assessment data
                assessment_data = await self._get_assessment_context()
                if assessment_data:
                    context["assessment"] = assessment_data

            if agent == AgentType.EXECUTION:
                # Need gameplan data
                gameplan_data = await self._get_gameplan_context()
                if gameplan_data:
                    context["gameplan"] = gameplan_data

            if agent in [
                AgentType.AWARDS,
                AgentType.EXTRACURRICULARS,
                AgentType.PROGRAMS,
                AgentType.SCHOLARSHIPS
            ]:
                # Specialists need both assessment and gameplan
                assessment_data = await self._get_assessment_context()
                gameplan_data = await self._get_gameplan_context()

                if assessment_data:
                    context["assessment"] = assessment_data
                if gameplan_data:
                    context["gameplan"] = gameplan_data

            # Add additional context
            if additional_context:
                context.update(additional_context)

            logger.info(f"Loaded context for {agent.value}: {list(context.keys())}")
            return context

        except Exception as e:
            logger.error(f"Error loading context: {e}")
            return context

    async def _get_assessment_context(self) -> Optional[Dict[str, Any]]:
        """
        Load assessment context from memory

        Returns:
            Assessment data dict or None
        """
        try:
            # Get all facts from warm memory
            all_facts = await self.memory.warm.get_all_facts()

            if not all_facts:
                return None

            # Structure assessment data
            assessment_data = {
                "ivyscore": None,
                "gaps": [],
                "strengths": [],
                "weaknesses": [],
                "profile": {}
            }

            for fact in all_facts:
                category = fact.get("category", "")
                fact_type = fact.get("fact_type", "")
                value = fact.get("value")

                if category == "assessment" or fact_type in ["ivy_score", "gaps", "strengths", "weaknesses"]:
                    if "ivyscore" in str(fact_type).lower() or "ivy_score" in str(fact_type).lower():
                        try:
                            assessment_data["ivyscore"] = float(value) if value else None
                        except:
                            pass
                    elif "gap" in str(fact_type).lower():
                        if isinstance(value, list):
                            assessment_data["gaps"] = value
                    elif "strength" in str(fact_type).lower():
                        if isinstance(value, list):
                            assessment_data["strengths"] = value
                    elif "weakness" in str(fact_type).lower():
                        if isinstance(value, list):
                            assessment_data["weaknesses"] = value
                else:
                    assessment_data["profile"][fact_type or category] = value

            return assessment_data

        except Exception as e:
            logger.error(f"Error loading assessment context: {e}")
            return None

    async def _get_gameplan_context(self) -> Optional[Dict[str, Any]]:
        """
        Load gameplan context from memory

        Returns:
            GamePlan data dict or None
        """
        try:
            # Get gameplan facts from warm memory
            facts = await self.memory.warm.get_facts_by_category("gameplan")

            if not facts:
                return None

            # Structure gameplan data
            gameplan_data = {
                "roadmap": None,
                "priorities": [],
                "quarters": [],
                "timeline": None
            }

            for fact in facts:
                fact_type = fact.get("fact_type", "")
                value = fact.get("value")

                if "roadmap" in str(fact_type).lower():
                    gameplan_data["roadmap"] = value
                elif "priorit" in str(fact_type).lower():
                    if isinstance(value, list):
                        gameplan_data["priorities"] = value
                elif "quarter" in str(fact_type).lower():
                    if isinstance(value, list):
                        gameplan_data["quarters"] = value
                elif "timeline" in str(fact_type).lower():
                    gameplan_data["timeline"] = value

            return gameplan_data

        except Exception as e:
            logger.error(f"Error loading gameplan context: {e}")
            return None

    async def _check_handoff(
        self,
        current_agent: AgentType,
        response: Dict[str, Any]
    ) -> Optional[HandoffDecision]:
        """
        Check if agent should hand off to another agent

        Handoff triggers:
        1. Agent explicitly requests handoff (response['handoff_to'])
        2. Goal tracker indicates phase completion
        3. User message indicates need for different agent

        Args:
            current_agent: Current agent type
            response: Agent response

        Returns:
            HandoffDecision if handoff needed, None otherwise
        """
        try:
            # Check explicit handoff request from agent
            if response.get("handoff_to"):
                next_agent = AgentType(response["handoff_to"])

                return HandoffDecision(
                    should_handoff=True,
                    from_agent=current_agent,
                    to_agent=next_agent,
                    reason=response.get("handoff_reason", "Agent completed its task"),
                    context=response.get("handoff_context", {}),
                    automatic=response.get("handoff_automatic", True)
                )

            # Check goal tracker for automatic handoffs
            goal_status = await self.goal_tracker.get_status()

            # Assessment → GamePlan
            if (current_agent == AgentType.ASSESSMENT and
                goal_status.get("assessment_complete")):

                return HandoffDecision(
                    should_handoff=True,
                    from_agent=current_agent,
                    to_agent=AgentType.GAMEPLAN,
                    reason="Assessment complete. Ready to create your strategic roadmap!",
                    context=await self._get_assessment_context(),
                    automatic=False  # Require user confirmation
                )

            # GamePlan → Execution
            if (current_agent == AgentType.GAMEPLAN and
                goal_status.get("gameplan_created")):

                return HandoffDecision(
                    should_handoff=True,
                    from_agent=current_agent,
                    to_agent=AgentType.EXECUTION,
                    reason="GamePlan created. Let's start executing your 93-week roadmap!",
                    context=await self._get_gameplan_context(),
                    automatic=False  # Require user confirmation
                )

            # No handoff needed
            return None

        except Exception as e:
            logger.error(f"Error checking handoff: {e}")
            return None

    async def accept_handoff(
        self,
        handoff: HandoffDecision
    ) -> Dict[str, Any]:
        """
        Accept a pending handoff

        Args:
            handoff: HandoffDecision to accept

        Returns:
            Response dict with handoff acceptance status
        """
        try:
            logger.info(f"Accepting handoff from {handoff.from_agent.value} to {handoff.to_agent.value}")

            # Transfer context
            transferred_context = self.context_transfer.transfer(
                from_agent=handoff.from_agent,
                to_agent=handoff.to_agent,
                context=handoff.context
            )

            # Update current agent
            self.current_agent = handoff.to_agent

            # Clear pending handoff
            self.pending_handoff = None

            # Log handoff
            await self.memory.hot.store_conversation_turn(
                role="system",
                content=f"Handoff from {handoff.from_agent.value} to {handoff.to_agent.value}",
                metadata={
                    "handoff": True,
                    "from": handoff.from_agent.value,
                    "to": handoff.to_agent.value,
                    "reason": handoff.reason
                }
            )

            return {
                "success": True,
                "new_agent": handoff.to_agent.value,
                "context_transferred": list(transferred_context.keys()),
                "message": f"Successfully handed off to {handoff.to_agent.value}"
            }

        except Exception as e:
            logger.error(f"Error accepting handoff: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    async def decline_handoff(
        self,
        handoff: HandoffDecision
    ) -> Dict[str, Any]:
        """
        Decline a pending handoff (continue with current agent)

        Args:
            handoff: HandoffDecision to decline

        Returns:
            Response dict with decline status
        """
        try:
            logger.info(f"Declining handoff from {handoff.from_agent.value} to {handoff.to_agent.value}")

            # Clear pending handoff
            self.pending_handoff = None

            return {
                "success": True,
                "message": f"Continuing with {handoff.from_agent.value}"
            }

        except Exception as e:
            logger.error(f"Error declining handoff: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    async def get_agent_status(self) -> Dict[str, Any]:
        """
        Get status of all agents

        Returns:
            Status dict with agent states
        """
        try:
            goal_status = await self.goal_tracker.get_status()

            return {
                "current_agent": self.current_agent.value if self.current_agent else None,
                "current_phase": goal_status.get("current_phase"),
                "agents": {
                    "assessment": {
                        "status": "complete" if goal_status.get("assessment_complete") else "active",
                        "progress": 100 if goal_status.get("assessment_complete") else 0
                    },
                    "gameplan": {
                        "status": "complete" if goal_status.get("gameplan_created") else "pending",
                        "progress": 100 if goal_status.get("gameplan_created") else 0
                    },
                    "execution": {
                        "status": "active" if goal_status.get("execution_started") else "pending",
                        "progress": goal_status.get("weeks_completed", 0)
                    },
                    "specialists": {
                        "awards": {"status": "available", "progress": 0},
                        "extracurriculars": {"status": "available", "progress": 0},
                        "programs": {"status": "available", "progress": 0},
                        "scholarships": {"status": "available", "progress": 0}
                    }
                },
                "pending_handoff": self.pending_handoff.__dict__ if self.pending_handoff else None
            }

        except Exception as e:
            logger.error(f"Error getting agent status: {e}")
            return {
                "current_agent": None,
                "current_phase": "unknown",
                "agents": {},
                "error": str(e)
            }

    async def cleanup(self):
        """Cleanup resources"""
        try:
            # Cleanup all agents
            for agent in self.agents.values():
                if hasattr(agent, 'cleanup'):
                    await agent.cleanup()

            logger.info("Orchestrator cleanup complete")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
