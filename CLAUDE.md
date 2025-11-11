# IvyLevel v1.0 - Development Rules for Claude Code
**MANDATORY RULES - NO EXCEPTIONS**

## Rule 0: Bug Reports ONLY - No Auto-Fixing
**CRITICAL:** When bugs or issues are discovered:
❌ NEVER apply fixes automatically
❌ NEVER implement solutions without approval
✅ ALWAYS create detailed bug report first
✅ ALWAYS wait for team review and approval

**Bug Report Process:**
1. Create `BUG_REPORT_XXX_<issue_name>.md` in project root
2. Include detailed analysis with:
   - What user expected vs. what they got
   - Root cause analysis
   - Code snippets showing the problem
   - Impact assessment
   - Proposed fix (high-level only, DO NOT IMPLEMENT)
   - Testing recommendations
3. Present report to user
4. Wait for explicit approval before implementing ANY fix

**Exception:** Only syntax errors, typos, and build failures can be fixed immediately.

## Rule 1: No Duplicate Files
❌ NEVER create: base_agent_v2.py, base_agent_new.py, assessment_old.py
✅ ALWAYS edit existing files in place
**Check before creating:** `find . -name "*similar*"`

## Rule 2: Sacred File Structure
Only create files in these locations:
- backend/agents/
- backend/api/
- backend/memory/
- backend/intelligence/
- backend/models/
- backend/services/
- backend/tests/
- frontend/app/
- frontend/components/
- frontend/lib/
- data/
- database/

❌ Never create: backend2/, old_backend/, test_versions/

## Rule 3: Test Before Commit
```bash
# Always run before commit
pytest backend/tests -v

# Only commit if tests pass
git add .
git commit -m "feat: description"
```

## Rule 4: One .env File
Only one .env file at project root.
❌ Never: .env.local, .env.dev, .env.production

## Rule 5: Track Everything
After each commit, IMPLEMENTATION.md auto-updates.
Check progress: `cat IMPLEMENTATION.md`

## Rule 6: Incremental Development
Build one method at a time:
1. Write method (20-50 lines)
2. Write test
3. Test passes
4. Commit
5. Repeat

## Rule 7: No Bespoke Fixes
Fix root cause, not symptoms.
❌ Never hide errors with try/catch
✅ Always understand why it fails first

## Development Workflow

### Starting Work
```bash
cat IMPLEMENTATION.md  # See current state
git status             # Check uncommitted changes
```

### While Coding
```bash
# After each small increment:
pytest backend/tests/test_<component>.py -v
git add .
git commit -m "feat(component): what I did"
```

### Quality Checklist
Before every commit:
- [ ] Tests written?
- [ ] Tests passing?
- [ ] No duplicate files?
- [ ] Files in correct location?
- [ ] IMPLEMENTATION.md will auto-update
- [ ] Commit message format: `<type>(<scope>): <subject>`

Types: feat, fix, test, refactor, docs

## If Confused
1. Read IMPLEMENTATION.md
2. Ask user for clarification
3. Never guess

---

# FRONTEND-SPECIFIC RULES (v1.0 Multi-Agent Platform)

## ABSOLUTE RULES - NEVER VIOLATE

### Frontend Rule 1: Port Configuration - NEVER CHANGE
```
Frontend:  http://localhost:3000  # FIXED - ALWAYS
Backend:   http://localhost:8000  # FIXED - ALWAYS
```

**Why these ports?**
- Frontend 3000: Standard Next.js development port
- Backend 8000: Standard FastAPI port
- Changing these breaks environment configuration, WebSocket connections, and API integration

**⚠️ CRITICAL**: If you see ANY code attempting to use different ports, STOP and fix immediately.

### Frontend Rule 2: Real Frontend Testing - NO EXCEPTIONS

✅ **ALWAYS** test using the actual Next.js frontend at `http://localhost:3000`
❌ **NEVER** create bespoke test UIs, standalone HTML files, or alternative interfaces

