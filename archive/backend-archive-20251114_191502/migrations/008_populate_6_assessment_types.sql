-- ============================================================================
-- Migration 008: Populate 6 Assessment-Specific Intelligence Types from v10
-- These are DOMAIN_SPECIFIC types used by AssessmentAgent
-- ============================================================================

-- Enable migrations
SET app.migration = true;

BEGIN;

-- =============================================================================
-- TYPE-080: Diagnostic Profile Assessment (Coaching Fidelity: 90%)
-- =============================================================================
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, extraction_method, coaching_fidelity_score,
    confidence_threshold, version, active
) VALUES (
    'TYPE-080',
    'Diagnostic Profile Assessment',
    'DOMAIN_SPECIFIC',
    'assessment',
    'Comprehensive student diagnostic framework covering academic foundation, extracurricular depth, narrative coherence, and strategic positioning',
    '{
        "framework": {
            "name": "4-Quadrant Diagnostic Framework",
            "description": "Holistic assessment across academic, extracurricular, narrative, and strategic dimensions",
            "mental_model": "Students succeed when all four quadrants are aligned - missing any quadrant creates vulnerability"
        },
        "tactics": [
            {
                "name": "Academic Foundation Audit",
                "description": "Assess GPA, test scores, course rigor, and academic trajectory",
                "steps": [
                    "GPA analysis (weighted vs unweighted)",
                    "Test score benchmarking (SAT/ACT percentiles)",
                    "Course rigor evaluation (AP/IB/Honors count)",
                    "Trend analysis (improving vs declining)",
                    "School context normalization (Naviance data)"
                ]
            },
            {
                "name": "Extracurricular Depth Assessment",
                "description": "Evaluate EC impact, leadership, and time commitment",
                "steps": [
                    "Spike identification (depth over breadth)",
                    "Leadership role validation",
                    "Impact measurement (quantifiable outcomes)",
                    "Time commitment analysis (hours/week)",
                    "Award/recognition inventory"
                ]
            },
            {
                "name": "Narrative Coherence Check",
                "description": "Assess story clarity and authentic voice",
                "steps": [
                    "Thread identification (what connects activities?)",
                    "Authentic voice check (sounds like student?)",
                    "Why This College fit demonstration",
                    "Personal growth arc clarity",
                    "Differentiation from peers"
                ]
            }
        ],
        "techniques": [
            "GPA normalization algorithms",
            "Test score percentile mapping",
            "EC impact scoring rubric",
            "Narrative thread extraction",
            "Competitive context calibration",
            "Gap priority ranking"
        ],
        "chips": [
            "CHIP-080-HUDA-INITIAL-DIAGNOSTIC",
            "CHIP-080-ACADEMIC-FOUNDATION-STRONG",
            "CHIP-080-EC-SPIKE-IDENTIFIED",
            "CHIP-080-NARRATIVE-COHERENCE-GAP"
        ],
        "metrics": {
            "success_criteria": [
                "All 4 quadrants assessed",
                "Top 3 strengths identified",
                "Top 3 gaps prioritized",
                "Actionable next steps defined",
                "Competitive context calibrated"
            ],
            "validation": "Diagnostic accuracy validated against admission outcomes; students address identified gaps successfully"
        },
        "triggers": {
            "conditions": [
                "new student assessment",
                "initial diagnostic",
                "competitiveness check",
                "profile evaluation",
                "where do I stand"
            ]
        }
    }'::jsonb,
    ARRAY['W001_initial_assessment', 'W004_strategic_profile', 'W018_brutally_honest_assessment'],
    'CoachingIntelligenceExtractor',
    0.90,
    0.70,
    '1.0.0',
    true
);

