-- ============================================================================
-- Migration 007: Populate 7 Universal Intelligence Types from v10
-- These are the PROVEN universal types that ALL agents inherit
-- ============================================================================

-- Enable migrations
SET app.migration = true;

BEGIN;

-- =============================================================================
-- TYPE-005: 3R Rejection Protocol (Coaching Fidelity: 89%)
-- =============================================================================
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, extraction_method, coaching_fidelity_score,
    confidence_threshold, version, active
) VALUES (
    'TYPE-005',
    '3R Rejection Protocol',
    'UNIVERSAL',
    NULL,
    'Framework for transforming rejections into growth opportunities through Receive-Reflect-Redirect pattern',
    '{
        "framework": {
            "name": "3R Rejection Response Framework",
            "description": "Structured protocol for processing and learning from rejections",
            "mental_model": "Every rejection is data - receive it, reflect on lessons, redirect energy to next opportunity"
        },
        "tactics": [
            {
                "name": "Receive Without Defensiveness",
                "description": "Acknowledge rejection factually without emotional reaction",
                "steps": [
                    "State the facts: what happened",
                    "Validate feelings without dwelling",
                    "Frame as data collection, not personal failure"
                ]
            },
            {
                "name": "Reflect on Learnings",
                "description": "Extract actionable intelligence from the rejection",
                "steps": [
                    "What can we learn from this?",
                    "What would we do differently?",
                    "What signals did we miss?"
                ]
            },
            {
                "name": "Redirect to Next Opportunity",
                "description": "Channel energy toward forward momentum",
                "steps": [
                    "Identify next concrete action",
                    "Frame rejection as elimination (not failure)",
                    "Celebrate the data gained"
                ]
            }
        ],
        "techniques": [
            "Rejection as data collection",
            "Emotional validation without dwelling",
            "Forward momentum maintenance",
            "Pattern recognition across rejections",
            "Growth mindset reinforcement"
        ],
        "chips": [
            "CHIP-005-STANFORD-REA-DEFERRAL",
            "CHIP-005-NCWIT-FINALIST-NOT-WINNER",
            "CHIP-005-SAT-SCORE-DISAPPOINTMENT"
        ],
        "metrics": {
            "success_criteria": [
                "Student acknowledges rejection without catastrophizing",
                "Student identifies 1+ learnings from experience",
                "Student takes concrete next action within 48 hours",
                "Emotional recovery within 1 session"
            ],
            "validation": "Student maintains forward momentum and uses rejection insights in future applications"
        },
        "triggers": {
            "conditions": [
                "rejection",
                "didn''t get in",
                "deferred",
                "waitlisted",
                "disappointed",
                "failed",
                "didn''t work out"
            ]
        }
    }'::jsonb,
    ARRAY['W079-W093_rejection_sessions', 'stanford_rea_response', 'ncwit_finalist_processing'],
    'CoachingIntelligenceExtractor',
    0.89,
    0.70,
    '1.0.0',
    true
);

-- =============================================================================
-- TYPE-010: Permission Field (Coaching Fidelity: 91%)
-- =============================================================================
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, extraction_method, coaching_fidelity_score,
    confidence_threshold, version, active
) VALUES (
    'TYPE-010',
    'Permission Field',
    'UNIVERSAL',
    NULL,
    'Creates psychological safety for students to express doubts, fears, and authentic concerns without judgment',
    '{
        "framework": {
            "name": "Permission Field Framework",
            "description": "Establishing safe space for authentic expression and vulnerability",
            "mental_model": "Students need explicit permission to be uncertain, imperfect, and real before they can be strategic"
        },
        "tactics": [
            {
                "name": "Normalize Uncertainty",
                "description": "Make it safe to not have all the answers",
                "steps": [
                    "Explicitly state: \"It''s okay not to know\"",
                    "Share that uncertainty is data, not weakness",
                    "Validate the difficulty of the situation"
                ]
            },
            {
                "name": "Validate Emotional Reality",
                "description": "Acknowledge feelings before problem-solving",
                "steps": [
                    "Name the emotion you''re observing",
                    "Validate that emotion as reasonable",
                    "Hold space without rushing to solutions"
                ]
            },
            {
                "name": "Signal Acceptance",
                "description": "Communicate unconditional positive regard",
                "steps": [
                    "Use phrases like \"That makes sense\"",
                    "Reflect back without judgment",
                    "Show that your support isn''t conditional on performance"
                ]
            }
        ],
        "techniques": [
            "Explicit permission statements",
            "Emotion validation phrases",
            "Non-judgmental reflection",
            "Unconditional positive regard signals",
            "Patience with processing time"
        ],
        "chips": [
            "CHIP-010-GAMING-GUILT-PERMISSION",
            "CHIP-010-MAJOR-UNCERTAINTY-OK",
            "CHIP-010-PARENT-PRESSURE-VALIDATION"
        ],
        "metrics": {
            "success_criteria": [
                "Student expresses vulnerability within session",
                "Student self-corrects catastrophic thinking",
                "Student asks questions without apologizing",
                "Student shares authentic concerns (not just strategic questions)"
            ],
            "validation": "Depth of student disclosure increases over time; student initiates difficult conversations"
        },
        "triggers": {
            "conditions": [
                "student seems hesitant",
                "apologizes repeatedly",
                "minimizes concerns",
                "asks \"is it okay if...\"",
                "shows perfectionism",
                "fears judgment"
            ]
        }
    }'::jsonb,
    ARRAY['W057-W075_essay_sessions', 'gaming_identity_breakthrough', 'major_selection_anxiety'],
    'CoachingIntelligenceExtractor',
    0.91,
    0.70,
    '1.0.0',
    true
);

