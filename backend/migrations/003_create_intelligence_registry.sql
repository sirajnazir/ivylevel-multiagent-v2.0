-- =============================================================================
-- MIGRATION: Create Intelligence Type Registry Table
-- Version: 003
-- Date: 2025-11-12
-- Purpose: Create table to store intelligence types with 5-level hierarchy
--
-- This table stores the intelligence type registry for v2.0
-- Each row represents one intelligence type (universal or domain-specific)
-- =============================================================================

-- Enable migrations
SET app.migration = true;

BEGIN;

-- Create intelligence_type_registry table
CREATE TABLE IF NOT EXISTS intelligence_type_registry (
    -- Level 1: Identity
    type_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN ('UNIVERSAL', 'DOMAIN_SPECIFIC')),
    domain TEXT,  -- NULL for universal types, e.g., 'assessment', 'gameplan' for domain-specific
    version TEXT NOT NULL DEFAULT '1.0.0',

    -- Level 2: Framework (Mental Model)
    framework_id TEXT,
    framework_name TEXT,
    framework_description TEXT,
    framework_data JSONB,  -- Contains core principle, mental model, dimensions

    -- Level 3: Tactics (Executable Procedures)
    tactics JSONB,  -- Array of tactic objects with name, when, expected_outcome, process

    -- Level 4: Techniques (Atomic Actions)
    techniques JSONB,  -- Array of technique objects with name, input, process, output

    -- Level 5: Chips (Knowledge Artifacts)
    chip_ids TEXT[],  -- Array of chip IDs that reference framework_chip_registry

    -- Metadata
    metrics JSONB,  -- Effectiveness scores, usage counts, success rates
    triggers JSONB,  -- Activation patterns, student states that trigger this type
    provenance JSONB,  -- Source transcripts, extraction info, validation status
    archetype_adaptations JSONB,  -- How this type adapts for different student archetypes

    -- Status and tracking
    status TEXT DEFAULT 'active' CHECK (status IN ('active', 'deprecated', 'testing')),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by TEXT,
    updated_by TEXT
);

-- Create indexes for common queries
CREATE INDEX IF NOT EXISTS idx_intelligence_type_category ON intelligence_type_registry(category);
CREATE INDEX IF NOT EXISTS idx_intelligence_type_domain ON intelligence_type_registry(domain);
CREATE INDEX IF NOT EXISTS idx_intelligence_type_status ON intelligence_type_registry(status);

-- Add comments
COMMENT ON TABLE intelligence_type_registry IS 'Registry of all intelligence types (universal and domain-specific) with complete 5-level hierarchies';
COMMENT ON COLUMN intelligence_type_registry.type_id IS 'Unique identifier (e.g., TYPE-005, TYPE-020)';
COMMENT ON COLUMN intelligence_type_registry.category IS 'UNIVERSAL (all agents) or DOMAIN_SPECIFIC (specific agents)';
COMMENT ON COLUMN intelligence_type_registry.domain IS 'Domain for domain-specific types (assessment, gameplan, etc.) - NULL for universal';
COMMENT ON COLUMN intelligence_type_registry.framework_data IS 'Level 2: Core principle, mental model, dimensions (JSONB)';
COMMENT ON COLUMN intelligence_type_registry.tactics IS 'Level 3: Array of tactic objects (JSONB)';
COMMENT ON COLUMN intelligence_type_registry.techniques IS 'Level 4: Array of technique objects (JSONB)';
COMMENT ON COLUMN intelligence_type_registry.chip_ids IS 'Level 5: Array of framework chip IDs';

COMMIT;

-- Verification
DO $$
BEGIN
    RAISE NOTICE '';
    RAISE NOTICE '═══════════════════════════════════════════════════════════════';
    RAISE NOTICE '  ✅ MIGRATION 003 COMPLETED SUCCESSFULLY';
    RAISE NOTICE '═══════════════════════════════════════════════════════════════';
    RAISE NOTICE '  Created intelligence_type_registry table';
    RAISE NOTICE '  Created indexes for category, domain, status';
    RAISE NOTICE '  Ready for Task 1.5 to populate 7 universal types';
    RAISE NOTICE '═══════════════════════════════════════════════════════════════';
    RAISE NOTICE '';
END $$;
