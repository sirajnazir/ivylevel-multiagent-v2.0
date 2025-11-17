"""
Agent-specific adapters for EQ Enhancement Service
Provides backward-compatible integration for all agents
"""

from typing import Optional, Dict, Any
import logging
from datetime import datetime
from .eq_enhancement_service import (
    EQEnhancementService,
    EQEnhancementRequest,
    EQEnhancementResponse,
    EQContext,
    AgentType,
    SessionType,
    Coach,
    get_eq_enhancement_service
)

logger = logging.getLogger(__name__)

class EQAgentAdapter:
    """
    Base adapter for agent integration
    Each agent can extend this for custom behavior
    """

    def __init__(self, agent_type: AgentType, db_conn=None):
        self.agent_type = agent_type
        self.service = get_eq_enhancement_service(db_conn)
        self.default_coach = Coach.JENNY
        self.enabled = True  # Feature flag

    async def enhance_response(
        self,
        base_content: str,
        student_message: str,
        student_id: str,
        session_id: Optional[str] = None,
        phase: int = 1,
        layer: int = 1,
        facts_collected: int = 0,
        **kwargs
    ) -> str:
        """
        Simplified interface for agents

        Args:
            base_content: Raw question/response from agent
            student_message: What student just said
            student_id: Student identifier
            session_id: Session identifier (auto-generated if not provided)
            phase: Current phase (1-4)
            layer: Current layer
            facts_collected: Number of facts collected
            **kwargs: Additional context

        Returns:
            Enhanced response string
        """

        # Feature flag check
        if not self.enabled:
            logger.debug(f"[EQ_ADAPTER] Enhancement disabled for {self.agent_type.value}")
            return base_content

        # Auto-generate session_id if not provided
        if not session_id:
            session_id = f"{student_id}_{self.agent_type.value}_{datetime.now().strftime('%Y%m%d')}"

        # Determine session type
        session_type = self._infer_session_type(kwargs)

        # Build context
        context = EQContext(
            agent_type=self.agent_type,
            session_type=session_type,
            coach=kwargs.get('coach', self.default_coach),
            student_id=student_id,
            session_id=session_id,
            phase=phase,
            layer=layer,
            week=kwargs.get('week'),
            parent_present=kwargs.get('parent_present', False),
            crisis_mode=kwargs.get('crisis_mode', False),
            celebration_due=kwargs.get('celebration_due', False),
            facts_collected=facts_collected,
            conversation_turn=kwargs.get('turn', 0),
            last_student_message=student_message,
            metadata=kwargs.get('metadata', {})
        )

        # Build request
        request = EQEnhancementRequest(
            base_content=base_content,
            context=context,
            student_message=student_message,
            request_id=kwargs.get('request_id'),
            skip_enhancement=kwargs.get('skip_enhancement', False),
            force_cues=kwargs.get('force_cues'),
            avoid_cues=kwargs.get('avoid_cues')
        )

        try:
            # Call service
            response = await self.service.enhance(request)

            # Log telemetry
            self._log_telemetry(response)

            return response.enhanced_content

        except Exception as e:
            logger.error(f"[EQ_ADAPTER] Enhancement failed for {self.agent_type.value}: {e}")
            return base_content  # Fallback to original

    def _infer_session_type(self, kwargs: Dict) -> SessionType:
        """Infer session type from context"""
        if kwargs.get('crisis_mode'):
            return SessionType.CRISIS_NAVIGATION
        elif kwargs.get('parent_present'):
            return SessionType.PARENT_UPDATE
        elif kwargs.get('celebration_due'):
            return SessionType.CELEBRATION_SESSION
        elif kwargs.get('is_initial'):
            return SessionType.INITIAL_ASSESSMENT
        else:
            return SessionType.WEEKLY_CHECKIN

    def _log_telemetry(self, response: EQEnhancementResponse):
        """Log enhancement telemetry"""
        logger.info(
            f"[EQ_ADAPTER] Enhanced: agent={self.agent_type.value}, "
            f"time={response.enhancement_time_ms}ms, "
            f"warmth={response.warmth_score:.2f}, "
            f"celebration_rate={response.celebration_rate:.2f}"
        )

    def set_enabled(self, enabled: bool):
        """Enable/disable EQ enhancement (feature flag)"""
        self.enabled = enabled
        logger.info(f"[EQ_ADAPTER] EQ enhancement {['disabled', 'enabled'][enabled]} for {self.agent_type.value}")

    def set_default_coach(self, coach: Coach):
        """Set default coach for this agent"""
        self.default_coach = coach

# ============================================================================
# AGENT-SPECIFIC ADAPTERS
# ============================================================================

class AssessmentAgentAdapter(EQAgentAdapter):
    """Adapter for Assessment Agent"""

    def __init__(self, db_conn=None):
        super().__init__(AgentType.ASSESSMENT, db_conn)

    def _infer_session_type(self, kwargs: Dict) -> SessionType:
        """Assessment-specific session type inference"""
        if kwargs.get('is_initial', True):
            return SessionType.INITIAL_ASSESSMENT
        return super()._infer_session_type(kwargs)

class GamePlanAgentAdapter(EQAgentAdapter):
    """Adapter for GamePlan Agent"""

    def __init__(self, db_conn=None):
        super().__init__(AgentType.GAMEPLAN, db_conn)

    def _infer_session_type(self, kwargs: Dict) -> SessionType:
        """GamePlan-specific session type inference"""
        if kwargs.get('is_strategy_session'):
            return SessionType.STRATEGY_SESSION
        return super()._infer_session_type(kwargs)

class ExecutionAgentAdapter(EQAgentAdapter):
    """Adapter for Execution Agent"""

    def __init__(self, db_conn=None):
        super().__init__(AgentType.EXECUTION, db_conn)

    def _infer_session_type(self, kwargs: Dict) -> SessionType:
        """Execution-specific session type inference"""
        if kwargs.get('is_review'):
            return SessionType.EXECUTION_REVIEW
        return SessionType.WEEKLY_CHECKIN

# Adapters for other agents
class AwardsAgentAdapter(EQAgentAdapter):
    def __init__(self, db_conn=None):
        super().__init__(AgentType.AWARDS, db_conn)

class ExtracurricularsAgentAdapter(EQAgentAdapter):
    def __init__(self, db_conn=None):
        super().__init__(AgentType.EXTRACURRICULARS, db_conn)

class ProgramsAgentAdapter(EQAgentAdapter):
    def __init__(self, db_conn=None):
        super().__init__(AgentType.PROGRAMS, db_conn)

class ScholarshipsAgentAdapter(EQAgentAdapter):
    def __init__(self, db_conn=None):
        super().__init__(AgentType.SCHOLARSHIPS, db_conn)
