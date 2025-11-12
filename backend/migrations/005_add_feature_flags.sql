-- =============================================================================
-- MIGRATION: Add Feature Flag Tables
-- Version: 005
-- Date: 2025-11-12
-- Purpose: Add feature flag system for v1.6 → v2.0 gradual rollout
-- =============================================================================

-- Enable migrations
SET app.migration = true;

BEGIN;

-- =============================================================================
-- TABLE 1: feature_flags
-- Purpose: Global feature flag configuration
-- =============================================================================

CREATE TABLE IF NOT EXISTS feature_flags (
    flag_name VARCHAR(100) PRIMARY KEY,
    enabled BOOLEAN DEFAULT FALSE,
    rollout_percentage INTEGER DEFAULT 0 CHECK (rollout_percentage >= 0 AND rollout_percentage <= 100),
    description TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    updated_by TEXT
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_feature_flags_enabled ON feature_flags(enabled);

-- Comments
COMMENT ON TABLE feature_flags IS 'Global feature flag configuration for gradual rollout';
COMMENT ON COLUMN feature_flags.rollout_percentage IS 'Percentage of users to enable (0-100)';

-- =============================================================================
-- TABLE 2: feature_flag_overrides
-- Purpose: Student-specific flag overrides
-- =============================================================================

CREATE TABLE IF NOT EXISTS feature_flag_overrides (
    id SERIAL PRIMARY KEY,
    flag_name VARCHAR(100) NOT NULL REFERENCES feature_flags(flag_name) ON DELETE CASCADE,
    student_id TEXT NOT NULL,
    enabled BOOLEAN NOT NULL,
    reason TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    created_by TEXT,

    UNIQUE(flag_name, student_id)
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_feature_flag_overrides_flag ON feature_flag_overrides(flag_name);
CREATE INDEX IF NOT EXISTS idx_feature_flag_overrides_student ON feature_flag_overrides(student_id);

-- Comments
COMMENT ON TABLE feature_flag_overrides IS 'Student-specific feature flag overrides';
COMMENT ON COLUMN feature_flag_overrides.reason IS 'Why this student has an override (testing, early access, etc.)';

-- =============================================================================
-- TABLE 3: feature_flag_usage_stats
-- Purpose: Track feature flag usage for monitoring
-- =============================================================================

CREATE TABLE IF NOT EXISTS feature_flag_usage_stats (
    id SERIAL PRIMARY KEY,
    flag_name VARCHAR(100) NOT NULL REFERENCES feature_flags(flag_name) ON DELETE CASCADE,
    date DATE NOT NULL,

    -- Usage counts
    total_checks INTEGER DEFAULT 0,
    enabled_count INTEGER DEFAULT 0,
    disabled_count INTEGER DEFAULT 0,

    -- Unique students
    unique_students_enabled INTEGER DEFAULT 0,
    unique_students_disabled INTEGER DEFAULT 0,

    -- Updated at
    last_updated TIMESTAMP DEFAULT NOW(),

    UNIQUE(flag_name, date)
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_feature_flag_usage_flag ON feature_flag_usage_stats(flag_name);
CREATE INDEX IF NOT EXISTS idx_feature_flag_usage_date ON feature_flag_usage_stats(date);

-- Comments
COMMENT ON TABLE feature_flag_usage_stats IS 'Daily usage statistics for feature flags';

-- =============================================================================
-- INSERT DEFAULT FLAGS
-- =============================================================================

-- Flag 1: USE_BASE_AGENT (main v2.0 rollout flag)
INSERT INTO feature_flags (
    flag_name,
    enabled,
    rollout_percentage,
    description,
    updated_by
) VALUES (
    'USE_BASE_AGENT',
    FALSE,
    0,
    'Enable v2.0 BaseAgent architecture (vs v1.6 standalone agents)',
    'migration_005'
);

-- Flag 2: USE_INTELLIGENCE_REGISTRY
INSERT INTO feature_flags (
    flag_name,
    enabled,
    rollout_percentage,
    description,
    updated_by
) VALUES (
    'USE_INTELLIGENCE_REGISTRY',
    FALSE,
    0,
    'Enable IntelligenceRegistry for dynamic intelligence loading',
    'migration_005'
);

-- Flag 3: USE_ARCHETYPE_SYSTEM (future)
INSERT INTO feature_flags (
    flag_name,
    enabled,
    rollout_percentage,
    description,
    updated_by
) VALUES (
    'USE_ARCHETYPE_SYSTEM',
    FALSE,
    0,
    'Enable archetype classification system (Phase D)',
    'migration_005'
);

-- Flag 4: USE_TWO_STREAM_MODEL (future)
INSERT INTO feature_flags (
    flag_name,
    enabled,
    rollout_percentage,
    description,
    updated_by
) VALUES (
    'USE_TWO_STREAM_MODEL',
    FALSE,
    0,
    'Enable two-stream model (content + EQ separation) (Phase E)',
    'migration_005'
);

-- =============================================================================
-- VERIFICATION CHECKS
-- =============================================================================

DO $$
DECLARE
    flag_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO flag_count FROM feature_flags;

    IF flag_count != 4 THEN
        RAISE EXCEPTION '❌ Expected 4 default flags, found %', flag_count;
    END IF;

    RAISE NOTICE '✅ Created 4 default feature flags';
END $$;

COMMIT;

-- =============================================================================
-- MIGRATION COMPLETE
-- =============================================================================

DO $$
BEGIN
    RAISE NOTICE '';
    RAISE NOTICE '═══════════════════════════════════════════════════════════════';
    RAISE NOTICE '  ✅ MIGRATION 005 COMPLETED SUCCESSFULLY';
    RAISE NOTICE '═══════════════════════════════════════════════════════════════';
    RAISE NOTICE '  Created 3 feature flag tables';
    RAISE NOTICE '  Inserted 4 default feature flags';
    RAISE NOTICE '  All flags start at 0%% rollout (safe)';
    RAISE NOTICE '  Ready for gradual v1.6 → v2.0 rollout';
    RAISE NOTICE '═══════════════════════════════════════════════════════════════';
    RAISE NOTICE '';
END $$;
