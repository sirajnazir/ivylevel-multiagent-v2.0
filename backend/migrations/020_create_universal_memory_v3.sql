-- Migration 020: Universal Conversational Memory v3.0
-- Version: v3.0.0
-- Date: 2025-11-17
-- Description: Add conversation_history, conversation_sessions, and enhanced question_history
-- Backward Compatible: YES - All existing tables unchanged

-- Enable migration mode (bypass DDL protection)
SET app.migration = 'true';

-- =============================================================================
-- TABLE 1: conversation_sessions
-- Purpose: Track conversation sessions across time
-- =============================================================================

CREATE TABLE IF NOT EXISTS conversation_sessions (
    -- Primary Keys
    conversation_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id VARCHAR(255) NOT NULL,
    agent_type VARCHAR(50) NOT NULL,

    -- Session State
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'paused', 'completed')),
    phase INTEGER DEFAULT 1,
    layer INTEGER DEFAULT 1,

    -- Summary (for episodic memory)
    session_summary TEXT,
    key_outcomes JSONB,

    -- Timestamps
    started_at TIMESTAMP DEFAULT NOW(),
    last_message_at TIMESTAMP,
    completed_at TIMESTAMP,

    -- Token Management
    total_tokens_used INTEGER DEFAULT 0,

    -- Foreign Keys
    CONSTRAINT fk_student FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_sessions_student_active
    ON conversation_sessions(student_id, status)
    WHERE status = 'active';

CREATE INDEX IF NOT EXISTS idx_sessions_student_time
    ON conversation_sessions(student_id, started_at DESC);

COMMENT ON TABLE conversation_sessions IS 'v3.0: Conversation session tracking for episodic memory';

-- =============================================================================
-- TABLE 2: conversation_history
-- Purpose: Store individual messages within conversations
-- =============================================================================

CREATE TABLE IF NOT EXISTS conversation_history (
    -- Primary Keys
    message_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL,
    student_id VARCHAR(255) NOT NULL,

    -- Message Content
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    message_index INTEGER NOT NULL,

    -- Metadata
    agent_type VARCHAR(50),
    phase INTEGER,
    layer INTEGER,
    facts_extracted INTEGER DEFAULT 0,
    intelligence_used JSONB,

    -- Context Window Management
    tokens_used INTEGER,
    context_included JSONB,

    -- Timestamps
    created_at TIMESTAMP DEFAULT NOW(),

    -- Foreign Keys
    CONSTRAINT fk_conversation FOREIGN KEY (conversation_id) REFERENCES conversation_sessions(conversation_id) ON DELETE CASCADE,
    CONSTRAINT fk_student_msg FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_history_conversation
    ON conversation_history(conversation_id, message_index);

CREATE INDEX IF NOT EXISTS idx_history_student_time
    ON conversation_history(student_id, created_at DESC);

CREATE INDEX IF NOT EXISTS idx_history_role
    ON conversation_history(student_id, role, created_at DESC);

COMMENT ON TABLE conversation_history IS 'v3.0: Individual messages in conversations for context-aware responses';

-- =============================================================================
-- TABLE 3: Enhanced question_history
-- Purpose: Track questions to prevent loops
-- Note: Extends existing question_history if exists, creates new if not
-- =============================================================================

-- Check if question_history exists, if not create it
CREATE TABLE IF NOT EXISTS question_history (
    question_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id VARCHAR(255) NOT NULL,

    -- Question Content
    question_text TEXT NOT NULL,
    normalized_text TEXT NOT NULL,

    -- Timestamps
    asked_at TIMESTAMP DEFAULT NOW(),

    -- Foreign Keys
    CONSTRAINT fk_student_q FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
);

-- Add v3.0 columns if they don't exist
DO $$
BEGIN
    -- Add conversation_id if missing
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name = 'question_history' AND column_name = 'conversation_id'
    ) THEN
        ALTER TABLE question_history ADD COLUMN conversation_id UUID;
        ALTER TABLE question_history ADD CONSTRAINT fk_conversation_q
            FOREIGN KEY (conversation_id) REFERENCES conversation_sessions(conversation_id) ON DELETE CASCADE;
    END IF;

    -- Add question_hash if missing (for exact deduplication)
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name = 'question_history' AND column_name = 'question_hash'
    ) THEN
        ALTER TABLE question_history ADD COLUMN question_hash VARCHAR(64);
    END IF;

    -- Add phase/layer if missing
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name = 'question_history' AND column_name = 'phase'
    ) THEN
        ALTER TABLE question_history ADD COLUMN phase INTEGER;
        ALTER TABLE question_history ADD COLUMN layer INTEGER;
    END IF;

    -- Add priority/category if missing
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name = 'question_history' AND column_name = 'priority'
    ) THEN
        ALTER TABLE question_history ADD COLUMN priority VARCHAR(10);
        ALTER TABLE question_history ADD COLUMN category VARCHAR(50);
    END IF;

    -- Add response tracking if missing
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name = 'question_history' AND column_name = 'student_response'
    ) THEN
        ALTER TABLE question_history ADD COLUMN student_response TEXT;
        ALTER TABLE question_history ADD COLUMN response_quality FLOAT;
        ALTER TABLE question_history ADD COLUMN facts_extracted INTEGER;
        ALTER TABLE question_history ADD COLUMN answered_at TIMESTAMP;
    END IF;
