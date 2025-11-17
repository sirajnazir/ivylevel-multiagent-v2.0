-- ============================================================================
-- IVYLEVEL V2.3.0 - EQ ENHANCEMENT INFRASTRUCTURE
-- ============================================================================
-- Date: 2025-11-15
-- Purpose: Add telemetry and configuration tables for EQ enhancement system
-- Compatible with: Existing eq_utterances, eq_calibration_stats, eq_signal_sets, eq_signals

-- ============================================================================
-- PERFORMANCE INDEXES
-- ============================================================================

-- Optimize queries for warmth examples
CREATE INDEX IF NOT EXISTS idx_eq_utterances_jenny_warmth
ON eq_utterances(speaker, ((cues->>'warmth')::boolean))
WHERE speaker = 'Jenny' AND (cues->>'warmth')::boolean = true;

-- Optimize queries for celebration examples
CREATE INDEX IF NOT EXISTS idx_eq_utterances_jenny_celebration
ON eq_utterances(speaker, ((cues->>'celebration')::boolean))
WHERE speaker = 'Jenny' AND (cues->>'celebration')::boolean = true;

-- Optimize queries for move type
CREATE INDEX IF NOT EXISTS idx_eq_utterances_move_speaker
ON eq_utterances(move_type, speaker);

-- Optimize session queries
CREATE INDEX IF NOT EXISTS idx_eq_calibration_lookup
ON eq_calibration_stats(student_id, session_id, last_updated DESC);

-- ============================================================================
-- NEW TABLES
-- ============================================================================

