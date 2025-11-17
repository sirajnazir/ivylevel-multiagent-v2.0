-- Migration 010: Populate Execution Intelligence Types
-- Date: 2025-11-12
-- Types: TYPE-037 through TYPE-042 (6 types)
-- Domain: execution (week-by-week implementation tracking)

-- TYPE-037: Weekly Sprint Planning
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-037',
    'Weekly Sprint Planning',
    'DOMAIN_SPECIFIC',
    'execution',
    'Plans weekly activities and priorities from roadmap',
    '{
        "framework": {"name": "Weekly Sprint Framework", "mental_model": "Weekly wins compound into yearly success"},
        "tactics": [
            {"name": "Week Breakdown", "steps": ["Extract week activities from roadmap", "Prioritize by impact", "Schedule time blocks"]},
            {"name": "Capacity Check", "steps": ["Verify time availability", "Account for school/family commitments", "Build buffer time"]},
            {"name": "Milestone Tracking", "steps": ["Define weekly success metrics", "Set checkpoints", "Plan celebration"]}
        ],
        "techniques": ["Sprint planning", "Time blocking", "Priority ranking", "Capacity planning"],
        "chips": ["CHIP-060-WEEKLY-TEMPLATE", "CHIP-061-TIME-BLOCKS", "CHIP-062-SUCCESS-METRICS"]
    }'::jsonb,
    ARRAY['template_v1'], 0.87, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-038: Progress Tracking
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-038',
    'Progress Tracking',
    'DOMAIN_SPECIFIC',
    'execution',
    'Tracks completion and identifies blockers',
    '{
        "framework": {"name": "Progress Dashboard", "mental_model": "What gets measured gets done"},
        "tactics": [
            {"name": "Completion Tracking", "steps": ["Mark activities complete/incomplete", "Calculate completion rate", "Identify patterns"]},
            {"name": "Blocker Detection", "steps": ["Surface obstacles early", "Categorize blockers", "Escalate critical issues"]},
            {"name": "Momentum Maintenance", "steps": ["Celebrate small wins", "Visualize progress", "Maintain motivation"]}
        ],
        "techniques": ["Progress visualization", "Blocker categorization", "Momentum tracking", "Win celebration"],
        "chips": ["CHIP-070-PROGRESS-DASHBOARD", "CHIP-071-BLOCKER-TAXONOMY", "CHIP-072-WIN-TRACKER"]
    }'::jsonb,
    ARRAY['template_v1'], 0.89, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-039: Accountability Check-ins
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-039',
    'Accountability Check-ins',
    'DOMAIN_SPECIFIC',
    'execution',
    'Weekly accountability and course correction',
    '{
        "framework": {"name": "Accountability Framework", "mental_model": "Accountability drives execution"},
        "tactics": [
            {"name": "Weekly Review", "steps": ["Review commitments vs actuals", "Honest assessment of effort", "Identify learning opportunities"]},
            {"name": "Course Correction", "steps": ["Adjust next week plan", "Address recurring blockers", "Realign with roadmap"]},
            {"name": "Motivation Boost", "steps": ["Acknowledge effort", "Reinforce why it matters", "Visualize end goal"]}
        ],
        "techniques": ["Reflective questioning", "Non-judgmental feedback", "Growth mindset reinforcement", "Goal visualization"],
        "chips": ["CHIP-080-REVIEW-TEMPLATE", "CHIP-081-CORRECTION-GUIDE", "CHIP-082-MOTIVATION-PROMPTS"]
    }'::jsonb,
    ARRAY['template_v1'], 0.86, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-040: Deadline Management
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-040',
    'Deadline Management',
    'DOMAIN_SPECIFIC',
    'execution',
    'Tracks deadlines and prevents last-minute rushes',
    '{
        "framework": {"name": "Deadline Cascade System", "mental_model": "Early preparation = quality outcomes"},
        "tactics": [
            {"name": "Deadline Tracking", "steps": ["Import all major deadlines", "Set reminder milestones", "Create buffer zones"]},
            {"name": "Rush Prevention", "steps": ["Start work early", "Break into phases", "Build quality check time"]},
            {"name": "Crisis Management", "steps": ["Triage when behind", "Minimize damage", "Learn for next time"]}
        ],
        "techniques": ["Backward planning", "Buffer insertion", "Triage protocols", "Quality gates"],
        "chips": ["CHIP-090-DEADLINE-CALENDAR", "CHIP-091-BUFFER-CALCULATOR", "CHIP-092-CRISIS-PROTOCOL"]
    }'::jsonb,
    ARRAY['template_v1'], 0.88, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-041: Habit Formation
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-041',
    'Habit Formation',
    'DOMAIN_SPECIFIC',
    'execution',
    'Builds sustainable routines and habits',
    '{
        "framework": {"name": "Habit Stacking Framework", "mental_model": "Habits compound into excellence"},
        "tactics": [
            {"name": "Habit Design", "steps": ["Identify keystone habits", "Make them tiny and easy", "Stack on existing routines"]},
            {"name": "Environment Setup", "steps": ["Remove friction", "Add cues and triggers", "Design for success"]},
            {"name": "Consistency Building", "steps": ["Track daily streaks", "Celebrate consistency", "Never miss twice"]}
        ],
        "techniques": ["Habit stacking", "Environment design", "Tiny habits", "Streak tracking"],
        "chips": ["CHIP-100-HABIT-BUILDER", "CHIP-101-ENVIRONMENT-DESIGN", "CHIP-102-STREAK-TRACKER"]
    }'::jsonb,
    ARRAY['template_v1'], 0.85, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-042: Energy Management
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-042',
    'Energy Management',
    'DOMAIN_SPECIFIC',
    'execution',
    'Optimizes energy levels and prevents burnout',
    '{
        "framework": {"name": "Energy Optimization Framework", "mental_model": "Manage energy, not just time"},
        "tactics": [
            {"name": "Energy Audit", "steps": ["Track energy highs and lows", "Identify drains and boosts", "Map to daily rhythm"]},
            {"name": "Strategic Scheduling", "steps": ["Hard tasks during peak energy", "Easy tasks during low energy", "Build recovery time"]},
            {"name": "Burnout Prevention", "steps": ["Monitor warning signs", "Enforce rest periods", "Adjust load proactively"]}
        ],
        "techniques": ["Energy tracking", "Circadian scheduling", "Recovery protocols", "Burnout detection"],
        "chips": ["CHIP-110-ENERGY-AUDIT", "CHIP-111-OPTIMAL-SCHEDULE", "CHIP-112-BURNOUT-SIGNALS"]
    }'::jsonb,
    ARRAY['template_v1'], 0.87, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

SELECT type_id, name, coaching_fidelity_score FROM intelligence_type_registry WHERE domain = 'execution' ORDER BY type_id;
