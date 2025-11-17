-- Migration 012: Populate Extracurriculars Intelligence Types
-- Date: 2025-11-12
-- Types: TYPE-022 through TYPE-026, TYPE-044 (6 types)
-- Domain: extracurriculars (activity development and leadership)

-- TYPE-022: Activity Selection
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-022',
    'Activity Selection',
    'DOMAIN_SPECIFIC',
    'extracurriculars',
    'Guides strategic extracurricular selection',
    '{
        "framework": {"name": "Activity Selection Framework", "mental_model": "Depth over breadth"},
        "tactics": [
            {"name": "Interest Assessment", "steps": ["Identify genuine passions", "Evaluate sustainability", "Consider skill building"]},
            {"name": "Spike Development", "steps": ["Choose 1-2 core activities", "Plan for leadership trajectory", "Build depth over time"]},
            {"name": "Portfolio Balance", "steps": ["Academic + non-academic mix", "Individual + team activities", "Service + achievement"]}
        ],
        "techniques": ["Interest inventory", "Spike identification", "Portfolio design", "Commitment planning"],
        "chips": ["CHIP-170-INTEREST-INVENTORY", "CHIP-171-SPIKE-PLANNER", "CHIP-172-PORTFOLIO-DESIGNER"]
    }'::jsonb,
    ARRAY['template_v1'], 0.88, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-023: Leadership Development
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-023',
    'Leadership Development',
    'DOMAIN_SPECIFIC',
    'extracurriculars',
    'Builds path to leadership roles',
    '{
        "framework": {"name": "Leadership Trajectory Framework", "mental_model": "Leadership earned, not given"},
        "tactics": [
            {"name": "Role Progression", "steps": ["Start as member", "Become valued contributor", "Rise to leadership"]},
            {"name": "Value Creation", "steps": ["Solve real problems", "Show initiative", "Build relationships"]},
            {"name": "Visibility Building", "steps": ["Communicate contributions", "Seek mentorship", "Position for elections/appointments"]}
        ],
        "techniques": ["Progression planning", "Value demonstration", "Relationship building", "Strategic positioning"],
        "chips": ["CHIP-180-ROLE-LADDER", "CHIP-181-VALUE-TRACKER", "CHIP-182-VISIBILITY-BUILDER"]
    }'::jsonb,
    ARRAY['template_v1'], 0.87, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-024: Impact Amplification
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-024',
    'Impact Amplification',
    'DOMAIN_SPECIFIC',
    'extracurriculars',
    'Maximizes measurable activity impact',
    '{
        "framework": {"name": "Impact Maximization Framework", "mental_model": "Document and amplify"},
        "tactics": [
            {"name": "Impact Measurement", "steps": ["Define success metrics", "Track quantifiable results", "Document achievements"]},
            {"name": "Scale Strategy", "steps": ["Start small, prove concept", "Grow systematically", "Multiply impact"]},
            {"name": "Storytelling", "steps": ["Frame impact narratively", "Use before/after", "Quantify results"]}
        ],
        "techniques": ["Metrics definition", "Scale planning", "Impact documentation", "Narrative framing"],
        "chips": ["CHIP-190-IMPACT-METRICS", "CHIP-191-SCALE-PLANNER", "CHIP-192-STORY-FORMATTER"]
    }'::jsonb,
    ARRAY['template_v1'], 0.89, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-025: Time Optimization
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-025',
    'Time Optimization',
    'DOMAIN_SPECIFIC',
    'extracurriculars',
    'Optimizes time investment across activities',
    '{
        "framework": {"name": "Activity Time Framework", "mental_model": "ROI on every hour"},
        "tactics": [
            {"name": "Time Audit", "steps": ["Track actual time spent", "Compare to perceived value", "Identify inefficiencies"]},
            {"name": "Priority Allocation", "steps": ["Rank activities by importance", "Allocate time proportionally", "Cut low-value activities"]},
            {"name": "Efficiency Gains", "steps": ["Batch similar tasks", "Reduce travel time", "Streamline processes"]}
        ],
        "techniques": ["Time tracking", "ROI analysis", "Priority ranking", "Efficiency optimization"],
        "chips": ["CHIP-200-TIME-TRACKER", "CHIP-201-ROI-CALCULATOR", "CHIP-202-EFFICIENCY-GUIDE"]
    }'::jsonb,
    ARRAY['template_v1'], 0.86, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-026: Activity Narrative
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-026',
    'Activity Narrative',
    'DOMAIN_SPECIFIC',
    'extracurriculars',
    'Crafts compelling activity descriptions',
    '{
        "framework": {"name": "Activity Description Framework", "mental_model": "Show, dont just tell"},
        "tactics": [
            {"name": "Description Crafting", "steps": ["Start with action verbs", "Quantify impact", "Show leadership"]},
            {"name": "Narrative Arc", "steps": ["Problem identified", "Action taken", "Result achieved"]},
            {"name": "Differentiation", "steps": ["Highlight unique aspects", "Show progression", "Demonstrate depth"]}
        ],
        "techniques": ["Action verb usage", "Impact quantification", "Narrative structure", "Differentiation"],
        "chips": ["CHIP-210-ACTION-VERBS", "CHIP-211-IMPACT-QUANTIFIER", "CHIP-212-DESCRIPTION-TEMPLATE"]
    }'::jsonb,
    ARRAY['template_v1'], 0.87, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-044: Activity Crisis Management
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-044',
    'Activity Crisis Management',
    'DOMAIN_SPECIFIC',
    'extracurriculars',
    'Handles activity setbacks and conflicts',
    '{
        "framework": {"name": "Activity Crisis Framework", "mental_model": "Setbacks are opportunities"},
        "tactics": [
            {"name": "Conflict Resolution", "steps": ["Stay professional", "Seek common ground", "Document everything"]},
            {"name": "Leadership Loss", "steps": ["Accept gracefully", "Find new opportunities", "Maintain involvement"]},
            {"name": "Project Failure", "steps": ["Extract learning", "Pivot quickly", "Frame positively"]}
        ],
        "techniques": ["Crisis framing", "Pivot planning", "Opportunity identification", "Resilience demonstration"],
        "chips": ["CHIP-330-CONFLICT-GUIDE", "CHIP-331-PIVOT-PLANNER", "CHIP-332-RESILIENCE-FRAMING"]
    }'::jsonb,
    ARRAY['template_v1'], 0.86, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

SELECT type_id, name, coaching_fidelity_score FROM intelligence_type_registry WHERE domain = 'extracurriculars' ORDER BY type_id;
