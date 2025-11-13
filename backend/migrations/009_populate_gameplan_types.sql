-- Migration 009: Populate GamePlan Intelligence Types
-- Date: 2025-11-12
-- Types: TYPE-001 through TYPE-007 (6 types)
-- Source: Template-based initial implementation

-- TYPE-001: GamePlan Synthesis
INSERT INTO intelligence_type_registry (
    type_id,
    name,
    category,
    domain,
    description,
    components,
    source_data,
    coaching_fidelity_score,
    extraction_method,
    confidence_threshold,
    usage_count,
    success_count,
    active,
    version
) VALUES (
    'TYPE-001',
    'GamePlan Synthesis',
    'DOMAIN_SPECIFIC',
    'gameplan',
    'Synthesizes comprehensive 93-week roadmap from assessment data',
    '{
        "framework": {
            "name": "93-Week Roadmap Framework",
            "description": "Comprehensive planning from 9th grade through college apps",
            "mental_model": "Success = Right activities × Right timing × Right execution"
        },
        "tactics": [
            {
                "name": "Phase Sequencing",
                "description": "Order activities by dependency and timing",
                "steps": [
                    "Identify student current grade and graduation year",
                    "Map activities to optimal grade windows",
                    "Sequence by prerequisite dependencies",
                    "Account for school calendar constraints"
                ]
            },
            {
                "name": "Resource Allocation",
                "description": "Distribute time/energy across activities",
                "steps": [
                    "Calculate total available hours (168 hours/week framework)",
                    "Allocate to academics, ECs, rest, family",
                    "Ensure sustainable load (avoid burnout)",
                    "Build buffer for unexpected opportunities"
                ]
            },
            {
                "name": "Milestone Mapping",
                "description": "Define key checkpoints and deadlines",
                "steps": [
                    "Identify major deadlines (apps, tests, summer programs)",
                    "Set quarterly review points",
                    "Define success metrics per phase",
                    "Create contingency plans for delays"
                ]
            }
        ],
        "techniques": [
            "Backward planning from college app deadlines",
            "Critical path analysis for dependencies",
            "Time blocking with 168-hour framework",
            "Slack time insertion for flexibility",
            "Parent communication checkpoints",
            "Quarterly adjustment cycles"
        ],
        "chips": [
            "CHIP-001-ROADMAP-TEMPLATE",
            "CHIP-002-GRADE-WINDOWS",
            "CHIP-003-ACTIVITY-SEQUENCING",
            "CHIP-004-TIME-ALLOCATION-MATRIX"
        ]
    }'::jsonb,
    ARRAY['template_v1'],
    0.90,
    'template_based',
    0.80,
    0,
    0,
    true,
    '1.0.0'
);

-- TYPE-002: Weak Spot Prioritization
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-002',
    'Weak Spot Prioritization',
    'DOMAIN_SPECIFIC',
    'gameplan',
    'Prioritizes gaps by impact and feasibility',
    '{
        "framework": {
            "name": "Gap Impact Matrix",
            "description": "Score gaps by (impact × feasibility) to prioritize",
            "mental_model": "Fix highest-leverage gaps first"
        },
        "tactics": [
            {
                "name": "Impact Scoring",
                "description": "Quantify how much gap hurts college chances",
                "steps": [
                    "Assess gap severity (critical/important/nice-to-have)",
                    "Evaluate visibility to admissions officers",
                    "Consider competitiveness tier impact",
                    "Factor in student archetype fit"
                ]
            },
            {
                "name": "Feasibility Assessment",
                "description": "Determine how realistic gap closure is",
                "steps": [
                    "Calculate time required",
                    "Assess resource availability",
                    "Evaluate student capacity and interest",
                    "Consider external dependencies"
                ]
            },
            {
                "name": "Priority Ranking",
                "description": "Order gaps by (impact × feasibility) score",
                "steps": [
                    "Calculate composite score per gap",
                    "Rank from highest to lowest",
                    "Group into must-fix / should-fix / nice-to-fix",
                    "Allocate roadmap resources accordingly"
                ]
            }
        ],
        "techniques": [
            "Impact-feasibility matrix (2x2 quadrants)",
            "Weighted scoring algorithm",
            "Dependency chain analysis",
            "Time-to-close estimation",
            "Risk-adjusted prioritization"
        ],
        "chips": [
            "CHIP-010-GAP-IMPACT-SCORES",
            "CHIP-011-FEASIBILITY-RUBRIC",
            "CHIP-012-PRIORITY-MATRIX"
        ]
    }'::jsonb,
    ARRAY['template_v1'],
    0.88,
    'template_based',
    0.80,
    0,
    0,
    true,
    '1.0.0'
);