**Why?**
- We need to test the REAL user experience
- Edge cases only appear in production-like environments
- Design system, styling, and interactions must be validated in context

**If backend testing is needed**: Use pytest, curl, or Postman - NOT custom UIs.

### Frontend Rule 3: Version Display - MANDATORY ON EVERY PAGE

Every page MUST display the current version number in the footer:

```typescript
// components/footer/VersionDisplay.tsx
<div className="text-xs text-gray-400">
  IvyLevel v{process.env.NEXT_PUBLIC_VERSION}
</div>
```

### Frontend Rule 4: Zero Hardcoding Principle - DYNAMIC DATA ONLY

❌ **NEVER HARDCODE**:
- Student names, profiles, or data
- Agent responses or messages
- IvyScores or metrics
- Recommendations or advice
- Timelines or schedules

✅ **ALWAYS FETCH** from backend APIs using intelligence types

**Exception**: Static UI text, labels, and error messages are acceptable.

### Frontend Rule 5: Intelligence-Driven Architecture

**Every feature must map to intelligence types (TYPE-001 through TYPE-045)**

Example:
```typescript
// ❌ BAD: Hardcoded logic
const getRecommendation = (gpa: number) => {
  if (gpa > 3.8) return "Apply to Ivy League";
  return "Apply to state schools";
};

// ✅ GOOD: Intelligence-driven
const getRecommendation = async (studentId: string) => {
  const response = await intelligenceAPI.execute({
    intelligenceType: 'TYPE-012', // College List Builder
    studentId,
    context: {}
  });
  return response.recommendation;
};
```

## FRONTEND DEVELOPMENT WORKFLOW

### Starting Frontend Development Session

**Every time you start coding frontend:**

1. Check current version: `cat VERSION`
2. Start backend: `cd backend && uvicorn app.main:app --reload --port 8000`
3. Start frontend: `cd frontend && npm run dev` (automatically uses port 3000)
4. Open browser: `http://localhost:3000`
5. Check student context: Verify "new-huda" loads correctly

### Frontend Trace/Logging Requirements

**ALL frontend operations must be traced:**

```typescript
import { trace } from '@/lib/trace';

const fetchStudentProfile = async (studentId: string) => {
  const traceId = trace.start('fetch_student_profile', { studentId });

  try {
    const response = await api.get(`/students/${studentId}`);
    trace.success(traceId, 'fetch_student_profile', {
      profileId: response.data.id
    });
    return response.data;
  } catch (error) {
    trace.error(traceId, 'fetch_student_profile', error);
    throw error;
  }
};
```

**Trace all**:
- API requests
- Agent interactions
- Intelligence executions
- User actions (clicks, form submissions)
- Navigation events
- WebSocket messages

## FRONTEND ENVIRONMENT VARIABLES

### Required Frontend Variables (.env.local)

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
NEXT_PUBLIC_VERSION=1.0.0-alpha.1
NEXT_PUBLIC_ENABLE_TRACES=true
NEXT_PUBLIC_DEFAULT_STUDENT=new-huda
NEXT_PUBLIC_APP_NAME=IvyLevel
```

## FRONTEND EMERGENCY PROCEDURES

### Frontend Won't Start

1. Check port 3000: `lsof -ti:3000 | xargs kill -9`
2. Clear Next.js cache: `rm -rf frontend/.next`
3. Reinstall dependencies: `cd frontend && rm -rf node_modules && npm install`
4. Check Node version: `node --version` (should be 18+)

### API Connection Failures

1. Verify backend is running: `curl http://localhost:8000/health`
2. Check CORS configuration in `backend/app/main.py`
3. Verify `.env.local` has correct API_URL
4. Check browser console for CORS errors
5. Restart both frontend and backend

### Student Data Not Loading

1. Verify student exists: `curl http://localhost:8000/api/students/new-huda`
2. Check StudentContext initialization in `frontend/src/app/layout.tsx`
3. Verify environment variable: `echo $NEXT_PUBLIC_DEFAULT_STUDENT`
4. Check browser Application tab → Local Storage
5. Clear browser cache and reload

