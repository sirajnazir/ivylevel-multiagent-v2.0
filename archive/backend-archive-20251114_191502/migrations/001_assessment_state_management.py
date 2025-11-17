#!/usr/bin/env python3
"""
Database Migration: Assessment Agent State Management

Creates proper tables for:
1. Conversation state tracking
2. Message history
3. Question tracking (prevent loops)
4. Debug trace events
"""

import psycopg2
from datetime import datetime
import os

# Get database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/ivylevel")

MIGRATION_SQL = """
-- Enable migrations
SET app.migration = true;

-- ============================================================================
-- TABLE: conversation_state
-- Tracks assessment session state across API calls
-- ============================================================================

CREATE TABLE IF NOT EXISTS conversation_state (
    id SERIAL PRIMARY KEY,
    student_id TEXT NOT NULL UNIQUE,

    -- Phase tracking
    current_phase INTEGER NOT NULL DEFAULT 1,
    current_layer INTEGER NOT NULL DEFAULT 1,

    -- Progress tracking
    facts_collected INTEGER NOT NULL DEFAULT 0,
    message_count INTEGER NOT NULL DEFAULT 0,

    -- Question tracking (prevent loops)
    questions_asked JSONB DEFAULT '[]'::jsonb,

    -- Full conversation history
    conversation_history JSONB DEFAULT '[]'::jsonb,

    -- Session metadata
    session_start TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- Welcome message tracking
    welcome_sent BOOLEAN DEFAULT FALSE,

    -- Phase completion timestamps
    phase_1_completed TIMESTAMP NULL,
    phase_2_completed TIMESTAMP NULL,
    phase_3_completed TIMESTAMP NULL,
    phase_4_completed TIMESTAMP NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_conv_state_student ON conversation_state(student_id);
CREATE INDEX IF NOT EXISTS idx_conv_state_phase ON conversation_state(current_phase);
CREATE INDEX IF NOT EXISTS idx_conv_state_activity ON conversation_state(last_activity);

-- ============================================================================
-- TABLE: assessment_debug_traces
-- Captures detailed execution traces for debugging
-- ============================================================================

CREATE TABLE IF NOT EXISTS assessment_debug_traces (
    id SERIAL PRIMARY KEY,
    student_id TEXT NOT NULL,
    trace_category VARCHAR(50) NOT NULL,
    message TEXT NOT NULL,
    metadata JSONB DEFAULT '{}'::jsonb,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_debug_student ON assessment_debug_traces(student_id);
CREATE INDEX IF NOT EXISTS idx_debug_category ON assessment_debug_traces(trace_category);
CREATE INDEX IF NOT EXISTS idx_debug_timestamp ON assessment_debug_traces(timestamp);

-- ============================================================================
-- TABLE: question_history
-- Detailed tracking of every question asked (for loop prevention)
-- ============================================================================

CREATE TABLE IF NOT EXISTS question_history (
    id SERIAL PRIMARY KEY,
    student_id TEXT NOT NULL,
    question_text TEXT NOT NULL,
    question_normalized TEXT NOT NULL,
    layer INTEGER NOT NULL,
    phase INTEGER NOT NULL,
    asked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_question_student ON question_history(student_id);
CREATE INDEX IF NOT EXISTS idx_question_normalized ON question_history(question_normalized);

-- ============================================================================
-- TRIGGER: Update updated_at timestamp
-- ============================================================================

CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

DROP TRIGGER IF EXISTS update_conversation_state_updated_at ON conversation_state;
CREATE TRIGGER update_conversation_state_updated_at
    BEFORE UPDATE ON conversation_state
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- FUNCTION: Get conversation state with safety
-- ============================================================================

CREATE OR REPLACE FUNCTION get_or_create_conversation_state(
    p_student_id TEXT
)
RETURNS TABLE (
    id INTEGER,
    student_id TEXT,
    current_phase INTEGER,
    current_layer INTEGER,
    facts_collected INTEGER,
    message_count INTEGER,
    questions_asked JSONB,
    conversation_history JSONB,
    welcome_sent BOOLEAN
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        cs.id,
        cs.student_id,
        cs.current_phase,
        cs.current_layer,
        cs.facts_collected,
        cs.message_count,
        cs.questions_asked,
        cs.conversation_history,
        cs.welcome_sent
    FROM conversation_state cs
    WHERE cs.student_id = p_student_id;

    IF NOT FOUND THEN
        INSERT INTO conversation_state (
            student_id,
            current_phase,
            current_layer,
            facts_collected,
            message_count,
            questions_asked,
            conversation_history,
            welcome_sent
        ) VALUES (
            p_student_id,
            1,
            1,
            0,
            0,
            '[]'::jsonb,
            '[]'::jsonb,
            FALSE
        )
        RETURNING
            conversation_state.id,
            conversation_state.student_id,
            conversation_state.current_phase,
            conversation_state.current_layer,
            conversation_state.facts_collected,
            conversation_state.message_count,
            conversation_state.questions_asked,
            conversation_state.conversation_history,
            conversation_state.welcome_sent
        INTO
            id,
            student_id,
            current_phase,
            current_layer,
            facts_collected,
            message_count,
            questions_asked,
            conversation_history,
            welcome_sent;

        RETURN NEXT;
    END IF;
END;
$$ LANGUAGE plpgsql;
"""