-- =============================================================================
-- TYPE-081: IvyScore Calculation (Coaching Fidelity: 92%) ⭐ CROWN JEWEL
-- =============================================================================
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, extraction_method, coaching_fidelity_score,
    confidence_threshold, version, active
) VALUES (
    'TYPE-081',
    'IvyScore Calculation',
    'DOMAIN_SPECIFIC',
    'assessment',
    'Calculate comprehensive competitiveness score across 9 dimensions using weighted rubric system with evidence-based scoring',
    '{
        "framework": {
            "name": "9-Dimension Weighted Rubric",
            "description": "Holistic competitiveness scoring system that evaluates academic foundation, extracurricular impact, and narrative strength",
            "mental_model": "Not just what you did, but how well you did it across all dimensions that matter to top colleges"
        },
        "tactics": [
            {
                "name": "Dimension Scoring Protocol",
                "description": "Score each of 9 dimensions on 0-10 scale with evidence",
                "steps": [
                    "1. GPA Scoring (0-10): Normalize by school context",
                    "2. Test Scores (0-10): Percentile-based scoring",
                    "3. Course Rigor (0-10): AP/IB/Honors depth",
                    "4. EC Leadership (0-10): Role significance + impact",
                    "5. EC Impact (0-10): Measurable outcomes + awards",
                    "6. EC Time (0-10): Commitment depth (hours/week × years)",
                    "7. Essays (0-10): Voice + insight + differentiation",
                    "8. Recommendations (0-10): Strength + specificity",
                    "9. Special Factors (0-10): URM, first-gen, adversity, hooks"
                ]
            },
            {
                "name": "Weighted Aggregation",
                "description": "Apply dimension weights and calculate final IvyScore",
                "steps": [
                    "Apply dimension weights (academic: 40%, EC: 35%, narrative: 20%, special: 5%)",
                    "Sum weighted scores to get raw score (0-100)",
                    "Apply school-tier modifier (target school selectivity)",
                    "Round to final IvyScore (0-100)"
                ]
            },
            {
                "name": "Tier Assignment",
                "description": "Map IvyScore to competitiveness tier",
                "steps": [
                    "Elite (90-100): Strong admit chance at HYPSM",
                    "Strong (80-89): Competitive at T20, strong at T50",
                    "Competitive (70-79): Realistic shot at T50, strong at T100",
                    "Developing (60-69): Building foundation, T100+ realistic",
                    "Foundation (<60): Significant gaps to address"
                ]
            }
        ],
        "techniques": [
            "GPA normalization by school profile",
            "Test score percentile mapping",
            "AP/IB rigor quantification",
            "EC impact scoring algorithm",
            "Leadership role weighting",
            "Time commitment calculation (hours × years)",
            "Essay quality rubric",
            "Recommendation strength assessment",
            "Special factors bonus calculation",
            "School-tier selectivity modifier"
        ],
        "chips": [
            "CHIP-081-GPA-NORMALIZATION-MATRIX",
            "CHIP-081-TEST-SCORE-PERCENTILE-MAP",
            "CHIP-081-EC-IMPACT-RUBRIC",
            "CHIP-081-LEADERSHIP-WEIGHT-TABLE",
            "CHIP-081-TIER-ASSIGNMENT-THRESHOLDS",
            "CHIP-081-DIMENSION-WEIGHTS"
        ],
        "metrics": {
            "success_criteria": [
                "All 9 dimensions scored with evidence",
                "Weighted aggregation correct",
                "Tier assignment accurate",
                "Gap analysis complete (lowest 3 dimensions)",
                "Score correlates with admission outcomes"
            ],
            "validation": "IvyScore accuracy validated against actual admission results; tier assignments match final outcomes 85%+"
        },
        "triggers": {
            "conditions": [
                "ivyscore",
                "competitiveness score",
                "where do I stand",
                "chances at",
                "calculate my score",
                "rubric assessment"
            ]
        }
    }'::jsonb,
    ARRAY['W001-W093_all_assessments', 'ivyscore_methodology', 'competitiveness_rubric'],
    'CoachingIntelligenceExtractor',
    0.92,
    0.70,
    '1.0.0',
    true
);

