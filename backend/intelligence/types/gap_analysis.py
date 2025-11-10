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
        """Execute gap analysis with prioritization

        Input:
            - student_gpa: float
            - sat_score: int (optional)
            - act_score: int (optional)
            - target_tier: str (e.g., 'ivy', 't20', 't50')
            - activities: List[Dict] (optional)
            - facts: List[Dict] (optional) - for profile extraction
            - grade: int (optional) - current grade level
            - student_id: str (optional)

        Output:
            - gaps: List[Dict] - prioritized gaps
            - p0_gaps: List[Dict] - critical gaps
            - p1_gaps: List[Dict] - high priority gaps
            - p2_gaps: List[Dict] - nice to have gaps
            - quick_wins: List[Dict] - gaps closable in < 3 months
            - blocking_gaps: List[Dict] - gaps that block other progress
            - action_timeline: Dict[str, List[str]] - month-by-month plan
            - overall_assessment: str
            - priority_order: List[str]
            - gap_count: int
        """
        gaps = []
        student_id = input_data.get('student_id', 'unknown')
        facts = input_data.get('facts', [])

        # Academic gap
        if input_data.get('student_gpa', 0) < 3.8:
            severity = self._calculate_severity(
                input_data.get('student_gpa', 0),
                3.8,
                input_data.get('target_tier', 't50')
            )
            gaps.append({
                'dimension': 'academic',
                'gap_type': 'gpa_improvement',
                'severity': severity,
                'current': input_data.get('student_gpa', 0),
                'target': 3.8,
                'gap': 3.8 - input_data.get('student_gpa', 0),
                'description': f"GPA gap: {input_data.get('student_gpa', 0)} → 3.8",
                'recommendation': self._get_academic_recommendation(severity)
            })

        # Test score gap (SAT)
        if 'sat_score' in input_data and input_data['sat_score'] < 1450:
            gaps.append({
                'dimension': 'academic',
                'gap_type': 'test_score',
                'test_type': 'SAT',
                'severity': 'high' if input_data['sat_score'] < 1350 else 'medium',
                'current': input_data['sat_score'],
                'target': 1450,
                'gap': 1450 - input_data['sat_score'],
                'description': f"SAT gap: {input_data['sat_score']} → 1450",
                'recommendation': 'Focus on SAT prep with targeted practice'
            })

        # Activity gap (simplified)
        activities = input_data.get('activities', [])
        if len(activities) < 3:
            gaps.append({
                'dimension': 'activities',
                'gap_type': 'activity_depth',
                'severity': 'high',
                'current': len(activities),
                'target': 5,
                'gap': 5 - len(activities),
                'description': f"Activity gap: {len(activities)} activities → 5 activities",
                'recommendation': 'Build portfolio with quality activities'
            })

        # NEW: Call TYPE-086 for prioritization if gaps exist
        if len(gaps) > 0:
            # Get student context
            student_context = {
                "grade": input_data.get("grade", 11),
                "target_tier": input_data.get("target_tier", "t20")
            }

            current_profile = {
                "gpa": self._extract_gpa(facts) if facts else input_data.get('student_gpa', 0),
                "test_score": self._extract_test_score(facts) if facts else input_data.get('sat_score', 0),
                "activities": self._count_activities(facts) if facts else len(activities)
            }

            # Use TYPE-086 to prioritize (if available)
            try:
                from backend.intelligence.types.gap_priority_analyzer import GapPriorityAnalyzer
                prioritizer = GapPriorityAnalyzer()

                priority_result = await prioritizer.execute({
                    "gaps": gaps,
                    "student_context": student_context,
                    "current_profile": current_profile,
                    "target_tier": student_context["target_tier"],
                    "student_id": student_id
                })

                priority_data = priority_result.get("data", {})

                # Overall assessment
                overall = self._synthesize(gaps)

                # Priority order
                priority = self._prioritize_gaps(priority_data.get("prioritized_gaps", gaps))

                return {
                    'triggered': True,
                    'gaps': priority_data.get("prioritized_gaps", gaps),
                    'p0_gaps': priority_data.get("p0_gaps", []),
                    'p1_gaps': priority_data.get("p1_gaps", []),
                    'p2_gaps': priority_data.get("p2_gaps", []),
                    'unclosable_gaps': priority_data.get("unclosable_gaps", []),
                    'quick_wins': priority_data.get("quick_wins", []),
                    'blocking_gaps': priority_data.get("blocking_gaps", []),
                    'action_timeline': priority_data.get("action_timeline", {}),
                    'overall_assessment': overall,
                    'priority_order': priority,
                    'gap_count': len(gaps),
                    'months_remaining': priority_data.get("months_remaining", 12)
                }
            except ImportError:
                # TYPE-086 not available, return basic gaps
                overall = self._synthesize(gaps)
                priority = self._prioritize_gaps(gaps)

                return {
                    'triggered': True,
                    'gaps': gaps,
                    'overall_assessment': overall,
                    'priority_order': priority,
                    'gap_count': len(gaps)
                }
        else:
            # No gaps
            return {
                'triggered': True,
                'gaps': [],
                'p0_gaps': [],
                'p1_gaps': [],
                'p2_gaps': [],
                'unclosable_gaps': [],
                'quick_wins': [],
                'blocking_gaps': [],
                'action_timeline': {},
                'overall_assessment': "No significant gaps identified - on track for target tier",
                'priority_order': [],
                'gap_count': 0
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

    def _extract_gpa(self, facts: List[Dict]) -> float:
        """Extract GPA from facts"""
        import re

        gpa_facts = [f for f in facts if 'gpa' in str(f.get('value', '')).lower()]
        if gpa_facts:
            try:
                gpa_str = str(gpa_facts[0].get('value', '0'))
                match = re.search(r'(\d+\.?\d*)', gpa_str)
                if match:
                    return float(match.group(1))
            except:
                pass
        return 0.0

    def _extract_test_score(self, facts: List[Dict]) -> int:
        """Extract test score (SAT/ACT) from facts"""
        import re

        # Look for SAT score (typically 1000-1600)
        sat_facts = [f for f in facts if 'sat' in str(f.get('value', '')).lower()]
        if sat_facts:
            try:
                sat_str = str(sat_facts[0].get('value', '0'))
                match = re.search(r'(\d{3,4})', sat_str)
                if match:
                    score = int(match.group(1))
                    if 400 <= score <= 1600:  # Valid SAT range
                        return score
            except:
                pass

        # Look for ACT score (typically 1-36, convert to SAT equivalent)
        act_facts = [f for f in facts if 'act' in str(f.get('value', '')).lower()]
        if act_facts:
            try:
                act_str = str(act_facts[0].get('value', '0'))
                match = re.search(r'(\d{1,2})', act_str)
                if match:
                    act_score = int(match.group(1))
                    if 1 <= act_score <= 36:  # Valid ACT range
                        # Convert ACT to SAT (approximate)
                        act_to_sat = {
                            36: 1600, 35: 1560, 34: 1520, 33: 1480, 32: 1440,
                            31: 1400, 30: 1360, 29: 1320, 28: 1280, 27: 1240,
                            26: 1200, 25: 1160, 24: 1120, 23: 1080, 22: 1040,
                            21: 1000, 20: 960, 19: 920, 18: 880, 17: 840,
                            16: 800, 15: 760, 14: 720, 13: 680, 12: 640,
                            11: 600, 10: 560, 9: 520
                        }
                        return act_to_sat.get(act_score, 0)
            except:
                pass

        return 0

    def _count_activities(self, facts: List[Dict]) -> int:
        """Count extracurricular activities from facts"""
        activity_facts = [
            f for f in facts
            if f.get('category') == 'activities' or
               'activity' in str(f.get('category', '')).lower() or
               'extracurricular' in str(f.get('value', '')).lower()
        ]
        return len(activity_facts)
