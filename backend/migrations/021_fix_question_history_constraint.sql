-- Migration 021: Fix Question History Constraint (v3.1)
-- Purpose: Add missing unique constraint for question deduplication
-- Date: 2025-11-17
-- Part of: v3.1 Universal Context Utilization Fix

BEGIN;

-- Add missing unique constraint for question deduplication
ALTER TABLE question_history
ADD CONSTRAINT unique_student_question_hash
UNIQUE (student_id, question_hash);

-- Add index for performance
CREATE INDEX IF NOT EXISTS idx_question_hash
ON question_history(question_hash);

-- Add conversation_id if missing (for future conversation tracking)
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name='question_history' AND column_name='conversation_id'
    ) THEN
        ALTER TABLE question_history
        ADD COLUMN conversation_id UUID;

        -- Add foreign key constraint
        ALTER TABLE question_history
        ADD CONSTRAINT fk_conversation
        FOREIGN KEY (conversation_id)
        REFERENCES conversation_sessions(conversation_id)
        ON DELETE CASCADE;

        -- Add index
        CREATE INDEX idx_question_conversation
        ON question_history(conversation_id);
    END IF;
END $$;

COMMIT;

-- Verify changes
\d question_history
