-- Migration 014: Populate Scholarships Intelligence Types
-- Date: 2025-11-12
-- Types: TYPE-032 through TYPE-036, TYPE-046 (6 types)
-- Domain: scholarships (financial aid and scholarship strategy)

-- TYPE-032: Scholarship Discovery
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-032',
    'Scholarship Discovery',
    'DOMAIN_SPECIFIC',
    'scholarships',
    'Identifies relevant scholarship opportunities',
    '{
        "framework": {"name": "Scholarship Matching Framework", "mental_model": "Every dollar counts"},
        "tactics": [
            {"name": "Profile Matching", "steps": ["Identify eligibility criteria", "Match to student profile", "Prioritize best fits"]},
            {"name": "Database Mining", "steps": ["Search multiple databases", "Track local opportunities", "Monitor deadlines"]},
            {"name": "Hidden Gem Finding", "steps": ["Employer scholarships", "Community organizations", "Niche awards"]}
        ],
        "techniques": ["Criteria matching", "Multi-source search", "Deadline tracking", "Opportunity prioritization"],
        "chips": ["CHIP-270-SCHOLARSHIP-DATABASE", "CHIP-271-MATCHING-ALGORITHM", "CHIP-272-DEADLINE-TRACKER"]
    }'::jsonb,
    ARRAY['template_v1'], 0.88, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-033: Financial Aid Strategy
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-033',
    'Financial Aid Strategy',
    'DOMAIN_SPECIFIC',
    'scholarships',
    'Optimizes financial aid applications',
    '{
        "framework": {"name": "Aid Maximization Framework", "mental_model": "Need-based + merit-based = full package"},
        "tactics": [
            {"name": "FAFSA Optimization", "steps": ["Complete early and accurately", "Understand EFC calculation", "Appeal if needed"]},
            {"name": "CSS Profile Strategy", "steps": ["Research school policies", "Document special circumstances", "Provide clear explanations"]},
            {"name": "Merit Aid Pursuit", "steps": ["Target schools with merit aid", "Exceed admission thresholds", "Negotiate offers"]}
        ],
        "techniques": ["Form completion", "Documentation", "Special circumstances", "Negotiation"],
        "chips": ["CHIP-280-FAFSA-GUIDE", "CHIP-281-CSS-CHECKLIST", "CHIP-282-NEGOTIATION-SCRIPT"]
    }'::jsonb,
    ARRAY['template_v1'], 0.87, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-034: Essay Strategy
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-034',
    'Essay Strategy',
    'DOMAIN_SPECIFIC',
    'scholarships',
    'Crafts compelling scholarship essays',
    '{
        "framework": {"name": "Scholarship Essay Framework", "mental_model": "Why you, why this scholarship"},
        "tactics": [
            {"name": "Prompt Analysis", "steps": ["Understand what they want", "Identify key criteria", "Plan response structure"]},
            {"name": "Story Selection", "steps": ["Choose relevant experiences", "Show financial need/merit", "Demonstrate values alignment"]},
            {"name": "Essay Recycling", "steps": ["Adapt existing essays", "Customize for each scholarship", "Maintain authenticity"]}
        ],
        "techniques": ["Prompt deconstruction", "Story mining", "Essay adaptation", "Value demonstration"],
        "chips": ["CHIP-290-PROMPT-ANALYZER", "CHIP-291-STORY-SELECTOR", "CHIP-292-ESSAY-ADAPTER"]
    }'::jsonb,
    ARRAY['template_v1'], 0.89, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-035: Application Efficiency
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-035',
    'Application Efficiency',
    'DOMAIN_SPECIFIC',
    'scholarships',
    'Maximizes applications with minimal time',
    '{
        "framework": {"name": "Scholarship Efficiency Framework", "mental_model": "Work smart, not just hard"},
        "tactics": [
            {"name": "Template Building", "steps": ["Create reusable essays", "Build info sheet", "Standardize materials"]},
            {"name": "Batch Processing", "steps": ["Group similar applications", "Complete in sessions", "Maintain quality"]},
            {"name": "Deadline Management", "steps": ["Track all deadlines", "Start early", "Build buffer time"]}
        ],
        "techniques": ["Template creation", "Batch processing", "Calendar management", "Quality control"],
        "chips": ["CHIP-300-TEMPLATE-LIBRARY", "CHIP-301-BATCH-PLANNER", "CHIP-302-DEADLINE-SYSTEM"]
    }'::jsonb,
    ARRAY['template_v1'], 0.86, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-036: Award Tracking
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-036',
    'Award Tracking',
    'DOMAIN_SPECIFIC',
    'scholarships',
    'Tracks scholarship applications and awards',
    '{
        "framework": {"name": "Scholarship Portfolio Framework", "mental_model": "Track everything, celebrate wins"},
        "tactics": [
            {"name": "Application Tracking", "steps": ["Log all applications", "Track submission status", "Follow up as needed"]},
            {"name": "Award Management", "steps": ["Record all wins", "Track renewal requirements", "Plan acceptance"]},
            {"name": "ROI Analysis", "steps": ["Calculate time invested", "Measure dollars won", "Optimize strategy"]}
        ],
        "techniques": ["Portfolio tracking", "Status monitoring", "Win celebration", "ROI calculation"],
        "chips": ["CHIP-310-APPLICATION-TRACKER", "CHIP-311-AWARD-RECORDER", "CHIP-312-ROI-CALCULATOR"]
    }'::jsonb,
    ARRAY['template_v1'], 0.87, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-046: Local Scholarship Mining
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-046',
    'Local Scholarship Mining',
    'DOMAIN_SPECIFIC',
    'scholarships',
    'Identifies local and niche scholarship opportunities',
    '{
        "framework": {"name": "Local Gem Discovery", "mental_model": "Local scholarships = less competition"},
        "tactics": [
            {"name": "Community Search", "steps": ["Contact guidance counselor", "Check local businesses", "Survey community organizations"]},
            {"name": "Employer Programs", "steps": ["Parent employer programs", "Local company scholarships", "Industry associations"]},
            {"name": "Niche Targeting", "steps": ["Heritage organizations", "Hobby/interest groups", "Unique characteristics"]}
        ],
        "techniques": ["Local networking", "Niche identification", "Community engagement", "Low-competition targeting"],
        "chips": ["CHIP-350-LOCAL-DATABASE", "CHIP-351-EMPLOYER-FINDER", "CHIP-352-NICHE-MATCHER"]
    }'::jsonb,
    ARRAY['template_v1'], 0.89, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

SELECT type_id, name, coaching_fidelity_score FROM intelligence_type_registry WHERE domain = 'scholarships' ORDER BY type_id;