## FRONTEND PRE-COMMIT CHECKLIST

Before committing ANY frontend code:

- [ ] All API calls use correct ports (3000, 8000)
- [ ] No hardcoded student data
- [ ] Trace points added for new operations
- [ ] Version number displays in footer
- [ ] Tested in real frontend (not bespoke UI)
- [ ] TypeScript compiles with no errors: `npm run type-check`
- [ ] Linter passes: `npm run lint`
- [ ] All intelligence types documented in commit message
- [ ] Responsive design tested (mobile, tablet, desktop)
- [ ] Loading and error states implemented
- [ ] Environment variables used (not hardcoded values)

## FRONTEND ARCHITECTURE QUICK REFERENCE

### Component Architecture (4 Layers)

1. **Primitives**: Button, Input, Card, Badge, Avatar
2. **Agents**: AgentAvatar, AgentMessage, AgentThinking
3. **Orchestration**: MultiAgentChat, AgentHandoff, ConversationFlow
4. **Intelligence**: IntelligenceExecutor, TraceViewer, LLMDebugger

### API Client Structure

```typescript
// frontend/src/lib/api/client.ts
export const api = {
  students: {
    get: (id: string) => fetch(`${API_URL}/students/${id}`),
    update: (id: string, data: any) => fetch(`${API_URL}/students/${id}`, { method: 'PATCH', body: data })
  },
  intelligence: {
    execute: (type: string, context: any) => fetch(`${API_URL}/intelligence/execute`, { method: 'POST', body: { type, context } })
  },
  agents: {
    chat: (agentType: string, message: string) => fetch(`${API_URL}/agents/${agentType}/chat`, { method: 'POST', body: { message } })
  }
};
```

---

## Environment Variables - REQUIRED SETUP

### Frontend Environment Variables

**File: `/frontend/.env.local`**

```bash
# API Endpoints
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000

# Version Display
NEXT_PUBLIC_VERSION=1.0.0-alpha.1
NEXT_PUBLIC_BUILD_DATE=2025-01-15T10:30:00Z

# Feature Flags
NEXT_PUBLIC_ENABLE_TRACES=true
NEXT_PUBLIC_ENABLE_SOUNDS=false

# Student Account (for testing)
NEXT_PUBLIC_DEFAULT_STUDENT=new-huda
```

### Backend Environment Variables

**File: `/backend/.env`**

```bash
# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/ivylevel

# Anthropic API
ANTHROPIC_API_KEY=your_key_here

# Environment
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=INFO
```

**CRITICAL RULES:**

1. ❌ **NEVER commit `.env` or `.env.local` files to git**
2. ✅ **ALWAYS use `.env.example` as template**
3. ✅ **ALWAYS restart servers after changing environment variables**
4. ✅ **ALWAYS verify environment variables loaded correctly on startup**

### Verification

```bash
# Frontend - Check environment variables loaded
curl http://localhost:3000/api/config

# Backend - Check environment variables
cd backend && source venv/bin/activate && python -c "import os; print(os.getenv('DATABASE_URL'))"
```

---

## Error Handling Patterns - MANDATORY

### Frontend Error Handling

**Pattern 1: API Call Error Handling**

```typescript
// ✅ CORRECT - Comprehensive error handling
const loadStudentProfile = async (studentId: string) => {
  const traceId = trace.start('loadStudentProfile', { studentId });
  
  try {
    const response = await api.student.getProfile(studentId);
    
    trace.success(traceId, 'loadStudentProfile', {
      profile: response.data
    });
    
    return response.data;
    
  } catch (error: any) {
    // Log error to trace system
    trace.error(traceId, 'loadStudentProfile', error);
    
    // Handle specific error types
    if (error.response?.status === 404) {
      throw new AppError(
        'Student not found',
        'STUDENT_NOT_FOUND',
        404
      );
    }
    
    if (error.response?.status === 401) {
      throw new AppError(
        'Session expired. Please log in again.',
        'UNAUTHORIZED',
        401
      );
    }
    
    if (!error.response) {
      throw new AppError(
        'Network error. Please check your connection.',
        'NETWORK_ERROR',
        0
      );
    }
    
    // Generic error
    throw new AppError(
      error.response?.data?.message || 'Failed to load student profile',
      'API_ERROR',
      error.response?.status || 500
    );
  }
};

// ❌ WRONG - No error handling
const loadStudentProfile = async (studentId: string) => {
  const response = await api.student.getProfile(studentId);
  return response.data; // What if this fails?
};
```