-- =============================================================================
-- TYPE-082: Gap Analysis Matrix (Coaching Fidelity: 88%)
-- =============================================================================
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, extraction_method, coaching_fidelity_score,
    confidence_threshold, version, active
) VALUES (
    'TYPE-082',
    'Gap Analysis Matrix',
    'DOMAIN_SPECIFIC',
    'assessment',
    'Systematic identification and prioritization of profile gaps with actionable remediation strategies',
    '{
        "framework": {
            "name": "Gap Identification and Prioritization Framework",
            "description": "Three-tier gap classification system with urgency and impact scoring",
            "mental_model": "Not all gaps are equal - prioritize by impact on admission chances and time required to close"
        },
        "tactics": [
            {
                "name": "Gap Identification Sweep",
                "description": "Systematically identify all gaps across 9 dimensions",
                "steps": [
                    "Compare current state to target school expectations",
                    "Identify missing elements (awards, leadership, test scores)",
                    "Assess narrative gaps (story coherence, voice clarity)",
                    "Check strategic positioning gaps (differentiation, fit)"
                ]
            },
            {
                "name": "Priority Classification",
                "description": "Classify gaps into Critical/Important/Nice-to-Have",
                "steps": [
                    "Critical: Must close for realistic chance (test scores, GPA trend)",
                    "Important: Significant impact if closed (leadership, awards)",
                    "Nice-to-Have: Incremental improvement (additional APs, minor ECs)"
                ]
            },
            {
                "name": "Action Plan Generation",
                "description": "Create time-bound action plans for top priority gaps",
                "steps": [
                    "Estimate time to close each gap",
                    "Sequence actions by dependency and deadline",
                    "Assign concrete next steps with owners",
                    "Set milestones and check-in dates"
                ]
            }
        ],
        "techniques": [
            "Competitive benchmark comparison",
            "Gap impact scoring",
            "Time-to-close estimation",
            "Dependency mapping",
            "Urgency calculation (deadline proximity)",
            "Feasibility assessment",
            "Resource requirement analysis"
        ],
        "chips": [
            "CHIP-082-SAT-SCORE-GAP-ACTION-PLAN",
            "CHIP-082-LEADERSHIP-GAP-SUMMER-PROGRAM",
            "CHIP-082-NARRATIVE-COHERENCE-ESSAY-PIVOT",
            "CHIP-082-AWARD-PIPELINE-DEVELOPMENT"
        ],
        "metrics": {
            "success_criteria": [
                "All gaps identified and documented",
                "Top 3 gaps prioritized with rationale",
                "Action plan created for each priority gap",
                "Time estimates realistic",
                "Student commits to action plan"
            ],
            "validation": "Gap closure rate tracks to plan; students execute on prioritized actions; admission outcomes improve"
        },
        "triggers": {
            "conditions": [
                "what are my gaps",
                "what should I improve",
                "weaknesses in my profile",
                "what am I missing",
                "gap analysis"
            ]
        }
    }'::jsonb,
    ARRAY['W001_W018_gap_identification', 'W044_strategic_consolidation', 'W047_10_spot_strategy'],
    'CoachingIntelligenceExtractor',
    0.88,
    0.70,
    '1.0.0',
    true
);

-- =============================================================================
-- TYPE-083: Archetype Classification (Coaching Fidelity: 87%)
-- =============================================================================
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, extraction_method, coaching_fidelity_score,
    confidence_threshold, version, active
) VALUES (
    'TYPE-083',
    'Archetype Classification',
    'DOMAIN_SPECIFIC',
    'assessment',
    'Classify student into strategic archetype based on profile strengths and positioning opportunities',
    '{
        "framework": {
            "name": "7-Archetype Classification System",
            "description": "Student archetypes based on spike identification and strategic positioning",
            "mental_model": "Every student has a natural spike - identify it, name it, build strategy around it"
        },
        "tactics": [
            {
                "name": "Spike Identification",
                "description": "Identify students primary area of excellence",
                "steps": [
                    "Analyze EC time distribution",
                    "Identify award/recognition patterns",
                    "Assess depth vs breadth balance",
                    "Determine authentic passion vs resume building"
                ]
            },
            {
                "name": "Archetype Mapping",
                "description": "Map student to one of 7 archetypes",
                "steps": [
                    "Academic Superstar: Perfect stats, research, Olympiads",
                    "Impact Entrepreneur: Founded initiatives with measurable outcomes",
                    "Creative Innovator: Arts, design, storytelling excellence",
                    "STEM Leader: CS/engineering depth + team leadership",
                    "Community Builder: Service leadership + systemic change",
                    "Renaissance Scholar: Genuine interdisciplinary excellence",
                    "Adversity Overcomer: Significant challenges + resilience"
                ]
            },
            {
                "name": "Strategy Alignment",
                "description": "Align gameplan to archetype strengths",
                "steps": [
                    "College list strategy by archetype fit",
                    "Essay angle optimization",
                    "EC development focused on spike deepening",
                    "Award pipeline targeted to archetype"
                ]
            }
        ],
        "techniques": [
            "Time allocation analysis",
            "Award pattern recognition",
            "Depth vs breadth scoring",
            "Authenticity validation",
            "Archetype-college fit mapping",
            "Differentiation potential assessment"
        ],
        "chips": [
            "CHIP-083-HUDA-IMPACT-ENTREPRENEUR",
            "CHIP-083-STEM-LEADER-PROFILE",
            "CHIP-083-CREATIVE-INNOVATOR-SPIKE",
            "CHIP-083-ARCHETYPE-COLLEGE-FIT-MATRIX"
        ],
        "metrics": {
            "success_criteria": [
                "Primary spike identified",
                "Archetype assigned with confidence",
                "Strategy aligned to archetype",
                "Student validates archetype as authentic",
                "Essay angles leverage archetype"
            ],
            "validation": "Archetype-aligned strategies yield better outcomes; students feel represented by their archetype"
        },
        "triggers": {
            "conditions": [
                "what type of student am I",
                "what''s my spike",
                "how should I position myself",
                "student archetype",
                "profile classification"
            ]
        }
    }'::jsonb,
    ARRAY['W001_profile_assessment', 'W047_major_selection', 'W050_positioning_pivot'],
    'CoachingIntelligenceExtractor',
    0.87,
    0.70,
    '1.0.0',
    true
);