-- Table 1: Enhancement Telemetry
-- Tracks every EQ enhancement request/response for monitoring
CREATE TABLE IF NOT EXISTS eq_enhancement_telemetry (
    id SERIAL PRIMARY KEY,
    request_id UUID DEFAULT gen_random_uuid(),
    agent_type VARCHAR(50),
    session_type VARCHAR(50),
    coach VARCHAR(50),
    student_id VARCHAR(255),
    session_id VARCHAR(255),
    original_content TEXT,
    enhanced_content TEXT,
    original_length INT,
    enhanced_length INT,
    cues_applied JSONB,
    move_type VARCHAR(100),
    examples_used JSONB,
    warmth_score NUMERIC(3,2),
    specificity_score NUMERIC(3,2),
    celebration_detected BOOLEAN,
    celebration_rate NUMERIC(4,3),
    enhancement_time_ms INT,
    confidence NUMERIC(3,2),
    error_message TEXT,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for telemetry queries
CREATE INDEX IF NOT EXISTS idx_telemetry_student_session
ON eq_enhancement_telemetry(student_id, session_id, created_at DESC);

CREATE INDEX IF NOT EXISTS idx_telemetry_agent_date
ON eq_enhancement_telemetry(agent_type, created_at DESC);

CREATE INDEX IF NOT EXISTS idx_telemetry_performance
ON eq_enhancement_telemetry(enhancement_time_ms, created_at DESC);

-- Table 2: Agent Configuration
-- Feature flags and settings per agent
CREATE TABLE IF NOT EXISTS eq_agent_config (
    agent_type VARCHAR(50) PRIMARY KEY,
    enabled BOOLEAN DEFAULT true,
    default_coach VARCHAR(50) DEFAULT 'jenny',
    target_warmth NUMERIC(3,2) DEFAULT 0.85,
    target_celebration NUMERIC(3,2) DEFAULT 0.11,
    target_specificity NUMERIC(3,2) DEFAULT 0.92,
    min_response_length INT DEFAULT 60,
    max_response_length INT DEFAULT 120,
    cache_enabled BOOLEAN DEFAULT true,
    config JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Trigger to update updated_at
CREATE OR REPLACE FUNCTION update_eq_agent_config_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_eq_agent_config_updated_at
BEFORE UPDATE ON eq_agent_config
FOR EACH ROW
EXECUTE FUNCTION update_eq_agent_config_timestamp();

-- Table 3: Coach Profiles
-- Configuration for different coaching personalities
CREATE TABLE IF NOT EXISTS eq_coach_profiles (
    coach_name VARCHAR(50) PRIMARY KEY,
    display_name VARCHAR(100),
    description TEXT,
    warmth_baseline NUMERIC(3,2) DEFAULT 0.85,
    celebration_rate NUMERIC(3,2) DEFAULT 0.11,
    specificity_baseline NUMERIC(3,2) DEFAULT 0.92,
    response_style VARCHAR(50) DEFAULT 'professional',
    active BOOLEAN DEFAULT true,
    profile_data JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- SEED DATA
-- ============================================================================

-- Insert default agent configurations
INSERT INTO eq_agent_config (agent_type, enabled, default_coach) VALUES
    ('assessment', true, 'jenny'),
    ('gameplan', true, 'jenny'),
    ('execution', true, 'jenny'),
    ('awards', true, 'jenny'),
    ('extracurriculars', true, 'jenny'),
    ('programs', true, 'jenny'),
    ('scholarships', true, 'jenny')
ON CONFLICT (agent_type) DO NOTHING;

-- Insert coach profiles
INSERT INTO eq_coach_profiles (coach_name, display_name, description, warmth_baseline, celebration_rate, specificity_baseline, response_style, active) VALUES
    ('jenny', 'Jenny', 'Warm Stanford college admissions coach with professional tone', 0.85, 0.11, 0.92, 'professional', true),
    ('huda', 'Huda', 'Peer mentor with casual, relatable style', 0.90, 0.15, 0.88, 'casual', false),
    ('system', 'System', 'Neutral system responses (fallback)', 0.50, 0.00, 0.70, 'neutral', true)
ON CONFLICT (coach_name) DO NOTHING;

-- ============================================================================
-- VERIFICATION QUERIES
-- ============================================================================

-- Verify existing EQ infrastructure
DO $$
DECLARE
    utterance_count INT;
    session_count INT;
    jenny_count INT;
BEGIN
    -- Count utterances
    SELECT COUNT(*) INTO utterance_count FROM eq_utterances;
    SELECT COUNT(DISTINCT set_id) INTO session_count FROM eq_utterances;
    SELECT COUNT(*) INTO jenny_count FROM eq_utterances WHERE speaker = 'Jenny';

    RAISE NOTICE 'EQ Infrastructure Verified:';
    RAISE NOTICE '  Total Utterances: %', utterance_count;
    RAISE NOTICE '  Unique Sessions: %', session_count;
    RAISE NOTICE '  Jenny Utterances: %', jenny_count;

    IF utterance_count < 100 THEN
        RAISE WARNING 'Low utterance count detected. Expected 1,961+';
    END IF;

    IF jenny_count < 100 THEN
        RAISE WARNING 'Low Jenny utterance count. Expected 185+';
    END IF;
END $$;

-- ============================================================================
-- UTILITY VIEWS
-- ============================================================================

-- View 1: Enhancement Performance Dashboard
CREATE OR REPLACE VIEW v_eq_enhancement_performance AS
SELECT
    agent_type,
    DATE(created_at) as date,
    COUNT(*) as total_enhancements,
    AVG(enhancement_time_ms) as avg_latency_ms,
    PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY enhancement_time_ms) as p50_latency_ms,
    PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY enhancement_time_ms) as p95_latency_ms,
    PERCENTILE_CONT(0.99) WITHIN GROUP (ORDER BY enhancement_time_ms) as p99_latency_ms,
    AVG(warmth_score) as avg_warmth,
    AVG(specificity_score) as avg_specificity,
    AVG(celebration_rate) as avg_celebration_rate,
    SUM(CASE WHEN error_message IS NOT NULL THEN 1 ELSE 0 END) as error_count
FROM eq_enhancement_telemetry
GROUP BY agent_type, DATE(created_at)
ORDER BY date DESC, agent_type;

-- View 2: Student EQ Profile
CREATE OR REPLACE VIEW v_student_eq_profile AS
SELECT
    s.student_id,
    COUNT(DISTINCT s.session_id) as total_sessions,
    SUM(s.response_count) as total_responses,
    SUM(s.celebration_count) as total_celebrations,
    AVG(s.celebration_rate) as avg_celebration_rate,
    MAX(s.last_updated) as last_session_date
FROM eq_calibration_stats s
GROUP BY s.student_id;

-- View 3: Agent Adoption Status
CREATE OR REPLACE VIEW v_eq_agent_adoption AS
SELECT
    c.agent_type,
    c.enabled,
    c.default_coach,
    COUNT(DISTINCT t.session_id) as sessions_enhanced,
    MAX(t.created_at) as last_enhancement_date,
    AVG(t.warmth_score) as avg_warmth,
    AVG(t.celebration_rate) as avg_celebration_rate
FROM eq_agent_config c
LEFT JOIN eq_enhancement_telemetry t ON c.agent_type = t.agent_type
GROUP BY c.agent_type, c.enabled, c.default_coach
ORDER BY c.agent_type;

-- ============================================================================
-- GRANT PERMISSIONS
-- ============================================================================

-- Grant access to backend user (adjust user as needed)
-- GRANT SELECT, INSERT, UPDATE ON eq_enhancement_telemetry TO ivylevel_backend;
-- GRANT SELECT, UPDATE ON eq_agent_config TO ivylevel_backend;
-- GRANT SELECT ON eq_coach_profiles TO ivylevel_backend;

-- ============================================================================
-- COMPLETION MESSAGE
-- ============================================================================

DO $$
BEGIN
    RAISE NOTICE '========================================';
    RAISE NOTICE 'IvyLevel v2.3.0 Migration Complete!';
    RAISE NOTICE '========================================';
    RAISE NOTICE 'New Tables Created:';
    RAISE NOTICE '  - eq_enhancement_telemetry';
    RAISE NOTICE '  - eq_agent_config (7 agents configured)';
    RAISE NOTICE '  - eq_coach_profiles (3 coaches seeded)';
    RAISE NOTICE '';
    RAISE NOTICE 'New Indexes Created:';
    RAISE NOTICE '  - Performance indexes on eq_utterances';
    RAISE NOTICE '  - Telemetry query indexes';
    RAISE NOTICE '';
    RAISE NOTICE 'Views Created:';
    RAISE NOTICE '  - v_eq_enhancement_performance';
    RAISE NOTICE '  - v_student_eq_profile';
    RAISE NOTICE '  - v_eq_agent_adoption';
    RAISE NOTICE '';
    RAISE NOTICE 'Status: READY FOR v2.3.0 SERVICE DEPLOYMENT';
    RAISE NOTICE '========================================';
END $$;