**Pattern 2: Component Error Boundaries**

```typescript
// ✅ CORRECT - Wrap components in error boundaries
<ErrorBoundary>
  <StudentProfile />
</ErrorBoundary>

// ❌ WRONG - No error boundary
<StudentProfile />
```

### Backend Error Handling

**Pattern 1: API Endpoint Error Handling**

```python
# ✅ CORRECT - Structured error handling
@router.get("/students/{student_id}")
async def get_student(
    student_id: str,
    db: Session = Depends(get_db)
):
    try:
        student = await db.query(Student).filter_by(id=student_id).first()
        
        if not student:
            raise HTTPException(
                status_code=404,
                detail={
                    "error": {
                        "code": "STUDENT_NOT_FOUND",
                        "message": f"Student {student_id} not found"
                    }
                }
            )
        
        return {
            "success": True,
            "data": student.to_dict()
        }
        
    except HTTPException:
        raise  # Re-raise HTTP exceptions
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": "An unexpected error occurred"
                }
            }
        )

# ❌ WRONG - No error handling
@router.get("/students/{student_id}")
async def get_student(student_id: str, db: Session = Depends(get_db)):
    student = await db.query(Student).filter_by(id=student_id).first()
    return student  # What if student is None? What if DB fails?
```

---

## Common Pitfalls & Solutions

### Pitfall 1: "I can't connect to backend"

**Symptoms:**
- Frontend shows network errors
- API calls fail with timeout
- `ERR_CONNECTION_REFUSED` in browser console

**Solution:**

```bash
# Step 1: Check if backend is running
lsof -i :8000
# Should show uvicorn process

# Step 2: If not running, start backend
cd backend
source venv/bin/activate
uvicorn main:app --reload --port 8000

# Step 3: Check backend logs
tail -f logs/*.log
# Look for "Application startup complete"

# Step 4: Test backend directly
curl http://localhost:8000/health
# Should return: {"status":"healthy"}

# Step 5: Check NEXT_PUBLIC_API_URL in frontend/.env.local
cat frontend/.env.local | grep API_URL
# Should be: NEXT_PUBLIC_API_URL=http://localhost:8000

# Step 6: Restart frontend after env change
cd frontend
npm run dev
```

---

### Pitfall 2: "Database connection refused"

**Symptoms:**
- Backend crashes on startup
- Error: `connection refused` or `could not connect to server`

**Solution:**

```bash
# Step 1: Check if PostgreSQL is running
pg_isready
# Should return: accepting connections

# Step 2: If not running, start PostgreSQL
# On macOS:
brew services start postgresql@15

# On Linux:
sudo systemctl start postgresql

# Step 3: Verify database exists
psql -l | grep ivylevel
# Should show: ivylevel database

# Step 4: If database missing, create it
createdb ivylevel

# Step 5: Check DATABASE_URL in backend/.env
cat backend/.env | grep DATABASE_URL
# Should match your PostgreSQL credentials

# Step 6: Test connection
cd backend && source venv/bin/activate
python -c "import asyncpg; import asyncio; asyncio.run(asyncpg.connect('postgresql://postgres:postgres@localhost:5432/ivylevel'))"
```

---

### Pitfall 3: "Student data shows as undefined"

**Symptoms:**
- UI shows "undefined" for student name
- Profile data missing
- Console shows: `Cannot read property 'firstName' of undefined`