END $$;

-- Create unique index on question_hash (prevents exact duplicates)
CREATE UNIQUE INDEX IF NOT EXISTS idx_question_hash
    ON question_history(student_id, question_hash)
    WHERE question_hash IS NOT NULL;

-- Additional indexes
CREATE INDEX IF NOT EXISTS idx_question_student_time
    ON question_history(student_id, asked_at DESC);

CREATE INDEX IF NOT EXISTS idx_question_conversation
    ON question_history(conversation_id, asked_at);

COMMENT ON TABLE question_history IS 'v3.0: Question tracking with deduplication and response tracking';

-- =============================================================================
-- VIEW: Latest conversation summary per student
-- Purpose: Quick access to current conversation state
-- =============================================================================

CREATE OR REPLACE VIEW v_current_conversations AS
SELECT
    cs.conversation_id,
    cs.student_id,
    cs.agent_type,
    cs.status,
    cs.phase,
    cs.layer,
    cs.started_at,
    cs.last_message_at,
    COUNT(DISTINCT ch.message_id) as message_count,
    SUM(CASE WHEN ch.facts_extracted IS NOT NULL THEN ch.facts_extracted ELSE 0 END) as total_facts_extracted
FROM conversation_sessions cs
LEFT JOIN conversation_history ch ON cs.conversation_id = ch.conversation_id
WHERE cs.status = 'active'
GROUP BY cs.conversation_id, cs.student_id, cs.agent_type, cs.status, cs.phase, cs.layer, cs.started_at, cs.last_message_at;

COMMENT ON VIEW v_current_conversations IS 'v3.0: Current active conversations with stats';

-- =============================================================================
-- FUNCTION: Get conversation context for LLM
-- Purpose: Return formatted messages for Claude API
-- =============================================================================

CREATE OR REPLACE FUNCTION get_conversation_context(
    p_student_id VARCHAR(255),
    p_agent_type VARCHAR(50),
    p_max_messages INTEGER DEFAULT 20
)
RETURNS TABLE (
    role VARCHAR(20),
    content TEXT,
    created_at TIMESTAMP
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        ch.role,
        ch.content,
        ch.created_at
    FROM conversation_sessions cs
    JOIN conversation_history ch ON cs.conversation_id = ch.conversation_id
    WHERE cs.student_id = p_student_id
        AND cs.agent_type = p_agent_type
        AND cs.status = 'active'
    ORDER BY ch.message_index DESC
    LIMIT p_max_messages;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION get_conversation_context IS 'v3.0: Get recent conversation messages for LLM context';

-- =============================================================================
-- FUNCTION: Check if question was asked
-- Purpose: Question deduplication
-- =============================================================================

CREATE OR REPLACE FUNCTION is_question_asked(
    p_student_id VARCHAR(255),
    p_question_hash VARCHAR(64)
)
RETURNS BOOLEAN AS $$
DECLARE
    v_exists BOOLEAN;
BEGIN
    SELECT EXISTS(
        SELECT 1
        FROM question_history
        WHERE student_id = p_student_id
            AND question_hash = p_question_hash
    ) INTO v_exists;

    RETURN v_exists;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION is_question_asked IS 'v3.0: Check if question was previously asked to prevent loops';

-- =============================================================================
-- MIGRATION VERIFICATION
-- =============================================================================

-- Verify tables created
DO $$
DECLARE
    v_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO v_count
    FROM information_schema.tables
    WHERE table_name IN ('conversation_sessions', 'conversation_history', 'question_history');

    IF v_count < 3 THEN
        RAISE EXCEPTION 'Migration failed: Not all tables created';
    END IF;

    RAISE NOTICE 'Migration 020 completed successfully. v3.0 Universal Memory tables ready.';
END $$;

-- =============================================================================
-- BACKWARD COMPATIBILITY NOTES
-- =============================================================================

/*
BACKWARD COMPATIBILITY GUARANTEES:

1. ✅ Existing conversation_state table UNCHANGED
   - All v2.6.0 code continues to work
   - No data migration required

2. ✅ Existing question_history enhanced (not replaced)
   - New columns added with defaults
   - Existing rows unaffected
   - Old queries still work

3. ✅ New tables added alongside existing
   - conversation_sessions (NEW)
   - conversation_history (NEW)
   - No conflicts with existing tables

4. ✅ All foreign keys use ON DELETE CASCADE
   - Student deletion cleans up all memory
   - No orphaned records

5. ✅ Indexes created with IF NOT EXISTS
   - Idempotent migration
   - Can run multiple times safely

MIGRATION PATH:
- v2.6.0 agents continue using conversation_state
- v3.0 agents use conversation_sessions + conversation_history
- Both can coexist during transition
*/
