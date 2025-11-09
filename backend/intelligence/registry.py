"""Intelligence Type Registry

Central registry for all 46 intelligence types.
"""

from typing import Dict, Optional
from backend.intelligence.types.base import BaseIntelligenceType
from backend.intelligence.types.gap_analysis import GapAnalysisEngine
from backend.intelligence.types.fact_extractor import FactExtractor
from backend.intelligence.types.four_phase_flow import FourPhaseFlow
from backend.intelligence.types.ivy_score_calculation import IvyScoreCalculation
from backend.intelligence.types.potential_indicator_extraction import PotentialIndicatorExtraction
from backend.intelligence.types.gap_priority_analyzer import GapPriorityAnalyzer
from backend.intelligence.types.gameplan_synthesis import GamePlanSynthesis
from backend.intelligence.types.student_state_evaluation import StudentStateEvaluation
from backend.intelligence.types.gap_closing_orchestrator import GapClosingOrchestrator
from backend.intelligence.types.decision_intelligence import DecisionIntelligence
from backend.intelligence.types.state_change_detector import StateChangeDetector
from backend.intelligence.types.plan_adjustment_engine import PlanAdjustmentEngine
from backend.intelligence.types.award_opportunity_detection import AwardOpportunityDetection
from backend.intelligence.types.award_application_strategy import AwardApplicationStrategy
from backend.intelligence.types.award_essay_guidance import AwardEssayGuidance
from backend.intelligence.types.award_timeline_management import AwardTimelineManagement
from backend.intelligence.types.award_impact_assessment import AwardImpactAssessment
from backend.intelligence.types.award_portfolio_builder import AwardPortfolioBuilder
from backend.intelligence.types.award_recommendation_engine import AwardRecommendationEngine
from backend.intelligence.types.question_flow_controller import QuestionFlowController
from backend.intelligence.types.response_analyzer import ResponseAnalyzer
from backend.intelligence.types.assessment_quality_gate import AssessmentQualityGate
from backend.intelligence.types.ec_discovery import ECDiscovery
from backend.intelligence.types.ec_impact_assessment import ECImpactAssessment
from backend.intelligence.types.ec_timeline_management import ECTimelineManagement
from backend.intelligence.types.ec_portfolio_builder import ECPortfolioBuilder
from backend.intelligence.types.ec_strategic_guidance import ECStrategicGuidance
from backend.intelligence.types.ec_narrative_development import ECNarrativeDevelopment
from backend.intelligence.types.program_discovery import ProgramDiscovery
from backend.intelligence.types.program_application_strategy import ProgramApplicationStrategy
from backend.intelligence.types.program_impact_assessment import ProgramImpactAssessment
from backend.intelligence.types.scholarship_discovery import ScholarshipDiscovery
from backend.intelligence.types.scholarship_application_strategy import ScholarshipApplicationStrategy
from backend.intelligence.types.scholarship_impact_assessment import ScholarshipImpactAssessment
from backend.intelligence.types.essay_topic_selection import EssayTopicSelection
from backend.intelligence.types.essay_outline_development import EssayOutlineDevelopment
from backend.intelligence.types.essay_draft_review import EssayDraftReview
from backend.intelligence.types.essay_revision_guidance import EssayRevisionGuidance
from backend.intelligence.types.essay_polish_finalize import EssayPolishFinalize
from backend.intelligence.types.essay_portfolio_management import EssayPortfolioManagement
from backend.intelligence.types.application_timeline_management import ApplicationTimelineManagement
from backend.intelligence.types.application_checklist_generation import ApplicationChecklistGeneration
from backend.intelligence.types.application_status_tracking import ApplicationStatusTracking
from backend.intelligence.types.supplemental_essay_matching import SupplementalEssayMatching
from backend.intelligence.types.application_submission_verification import ApplicationSubmissionVerification
from backend.intelligence.types.application_portfolio_overview import ApplicationPortfolioOverview

