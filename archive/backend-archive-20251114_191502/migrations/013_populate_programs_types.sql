-- Migration 013: Populate Programs Intelligence Types
-- Date: 2025-11-12
-- Types: TYPE-027 through TYPE-031, TYPE-045 (6 types)
-- Domain: programs (summer programs and enrichment opportunities)

-- TYPE-027: Program Discovery
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-027',
    'Program Discovery',
    'DOMAIN_SPECIFIC',
    'programs',
    'Identifies relevant summer programs and opportunities',
    '{
        "framework": {"name": "Program Matching Framework", "mental_model": "Right program, right time, right student"},
        "tactics": [
            {"name": "Profile Matching", "steps": ["Assess student interests", "Match to program strengths", "Consider academic level"]},
            {"name": "Timeline Planning", "steps": ["Track application deadlines", "Plan for multiple summers", "Sequence experiences"]},
            {"name": "Financial Fit", "steps": ["Evaluate costs", "Identify aid opportunities", "Balance budget"]}
        ],
        "techniques": ["Interest mapping", "Deadline tracking", "Financial planning", "Portfolio optimization"],
        "chips": ["CHIP-220-PROGRAM-DATABASE", "CHIP-221-MATCHING-CRITERIA", "CHIP-222-FINANCIAL-PLANNER"]
    }'::jsonb,
    ARRAY['template_v1'], 0.88, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-028: Application Preparation
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-028',
    'Application Preparation',
    'DOMAIN_SPECIFIC',
    'programs',
    'Prepares strong program applications',
    '{
        "framework": {"name": "Program Application Framework", "mental_model": "Demonstrate fit and readiness"},
        "tactics": [
            {"name": "Fit Demonstration", "steps": ["Research program deeply", "Connect to student interests", "Show alignment"]},
            {"name": "Readiness Proof", "steps": ["Highlight relevant experience", "Show academic preparation", "Demonstrate maturity"]},
            {"name": "Essay Excellence", "steps": ["Answer prompt directly", "Show genuine interest", "Be specific and concrete"]}
        ],
        "techniques": ["Research depth", "Fit articulation", "Experience highlighting", "Essay crafting"],
        "chips": ["CHIP-230-RESEARCH-GUIDE", "CHIP-231-FIT-FRAMEWORK", "CHIP-232-ESSAY-PROMPTS"]
    }'::jsonb,
    ARRAY['template_v1'], 0.87, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-029: Program Maximization
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-029',
    'Program Maximization',
    'DOMAIN_SPECIFIC',
    'programs',
    'Maximizes value during program participation',
    '{
        "framework": {"name": "Program Value Framework", "mental_model": "Extract every drop of value"},
        "tactics": [
            {"name": "Network Building", "steps": ["Connect with instructors", "Build peer relationships", "Stay in touch"]},
            {"name": "Skill Acquisition", "steps": ["Set learning goals", "Practice actively", "Document growth"]},
            {"name": "Project Development", "steps": ["Create tangible output", "Go beyond requirements", "Build portfolio piece"]}
        ],
        "techniques": ["Relationship building", "Goal setting", "Active learning", "Project creation"],
        "chips": ["CHIP-240-NETWORK-BUILDER", "CHIP-241-LEARNING-GOALS", "CHIP-242-PROJECT-PLANNER"]
    }'::jsonb,
    ARRAY['template_v1'], 0.89, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-030: Post-Program Leverage
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-030',
    'Post-Program Leverage',
    'DOMAIN_SPECIFIC',
    'programs',
    'Leverages program experience for applications',
    '{
        "framework": {"name": "Experience Leverage Framework", "mental_model": "Program is beginning, not end"},
        "tactics": [
            {"name": "Recommendation Securing", "steps": ["Request letters while fresh", "Provide context", "Maintain relationships"]},
            {"name": "Story Development", "steps": ["Identify key moments", "Frame for essays", "Quantify impact"]},
            {"name": "Continued Engagement", "steps": ["Build on program learning", "Apply to school activities", "Deepen expertise"]}
        ],
        "techniques": ["Recommendation timing", "Story extraction", "Skill application", "Continued learning"],
        "chips": ["CHIP-250-RECOMMENDATION-TIMER", "CHIP-251-STORY-EXTRACTOR", "CHIP-252-ENGAGEMENT-PLANNER"]
    }'::jsonb,
    ARRAY['template_v1'], 0.86, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-031: Program Portfolio
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-031',
    'Program Portfolio',
    'DOMAIN_SPECIFIC',
    'programs',
    'Builds strategic multi-summer portfolio',
    '{
        "framework": {"name": "Multi-Summer Strategy", "mental_model": "Each summer builds on last"},
        "tactics": [
            {"name": "Progression Planning", "steps": ["9th: Exploration", "10th: Depth building", "11th: Peak achievement"]},
            {"name": "Story Arc", "steps": ["Show growth over time", "Demonstrate commitment", "Build expertise"]},
            {"name": "Diversification", "steps": ["Balance prestige and fit", "Mix academic and personal", "Create coherent narrative"]}
        ],
        "techniques": ["Multi-year planning", "Progression demonstration", "Narrative coherence", "Portfolio optimization"],
        "chips": ["CHIP-260-MULTI-SUMMER-PLANNER", "CHIP-261-PROGRESSION-TRACKER", "CHIP-262-NARRATIVE-BUILDER"]
    }'::jsonb,
    ARRAY['template_v1'], 0.87, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-045: Program Rejection Recovery
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-045',
    'Program Rejection Recovery',
    'DOMAIN_SPECIFIC',
    'programs',
    'Handles program rejections and finds alternatives',
    '{
        "framework": {"name": "Rejection Pivot Framework", "mental_model": "Rejection redirects, not rejects"},
        "tactics": [
            {"name": "Emotional Processing", "steps": ["Allow disappointment", "Extract lessons", "Reframe positively"]},
            {"name": "Quick Pivoting", "steps": ["Identify backup options", "Apply immediately", "Find hidden gems"]},
            {"name": "Alternative Pathways", "steps": ["Local programs", "Online opportunities", "Self-directed projects"]}
        ],
        "techniques": ["Rejection reframing", "Fast pivoting", "Alternative discovery", "Self-direction"],
        "chips": ["CHIP-340-REJECTION-SCRIPT", "CHIP-341-BACKUP-DATABASE", "CHIP-342-DIY-PROJECT-IDEAS"]
    }'::jsonb,
    ARRAY['template_v1'], 0.88, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

SELECT type_id, name, coaching_fidelity_score FROM intelligence_type_registry WHERE domain = 'programs' ORDER BY type_id;