-- =============================================================================
-- TYPE-084: Reality Calibration Protocol (Coaching Fidelity: 86%)
-- =============================================================================
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, extraction_method, coaching_fidelity_score,
    confidence_threshold, version, active
) VALUES (
    'TYPE-084',
    'Reality Calibration Protocol',
    'DOMAIN_SPECIFIC',
    'assessment',
    'Brutally honest assessment framework that calibrates student expectations with realistic admission chances',
    '{
        "framework": {
            "name": "Brutally Honest Calibration Framework",
            "description": "Evidence-based reality check that separates hope from realistic probability",
            "mental_model": "Kindness is truth - better to calibrate expectations early than face crushing disappointment later"
        },
        "tactics": [
            {
                "name": "Competitive Context Establishment",
                "description": "Set realistic baseline using admission data",
                "steps": [
                    "Pull historical Naviance data for target schools",
                    "Compare student stats to admitted students",
                    "Calculate admit rate by student tier",
                    "Show competitive landscape visually"
                ]
            },
            {
                "name": "Honest Conversation Protocol",
                "description": "Deliver difficult truths with empathy and actionability",
                "steps": [
                    "Start with students self-assessment",
                    "Present data-driven reality",
                    "Acknowledge gap between hope and probability",
                    "Immediately pivot to action plan",
                    "End with what IS possible"
                ]
            },
            {
                "name": "Recalibration Strategy",
                "description": "Adjust targets and strategy based on honest assessment",
                "steps": [
                    "Identify realistic reach/target/safety distribution",
                    "Adjust college list to include achievable options",
                    "Focus energy on gaps that move the needle",
                    "Set milestone-based recalibration checkpoints"
                ]
            }
        ],
        "techniques": [
            "Naviance data analysis",
            "Admit rate stratification",
            "Statistical probability modeling",
            "Empathy-wrapped truth delivery",
            "Immediate action pivoting",
            "Hope maintenance while reality-grounding",
            "Milestone-based recalibration"
        ],
        "chips": [
            "CHIP-084-W018-BRUTAL-HONESTY-SESSION",
            "CHIP-084-NAVIANCE-DATA-REVEAL",
            "CHIP-084-EXPECTATION-RECALIBRATION",
            "CHIP-084-ACHIEVABLE-EXCELLENCE-PIVOT"
        ],
        "metrics": {
            "success_criteria": [
                "Student understands realistic chances",
                "Expectations calibrated to data",
                "College list adjusted appropriately",
                "Action plan focused on high-impact gaps",
                "Hope maintained despite reality check"
            ],
            "validation": "Students avoid unrealistic fixations; final college lists balanced; fewer crushing disappointments"
        },
        "triggers": {
            "conditions": [
                "what are my chances at",
                "be honest with me",
                "realistic assessment",
                "where do I actually stand",
                "brutal honesty"
            ]
        }
    }'::jsonb,
    ARRAY['W018_brutally_honest_assessment', 'W024_strategic_college_selection', 'naviance_data_sessions'],
    'CoachingIntelligenceExtractor',
    0.86,
    0.70,
    '1.0.0',
    true
);