**Solution:**

```bash
# Step 1: Verify student exists in database
psql ivylevel -c "SELECT * FROM students WHERE email='new-huda@test.ivylevel.com'"
# Should show student record

# Step 2: If student missing, create it
cd backend
python scripts/create_test_student.py

# Step 3: Check API response in browser
# Open DevTools → Network → Find /api/students/new-huda
# Should return: {"success": true, "data": {...}}

# Step 4: Verify environment variable
echo $NEXT_PUBLIC_DEFAULT_STUDENT
# Should be: new-huda

# Step 5: Check browser console for errors
# F12 → Console → Look for red errors
```

---

### Pitfall 4: "Port already in use"

**Symptoms:**
- Error: `EADDRINUSE: address already in use :::3000`
- Server won't start
- Port conflict

**Solution:**

```bash
# Step 1: Find process using port
lsof -i :3000  # For frontend
lsof -i :8000  # For backend

# Step 2: Kill the process
kill -9 <PID>  # Use PID from lsof output

# Step 3: Or kill all node/python processes (nuclear option)
pkill -f "next-server"
pkill -f "uvicorn"

# Step 4: Use the stop script
./scripts/stop-dev.sh

# Step 5: Verify ports are free
lsof -i :3000  # Should return nothing
lsof -i :8000  # Should return nothing

# Step 6: Start fresh
./scripts/start-dev.sh
```

---

## First-Time Setup Instructions

### Prerequisites

1. **Node.js 18+**: Download from https://nodejs.org/
2. **Python 3.11+**: Download from https://python.org/
3. **PostgreSQL 15+**: Download from https://postgresql.org/
4. **Git**: Download from https://git-scm.com/

### Setup Steps

```bash
# 1. Clone repository
git clone <repository-url>
cd new-ivylevel-multiagent-platform-v1.0

# 2. Run first-time setup script
chmod +x scripts/first-time-setup.sh
./scripts/first-time-setup.sh

# 3. Update backend/.env with your Anthropic API key
nano backend/.env
# Change: ANTHROPIC_API_KEY=your_actual_api_key

# 4. Start development servers
./scripts/start-dev.sh

# 5. Open browser
# Frontend: http://localhost:3000
# Backend:  http://localhost:8000/docs

# 6. Verify test student exists
curl http://localhost:8000/api/students/new-huda@test.ivylevel.com
```

### Daily Development Workflow

```bash
# Starting work
./scripts/start-dev.sh

# View logs
tail -f logs/backend/uvicorn.log
tail -f logs/frontend/nextjs.log

# Stopping work
./scripts/stop-dev.sh
```

---

## Testing & Validation

### Run All Tests

```bash
# Backend tests
cd backend
source venv/bin/activate
pytest tests/ -v

# Frontend type checking
cd frontend
npm run type-check

# Frontend linting
npm run lint
```

### Validate Setup

```bash
# Validate backend is working
cd backend
python scripts/validate_backend.py

# Test integration
./scripts/test-integration.sh
```

---

## Quick Reference

### Important Ports
- **Frontend**: http://localhost:3000 (NEVER CHANGE)
- **Backend**: http://localhost:8000 (NEVER CHANGE)

### Important Files
- `backend/.env` - Backend environment variables
- `frontend/.env.local` - Frontend environment variables
- `.env.example` - Template for environment variables
- `scripts/first-time-setup.sh` - One-time setup script
- `scripts/start-dev.sh` - Start development servers
- `scripts/stop-dev.sh` - Stop development servers

### Important Commands
```bash
# Setup
./scripts/first-time-setup.sh

# Start/Stop
./scripts/start-dev.sh
./scripts/stop-dev.sh

# Create test student
cd backend && python scripts/create_test_student.py

# Check database
psql ivylevel -c "SELECT * FROM students"

# View logs
tail -f logs/backend/uvicorn.log
tail -f logs/frontend/nextjs.log
```

---