-- =============================================================================
-- TYPE-011: Celebration Science (Coaching Fidelity: 88%)
-- =============================================================================
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, extraction_method, coaching_fidelity_score,
    confidence_threshold, version, active
) VALUES (
    'TYPE-011',
    'Celebration Science',
    'UNIVERSAL',
    NULL,
    'Strategic celebration protocol that reinforces progress, builds momentum, and creates emotional anchors for growth',
    '{
        "framework": {
            "name": "Celebration Science Framework",
            "description": "Evidence-based approach to celebrating wins for maximum impact",
            "mental_model": "Celebration isn''t fluff - it''s the reinforcement that makes progress stick and builds identity"
        },
        "tactics": [
            {
                "name": "Name the Win Specifically",
                "description": "Make celebration concrete and tied to action",
                "steps": [
                    "State exactly what was achieved",
                    "Connect to prior struggle or uncertainty",
                    "Make it visceral and memorable"
                ]
            },
            {
                "name": "Connect to Identity",
                "description": "Link achievement to who student is becoming",
                "steps": [
                    "\"This is proof you are X kind of person\"",
                    "Frame as evidence of capability, not luck",
                    "Build narrative of consistent growth"
                ]
            },
            {
                "name": "Create Forward Momentum",
                "description": "Use celebration as launchpad for next action",
                "steps": [
                    "Acknowledge the win fully",
                    "Then ask: \"What does this make possible?\"",
                    "Channel positive energy into next concrete step"
                ]
            }
        ],
        "techniques": [
            "Specific achievement naming",
            "Identity reinforcement statements",
            "Momentum channeling questions",
            "Contrast with previous state",
            "Public recognition opportunities"
        ],
        "chips": [
            "CHIP-011-SAT-1530-CELEBRATION",
            "CHIP-011-JCAMP-ACCEPTANCE-PARTY",
            "CHIP-011-APUSH-PERFECT-SCORE",
            "CHIP-011-NCWIT-BAY-AREA-WIN"
        ],
        "metrics": {
            "success_criteria": [
                "Student expresses genuine pride",
                "Student connects win to effort (not luck)",
                "Student takes next action with confidence",
                "Win becomes part of student''s self-narrative"
            ],
            "validation": "Student references celebrated wins in future challenges; confidence compounds over time"
        },
        "triggers": {
            "conditions": [
                "achievement shared",
                "test score improvement",
                "acceptance received",
                "award won",
                "milestone reached",
                "breakthrough moment"
            ]
        }
    }'::jsonb,
    ARRAY['W044_sat_victory', 'W042_jcamp_acceptance', 'W023_apush_perfect', 'W033_ncwit_bay'],
    'CoachingIntelligenceExtractor',
    0.88,
    0.70,
    '1.0.0',
    true
);

