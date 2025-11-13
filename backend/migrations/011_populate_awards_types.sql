-- Migration 011: Populate Awards Intelligence Types
-- Date: 2025-11-12
-- Types: TYPE-014 through TYPE-019, TYPE-043 (6 types)
-- Domain: awards (scholarship and award strategy)

-- TYPE-014: Award Discovery
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-014',
    'Award Discovery',
    'DOMAIN_SPECIFIC',
    'awards',
    'Identifies relevant awards and scholarships',
    '{
        "framework": {"name": "Award Matching Framework", "mental_model": "Right awards for right students"},
        "tactics": [
            {"name": "Profile Matching", "steps": ["Analyze student strengths", "Map to award criteria", "Prioritize best fits"]},
            {"name": "Timing Optimization", "steps": ["Track application windows", "Plan preparation time", "Sequence applications"]},
            {"name": "Portfolio Building", "steps": ["Balance prestige and probability", "Mix reaches and safeties", "Maximize ROI"]}
        ],
        "techniques": ["Criteria matching", "Timeline planning", "Portfolio optimization", "ROI analysis"],
        "chips": ["CHIP-120-AWARD-DATABASE", "CHIP-121-MATCHING-ALGORITHM", "CHIP-122-PORTFOLIO-PLANNER"]
    }'::jsonb,
    ARRAY['template_v1'], 0.88, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-015: Application Strategy
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-015',
    'Application Strategy',
    'DOMAIN_SPECIFIC',
    'awards',
    'Optimizes award application approach',
    '{
        "framework": {"name": "Application Optimization Framework", "mental_model": "Quality over quantity"},
        "tactics": [
            {"name": "Application Selection", "steps": ["Evaluate time investment", "Assess win probability", "Prioritize high-value targets"]},
            {"name": "Essay Recycling", "steps": ["Identify common prompts", "Adapt existing essays", "Maximize efficiency"]},
            {"name": "Submission Timing", "steps": ["Submit early when possible", "Avoid last-minute rush", "Plan revision cycles"]}
        ],
        "techniques": ["Priority scoring", "Essay adaptation", "Submission scheduling", "Quality control"],
        "chips": ["CHIP-130-PRIORITY-MATRIX", "CHIP-131-ESSAY-BANK", "CHIP-132-SUBMISSION-CALENDAR"]
    }'::jsonb,
    ARRAY['template_v1'], 0.86, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-016: Essay Development
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-016',
    'Essay Development',
    'DOMAIN_SPECIFIC',
    'awards',
    'Guides award essay writing and refinement',
    '{
        "framework": {"name": "Award Essay Framework", "mental_model": "Show impact, not just activity"},
        "tactics": [
            {"name": "Story Selection", "steps": ["Choose impactful moments", "Highlight unique angles", "Demonstrate growth"]},
            {"name": "Narrative Arc", "steps": ["Set up challenge", "Show action taken", "Demonstrate results"]},
            {"name": "Revision Process", "steps": ["Multiple drafts", "Peer feedback", "Polish for submission"]}
        ],
        "techniques": ["Story mining", "Narrative structure", "Impact quantification", "Iterative revision"],
        "chips": ["CHIP-140-STORY-PROMPTS", "CHIP-141-NARRATIVE-TEMPLATE", "CHIP-142-REVISION-CHECKLIST"]
    }'::jsonb,
    ARRAY['template_v1'], 0.89, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-017: Recommendation Management
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-017',
    'Recommendation Management',
    'DOMAIN_SPECIFIC',
    'awards',
    'Manages recommender relationships and requests',
    '{
        "framework": {"name": "Recommender Relationship Framework", "mental_model": "Strong relationships = strong letters"},
        "tactics": [
            {"name": "Recommender Selection", "steps": ["Identify best advocates", "Consider different perspectives", "Match to award criteria"]},
            {"name": "Request Strategy", "steps": ["Ask early and politely", "Provide context packet", "Follow up gracefully"]},
            {"name": "Relationship Nurturing", "steps": ["Show genuine interest", "Share updates", "Express gratitude"]}
        ],
        "techniques": ["Advocate identification", "Context provision", "Relationship building", "Gratitude expression"],
        "chips": ["CHIP-150-RECOMMENDER-SELECTOR", "CHIP-151-CONTEXT-PACKET", "CHIP-152-THANK-YOU-GUIDE"]
    }'::jsonb,
    ARRAY['template_v1'], 0.87, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-019: Award Impact Assessment
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-019',
    'Award Impact Assessment',
    'DOMAIN_SPECIFIC',
    'awards',
    'Evaluates award wins and portfolio strength',
    '{
        "framework": {"name": "Award Portfolio Analysis", "mental_model": "Awards tell a story"},
        "tactics": [
            {"name": "Win Analysis", "steps": ["Celebrate successes", "Analyze what worked", "Replicate winning formula"]},
            {"name": "Portfolio Assessment", "steps": ["Evaluate overall strength", "Identify gaps", "Plan next targets"]},
            {"name": "Story Integration", "steps": ["Weave awards into narrative", "Show progression", "Demonstrate impact"]}
        ],
        "techniques": ["Win pattern analysis", "Portfolio strength scoring", "Narrative integration", "Gap identification"],
        "chips": ["CHIP-160-WIN-ANALYZER", "CHIP-161-PORTFOLIO-SCORER", "CHIP-162-STORY-WEAVER"]
    }'::jsonb,
    ARRAY['template_v1'], 0.85, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

-- TYPE-043: Interview Preparation
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, coaching_fidelity_score, extraction_method,
    confidence_threshold, usage_count, success_count, active, version
) VALUES (
    'TYPE-043',
    'Interview Preparation',
    'DOMAIN_SPECIFIC',
    'awards',
    'Prepares for award interviews and presentations',
    '{
        "framework": {"name": "Interview Excellence Framework", "mental_model": "Preparation breeds confidence"},
        "tactics": [
            {"name": "Research Preparation", "steps": ["Know the organization", "Understand selection criteria", "Prepare specific examples"]},
            {"name": "Practice Strategy", "steps": ["Mock interviews", "Record and review", "Refine responses"]},
            {"name": "Presentation Delivery", "steps": ["Professional presence", "Clear communication", "Authentic enthusiasm"]}
        ],
        "techniques": ["STAR method", "Mock interviews", "Body language", "Question anticipation"],
        "chips": ["CHIP-320-INTERVIEW-PREP", "CHIP-321-STAR-GUIDE", "CHIP-322-PRESENTATION-TIPS"]
    }'::jsonb,
    ARRAY['template_v1'], 0.87, 'template_based', 0.80, 0, 0, true, '1.0.0'
);

SELECT type_id, name, coaching_fidelity_score FROM intelligence_type_registry WHERE domain = 'awards' ORDER BY type_id;