## Assessment Agent Development Guardrails (v1.2)

### CRITICAL: State Management Rules

**NEVER modify these core components without approval:**
1. ✅ `conversation_state` table schema
2. ✅ `question_history` table schema
3. ✅ `assessment_debug_traces` table schema
4. ✅ `PhaseManager` class logic
5. ✅ `QuestionTracker` similarity threshold (70%)
6. ✅ 27-layer phase progression gates

### State Persistence Requirements

**Every Assessment Agent interaction MUST:**
1. Load state from database on initialization
2. Update conversation history with EVERY message (user + assistant)
3. Save state to database after EVERY interaction
4. Track ALL questions asked (normalized)
5. Record debug traces in ALL 10 categories

**State Loading Pattern:**
```python
# ✅ CORRECT
agent = AssessmentAgent(student_id, db_connection)
# State is automatically loaded from database

# ❌ WRONG
agent = AssessmentAgent(student_id)
# No database connection = state loss
```

### Conversation History Rules

**CRITICAL:** Full conversation history MUST be sent to LLM

```python
# ✅ CORRECT
messages = [
    {"role": "system", "content": system_prompt},
    *self.conversation_history,  # ALL previous messages
    {"role": "user", "content": user_message}
]

# ❌ WRONG
messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": user_message}  # Only current message
]
```

**Why:** Without full history, LLM hallucinates facts and repeats questions.

### Phase Transition Gates

**NEVER allow phase jumping.** Phases MUST progress sequentially with hard gates:

| Phase | Layers | Facts Required | Transition Criteria |
|-------|--------|----------------|---------------------|
| 1 → 2 | 1-7 → 8 | 25+ | ALL layers 1-7 complete |
| 2 → 3 | 8-15 → 16 | 50+ | ALL layers 8-15 complete |
| 3 → 4 | 16-21 → 22 | 85+ | ALL layers 16-21 complete |
| 4 Complete | 22-27 | 105 | ALL layers 22-27 complete |

**Implementation:**
```python
# ✅ CORRECT - Hard gate enforcement
if self.current_phase == 1 and self.current_layer > 7 and self.facts_collected >= 25:
    self.current_phase = 2
    self.current_layer = 8

# ❌ WRONG - Allowing phase jumps
if self.facts_collected >= 50:
    self.current_phase = 3  # Skipped phase 2!
```

### Infinite Loop Prevention

**QuestionTracker MUST be used for ALL questions:**

```python
# ✅ CORRECT
if not self.question_tracker.is_question_asked(question):
    self.question_tracker.add_question(question)
    return question
else:
    # Generate different question

# ❌ WRONG
return question  # No loop check
```

**Similarity Threshold:** 70% keyword overlap (DO NOT CHANGE without testing)

### Debug Tracing Requirements

**ALL operations MUST be traced using these exact categories:**

```python
TRACE_CATEGORIES = {
    'STATE': 'State management operations',
    'INTEL': 'Intelligence execution',
    'PHASE': 'Phase transitions',
    'DB': 'Database operations',
    'LLM': 'Claude API calls',
    'QUESTION': 'Question generation',
    'FACT': 'Fact extraction',
    'WELCOME': 'Welcome message flow',
    'MESSAGE': 'Message processing',
    'API': 'API endpoint calls'
}

# ✅ CORRECT
self.tracer.log('STATE', f'Loaded state for student {student_id}', {
    'phase': state['current_phase'],
    'layer': state['current_layer']
})

# ❌ WRONG
logger.info(f'Loaded state')  # No category, no metadata
```

### Welcome Message Flow

**First interaction MUST send welcome message:**

```python
# ✅ CORRECT
if not self.welcome_sent:
    self.tracer.log('WELCOME', 'Sending welcome message')
    response = self._generate_welcome_message()
    self.welcome_sent = True
    self._persist_state()
    return response

# ❌ WRONG
# No welcome check - jumps straight to questions
```

### Database Transaction Rules