-- TYPE-003: Timeline Architecture
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-003',
    'Timeline Architecture',
    'DOMAIN_SPECIFIC',
    'gameplan',
    'Structures activities across 93-week timeline with optimal sequencing',
    '{
        "framework": {
            "name": "93-Week Timeline Framework",
            "description": "Right activity at right time = maximum impact",
            "mental_model": "Timing is everything"
        },
        "tactics": [
            {
                "name": "Grade Window Mapping",
                "description": "Assign activities to optimal grade windows",
                "steps": [
                    "9th grade: Foundation building",
                    "10th grade: Exploration and depth",
                    "11th grade: Spike development and testing",
                    "12th grade: Applications and maintenance"
                ]
            },
            {
                "name": "Seasonal Optimization",
                "description": "Leverage school calendar for maximum impact",
                "steps": [
                    "Summer: Intensive programs and projects",
                    "School year: Sustained activities and academics",
                    "Holiday breaks: Test prep and application work"
                ]
            },
            {
                "name": "Deadline Cascading",
                "description": "Work backward from final deadlines",
                "steps": [
                    "Start with college application deadlines",
                    "Add buffer time for unexpected delays",
                    "Account for dependencies between activities",
                    "Create milestone checkpoints"
                ]
            }
        ],
        "techniques": [
            "Critical path method",
            "Gantt chart visualization",
            "Buffer insertion",
            "Parallel vs sequential activity planning"
        ],
        "chips": [
            "CHIP-020-TIMELINE-TEMPLATE",
            "CHIP-021-GRADE-WINDOWS",
            "CHIP-022-DEADLINE-CASCADE"
        ]
    }'::jsonb,
    ARRAY['template_v1'],
    0.89,
    'template_based',
    0.80,
    0,
    0,
    true,
    '1.0.0'
);

-- TYPE-004: Multi-Path Convergence
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-004',
    'Multi-Path Convergence',
    'DOMAIN_SPECIFIC',
    'gameplan',
    'Creates multiple pathways to success with convergence points',
    '{
        "framework": {
            "name": "Multi-Path Strategy Framework",
            "description": "Multiple routes increase success probability",
            "mental_model": "Always have a Plan B (and C)"
        },
        "tactics": [
            {
                "name": "Path Identification",
                "description": "Define primary, secondary, and tertiary paths",
                "steps": [
                    "Primary path: Main strategy (highest probability)",
                    "Secondary path: Backup plan (different approach)",
                    "Tertiary path: Contingency (if all else fails)"
                ]
            },
            {
                "name": "Convergence Planning",
                "description": "Identify points where paths meet",
                "steps": [
                    "Find common milestones across paths",
                    "Set decision points for path switching",
                    "Define criteria for path selection"
                ]
            },
            {
                "name": "Resource Distribution",
                "description": "Allocate effort across multiple paths",
                "steps": [
                    "Primary path: 60% of resources",
                    "Secondary path: 30% of resources",
                    "Tertiary path: 10% of resources"
                ]
            }
        ],
        "techniques": [
            "Scenario planning",
            "Decision tree analysis",
            "Risk mitigation",
            "Optionality preservation"
        ],
        "chips": [
            "CHIP-030-PATH-TEMPLATES",
            "CHIP-031-CONVERGENCE-POINTS",
            "CHIP-032-SWITCHING-CRITERIA"
        ]
    }'::jsonb,
    ARRAY['template_v1'],
    0.87,
    'template_based',
    0.80,
    0,
    0,
    true,
    '1.0.0'
);

