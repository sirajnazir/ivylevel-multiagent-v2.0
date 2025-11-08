"""TYPE-082: Gap Analysis Engine

Identifies gaps between student's current state and target college tier.
Translated from v36.2 TypeScript implementation.
"""

from typing import Dict, List, Any
from backend.intelligence.types.base import BaseIntelligenceType

class GapAnalysisEngine(BaseIntelligenceType):
    """TYPE-082: Gap Analysis Engine"""

    def __init__(self):
        super().__init__(
            type_code="TYPE-082",
            name="Gap Analysis Engine",
            description="Identifies gaps between current state and target tier"
        )

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute gap analysis

        Input:
            - student_gpa: float
            - sat_score: int (optional)
            - act_score: int (optional)
            - target_tier: str (e.g., 'ivy', 't20', 't50')
            - activities: List[Dict] (optional)

        Output:
            - gaps: List[Dict]
            - overall_assessment: str
            - priority_order: List[str]
        """
        gaps = []

        # Academic gap
        if input_data.get('student_gpa', 0) < 3.8:
            severity = self._calculate_severity(
                input_data.get('student_gpa', 0),
                3.8,
                input_data.get('target_tier', 't50')
            )
            gaps.append({
                'dimension': 'academic',
                'severity': severity,
                'current': input_data.get('student_gpa', 0),
                'target': 3.8,
                'gap': 3.8 - input_data.get('student_gpa', 0),
                'recommendation': self._get_academic_recommendation(severity)
            })

        # Test score gap (SAT)
        if 'sat_score' in input_data and input_data['sat_score'] < 1450:
            gaps.append({
                'dimension': 'test_scores',
                'test_type': 'SAT',
                'severity': 'high' if input_data['sat_score'] < 1350 else 'medium',
                'current': input_data['sat_score'],
                'target': 1450,
                'gap': 1450 - input_data['sat_score'],
                'recommendation': 'Focus on SAT prep with targeted practice'
            })

        # Activity gap (simplified)
        activities = input_data.get('activities', [])
        if len(activities) < 3:
            gaps.append({
                'dimension': 'extracurriculars',
                'severity': 'high',
                'current': len(activities),
                'target': 5,
                'gap': 5 - len(activities),
                'recommendation': 'Build portfolio with quality activities'
            })

        # Overall assessment
        overall = self._synthesize(gaps)

        # Priority order
        priority = self._prioritize_gaps(gaps)

        return {
            'gaps': gaps,
            'overall_assessment': overall,
            'priority_order': priority,
            'gap_count': len(gaps)
        }

    def _calculate_severity(self, current: float, target: float, tier: str) -> str:
        """Calculate gap severity based on tier"""
        gap = target - current

        if tier == 'ivy':
            if gap > 0.3:
                return 'critical'
            elif gap > 0.2:
                return 'high'
            elif gap > 0.1:
                return 'medium'
        elif tier == 't20':
            if gap > 0.4:
                return 'critical'
            elif gap > 0.3:
                return 'high'
            elif gap > 0.2:
                return 'medium'
        else:  # t50
            if gap > 0.5:
                return 'high'
            elif gap > 0.3:
                return 'medium'

        return 'low'

    def _get_academic_recommendation(self, severity: str) -> str:
        """Get recommendation based on severity"""
        recommendations = {
            'critical': 'Immediate focus on GPA improvement required - consider reducing ECs',
            'high': 'Prioritize GPA in next two quarters while maintaining activities',
            'medium': 'Maintain GPA trajectory with consistent effort',
            'low': 'GPA is on target, maintain current approach'
        }
        return recommendations.get(severity, 'Monitor GPA regularly')

    def _synthesize(self, gaps: List[Dict[str, Any]]) -> str:
        """Synthesize overall assessment"""
        if not gaps:
            return "No significant gaps identified - on track for target tier"

        critical_gaps = [g for g in gaps if g.get('severity') == 'critical']
        if critical_gaps:
            return f"Critical gaps require immediate attention ({len(critical_gaps)} critical)"

        high_gaps = [g for g in gaps if g.get('severity') == 'high']
        if len(high_gaps) >= 2:
            return f"Multiple high-priority gaps identified ({len(high_gaps)} high priority)"

        return "Manageable gaps with focused effort over next 2 quarters"

    def _prioritize_gaps(self, gaps: List[Dict[str, Any]]) -> List[str]:
        """Prioritize gaps by severity"""
        severity_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}

        sorted_gaps = sorted(
            gaps,
            key=lambda g: severity_order.get(g.get('severity', 'low'), 3)
        )

        return [g['dimension'] for g in sorted_gaps]