**ALL state changes MUST be committed:**

```python
# ✅ CORRECT
cur.execute("INSERT INTO conversation_state ...")
self.db_conn.commit()

# ❌ WRONG
cur.execute("INSERT INTO conversation_state ...")
# No commit = state lost on crash
```

### Testing Requirements

**Before deploying Assessment Agent changes:**

1. Run migration: `python3 backend/migrations/001_assessment_state_management.py`
2. Test welcome message: First interaction should greet student
3. Test state persistence: Restart backend, verify conversation continues
4. Test loop prevention: Try asking same question twice
5. Test phase gates: Verify can't skip phases
6. Test trace logging: Check `assessment_debug_traces` table

### Common Mistakes to Avoid

| Mistake | Impact | Fix |
|---------|--------|-----|
| Creating new agent per request | State loss | Pass db_connection to constructor |
| Not sending full conversation history | Hallucinations | Include all messages in LLM call |
| Skipping question tracking | Infinite loops | Always check before asking |
| Not persisting state after changes | Data loss | Call `_persist_state()` after updates |
| Removing debug traces | Debugging impossible | Keep ALL trace categories |

### API Endpoint Rules

**Assessment API endpoints MUST:**
1. Use `db = Depends(get_db)` for database connection
2. Pass `db` to `AssessmentAgent(student_id, db)`
3. Call `agent.process_message()` (not `agent.run()`)
4. Return state from `agent.get_state()`
5. Handle errors with proper HTTP status codes

### Performance Considerations

**Conversation History Management:**
- Store full history in database (JSONB)
- Send last 20 messages to LLM (or all if < 20)
- Archive conversations > 100 messages

**Question Similarity Checks:**
- Use keyword overlap (fast)
- Normalize questions (lowercase, remove punctuation)
- Cache normalized questions in memory

**Database Queries:**
- Index on `student_id` for all tables
- Use transactions for multi-table updates
- Batch trace inserts (every 10 traces)

---

## Assessment Agent Quick Reference

### File Locations
- Agent: `backend/agents/assessment_agent.py`
- API Router: `backend/api/routers/assessment.py`
- Migration: `backend/migrations/001_assessment_state_management.py`
- Frontend Component: `frontend/components/assessment/DebugTraceViewer.tsx`

### Database Tables
- `conversation_state` - Assessment session state
- `question_history` - Asked questions for loop prevention
- `assessment_debug_traces` - Debug tracing
- `vital_facts` - Extracted student facts

### Key Constants
- `TOTAL_FACTS_TARGET = 105`
- `QUESTION_SIMILARITY_THRESHOLD = 0.7`
- `PHASE_1_LAYERS = 1-7` (25 facts)
- `PHASE_2_LAYERS = 8-15` (50 facts)
- `PHASE_3_LAYERS = 16-21` (85 facts)
- `PHASE_4_LAYERS = 22-27` (105 facts)

### Intelligence Types Used
- `TYPE-002` - Vital Fact Extraction (extract facts from responses)
- `TYPE-080` - Question Suggestion (generate follow-up questions)
- `TYPE-081` - Assessment Summary (summarize collected facts)

---

## Documentation Organization Rules

### CRITICAL: Keep Project Root Clean

**MANDATORY:** All documentation files MUST be organized into subdirectories.

### Required Directory Structure

```
/
├── docs/
│   ├── specifications/          # Master specs only (IVYLEVEL_VX.Y_SPECIFICATION.md)
│   ├── implementation-complete/ # Implementation summaries (IVYLEVEL_VX.Y_IMPLEMENTATION_COMPLETE.md)
│   ├── bug-reports/            # All BUG_REPORT_*.md files
│   ├── validation-reports/     # *_COMPLETE.md, SYSTEM_READY*.md, E2E_TEST_RESULTS.md
│   ├── guides/                 # TESTING_GUIDE.md, DEPLOYMENT_GUIDE.md, etc.
│   └── architecture/           # Architecture diagrams, system design docs
├── CLAUDE.md                    # Development rules (this file)
├── README.md                    # Project overview
├── START_HERE.md                # New session orientation
└── IMPLEMENTATION_TRACKER.md    # Current work tracking
```