-- =============================================================================
-- TYPE-085: Narrative Coherence Audit (Coaching Fidelity: 85%)
-- =============================================================================
INSERT INTO intelligence_type_registry (
    type_id, name, category, domain, description, components,
    source_data, extraction_method, coaching_fidelity_score,
    confidence_threshold, version, active
) VALUES (
    'TYPE-085',
    'Narrative Coherence Audit',
    'DOMAIN_SPECIFIC',
    'assessment',
    'Evaluate whether student profile tells a clear, authentic, differentiated story that AOs can follow',
    '{
        "framework": {
            "name": "3-Thread Narrative Coherence Framework",
            "description": "Assess whether activities, interests, and identity form clear narrative threads",
            "mental_model": "AOs read 50+ apps per day - if they can not instantly see your thread, you lose"
        },
        "tactics": [
            {
                "name": "Thread Identification",
                "description": "Extract narrative threads connecting student activities",
                "steps": [
                    "List all activities chronologically",
                    "Group activities by theme/connection",
                    "Identify 1-3 clear threads (not 10 disconnected activities)",
                    "Test if thread is authentic (passion) or constructed (resume)"
                ]
            },
            {
                "name": "Coherence Assessment",
                "description": "Evaluate clarity and strength of narrative",
                "steps": [
                    "Can AO understand your story in 30 seconds?",
                    "Does story explain why you chose your activities?",
                    "Does story connect to intended major/career?",
                    "Is voice authentic (sounds like you, not ChatGPT)?",
                    "Does story differentiate from peers?"
                ]
            },
            {
                "name": "Gap Remediation",
                "description": "Fix narrative incoherence issues",
                "steps": [
                    "If thread missing: Identify retroactive connection",
                    "If voice inauthentic: Extract real stories from conversation",
                    "If differentiation weak: Find unique angle/perspective",
                    "If Why This College unclear: Do deep school research"
                ]
            }
        ],
        "techniques": [
            "Activity clustering analysis",
            "Thread extraction algorithm",
            "Authenticity validation",
            "Voice pattern recognition",
            "Differentiation scoring",
            "Why This College fit testing",
            "30-second clarity test"
        ],
        "chips": [
            "CHIP-085-HUDA-SYNTHORIA-THREAD",
            "CHIP-085-GAMING-IDENTITY-COHERENCE",
            "CHIP-085-NEURODIVERSITY-NARRATIVE-ARC",
            "CHIP-085-THREAD-RETROACTIVE-CONNECTION"
        ],
        "metrics": {
            "success_criteria": [
                "1-3 clear threads identified",
                "Activities cluster meaningfully",
                "Story passes 30-second clarity test",
                "Voice authentic (not generic)",
                "Differentiation from peers clear",
                "Why This College specific and believable"
            ],
            "validation": "Essays feel cohesive; AOs can summarize student in one sentence; acceptance rate correlates with narrative clarity"
        },
        "triggers": {
            "conditions": [
                "does my profile make sense",
                "what''s my story",
                "narrative coherence",
                "do my activities connect",
                "how do I explain"
            ]
        }
    }'::jsonb,
    ARRAY['W047_college_app_kickoff', 'W057-W075_essay_sessions', 'W062_identity_crystallization'],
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
    assessment_count INTEGER;
    total_count INTEGER;
BEGIN
    -- Count assessment types
    SELECT COUNT(*) INTO assessment_count
    FROM intelligence_type_registry
    WHERE domain = 'assessment' AND active = true;

    -- Count all types
    SELECT COUNT(*) INTO total_count
    FROM intelligence_type_registry
    WHERE active = true;

    RAISE NOTICE '';
    RAISE NOTICE '═══════════════════════════════════════════════════════════════';
    RAISE NOTICE '  ✅ MIGRATION 008 COMPLETED SUCCESSFULLY';
    RAISE NOTICE '═══════════════════════════════════════════════════════════════';
    RAISE NOTICE '  Populated % assessment intelligence types from v10:', assessment_count;
    RAISE NOTICE '';
    RAISE NOTICE '  Assessment Types:';
    RAISE NOTICE '  - TYPE-080: Diagnostic Profile Assessment (90%% fidelity)';
    RAISE NOTICE '  - TYPE-081: IvyScore Calculation (92%% fidelity) ⭐ CROWN JEWEL';
    RAISE NOTICE '  - TYPE-082: Gap Analysis Matrix (88%% fidelity)';
    RAISE NOTICE '  - TYPE-083: Archetype Classification (87%% fidelity)';
    RAISE NOTICE '  - TYPE-084: Reality Calibration Protocol (86%% fidelity)';
    RAISE NOTICE '  - TYPE-085: Narrative Coherence Audit (85%% fidelity)';
    RAISE NOTICE '';
    RAISE NOTICE '  Average coaching fidelity: 88.0%%';
    RAISE NOTICE '  Total intelligence types: %', total_count;
    RAISE NOTICE '  - 7 Universal (inherited by all agents)';
    RAISE NOTICE '  - 6 Assessment (domain-specific)';
    RAISE NOTICE '';
    RAISE NOTICE '  🎯 AssessmentAgentV2 now has access to 13 intelligence types!';
    RAISE NOTICE '═══════════════════════════════════════════════════════════════';
    RAISE NOTICE '';
END $$;
