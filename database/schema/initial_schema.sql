-- ============================================
-- IvyLevel v1.0 Database Schema
-- Created: 2025-11-07
-- ============================================

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================
-- CORE TABLES
-- ============================================

-- Students
CREATE TABLE students (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    graduation_year INTEGER NOT NULL,

    -- Status
    current_phase VARCHAR(50) DEFAULT 'assessment',
    status VARCHAR(50) DEFAULT 'active',

    -- Timestamps
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Conversations (full message history)
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    student_id UUID REFERENCES students(id) ON DELETE CASCADE,
    agent_name VARCHAR(50) NOT NULL,

    -- Message
    role VARCHAR(20) NOT NULL, -- 'user' or 'assistant'
    content TEXT NOT NULL,
    metadata JSONB DEFAULT '{}',

    -- Timestamps
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_conversations_student ON conversations(student_id);
CREATE INDEX idx_conversations_agent ON conversations(agent_name);
CREATE INDEX idx_conversations_created ON conversations(created_at DESC);

-- Facts (extracted knowledge)
CREATE TABLE facts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    student_id UUID REFERENCES students(id) ON DELETE CASCADE,

    -- Fact classification
    tier INTEGER NOT NULL, -- 1-7 priority tiers
    category VARCHAR(100) NOT NULL,
    subcategory VARCHAR(100),

    -- Fact content
    value TEXT NOT NULL,
    confidence DECIMAL(3,2) NOT NULL, -- 0.0 to 1.0

    -- Source tracking
    extracted_from UUID REFERENCES conversations(id),
    source_type VARCHAR(50),

    -- Timestamps
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_facts_student ON facts(student_id);
CREATE INDEX idx_facts_tier ON facts(tier);
CREATE INDEX idx_facts_category ON facts(category);

-- Goals (tracked objectives)
CREATE TABLE goals (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    student_id UUID REFERENCES students(id) ON DELETE CASCADE,

    -- Goal details
    type VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    target_date DATE,

    -- Progress
    status VARCHAR(50) DEFAULT 'in_progress',
    progress INTEGER DEFAULT 0, -- 0-100

    -- Timestamps
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_goals_student ON goals(student_id);
CREATE INDEX idx_goals_status ON goals(status);

-- Agent Sessions (multi-agent conversation state)
CREATE TABLE agent_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    student_id UUID REFERENCES students(id) ON DELETE CASCADE,

    -- Session state
    active_agent VARCHAR(50) NOT NULL,
    session_data JSONB DEFAULT '{}',

    -- Timestamps
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_sessions_student ON agent_sessions(student_id);

-- Agent Handoffs (A2A communication)
CREATE TABLE agent_handoffs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    student_id UUID REFERENCES students(id) ON DELETE CASCADE,

    -- Handoff details
    from_agent VARCHAR(50) NOT NULL,
    to_agent VARCHAR(50) NOT NULL,

    -- Handoff data
    context JSONB NOT NULL,
    quality_score DECIMAL(3,2),

    -- Status
    status VARCHAR(50) DEFAULT 'pending',

    -- Timestamps
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_handoffs_student ON agent_handoffs(student_id);

-- ============================================
-- COACHING INTELLIGENCE TABLES
-- ============================================

-- Intelligence Types Registry
CREATE TABLE intelligence_types (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),

    -- Type identification
    type_code VARCHAR(20) UNIQUE NOT NULL, -- e.g., 'TYPE-080'
    name VARCHAR(100) NOT NULL,
    description TEXT,

    -- Configuration
    agent VARCHAR(50) NOT NULL,
    framework JSONB,

    -- Status
    is_active BOOLEAN DEFAULT true,

    -- Timestamps
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_intelligence_agent ON intelligence_types(agent);

-- ============================================
-- AUTO-UPDATE TRIGGERS
-- ============================================

CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_students_updated_at BEFORE UPDATE ON students
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_facts_updated_at BEFORE UPDATE ON facts
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_goals_updated_at BEFORE UPDATE ON goals
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- SEED DATA - New Student
-- ============================================

INSERT INTO students (email, first_name, last_name, graduation_year, current_phase)
VALUES ('huda.nextgen@ivylevel.com', 'Huda', 'NextGen', 2027, 'assessment')
RETURNING id;

-- ============================================
-- VIEWS
-- ============================================

CREATE VIEW student_progress AS
SELECT
    s.id,
    s.first_name,
    s.last_name,
    s.current_phase,
    COUNT(DISTINCT c.id) as total_messages,
    COUNT(DISTINCT f.id) as total_facts,
    COUNT(DISTINCT g.id) as total_goals,
    COUNT(DISTINCT CASE WHEN g.status = 'completed' THEN g.id END) as completed_goals
FROM students s
LEFT JOIN conversations c ON s.id = c.student_id
LEFT JOIN facts f ON s.id = f.student_id
LEFT JOIN goals g ON s.id = g.student_id
GROUP BY s.id, s.first_name, s.last_name, s.current_phase;