### File Naming Conventions

**Master Specifications:**
- `docs/specifications/IVYLEVEL_V1.2_SPECIFICATION.md`
- Format: `IVYLEVEL_V{major}.{minor}_SPECIFICATION.md`
- Time-stamped with "Last Updated: YYYY-MM-DD"
- Comprehensive, includes all features implemented

**Implementation Complete Reports:**
- `docs/implementation-complete/IVYLEVEL_V1.2_IMPLEMENTATION_COMPLETE.md`
- Format: `IVYLEVEL_V{major}.{minor}_IMPLEMENTATION_COMPLETE.md`
- Created AFTER each major version milestone
- Summary of what was built, tested, deployed

**Bug Reports:**
- `docs/bug-reports/BUG_REPORT_{number}_{issue_name}.md`
- Numbered sequentially
- Include root cause, impact, proposed fix

**Validation Reports:**
- `docs/validation-reports/{FEATURE}_COMPLETE.md`
- `docs/validation-reports/SYSTEM_READY_V{version}.md`
- Evidence that feature/system works as expected

**Guides:**
- `docs/guides/TESTING_GUIDE.md`
- `docs/guides/DEPLOYMENT_GUIDE.md`
- `docs/guides/{FEATURE}_INTEGRATION_GUIDE.md`

### Mandatory Actions on Every Implementation

**After completing ANY new feature:**

1. ✅ Update master spec: `docs/specifications/IVYLEVEL_V{current}_SPECIFICATION.md`
2. ✅ Move temporary docs to proper subdirectories
3. ✅ Update `IMPLEMENTATION_TRACKER.md` (mark items done)
4. ✅ Keep project root clean (only 4 files: CLAUDE.md, README.md, START_HERE.md, IMPLEMENTATION_TRACKER.md)

**After completing a MAJOR milestone (e.g., v1.2 → v1.3):**

1. ✅ Create new spec: `docs/specifications/IVYLEVEL_V1.3_SPECIFICATION.md`
2. ✅ Create completion report: `docs/implementation-complete/IVYLEVEL_V1.3_IMPLEMENTATION_COMPLETE.md`
3. ✅ Archive old versions (keep for reference)
4. ✅ Git commit with version tag

### What Belongs in Project Root

**ONLY these files allowed in root:**

1. `CLAUDE.md` - Development rules (this file)
2. `README.md` - Project overview and quick start
3. `START_HERE.md` - New session orientation
4. `IMPLEMENTATION_TRACKER.md` - Current work tracking

**Everything else** → `docs/` subdirectories

### Cleanup Command

Run this after every implementation session:

```bash
# Move misplaced docs
find . -maxdepth 1 -name "BUG_REPORT_*.md" -exec mv {} docs/bug-reports/ \;
find . -maxdepth 1 -name "*_COMPLETE.md" -exec mv {} docs/validation-reports/ \;
find . -maxdepth 1 -name "*_GUIDE.md" -exec mv {} docs/guides/ \;

# Verify clean root
ls -1 *.md | grep -v -E "(CLAUDE|README|START_HERE|IMPLEMENTATION_TRACKER)" && echo "⚠️ Clean up needed" || echo "✅ Project root clean"
```

### Version Management

**Current version tracked in:**
- `docs/specifications/IVYLEVEL_V{current}_SPECIFICATION.md` (comprehensive)
- `docs/implementation-complete/IVYLEVEL_V{current}_IMPLEMENTATION_COMPLETE.md` (summary)

**When to increment version:**
- **Major (X.0):** New agent, major architecture change
- **Minor (X.Y):** New feature, significant enhancement
- **Patch (X.Y.Z):** Bug fixes (optional, can use minor)

**Current version:** v1.2.0 (Perfect Assessment Agent with State Management)

---