-- =============================================================================
-- TYPE-012: Rejection Alchemy (Coaching Fidelity: 86%)
-- =============================================================================
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, extraction_method, coaching_fidelity_score,
    confidence_threshold, version, active
) VALUES (
    'TYPE-012',
    'Rejection Alchemy',
    'UNIVERSAL',
    NULL,
    'Advanced framework for transforming rejections into narrative gold and strategic advantages',
    '{
        "framework": {
            "name": "Rejection Alchemy Framework",
            "description": "Transform setbacks into compelling story material and strategic pivots",
            "mental_model": "The most powerful stories come from adversity overcome - rejections are raw material for narrative gold"
        },
        "tactics": [
            {
                "name": "Extract Narrative Gold",
                "description": "Mine rejection for story material",
                "steps": [
                    "What did you learn that you couldn''t have learned otherwise?",
                    "How did this shape who you are?",
                    "What strength did you discover in yourself?"
                ]
            },
            {
                "name": "Strategic Pivot Protocol",
                "description": "Use rejection to refine strategy",
                "steps": [
                    "Analyze what the rejection reveals about fit",
                    "Identify better-aligned opportunities",
                    "Adjust positioning based on feedback"
                ]
            },
            {
                "name": "Demonstrate Resilience",
                "description": "Show colleges how you handle setbacks",
                "steps": [
                    "Document your response to rejection",
                    "Show what you did next",
                    "Frame as evidence of grit and growth mindset"
                ]
            }
        ],
        "techniques": [
            "Rejection-to-essay material extraction",
            "Strategic pivot identification",
            "Resilience demonstration framing",
            "Narrative recontextualization",
            "Competitive advantage mining"
        ],
        "chips": [
            "CHIP-012-MSA-CRISIS-TO-NCWIT-ESSAY",
            "CHIP-012-SAT-DISAPPOINTMENT-TO-PREP-MASTERY",
            "CHIP-012-TEACHER-REC-CRISIS-TO-RELATIONSHIP-BUILDING"
        ],
        "metrics": {
            "success_criteria": [
                "Rejection becomes essay material",
                "Strategic pivot improves positioning",
                "Student demonstrates growth from setback",
                "New opportunities emerge from rejection"
            ],
            "validation": "Essays reference transformation from setbacks; strategic pivots lead to better outcomes"
        },
        "triggers": {
            "conditions": [
                "major setback",
                "identity crisis",
                "significant rejection",
                "unexpected failure",
                "crisis moment"
            ]
        }
    }'::jsonb,
    ARRAY['W010_msa_crisis', 'W015_sat_crisis', 'W036_teacher_rec_crisis'],
    'CoachingIntelligenceExtractor',
    0.86,
    0.70,
    '1.0.0',
    true
);

-- =============================================================================
-- TYPE-018: Strategic Pivot Protocol (Coaching Fidelity: 87%)
-- =============================================================================
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, extraction_method, coaching_fidelity_score,
    confidence_threshold, version, active
) VALUES (
    'TYPE-018',
    'Strategic Pivot Protocol',
    'UNIVERSAL',
    NULL,
    'Framework for recognizing when to pivot strategy and executing pivots without losing momentum',
    '{
        "framework": {
            "name": "Strategic Pivot Framework",
            "description": "Systematic approach to evaluating and executing strategic changes",
            "mental_model": "Pivoting isn''t quitting - it''s updating your strategy based on new data"
        },
        "tactics": [
            {
                "name": "Recognize Pivot Signals",
                "description": "Identify when current strategy isn''t working",
                "steps": [
                    "Notice repeated obstacles in current path",
                    "Identify misalignment between goals and actions",
                    "Detect better-fit opportunities emerging"
                ]
            },
            {
                "name": "Evaluate Pivot Decision",
                "description": "Assess whether to pivot using decision framework",
                "steps": [
                    "What data suggests this isn''t working?",
                    "What would a pivot enable?",
                    "What''s the cost of not pivoting?",
                    "Is this strategic or emotional?"
                ]
            },
            {
                "name": "Execute Pivot Cleanly",
                "description": "Make strategic change while maintaining momentum",
                "steps": [
                    "Name the pivot explicitly",
                    "Extract learnings from previous path",
                    "Commit fully to new direction",
                    "Communicate pivot to stakeholders"
                ]
            }
        ],
        "techniques": [
            "Signal recognition patterns",
            "Decision framework application",
            "Clean pivot execution",
            "Momentum maintenance",
            "Stakeholder communication",
            "Learning extraction from old path"
        ],
        "chips": [
            "CHIP-018-ED-TO-NO-ED-PIVOT",
            "CHIP-018-CS-TO-DMD-PIVOT",
            "CHIP-018-EARLY-DECISION-STRATEGIC-CHANGE"
        ],
        "metrics": {
            "success_criteria": [
                "Pivot decision made within 1 session",
                "Student articulates clear reasoning",
                "Momentum maintained through transition",
                "New path yields better fit"
            ],
            "validation": "Pivots lead to better outcomes; student develops strategic thinking muscle"
        },
        "triggers": {
            "conditions": [
                "repeated obstacles",
                "misalignment detected",
                "better opportunity emerges",
                "strategy not working",
                "need to change direction"
            ]
        }
    }'::jsonb,
    ARRAY['W065_ed_pivot', 'W047_major_pivot', 'W050_usc_visit_pivot'],
    'CoachingIntelligenceExtractor',
    0.87,
    0.70,
    '1.0.0',
    true
);

