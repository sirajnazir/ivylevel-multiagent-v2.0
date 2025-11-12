-- ============================================================================
-- Migration 006: Revise Intelligence Registry for v10 Structure
-- REVISED to match v10's exact structure with single JSONB components field
-- ============================================================================

-- Enable migrations
SET app.migration = true;

BEGIN;

-- Drop old table (clean slate for v10 migration)
DROP TABLE IF EXISTS intelligence_type_registry CASCADE;

-- Create intelligence type registry table with v10 structure
-- This stores ALL 46 intelligence types from v10
CREATE TABLE intelligence_type_registry (
    -- Level 1: Identity
    type_id VARCHAR(20) PRIMARY KEY,           -- TYPE-001, TYPE-081, etc.
    name VARCHAR(200) NOT NULL,                -- "IvyScore Calculation"
    category VARCHAR(50) NOT NULL,             -- UNIVERSAL or DOMAIN_SPECIFIC
    domain VARCHAR(50),                        -- "assessment", "gameplan", etc.
    description TEXT NOT NULL,

    -- Levels 2-5: Complete hierarchy stored as JSONB
    -- This matches v10's IntelligenceComponents exactly
    components JSONB NOT NULL,                 -- {framework, tactics, techniques, chips, metrics, triggers}

    -- Provenance (NEW in v2.0)
    source_data TEXT[],                        -- ["W001-W008_sessions", "student_huda"]
    extraction_method VARCHAR(100) DEFAULT 'manual',
    coaching_fidelity_score DECIMAL(3,2) DEFAULT 0.00 CHECK (coaching_fidelity_score BETWEEN 0 AND 1),

    -- Execution
    confidence_threshold DECIMAL(3,2) DEFAULT 0.70 CHECK (confidence_threshold BETWEEN 0 AND 1),

    -- Effectiveness tracking
    usage_count INTEGER DEFAULT 0,
    success_count INTEGER DEFAULT 0,

    -- Metadata
    version VARCHAR(20) DEFAULT '1.0.0',
    active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),

    -- Constraints
    CHECK (category IN ('UNIVERSAL', 'DOMAIN_SPECIFIC')),
    CHECK (usage_count >= success_count)  -- Can't have more successes than uses
);

-- Indexes for fast lookups
CREATE INDEX idx_intelligence_category ON intelligence_type_registry(category);
CREATE INDEX idx_intelligence_domain ON intelligence_type_registry(domain);
CREATE INDEX idx_intelligence_active ON intelligence_type_registry(active);
CREATE INDEX idx_intelligence_effectiveness ON intelligence_type_registry((success_count::float / NULLIF(usage_count, 0)));

-- GIN index for JSONB components (enables fast searches within framework/tactics/etc.)
CREATE INDEX idx_intelligence_components ON intelligence_type_registry USING GIN (components);

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_intelligence_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger to auto-update updated_at
CREATE TRIGGER intelligence_updated_at_trigger
    BEFORE UPDATE ON intelligence_type_registry
    FOR EACH ROW
    EXECUTE FUNCTION update_intelligence_updated_at();

-- Comments
COMMENT ON TABLE intelligence_type_registry IS 'Registry of all 46 intelligence types from v10 (REVISED)';
COMMENT ON COLUMN intelligence_type_registry.type_id IS 'Unique identifier (TYPE-XXX)';
COMMENT ON COLUMN intelligence_type_registry.components IS 'Complete 5-level hierarchy as JSONB: framework, tactics, techniques, chips, metrics, triggers';
COMMENT ON COLUMN intelligence_type_registry.coaching_fidelity_score IS 'How well this matches Jenny coaching (0-1)';

COMMIT;

-- =============================================================================
-- MIGRATION COMPLETE
-- =============================================================================

DO $$
BEGIN
    RAISE NOTICE '';
    RAISE NOTICE '═══════════════════════════════════════════════════════════════';
    RAISE NOTICE '  ✅ MIGRATION 006 COMPLETED SUCCESSFULLY';
    RAISE NOTICE '═══════════════════════════════════════════════════════════════';
    RAISE NOTICE '  Revised intelligence_type_registry for v10 structure';
    RAISE NOTICE '  - Single JSONB components field (framework, tactics, techniques, chips, metrics, triggers)';
    RAISE NOTICE '  - Provenance tracking (source_data, coaching_fidelity_score)';
    RAISE NOTICE '  - Effectiveness tracking (usage_count, success_count)';
    RAISE NOTICE '  Ready for 7 universal types migration';
    RAISE NOTICE '═══════════════════════════════════════════════════════════════';
    RAISE NOTICE '';
END $$;