-- TYPE-006: Quarterly Adaptation
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-006',
    'Quarterly Adaptation',
    'DOMAIN_SPECIFIC',
    'gameplan',
    'Reviews and adjusts roadmap every 12 weeks based on progress',
    '{
        "framework": {
            "name": "12-Week Adaptation Cycle",
            "description": "Plan quarterly, adjust quarterly, stay on track",
            "mental_model": "Rigid plans fail, adaptive plans succeed"
        },
        "tactics": [
            {
                "name": "Progress Review",
                "description": "Assess what happened vs what was planned",
                "steps": [
                    "Calculate completion rate for planned activities",
                    "Identify delays, blockers, and unexpected wins",
                    "Celebrate successes and learn from setbacks"
                ]
            },
            {
                "name": "Context Reassessment",
                "description": "Check if assumptions still hold",
                "steps": [
                    "Review external changes (school, family, opportunities)",
                    "Reassess student capacity and motivation",
                    "Update target schools if needed"
                ]
            },
            {
                "name": "Plan Adjustment",
                "description": "Modify roadmap based on reality",
                "steps": [
                    "Revise timeline if significantly behind/ahead",
                    "Re-prioritize gaps based on new information",
                    "Reallocate resources to highest-impact activities"
                ]
            }
        ],
        "techniques": [
            "Retrospective analysis",
            "Forward planning",
            "Priority re-ranking",
            "Stakeholder realignment"
        ],
        "chips": [
            "CHIP-040-QUARTERLY-REVIEW-TEMPLATE",
            "CHIP-041-ADJUSTMENT-TRIGGERS",
            "CHIP-042-RE-PLANNING-GUIDE"
        ]
    }'::jsonb,
    ARRAY['template_v1'],
    0.86,
    'template_based',
    0.80,
    0,
    0,
    true,
    '1.0.0'
);

-- TYPE-007: Time Mathematician
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-007',
    'Time Mathematician',
    'DOMAIN_SPECIFIC',
    'gameplan',
    'Calculates precise time requirements using 168-hour framework',
    '{
        "framework": {
            "name": "168-Hour Week Framework",
            "description": "Everyone has 168 hours/week - allocate wisely",
            "mental_model": "Time is the ultimate constraint"
        },
        "tactics": [
            {
                "name": "Time Inventory",
                "description": "Calculate available discretionary hours",
                "steps": [
                    "Fixed commitments: sleep (56h), school (40h), meals (14h)",
                    "Remaining discretionary: ~58 hours/week",
                    "Account for seasonal variations (finals, breaks)",
                    "Include hidden time (commute, prep, recovery)"
                ]
            },
            {
                "name": "Activity Costing",
                "description": "Estimate true time cost per activity",
                "steps": [
                    "Direct time: actual activity hours",
                    "Indirect time: travel, prep, recovery",
                    "Learning curve: initial vs steady-state time",
                    "Mental load: cognitive demand factor"
                ]
            },
            {
                "name": "Load Balancing",
                "description": "Ensure sustainable total commitment",
                "steps": [
                    "Sum all activity time costs",
                    "Compare to available discretionary hours",
                    "Flag overload if total > 90% of available time",
                    "Build in 10-15% buffer for unexpected events"
                ]
            }
        ],
        "techniques": [
            "Time blocking",
            "Capacity planning",
            "Buffer insertion",
            "Overload detection",
            "Sustainable pace calculation"
        ],
        "chips": [
            "CHIP-050-168-HOUR-TEMPLATE",
            "CHIP-051-ACTIVITY-TIME-COSTS",
            "CHIP-052-LOAD-BALANCING-RULES"
        ]
    }'::jsonb,
    ARRAY['template_v1'],
    0.91,
    'template_based',
    0.80,
    0,
    0,
    true,
    '1.0.0'
);

-- Verification query
SELECT
    type_id,
    name,
    coaching_fidelity_score,
    active
FROM intelligence_type_registry
WHERE domain = 'gameplan'
ORDER BY type_id;