def run_migration():
    """Execute database migration"""
    print("=" * 80)
    print("🗄️  DATABASE MIGRATION: Assessment Agent State Management")
    print("=" * 80)
    print()

    try:
        print("[DB] Connecting to database...")
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()
        print("[DB] ✓ Connected")
        print()

        print("[DB] Executing migration SQL...")
        cur.execute(MIGRATION_SQL)
        conn.commit()
        print("[DB] ✓ Migration complete")
        print()

        print("[DB] Verifying table creation...")
        cur.execute("""
            SELECT tablename
            FROM pg_tables
            WHERE tablename IN ('conversation_state', 'assessment_debug_traces', 'question_history')
            ORDER BY tablename
        """)
        tables = cur.fetchall()

        for table in tables:
            print(f"[DB] ✓ Table exists: {table[0]}")
        print()

        print("[DB] Verifying index creation...")
        cur.execute("""
            SELECT DISTINCT tablename, COUNT(*) as index_count
            FROM pg_indexes
            WHERE tablename IN ('conversation_state', 'assessment_debug_traces', 'question_history')
            GROUP BY tablename
            ORDER BY tablename
        """)
        indexes = cur.fetchall()

        for table, count in indexes:
            print(f"[DB] ✓ Indexes on {table}: {count}")
        print()

        print("[DB] Verifying function creation...")
        cur.execute("""
            SELECT proname
            FROM pg_proc
            WHERE proname = 'get_or_create_conversation_state'
        """)
        func = cur.fetchone()

        if func:
            print(f"[DB] ✓ Function exists: {func[0]}")
        print()

        print("[DB] Testing get_or_create_conversation_state function...")
        cur.execute("SELECT * FROM get_or_create_conversation_state('test_student_999')")
        result = cur.fetchone()

        if result:
            print(f"[DB] ✓ Function test passed")
            print(f"[DB]   - student_id: {result[1]}")
            print(f"[DB]   - current_phase: {result[2]}")
            print(f"[DB]   - current_layer: {result[3]}")
            print(f"[DB]   - facts_collected: {result[4]}")

        cur.execute("DELETE FROM conversation_state WHERE student_id = 'test_student_999'")
        conn.commit()
        print()

        cur.close()
        conn.close()

        print("=" * 80)
        print("✅ MIGRATION COMPLETE")
        print("=" * 80)
        print()
        print("📊 Summary:")
        print("  - conversation_state: Tracks assessment session state")
        print("  - assessment_debug_traces: Captures execution traces")
        print("  - question_history: Prevents infinite loops")
        print("  - get_or_create_conversation_state(): Safe state retrieval")
        print()

        return True

    except Exception as e:
        print(f"[DB] ✗ Migration failed: {e}")
        print()
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = run_migration()
    exit(0 if success else 1)
