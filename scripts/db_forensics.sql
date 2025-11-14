-- ============================================================================
-- DATABASE FORENSICS SCRIPT - v1.6 Production Schema Analysis
-- ============================================================================
-- Purpose: Extract complete schema and data patterns from production database
-- Output: Complete inventory of tables, columns, relationships, and samples
-- ============================================================================

\echo '════════════════════════════════════════════════════════════════════════'
\echo 'PART 1: TABLE INVENTORY'
\echo '════════════════════════════════════════════════════════════════════════'

\echo '\n📋 All tables with "fact" in name:'
\dt *fact*

\echo '\n📋 Complete table inventory:'
\dt

\echo '\n📊 Total table count:'
SELECT COUNT(*) as total_tables
FROM information_schema.tables
WHERE table_schema = 'public' AND table_type = 'BASE TABLE';

\echo '\n════════════════════════════════════════════════════════════════════════'
\echo 'PART 2: FACT TABLE STRUCTURES'
\echo '════════════════════════════════════════════════════════════════════════'

\echo '\n🏗️  vital_facts table:'
\d+ vital_facts

\echo '\n🏗️  kb_items table:'
\d+ kb_items

\echo '\n🏗️  fact_kinds table:'
\d+ fact_kinds

\echo '\n🏗️  student_facts table (if exists):'
\d+ student_facts

\echo '\n🏗️  facts_normalized table (if exists):'
\d+ facts_normalized

\echo '\n════════════════════════════════════════════════════════════════════════'
\echo 'PART 3: DATA INVENTORY'
\echo '════════════════════════════════════════════════════════════════════════'

\echo '\n📊 Record counts per fact table:'
SELECT 'vital_facts' as table_name, COUNT(*) as row_count FROM vital_facts
UNION ALL
SELECT 'kb_items', COUNT(*) FROM kb_items
UNION ALL
SELECT 'fact_kinds', COUNT(*) FROM fact_kinds
UNION ALL
SELECT 'student_facts', COUNT(*) FROM student_facts
UNION ALL
SELECT 'facts_normalized', COUNT(*) FROM facts_normalized;

\echo '\n📝 Sample vital_facts records:'
SELECT * FROM vital_facts LIMIT 5;

\echo '\n📝 Sample kb_items records:'
SELECT * FROM kb_items LIMIT 5;

\echo '\n📚 ALL fact kinds (proven taxonomy):'
SELECT kind, category, description
FROM fact_kinds
ORDER BY category, kind;

\echo '\n📊 Fact kinds by category:'
SELECT category, COUNT(*) as kind_count
FROM fact_kinds
GROUP BY category
ORDER BY kind_count DESC;

\echo '\n════════════════════════════════════════════════════════════════════════'
\echo 'PART 4: STUDENT DATA PATTERNS'
\echo '════════════════════════════════════════════════════════════════════════'

\echo '\n👥 Total students with facts:'
SELECT COUNT(DISTINCT student_id) as total_students FROM vital_facts;

\echo '\n📈 Facts per student (top 10):'
SELECT student_id, COUNT(*) as fact_count
FROM vital_facts
GROUP BY student_id
ORDER BY fact_count DESC
LIMIT 10;

\echo '\n🔝 Most common fact kinds:'
SELECT kind, COUNT(*) as usage_count
FROM vital_facts
GROUP BY kind
ORDER BY usage_count DESC
LIMIT 20;

\echo '\n👤 Sample student profile:'
SELECT kind, value, confidence, created_ts
FROM vital_facts
WHERE student_id = (SELECT student_id FROM vital_facts LIMIT 1)
ORDER BY created_ts
LIMIT 20;

\echo '\n════════════════════════════════════════════════════════════════════════'
\echo 'PART 5: ASSESSMENT AGENT TABLES'
\echo '════════════════════════════════════════════════════════════════════════'

\echo '\n🗣️  conversation_state table:'
\d+ conversation_state

\echo '\n❓ question_history table:'
\d+ question_history

\echo '\n🐛 assessment_debug_traces table:'
\d+ assessment_debug_traces

\echo '\n📊 Sample conversation states:'
SELECT student_id, current_phase, current_layer, facts_collected, message_count
FROM conversation_state
LIMIT 5;

\echo '\n📊 Question history sample:'
SELECT student_id, normalized_question, times_asked, last_asked
FROM question_history
ORDER BY times_asked DESC
LIMIT 10;

\echo '\n════════════════════════════════════════════════════════════════════════'
\echo 'PART 6: RELATIONSHIPS & INDEXES'
\echo '════════════════════════════════════════════════════════════════════════'

\echo '\n🔗 Foreign keys on vital_facts:'
SELECT
    tc.constraint_name,
    tc.table_name,
    kcu.column_name,
    ccu.table_name AS foreign_table_name,
    ccu.column_name AS foreign_column_name
FROM information_schema.table_constraints AS tc
JOIN information_schema.key_column_usage AS kcu
  ON tc.constraint_name = kcu.constraint_name
JOIN information_schema.constraint_column_usage AS ccu
  ON ccu.constraint_name = tc.constraint_name
WHERE tc.table_name = 'vital_facts' AND tc.constraint_type = 'FOREIGN KEY';

\echo '\n📇 Indexes on vital_facts:'
SELECT indexname, indexdef
FROM pg_indexes
WHERE tablename = 'vital_facts';

\echo '\n📇 Indexes on kb_items:'
SELECT indexname, indexdef
FROM pg_indexes
WHERE tablename = 'kb_items';

\echo '\n════════════════════════════════════════════════════════════════════════'
\echo 'BONUS: CRITICAL OPERATIONAL DATA'
\echo '════════════════════════════════════════════════════════════════════════'

\echo '\n⏱️  Most recent activity:'
SELECT
    'vital_facts' as table_name,
    MAX(created_ts) as latest_record
FROM vital_facts
UNION ALL
SELECT
    'conversation_state',
    MAX(updated_at)
FROM conversation_state;

\echo '\n📊 Student enrollment status:'
SELECT email, full_name, created_at
FROM students
ORDER BY created_at DESC
LIMIT 10;

\echo '\n🎯 Facts collected in last 24 hours:'
SELECT COUNT(*) as recent_facts
FROM vital_facts
WHERE created_ts > NOW() - INTERVAL '24 hours';

\echo '\n════════════════════════════════════════════════════════════════════════'
\echo 'FORENSICS COMPLETE ✅'
\echo '════════════════════════════════════════════════════════════════════════'