class IntelligenceRegistry:
    """Registry for all intelligence types"""

    def __init__(self):
        self.types: Dict[str, BaseIntelligenceType] = {}
        self._register_all_types()

    def _register_all_types(self):
        """Register all intelligence types"""
        # Register GamePlan Agent types
        self.register(GamePlanSynthesis())     # TYPE-001
        self.register(StudentStateEvaluation())    # TYPE-002
        self.register(GapClosingOrchestrator())    # TYPE-003
        self.register(DecisionIntelligence())      # TYPE-004
        self.register(StateChangeDetector())       # TYPE-006
        self.register(PlanAdjustmentEngine())      # TYPE-007

        # Register Awards Agent types
        self.register(AwardOpportunityDetection())  # TYPE-017
        self.register(AwardApplicationStrategy())    # TYPE-022
        self.register(AwardEssayGuidance())          # TYPE-023
        self.register(AwardTimelineManagement())     # TYPE-024
        self.register(AwardImpactAssessment())       # TYPE-025
        self.register(AwardPortfolioBuilder())       # TYPE-026
        self.register(AwardRecommendationEngine())   # TYPE-027

        # Register Assessment Agent types
        self.register(FourPhaseFlow())         # TYPE-080
        self.register(IvyScoreCalculation())   # TYPE-081
        self.register(GapAnalysisEngine())     # TYPE-082
        self.register(PotentialIndicatorExtraction())  # TYPE-083
        self.register(QuestionFlowController())        # TYPE-084
        self.register(FactExtractor())         # TYPE-085
        self.register(GapPriorityAnalyzer())   # TYPE-086
        self.register(ResponseAnalyzer())      # TYPE-087
        self.register(AssessmentQualityGate()) # TYPE-088

        # Register ECs Agent types
        self.register(ECDiscovery())           # TYPE-013
        self.register(ECImpactAssessment())    # TYPE-014
        self.register(ECTimelineManagement())  # TYPE-015
        self.register(ECPortfolioBuilder())    # TYPE-016
        # TYPE-017 shared with Awards Agent (AwardOpportunityDetection)
        self.register(ECStrategicGuidance())   # TYPE-018
        self.register(ECNarrativeDevelopment())  # TYPE-019

        # Register Programs Agent types
        self.register(ProgramDiscovery())              # TYPE-028
        self.register(ProgramApplicationStrategy())    # TYPE-029
        self.register(ProgramImpactAssessment())       # TYPE-030

        # Register Scholarships Agent types
        self.register(ScholarshipDiscovery())          # TYPE-031
        self.register(ScholarshipApplicationStrategy()) # TYPE-032
        self.register(ScholarshipImpactAssessment())   # TYPE-033

        # Register Essays Agent types
        self.register(EssayTopicSelection())           # TYPE-034
        self.register(EssayOutlineDevelopment())       # TYPE-035
        self.register(EssayDraftReview())              # TYPE-036
        self.register(EssayRevisionGuidance())         # TYPE-037
        self.register(EssayPolishFinalize())           # TYPE-038
        self.register(EssayPortfolioManagement())      # TYPE-039

        # Register Applications Agent types
        self.register(ApplicationTimelineManagement())     # TYPE-040
        self.register(ApplicationChecklistGeneration())    # TYPE-041
        self.register(ApplicationStatusTracking())         # TYPE-042
        self.register(SupplementalEssayMatching())         # TYPE-043
        self.register(ApplicationSubmissionVerification()) # TYPE-044
        self.register(ApplicationPortfolioOverview())      # TYPE-045

    def register(self, intelligence_type: BaseIntelligenceType):
        """Register an intelligence type"""
        self.types[intelligence_type.type_code] = intelligence_type

    def get(self, type_code: str) -> Optional[BaseIntelligenceType]:
        """Get intelligence type by code"""
        return self.types.get(type_code)

    def get_by_agent(self, agent_name: str) -> Dict[str, BaseIntelligenceType]:
        """Get all intelligence types for an agent"""
        # Mapping of agents to their intelligence types
        agent_types = {
            'assessment': ['TYPE-080', 'TYPE-081', 'TYPE-082', 'TYPE-083', 'TYPE-084', 'TYPE-085', 'TYPE-086', 'TYPE-087', 'TYPE-088'],
            'gameplan': ['TYPE-001', 'TYPE-002', 'TYPE-003', 'TYPE-004', 'TYPE-006', 'TYPE-007'],
            'execution': [f'TYPE-{i:03d}' for i in range(49, 64)],  # TYPE-049 through TYPE-063
            'awards': ['TYPE-017', 'TYPE-022', 'TYPE-023', 'TYPE-024', 'TYPE-025', 'TYPE-026', 'TYPE-027'],
            'ecs': ['TYPE-013', 'TYPE-014', 'TYPE-015', 'TYPE-016', 'TYPE-017', 'TYPE-019'],
            'programs': ['TYPE-028', 'TYPE-029', 'TYPE-030'],
            'scholarships': ['TYPE-031', 'TYPE-032', 'TYPE-033'],
            'essays': ['TYPE-034', 'TYPE-035', 'TYPE-036', 'TYPE-037', 'TYPE-038', 'TYPE-039'],
            'applications': ['TYPE-040', 'TYPE-041', 'TYPE-042', 'TYPE-043', 'TYPE-044', 'TYPE-045'],
        }

        type_codes = agent_types.get(agent_name, [])
        return {code: self.types[code] for code in type_codes if code in self.types}

    def list_all(self) -> Dict[str, Dict[str, str]]:
        """List all registered types"""
        return {
            code: intel_type.get_info()
            for code, intel_type in self.types.items()
        }

# Global registry instance
intelligence_registry = IntelligenceRegistry()