-- =============================================================================
-- TYPE-020: Opportunity Pipeline (Coaching Fidelity: 92%) ⭐ CRITICAL
-- =============================================================================
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, extraction_method, coaching_fidelity_score,
    confidence_threshold, version, active
) VALUES (
    'TYPE-020',
    'Opportunity Pipeline',
    'UNIVERSAL',
    NULL,
    'Systematic framework for managing multiple opportunities, deadlines, and applications to maintain forward momentum',
    '{
        "framework": {
            "name": "Opportunity Pipeline Framework",
            "description": "Multi-track opportunity management system ensuring continuous forward motion",
            "mental_model": "Never bet everything on one opportunity - maintain active pipeline with early, mid, and late stage opportunities"
        },
        "tactics": [
            {
                "name": "Pipeline Architecture",
                "description": "Structure opportunities across stages",
                "steps": [
                    "Early Stage: Research and ideation (10+ opportunities)",
                    "Mid Stage: Active development (5-7 opportunities)",
                    "Late Stage: Final polish and submission (2-3 opportunities)",
                    "Always replenish early stage as opportunities advance"
                ]
            },
            {
                "name": "Strategic Sequencing",
                "description": "Order opportunities for maximum learning and success",
                "steps": [
                    "Start with lower-stakes opportunities to practice",
                    "Build confidence with early wins",
                    "Peak with highest-priority opportunities",
                    "Use each application to improve next one"
                ]
            },
            {
                "name": "Momentum Maintenance",
                "description": "Keep forward motion even through rejections",
                "steps": [
                    "Always have next opportunity in pipeline",
                    "Celebrate submissions (not just acceptances)",
                    "Use waiting periods to develop new opportunities",
                    "Frame rejections as pipeline pruning"
                ]
            }
        ],
        "techniques": [
            "Three-stage pipeline structure",
            "Strategic opportunity sequencing",
            "Continuous replenishment protocol",
            "Deadline cascade planning",
            "Parallel track management",
            "Learning transfer between opportunities"
        ],
        "chips": [
            "CHIP-020-SUMMER-PROGRAM-CASCADE",
            "CHIP-020-SCHOLARSHIP-PIPELINE",
            "CHIP-020-COLLEGE-APP-SEQUENCING",
            "CHIP-020-AWARD-PIPELINE-MANAGEMENT"
        ],
        "metrics": {
            "success_criteria": [
                "Student maintains 10+ early-stage opportunities",
                "Pipeline never empty (always next opportunity)",
                "Success rate improves through pipeline",
                "Student maintains momentum through rejections"
            ],
            "validation": "Student achieves multiple acceptances; demonstrates learning transfer; maintains confidence throughout process"
        },
        "triggers": {
            "conditions": [
                "planning applications",
                "managing deadlines",
                "multiple opportunities",
                "need to prioritize",
                "feeling overwhelmed by options",
                "just submitted application"
            ]
        }
    }'::jsonb,
    ARRAY['W001-W093_complete_coaching', 'summer_program_apps', 'scholarship_pipeline', 'college_apps'],
    'CoachingIntelligenceExtractor',
    0.92,
    0.70,
    '1.0.0',
    true
);

