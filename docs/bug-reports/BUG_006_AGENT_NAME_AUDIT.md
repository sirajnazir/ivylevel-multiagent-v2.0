# Bug #006 - Agent Name Audit

## Current State (ALL AGENTS BROKEN)

| Agent | Current agent_name | Expected by Registry | Status |
|-------|-------------------|---------------------|---------|
| AssessmentAgentV2 | `"Assessment Agent v2"` | `"assessment"` | ❌ BROKEN |
| GamePlanAgentV2 | `"GamePlanAgent"` | `"gameplan"` | ❌ BROKEN |
| ExecutionAgentV2 | `"ExecutionAgent"` | `"execution"` | ❌ BROKEN |
| AwardsAgentV2 | `"AwardsAgent"` | `"awards"` | ❌ BROKEN |
| ExtracurricularsAgentV2 | `"ExtracurricularsAgent"` | `"ecs"` | ❌ BROKEN |
| ProgramsAgentV2 | `"ProgramsAgent"` | `"programs"` | ❌ BROKEN |
| ScholarshipsAgentV2 | `"ScholarshipsAgent"` | `"scholarships"` | ❌ BROKEN |

## Registry Expectations

From `backend/intelligence/registry.py:138-148`:
```python
agent_types = {
    'assessment': ['TYPE-080', 'TYPE-081', ...],
    'gameplan': ['TYPE-001', 'TYPE-002', ...],
    'execution': [f'TYPE-{i:03d}' for i in range(49, 64)],
    'awards': ['TYPE-017', 'TYPE-022', ...],
    'ecs': ['TYPE-013', 'TYPE-014', ...],  # ← Note: "ecs" NOT "extracurriculars"!
    'programs': ['TYPE-028', 'TYPE-029', ...],
    'scholarships': ['TYPE-031', 'TYPE-032', ...],
}
```

## Required Fixes

All 7 agents need their `agent_name` parameter changed to match registry keys (lowercase, short form).

See BUG_REPORT_006 for detailed fix plan.