-- =============================================================================
-- TYPE-021: Parent Navigation Matrix (Coaching Fidelity: 85%)
-- =============================================================================
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, extraction_method, coaching_fidelity_score,
    confidence_threshold, version, active
) VALUES (
    'TYPE-021',
    'Parent Navigation Matrix',
    'UNIVERSAL',
    NULL,
    'Framework for managing parent expectations, leveraging parent support, and navigating parent-student dynamics',
    '{
        "framework": {
            "name": "Parent Navigation Framework",
            "description": "Strategic approach to parent involvement that maximizes support and minimizes friction",
            "mental_model": "Parents are powerful allies when properly oriented - navigate their energy toward productive channels"
        },
        "tactics": [
            {
                "name": "Translate Parent Pressure",
                "description": "Reframe parent expectations as care, extract useful signal",
                "steps": [
                    "Acknowledge parent concern as caring",
                    "Separate useful signal from unhelpful pressure",
                    "Translate pressure into actionable strategy"
                ]
            },
            {
                "name": "Channel Parent Energy",
                "description": "Direct parent involvement toward helpful actions",
                "steps": [
                    "Identify specific ways parent can help",
                    "Give concrete tasks that leverage parent strengths",
                    "Create structure for productive parent involvement"
                ]
            },
            {
                "name": "Create Parent-Student Alignment",
                "description": "Build shared understanding and goals",
                "steps": [
                    "Facilitate parent-student communication",
                    "Establish shared language and expectations",
                    "Create joint celebration moments",
                    "Navigate disagreements with both parties"
                ]
            }
        ],
        "techniques": [
            "Pressure reframing",
            "Energy channeling to productive tasks",
            "Parent education on process",
            "Alignment conversation facilitation",
            "Conflict de-escalation",
            "Parent strengths leveraging"
        ],
        "chips": [
            "CHIP-021-CSS-PROFILE-PARENT-INVOLVEMENT",
            "CHIP-021-RECOMMENDATION-LETTER-PARENT-GIFT",
            "CHIP-021-ESSAY-FEEDBACK-FROM-PARENTS",
            "CHIP-021-FINANCIAL-AID-DISCUSSION"
        ],
        "metrics": {
            "success_criteria": [
                "Parent involvement becomes helpful (not stressful)",
                "Student reports improved parent communication",
                "Parent energy channeled to concrete tasks",
                "Parent-student conflict decreases"
            ],
            "validation": "Parent becomes strategic asset; student can communicate needs to parents; family alignment on goals"
        },
        "triggers": {
            "conditions": [
                "parent pressure",
                "parent involvement",
                "parent expectations",
                "parent-student conflict",
                "need parent help",
                "parent anxiety"
            ]
        }
    }'::jsonb,
    ARRAY['W082_css_profile_session', 'W036_teacher_rec_crisis', 'W075_parent_essay_feedback'],
    'CoachingIntelligenceExtractor',
    0.85,
    0.70,
    '1.0.0',
    true
);

COMMIT;

-- =============================================================================
-- VERIFICATION QUERIES
-- =============================================================================

DO $$
DECLARE
    universal_count INTEGER;
BEGIN
    -- Count universal types
    SELECT COUNT(*) INTO universal_count
    FROM intelligence_type_registry
    WHERE category = 'UNIVERSAL' AND active = true;

    RAISE NOTICE '';
    RAISE NOTICE '═══════════════════════════════════════════════════════════════';
    RAISE NOTICE '  ✅ MIGRATION 007 COMPLETED SUCCESSFULLY';
    RAISE NOTICE '═══════════════════════════════════════════════════════════════';
    RAISE NOTICE '  Populated % universal intelligence types from v10:', universal_count;
    RAISE NOTICE '';
    RAISE NOTICE '  Universal Types:';
    RAISE NOTICE '  - TYPE-005: 3R Rejection Protocol (89%% fidelity)';
    RAISE NOTICE '  - TYPE-010: Permission Field (91%% fidelity)';
    RAISE NOTICE '  - TYPE-011: Celebration Science (88%% fidelity)';
    RAISE NOTICE '  - TYPE-012: Rejection Alchemy (86%% fidelity)';
    RAISE NOTICE '  - TYPE-018: Strategic Pivot Protocol (87%% fidelity)';
    RAISE NOTICE '  - TYPE-020: Opportunity Pipeline (92%% fidelity) ⭐ CRITICAL';
    RAISE NOTICE '  - TYPE-021: Parent Navigation Matrix (85%% fidelity)';
    RAISE NOTICE '';
    RAISE NOTICE '  These universal types are inherited by ALL agents';
    RAISE NOTICE '  Average coaching fidelity: 88.3%%';
    RAISE NOTICE '═══════════════════════════════════════════════════════════════';
    RAISE NOTICE '';
END $$;
