# COMPLETE ASSESSMENT AGENT DATA FLOW
**Version:** v2.5.3 (as of 2025-11-17)
**Platform:** IvyLevel Multi-Agent Platform v1.0
**Base Directory:** `/Users/snazir/new-ivylevel-multiagent-platform-v1.0/`

---

## TABLE OF CONTENTS
1. [User Login & Reset Flow](#section-1-user-login--reset-flow)
2. [Assessment Page Load](#section-2-assessment-page-load)
3. [First Message Flow (User types "game dev")](#section-3-first-message-flow)
4. [Old/Wrong Code (To Be Fixed)](#section-4-oldwrong-code)
5. [Intelligence Type Architecture](#section-5-intelligence-type-architecture)

---

## SECTION 1: USER LOGIN & RESET FLOW

### 1.1 User Visits Login Page
**File:** `frontend/app/auth/login/page.tsx`
**Line:** 15-159

**Flow:**
```
Browser → http://localhost:3000/auth/login?role=student
  ↓
LoginPageContent Component Renders
  ↓
User enters credentials: new-huda@test.ivylevel.com / test123
```

**Key Functions:**
- `LoginPageContent()` - Main component
- `handleSubmit()` - Form submission handler (line 65)

---

### 1.2 User Clicks "Sign In" → Login Request

**File:** `frontend/lib/auth/AuthContext.tsx`
**Line:** 200-246
**Function:** `login(credentials: LoginCredentials)`

**Step-by-step:**

```typescript
// Step 1: Call login from AuthContext
const login = async (credentials) => {
  // Step 2: POST to backend
  const response = await fetch('http://localhost:8000/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(credentials)
  });

  // Step 3: Store tokens
  const data = await response.json();
  storeTokens(data); // Stores to localStorage

  // Step 4: Fetch user data
  const userData = await fetchUser(data.access_token);
  setUser(userData);

  // Step 5: Redirect to dashboard
  router.push('/dashboard');
}
```

**API Call:**
```
POST http://localhost:8000/auth/login
Headers: Content-Type: application/json
Body: {
  "email": "new-huda@test.ivylevel.com",
  "password": "test123"
}
```

---

### 1.3 Backend Authentication

**File:** `backend/api/routes/auth.py`
**Line:** 251-423
**Function:** `login(request: LoginRequest, db_session)`

**Step-by-step execution:**

```python
# Step 1: Verify user exists
# Line 271-276
user = db_session.query(User).filter(User.email == request.email).first()
if not user:
    raise HTTPException(status_code=401, detail="Invalid email or password")

# Step 2: Verify password
# Line 278-283
if not verify_password(request.password, user.password_hash):
    raise HTTPException(status_code=401, detail="Invalid email or password")

# Step 3: Check if user is active
# Line 285-290
if not user.is_active:
    raise HTTPException(status_code=401, detail="Account is disabled")

# Step 4: AUTO-RESET FOR TEST ACCOUNT (CRITICAL)
# Line 292-380
if request.email == "new-huda@ivylevel.com":
    logger.info(f"[AUTO-RESET] Using state_transaction for new-huda reset")

    # Import state transaction manager
    from state.manager import state_transaction

    # Connect to database
    import psycopg2
    DATABASE_URL = os.getenv("DATABASE_URL")
    db_conn = psycopg2.connect(DATABASE_URL)
    cur = db_conn.cursor()

    student_id = "new-huda"

    # Use state_transaction for guaranteed commit
    with state_transaction(db_conn, "login_reset", student_id) as txn:
        # Delete assessment-related data
        tables_to_clear = [
            "conversation_history",    # ✅ Clears chat messages
            "question_history",        # ✅ Clears asked questions
            "assessment_debug_traces", # ✅ Clears debug traces
            "vital_facts",             # ✅ Clears collected facts
            "student_facts",           # ✅ Clears student facts
            "assessment_sessions",     # ✅ Clears session data
            "fact_observations",       # ✅ Clears observations
            "eq_enhancement_telemetry",# ✅ Clears EQ telemetry
            "eq_calibration_stats"     # ✅ Clears EQ stats
        ]

        for table in tables_to_clear:
            cur.execute(f"DELETE FROM {table} WHERE student_id = %s", (student_id,))

        # Reset conversation_state
        cur.execute("""
            UPDATE conversation_state
            SET current_phase = 1,
                current_layer = 1,
                facts_collected = 0,
                message_count = 0,
                questions_asked = '[]'::jsonb,
                conversation_history = '[]'::jsonb,
                welcome_sent = FALSE
            WHERE student_id = %s
        """, (student_id,))

        # Commit with verification
        new_version = txn.commit(student_id, timeout=5.0)
        new_state_version = str(new_version.id)

    logger.info(f"[AUTO-RESET] new-huda account reset complete")

# Step 5: Generate JWT tokens
# Line 396-399
token_data = {"sub": str(user.id), "email": user.email, "role": user.role}
access_token = create_access_token(token_data)
refresh_token = create_refresh_token(token_data)

# Step 6: Update last login timestamp
# Line 401-403
user.last_login_at = datetime.utcnow()
db_session.commit()

# Step 7: Return token response
# Line 407-413
return TokenResponse(
    access_token=access_token,
    refresh_token=refresh_token,
    expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    state_version=new_state_version,  # NEW: State version for verification
    state_cleared=True                 # NEW: Indicates reset happened
)
```

**Database Tables Cleared:**
1. `conversation_history` - All chat messages deleted
2. `question_history` - All asked questions deleted
3. `assessment_debug_traces` - All debug traces deleted
4. `vital_facts` - All facts deleted
5. `student_facts` - All student facts deleted
6. `assessment_sessions` - All sessions deleted
7. `fact_observations` - All observations deleted
8. `eq_enhancement_telemetry` - All EQ telemetry deleted
9. `eq_calibration_stats` - All EQ stats deleted
10. `conversation_state` - Reset to initial state (phase=1, layer=1, facts=0)

**Database Connection:**
- URL: `postgresql://postgres:postgres@localhost:5432/ivylevel`
- Method: psycopg2 direct connection
- Transaction: `state_transaction` context manager (guarantees commit)

---

### 1.4 Frontend Receives Login Response

**File:** `frontend/lib/auth/AuthContext.tsx`
**Line:** 223-234

```typescript
// Response structure:
{
  access_token: "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  refresh_token: "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  token_type: "bearer",
  expires_in: 1800,
  state_version: "abc123",  // NEW: State version from reset
  state_cleared: true       // NEW: Indicates reset happened
}

// Stored in localStorage:
localStorage.setItem('ivylevel_access_token', data.access_token);
localStorage.setItem('ivylevel_refresh_token', data.refresh_token);

// Captured state version:
sessionStorage.setItem('expected_state_version', data.state_version);
```

---

### 1.5 User Redirected to Dashboard

**File:** `frontend/lib/auth/AuthContext.tsx`
**Line:** 241

```typescript
router.push('/dashboard');
```

**Result:** User is now authenticated and redirected to `/dashboard`

---

## SECTION 2: ASSESSMENT PAGE LOAD

### 2.1 User Clicks "Assessment" in Navigation

**Route:** `http://localhost:3000/assessment`
**File:** `frontend/app/assessment/page.tsx`
**Lines:** 1-484

**Component:** `AssessmentPage()`
**Line:** 32

---

### 2.2 Page Initialization - Load Version

**File:** `frontend/app/assessment/page.tsx`
**Lines:** 48-61

```typescript
useEffect(() => {
  const loadVersion = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/version');
      const versionInfo = await response.json();
      setAgentVersion(`v${versionInfo.agent}`);
    } catch (error) {
      setAgentVersion('v3.2.0'); // Fallback
    }
  };
  loadVersion();
}, []);
```

**API Call:**
```
GET http://localhost:8000/api/version
Response: {
  "agent": "2.5.3",
  "eq_service": "2.3.0",
  "platform": "1.0.0"
}
```

---

### 2.3 Check Intake Form Status (MVA Optimization)

**File:** `frontend/app/assessment/page.tsx`
**Lines:** 63-90

```typescript
useEffect(() => {
  const studentId = student?.id || 'new-huda';

  const checkIntakeStatus = async () => {
    try {
      const status = await api.intake.getStatus(studentId);
      // Status: { mva_status: { count, total, percentage, can_skip_to_strategy } }

      setMvaProgress(status.mva_status);

      // Show intake form if MVA is not complete (< 4 facts)
      if (!status.mva_status.can_skip_to_strategy) {
        setShowIntakeForm(true);
        setIntakeCompleted(false);
      } else {
        setShowIntakeForm(false);
        setIntakeCompleted(true);
      }
    } catch (error) {
      // On error, show intake form to be safe
      setShowIntakeForm(true);
    }
  };

  checkIntakeStatus();
}, [student]);
```

**API Call:**
```
GET http://localhost:8000/api/intake/status/{student_id}
Response: {
  "mva_status": {
    "count": 0,
    "total": 4,
    "percentage": 0,
    "can_skip_to_strategy": false,
    "collected": [],
    "missing": ["high_school", "grade_level", "gpa", "target_major"]
  }
}
```

---

### 2.4 Load Agent Metadata and Status

**File:** `frontend/app/assessment/page.tsx`
**Lines:** 115-184

```typescript
useEffect(() => {
  const studentId = student?.id || 'new-huda';
  const studentName = student?.firstName || 'Huda';

  // Only load welcome if intake is complete
  if (welcomeSent || !intakeCompleted) return;

  const loadAgent = async () => {
    try {
      // Step 1: Get metadata
      const metadataResponse = await api.agentV2.getMetadata('assessment');
      setMetadata(metadataResponse);

      // Step 2: Get status
      const statusResponse = await api.agentV2.getStatus('assessment', studentId);
      setAgentStatus(statusResponse);

      // Step 3: Fetch welcome message
      setIsTyping(true);

      const response = await api.agentV2.chat(
        'assessment',
        '', // Empty message triggers welcome
        studentId,
        studentName
      );

      // Step 4: Display welcome message
      const welcomeMessage: ChatMessage = {
        id: `msg-${Date.now()}`,
        role: 'agent',
        content: response.response,
        timestamp: new Date(),
        agentType: 'assessment',
        citations: response.metadata?.citations,
        suggestions: response.metadata?.suggested_responses
      };

      setMessages([welcomeMessage]);
      setWelcomeSent(true);

      // Step 5: Initialize debug traces
      if (response.metadata?.debug_traces) {
        setDebugTraces(response.metadata.debug_traces);
      }
    } catch (error) {
      console.error('[Assessment] Failed to load agent:', error);
    } finally {
      setIsTyping(false);
    }
  };

  loadAgent();
}, [welcomeSent, intakeCompleted]);
```

**API Calls:**

1. **Get Metadata:**
```
GET http://localhost:8000/api/agents/v2/assessment/metadata
Response: {
  "agent_type": "assessment",
  "intelligence_types": ["TYPE-080", "TYPE-081", ...],
  "phases": ["foundation", "academics", "activities", "synthesis"],
  "description": "Comprehensive student assessment across 27 intelligence layers"
}
```

2. **Get Status:**
```
GET http://localhost:8000/api/agents/v2/assessment/status/new-huda
Response: {
  "agent_type": "assessment",
  "student_id": "new-huda",
  "current_phase": "1",
  "facts_extracted": 0,
  "conversation_turns": 0
}
```

3. **Chat (Welcome):**
```
POST http://localhost:8000/api/agents/v2/chat
Body: {
  "agent_type": "assessment",
  "student_id": "new-huda",
  "message": "",  // Empty message triggers welcome
  "student_name": "Huda"
}
```

---

## SECTION 3: FIRST MESSAGE FLOW (User types "game dev")

### 3.1 Frontend: User Types Message

**File:** `frontend/app/assessment/page.tsx`
**Lines:** 189-275
**Function:** `handleSendMessage(content: string)`

```typescript
const handleSendMessage = async (content: string) => {
  const studentId = student?.id || 'new-huda';
  const studentName = student?.firstName || 'Huda';

  if (!content.trim()) return;

  // Step 1: Add user message to UI
  const userMessage: ChatMessage = {
    id: `user-${Date.now()}`,
    role: 'user',
    content: content.trim(),
    timestamp: new Date(),
    agentType: 'assessment'
  };

  setMessages(prev => [...prev, userMessage]);
  setIsTyping(true);

  try {
    // Step 2: Call backend API
    const response = await api.agentV2.chat(
      'assessment',
      content,
      studentId,
      studentName
    );

    // Step 3: Add assistant message to UI
    const assistantMessage: ChatMessage = {
      id: `agent-${Date.now()}`,
      role: 'agent',
      content: response.response,
      timestamp: new Date(),
      agentType: 'assessment',
      citations: response.metadata?.citations,
      suggestions: response.metadata?.suggested_responses
    };

    setMessages(prev => [...prev, assistantMessage]);

    // Step 4: Accumulate debug traces
    if (response.metadata?.debug_traces) {
      setDebugTraces(prev => [...prev, ...response.metadata.debug_traces]);
    }

    // Step 5: Update status
    if (response.phase) {
      setAgentStatus(prev => ({
        ...prev,
        current_phase: response.phase
      }));
    }

    // Step 6: Update MVA progress
    const status = await api.intake.getStatus(studentId);
    setMvaProgress(status.mva_status);

  } catch (error) {
    console.error('[Assessment] Chat error:', error);
  } finally {
    setIsTyping(false);
  }
};
```

**API Call:**
```
POST http://localhost:8000/api/agents/v2/chat
Headers: {
  "Content-Type": "application/json"
}
Body: {
  "agent_type": "assessment",
  "student_id": "new-huda",
  "message": "game dev",
  "student_name": "Huda"
}
```

---

### 3.2 Backend: API Route Handler

**File:** `backend/api/routes/agents.py`
**Lines:** 220-307
**Function:** `chat_with_agent(request: ChatRequest, db: Session)`

```python
@router.post("/chat", response_model=ChatResponse)
async def chat_with_agent(request: ChatRequest, db: Session = Depends(get_db)):
    """Universal chat endpoint for all 7 agents"""

    try:
        # Step 1: Get agent instance from cache (or create new)
        # Line 238-244
        agent = get_agent(
            agent_type=request.agent_type,  # "assessment"
            student_id=request.student_id,  # "new-huda"
            student_name=request.student_name,  # "Huda"
            db=db
        )

        # Step 2: Create query object for v2 agents
        # Line 247-252
        from primitives import AgentQuery
        query = AgentQuery(
            query_id=f"{request.student_id}_{request.agent_type}",
            student_id=request.student_id,
            message=request.message  # "game dev"
        )

        # Step 3: Process message using v2 agent pattern
        # Line 255
        agent_response = await agent.handle_query(query)

        # Step 4: Extract response text
        # Line 258-263
        if hasattr(agent_response, 'response_text'):
            response_text = agent_response.response_text
        elif hasattr(agent_response, 'response'):
            response_text = agent_response.response
        else:
            response_text = str(agent_response)

        # Step 5: Get current phase
        # Line 266-268
        current_phase = getattr(agent, 'current_phase', None)
        if current_phase is not None and isinstance(current_phase, int):
            current_phase = str(current_phase)

        # Step 6: Prepare metadata
        # Line 271-294
        metadata = {
            "agent_id": getattr(agent, 'agent_id', request.agent_type),
            "agent_name": getattr(agent, 'agent_name', 'Unknown')
        }

        # Extract citations, traces, and conversation stats
        if hasattr(agent_response, 'metadata') and agent_response.metadata:
            if 'citations' in agent_response.metadata:
                metadata['citations'] = agent_response.metadata['citations']
            if 'debug_traces' in agent_response.metadata:
                metadata['debug_traces'] = agent_response.metadata['debug_traces']
            if 'conversation_stats' in agent_response.metadata:
                metadata['conversation_stats'] = agent_response.metadata['conversation_stats']
            if 'suggested_responses' in agent_response.metadata:
                metadata['suggested_responses'] = agent_response.metadata['suggested_responses']

        # Step 7: Return response
        # Line 295-301
        return ChatResponse(
            response=response_text,
            agent_type=request.agent_type,
            student_id=request.student_id,
            phase=current_phase,
            metadata=metadata
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")
```

---

### 3.3 Agent Factory: Get or Create Agent Instance

**File:** `backend/api/routes/agents.py`
**Lines:** 162-217
**Function:** `get_agent(agent_type, student_id, student_name, db)`

```python
def get_agent(agent_type: str, student_id: str, student_name: str = "there", db: Session = None):
    """Get or create agent instance from cache"""

    cache_key = f"{student_id}:{agent_type}"

    # Step 1: Check cache
    # Line 184-185
    if cache_key in agent_cache:
        return agent_cache[cache_key]

    # Step 2: Get agent class
    # Line 188-202
    agent_map = {
        "assessment": AssessmentAgentV2,
        "gameplan": GamePlanAgentV2,
        "execution": ExecutionAgentV2,
        "awards": AwardsAgentV2,
        "extracurriculars": ExtracurricularsAgentV2,
        "programs": ProgramsAgentV2,
        "scholarships": ScholarshipsAgentV2
    }

    if agent_type not in agent_map:
        raise HTTPException(status_code=400, detail=f"Invalid agent_type: {agent_type}")

    agent_class = agent_map[agent_type]

    # Step 3: Create agent instance (v2 agents take NO parameters)
    # Line 206
    agent = agent_class()

    # Step 4: Inject dependencies
    # Line 209-211
    fact_store = get_fact_store()
    intelligence_registry = get_intelligence_registry()
    agent.set_dependencies(fact_store, intelligence_registry)

    # Step 5: Cache the instance
    # Line 214
    agent_cache[cache_key] = agent

    return agent
```

**Dependencies Injected:**
1. **FactStore** (singleton) - Handles all fact operations
2. **IntelligenceRegistry** (singleton) - Loads intelligence types from database

---

### 3.4 Agent Initialization: AssessmentAgentV2.__init__()

**File:** `backend/agents/assessment_agent_v2.py`
**Lines:** 122-154

```python
def __init__(self):
    """Initialize AssessmentAgentV2"""

    # Step 1: Call parent constructor (BaseAgent)
    # Line 124-127
    super().__init__(
        agent_id='assessment',
        agent_name='AssessmentAgentV2'
    )

    # Step 2: Initialize assessment state
    # Line 130-133
    self.current_phase = 1
    self.current_layer = 1
    self.facts_collected = 0
    self.welcome_sent = False

    # Step 3: Initialize Claude client for LLM extraction
    # Line 136
    self.claude_client = get_claude_client()

    # Step 4: Initialize question tracker (v2.1.3)
    # Line 139-140
    self.question_tracker = None  # Will be initialized per student
    self.conversation_history = []

    # Step 5: Initialize EQ enhancement adapter (v2.3.0)
    # Line 143-144
    self.eq_adapter = AssessmentAgentAdapter(db_conn=None)
    self.last_eq_response = None

    # Step 6: Initialize TYPE-080 metadata storage
    # Line 147
    self.type_080_metadata = None

    # Step 7: Initialize multi-intelligence orchestrator (v2.5.0)
    # Line 150-151
    self.orchestrator = None
    self.last_orchestration = None

    logger.info(f'[INIT] AssessmentAgentV2 v{AGENT_VERSION} initialized')
```

---

### 3.5 Dependency Injection: set_dependencies()

**File:** `backend/agents/assessment_agent_v2.py`
**Lines:** 159-175

```python
def set_dependencies(self, fact_store, intelligence_registry):
    """Set dependencies injected by BaseAgent (v2.5.0)"""

    # Step 1: Call parent implementation
    # Line 166
    super().set_dependencies(fact_store, intelligence_registry)

    # Step 2: Initialize orchestrator with database registry
    # Line 169-174
    if intelligence_registry:
        from core.assessment_orchestrator import AssessmentOrchestrator
        self.orchestrator = AssessmentOrchestrator(intelligence_registry)
        logger.info("[INIT] Multi-intelligence orchestrator initialized")
    else:
        logger.warning("[INIT] No intelligence registry - orchestrator not available")
```

**Result:** Agent is fully initialized and ready to handle queries

---

### 3.6 BaseAgent: handle_query() Entry Point

**File:** `backend/primitives/base_agent.py`
**Lines:** 177-291
**Function:** `handle_query(query: AgentQuery) -> AgentResponse`

```python
async def handle_query(self, query: AgentQuery) -> AgentResponse:
    """Main entry point for all agent queries (ENFORCED - cannot be overridden)"""

    start_time = datetime.now()
    response_id = str(uuid.uuid4())

    logger.info(f'[QUERY] {query.query_id} from student {query.student_id}')

    try:
        # STEP 0.1: Initialize universal conversation memory (v3.0)
        # Line 208-228
        try:
            from memory import ConversationMemory

            self.memory = ConversationMemory(
                student_id=query.student_id,
                agent_type=self.agent_id
            )
            await self.memory.initialize()

            # Record user message
            if self.memory and self.memory.initialized and query.message:
                await self.memory.add_message(
                    role='user',
                    content=query.message,
                    metadata={'query_id': query.query_id}
                )

            logger.info(f'[MEMORY v3.0] Initialized, session={self.memory.conversation_id}')
        except Exception as e:
            logger.warning(f'[MEMORY v3.0] Initialization failed: {e}')
            self.memory = None

        # STEP 0.2: Create RequestStateManager for this request (v2.1)
        # Line 232-236
        state = RequestStateManager(
            student_id=query.student_id,
            fact_store=self.fact_store
        )
        logger.debug(f'[STATE] Created RequestStateManager for {query.student_id}')

        # STEP 0.3: Load conversation context (v3.3.0)
        # Line 239-259
        if self.memory and self.memory.initialized:
            state.conversation_context = self.memory.get_conversation_context(max_messages=20)
            logger.info(f'[MEMORY v3.0] Injected {len(state.conversation_context)} messages')
        else:
            # Load from database if memory not available
            from primitives.database import execute_query
            history_query = """
                SELECT role, content
                FROM conversation_history
                WHERE student_id = $1
                ORDER BY created_at ASC
            """
            history_rows = await execute_query(history_query, query.student_id)
            state.conversation_context = [
                {'role': row['role'], 'content': row['content']}
                for row in history_rows
            ]
            logger.info(f'[v3.3.0] Loaded {len(state.conversation_context)} messages from DB')

        # STEP 0.4: Check for welcome message override (optional)
        # Line 262-290
        if hasattr(self, 'should_send_welcome') and await self.should_send_welcome(query):
            logger.info(f'[WELCOME] Sending welcome message for new student')
            if hasattr(self, 'generate_welcome_response'):
                welcome_response = await self.generate_welcome_response(query, response_id, state)

                # Record welcome in conversation memory (v3.0)
                if self.memory and self.memory.initialized:
                    try:
                        await self.memory.add_message(
                            role='assistant',
                            content=welcome_response.response_text,
                            metadata={
                                'response_id': welcome_response.response_id,
                                'is_welcome': True,
                                'facts_extracted': len(welcome_response.facts_used) if welcome_response.facts_used else 0
                            }
                        )

                        # Add conversation stats
                        if welcome_response.metadata is None:
                            welcome_response.metadata = {}
                        welcome_response.metadata['conversation_stats'] = self.memory.get_stats()
                    except Exception as e:
                        logger.warning(f'[MEMORY v3.0] Failed to record welcome: {e}')

                return welcome_response

        # STEP 1: Load facts via state manager
        # Line 293-295
        logger.debug(f'[FACTS] Loading facts for student {query.student_id}')
        facts = await state.get_facts()
        logger.info(f'[FACTS] Loaded {len(facts.facts)} facts')

        # STEP 2: Validate sufficiency (CANNOT skip)
        # Line 298-299
        if not self._validate_fact_sufficiency(facts):
            logger.warning(f'[FACTS] Insufficient data for query {query.query_id}')
            return self._generate_insufficient_data_response(...)
```

**At this point, flow transfers to AssessmentAgentV2.generate_response()**

---

### 3.7 AssessmentAgentV2: generate_response()

**File:** `backend/agents/assessment_agent_v2.py`
**Lines:** 741-987
**Function:** `generate_response(query: AgentQuery, state: RequestStateManager) -> str`

**This is the MAIN logic for assessment agent. Let's trace it step by step:**

---

#### 3.7.1 HYBRID STEP 1: Load Database State

**Lines:** 760-777

```python
# Log hybrid step 1
self.tracer.add_trace("HYBRID", "Step 1/6: Loading conversation state from PostgreSQL", {
    "step": 1,
    "component": "Database",
    "file": "backend/agents/assessment_agent_v2.py:704-745",
    "table": "conversation_state",
    "operation": "SELECT current_phase, current_layer, facts_collected"
})

# Load state from database
await self._load_assessment_state(query.student_id)

# Log completion
self.tracer.add_trace("HYBRID", f"Step 1/6 ✓: Loaded phase={self.current_phase}, layer={self.current_layer}, facts={self.facts_collected}", {
    "step": 1,
    "phase": self.current_phase,
    "layer": self.current_layer,
    "facts_count": self.facts_collected
})
```

**Database Query:** (`_load_assessment_state()` at line 993-1034)

```python
query = """
    SELECT
        current_phase,
        current_layer,
        facts_collected,
        questions_asked,
        welcome_sent
    FROM conversation_state
    WHERE student_id = $1
"""

row = await execute_one(query, student_id)

if row:
    self.current_phase = row['current_phase']
    self.current_layer = row['current_layer']
    self.facts_collected = row['facts_collected']

    # Initialize question tracker for existing conversation
    if not self.question_tracker:
        self.question_tracker = QuestionTracker(student_id=student_id, db_session=None)
else:
    # First time student - initialize state
    await self._initialize_assessment_state(student_id)
```

**Result for "new-huda" (after reset):**
- `current_phase = 1`
- `current_layer = 1`
- `facts_collected = 0`
- `welcome_sent = FALSE`

---

#### 3.7.2 Phase Progression Detection (v3.3.2)

**Lines:** 780-806

```python
message_lower = query.message.lower().strip()
phase_progression_keywords = ["next", "next phase", "move to next phase", "continue", "ready for next phase"]

# Check if user wants to progress to next phase
if any(keyword == message_lower or keyword in message_lower for keyword in phase_progression_keywords):
    # Check if we're at a phase boundary (enough facts collected)
    if self.facts_collected >= 10:
        logger.info(f"[v3.3.2] Phase progression requested by user: '{query.message}'")
        # Advance to next phase
        self.current_phase = min(self.current_phase + 1, 4)
        self.current_layer = self.PHASES[self.current_phase]['layers'][0]
        await self._update_assessment_state(query.student_id)

        # Return phase transition message
        phase_name = self.PHASES[self.current_phase]['name']
        phase_goal = self.PHASES[self.current_phase]['goal']
        return (
            f"Excellent! Let's move to **Phase {self.current_phase}: {phase_name}**.\n\n"
            f"{phase_goal}\n\n"
            f"Ready when you are!"
        )
    else:
        # Not enough facts yet - continue normal flow
        logger.info(f"[v3.3.2] Phase progression requested but insufficient facts ({self.facts_collected} < 10)")
```

**For "game dev" message:** This does NOT trigger phase progression (not a progression keyword)

---

#### 3.7.3 Escape Hatch Detection (v3.2.0)

**Lines:** 809-829

```python
escape_type = await self.detect_escape_request(query.message)

if escape_type:
    self.tracer.add_trace("v3.2", f"Escape hatch triggered: {escape_type}", {
        "escape_type": escape_type,
        "user_message": query.message[:100]
    })

    # Handle different escape types
    if escape_type == "skip":
        return await self._handle_skip_request(query, state)
    elif escape_type == "defer":
        return await self._handle_defer_request(query, state)
    elif escape_type == "redirect":
        return await self._handle_redirect_request(query, state)
```

**For "game dev" message:** This does NOT trigger escape hatch (not a skip/defer/redirect)

---

#### 3.7.4 HYBRID STEP 2: Python Fact Extraction

**Lines:** 831-866

```python
# Get existing facts
facts = await state.get_facts()

# Log hybrid step 2
self.tracer.add_trace("HYBRID", f"Step 2/6: Extracting facts from message using Python regex + LLM", {
    "step": 2,
    "component": "Python",
    "file": "backend/agents/assessment_agent_v2.py:798-1050",
    "message_length": len(query.message),
    "existing_facts": len(facts.facts)
})

# Extract facts from the message
extracted_facts = await self._extract_facts_from_message(
    student_id=query.student_id,
    message=query.message,  # "game dev"
    existing_facts=facts
)

if extracted_facts:
    self.tracer.add_trace("HYBRID", f"Step 2/6 ✓: Extracted {len(extracted_facts)} new facts", {
        "step": 2,
        "facts_extracted": len(extracted_facts),
        "fact_kinds": [f['kind'] for f in extracted_facts]
    })
    await state.add_facts(extracted_facts)
    self.facts_collected += len(extracted_facts)
    logger.info(f"[EXTRACT] Stored {len(extracted_facts)} facts, state auto-reloaded")
else:
    self.tracer.add_trace("HYBRID", "Step 2/6 ✓: No new facts extracted from message", {
        "step": 2,
        "facts_extracted": 0
    })

# Get fresh facts after storing
fresh_facts = await state.get_facts()
```

**Fact Extraction Details:** (`_extract_facts_from_message()` at line 1090-1124)

```python
async def _extract_facts_from_message(
    self,
    student_id: str,
    message: str,
    existing_facts: FactSet
) -> List[Dict[str, Any]]:
    """Extract facts from student message (hybrid: regex + LLM)"""

    extracted = []

    # STEP 1: Regex extraction (fast patterns)
    regex_facts = self._regex_extract(student_id, message)
    extracted.extend(regex_facts)

    # STEP 2: LLM extraction (for complex facts)
    if message and len(message.strip()) > 0:
        llm_facts = await self._llm_extract(student_id, message, existing_facts)
        extracted.extend(llm_facts)

    logger.info(f'[EXTRACT] Found {len(extracted)} facts from message')

    return extracted
```

**Regex Extraction:** (`_regex_extract()` at line 1126-1209)

```python
def _regex_extract(self, student_id: str, message: str) -> List[Dict[str, Any]]:
    """Extract facts using regex patterns"""
    facts = []
    message_lower = message.lower()

    # GPA patterns
    gpa_patterns = [r'gpa.*?(\d+\.\d+)', r'(\d+\.\d+)\s*gpa', ...]

    # SAT patterns
    sat_patterns = [r'sat.*?(\d{3,4})', r'(\d{3,4})\s*sat', ...]

    # Grade level patterns
    grade_patterns = [r'(freshman|sophomore|junior|senior)', r'(\d+)th grade', ...]

    # ... check each pattern ...

    return facts
```

**For "game dev" message:**
- Regex patterns: NO MATCH (not a number/grade)
- Returns: `[]`

**LLM Extraction:** (`_llm_extract()` at line 1211-1298)

```python
async def _llm_extract(
    self,
    student_id: str,
    message: str,
    existing_facts: FactSet
) -> List[Dict[str, Any]]:
    """Extract facts using Claude LLM"""

    # Build context
    collected_kinds = [f.kind for f in existing_facts.facts] if existing_facts.facts else []

    system_prompt = f"""You are an expert fact extractor for college admissions assessment.

Extract ALL factual information from the student's message into structured facts.

**Student's message:** "{message}"

**Facts already collected:** {', '.join(collected_kinds) if collected_kinds else 'None yet'}

**Fact extraction guidelines (use EXACT kind names):**

1. **High School / School Name:** School names, high school info
   - Extract as: {{"kind": "context_educational_setting", "value": "School Name"}}

2. **Interests/Subjects:** Academic interests, favorite subjects, passions
   - Extract as: {{"kind": "interests_academic_subject", "value": "Subject"}}
   - Extract EACH subject separately

3. **Activities/Extracurriculars:** Clubs, sports, projects, hobbies, volunteer work
   - Extract as: {{"kind": "activities_volunteer_work", "value": "Activity description"}}
   - Or: {{"kind": "activities_project", "value": "Project description"}}
   - Or: {{"kind": "activities_leadership_role", "value": "Leadership role"}}

4. **Target Major / Career Interest:** Intended major, career interest, future plans
   - Extract as: {{"kind": "interests_career_interest", "value": "Major/career name"}}

5. **Test Scores:** SAT/ACT scores
   - SAT total: {{"kind": "sat_total_score", "value": "score"}}
   - ACT composite: {{"kind": "act_composite", "value": "score"}}

6. **GPA:** Grade point average
   - Extract as: {{"kind": "profile_gpa", "value": "GPA value"}}

**CRITICAL RULES:**
- Use EXACT kind names as shown above
- Be LIBERAL - extract everything relevant
- Multiple facts per message is GOOD
- Confidence: 0.9 for explicit, 0.7 for inferred
- Return empty array if nothing to extract

**Response format (JSON only):**
{{"facts": [{{"kind": "...", "value": "...", "confidence": 0.9}}]}}
"""

    try:
        response = self.claude_client.chat_with_json(
            system=system_prompt,
            messages=[{
                "role": "user",
                "content": f"Extract facts from: {message}"
            }],
            max_tokens=500
        )

        facts = []
        for fact_data in response.get("facts", []):
            facts.append({
                'student_id': student_id,
                'kind': fact_data['kind'],
                'value': fact_data['value'],
                'confidence': fact_data.get('confidence', 0.8),
                'extraction_source': 'llm'
            })

        logger.info(f'[LLM-EXTRACT] Found {len(facts)} facts from message: {message[:50]}...')

        return facts

    except Exception as e:
        logger.error(f'[LLM-EXTRACT] Failed: {e}')
        return []
```

**For "game dev" message:**

**Claude API Call:**
```
POST https://api.anthropic.com/v1/messages
Headers: {
  "x-api-key": ANTHROPIC_API_KEY,
  "anthropic-version": "2023-06-01",
  "content-type": "application/json"
}
Body: {
  "model": "claude-sonnet-4-20250514",
  "system": "You are an expert fact extractor...",
  "messages": [
    {"role": "user", "content": "Extract facts from: game dev"}
  ],
  "max_tokens": 500
}
```

**Expected LLM Response:**
```json
{
  "facts": [
    {
      "kind": "interests_career_interest",
      "value": "Game Development",
      "confidence": 0.9
    }
  ]
}
```

**Facts Extracted:**
- 1 fact: `interests_career_interest = "Game Development"`

**Database Insert:** (via `state.add_facts()` → `FactStore.store_fact()`)

```sql
INSERT INTO vital_facts (
    student_id,
    kind,
    value,
    confidence,
    extraction_method,
    modality,
    created_ts
) VALUES (
    'new-huda',
    'interests_career_interest',
    'Game Development',
    0.9,
    'llm',
    'chat',
    NOW()
)
```

**Updated State:**
- `facts_collected = 1`

---

#### 3.7.5 Check Phase Advancement

**Line:** 873

```python
await self._check_phase_advancement()
```

**Function:** (`_check_phase_advancement()` at line 1318-1336)

```python
async def _check_phase_advancement(self):
    """Check if student should advance to next phase"""

    current_phase_config = self.PHASES[self.current_phase]
    min_facts = current_phase_config['min_facts']

    if self.facts_collected >= min_facts:
        if self.current_phase < 4:
            self.current_phase += 1
            self.current_layer = self.PHASES[self.current_phase]['layers'][0]

            logger.info(
                f'[PHASE] Advanced to Phase {self.current_phase}: '
                f'{self.PHASES[self.current_phase]["name"]}'
            )
```

**For "game dev" (1 fact):**
- Current phase: 1 (min_facts = 10)
- 1 < 10 → NO phase advancement
- Stays at Phase 1

---

#### 3.7.6 HYBRID STEP 3: Multi-Intelligence Orchestration

**Lines:** 869-917

```python
orchestration_result = None
if self.orchestrator:
    self.tracer.add_trace("HYBRID", "Step 3/6: Orchestrating all 6 intelligence types", {
        "step": 3,
        "component": "Multi-Intelligence Orchestrator",
        "file": "backend/core/assessment_orchestrator.py",
        "types": "TYPE-080 through TYPE-085",
        "conditional_execution": True
    })

    try:
        orchestration_result = await self.orchestrator.orchestrate(
            student_id=query.student_id,
            message=query.message,
            facts=fresh_facts,
            phase=self.current_phase,
            layer=self.current_layer,
            context={
                'conversation_history': self.conversation_history[-10:] if self.conversation_history else []
            }
        )

        # Store for citations
        self.last_orchestration = orchestration_result

        self.tracer.add_trace("HYBRID", f"Step 3/6 ✓: Orchestrated {len(orchestration_result.executions)} intelligence types", {
            "step": 3,
            "types_executed": len(orchestration_result.executions),
            "execution_time_ms": orchestration_result.total_execution_time_ms,
            "adaptive_questions": len(orchestration_result.adaptive_questions),
            "should_switch_mode": orchestration_result.should_switch_mode,
            "ivy_score": orchestration_result.ivy_score,
            "gaps_found": len(orchestration_result.gaps)
        })

    except Exception as e:
        logger.error(f"[ORCHESTRATE] Error: {e}", exc_info=True)
```

**Orchestrator Execution:** (`AssessmentOrchestrator.orchestrate()` - this is a complex multi-step process)

**Intelligence Types Executed (conditionally):**

1. **TYPE-080: Four-Phase Assessment Flow** (ALWAYS executed)
   - Generates adaptive questions based on phase and missing facts
   - Result: List of AdaptiveQuestion objects with priorities

2. **TYPE-081: IvyScore Calculation** (IF facts >= 50)
   - Calculates comprehensive IvyScore (0-100)
   - Result: IvyScore number

3. **TYPE-082: Gap Analysis Matrix** (ALWAYS executed)
   - Identifies missing fact categories
   - Result: List of Gap objects

4. **TYPE-083: Potential Indicator Extraction** (IF facts >= 20)
   - Identifies hidden strengths and potential
   - Result: List of PotentialIndicator objects

5. **TYPE-084: Mode Switching Engine** (IF prescriptive_needed)
   - Determines if student needs prescriptive vs. Socratic guidance
   - Result: mode, should_switch, prescriptive_message

6. **TYPE-085: Rubric Scoring Engine** (IF facts >= 40)
   - Scores student against college rubrics
   - Result: Rubric scores by dimension

**For "game dev" (1 fact):**
- Only TYPE-080 and TYPE-082 execute (others need more facts)
- TYPE-080 generates 3-5 adaptive questions
- TYPE-082 identifies 100+ missing fact categories

**Orchestration Result Structure:**
```python
OrchestrationResult(
    executions=[
        ExecutionResult(type_id='TYPE-080', ...),
        ExecutionResult(type_id='TYPE-082', ...)
    ],
    adaptive_questions=[
        AdaptiveQuestion(
            question="What subjects light you up in school?",
            priority=Priority.P0,
            category="interests",
            rationale="Core interest exploration"
        ),
        ...
    ],
    gaps=[
        Gap(category='academics', missing_facts=['gpa', 'sat', 'coursework']),
        Gap(category='activities', missing_facts=['extracurriculars', 'leadership']),
        ...
    ],
    ivy_score=None,  # Not calculated yet (need 50+ facts)
    should_switch_mode=False,
    current_mode='socratic',
    prescriptive_message=None,
    total_execution_time_ms=234.5
)
```

---

#### 3.7.7 HYBRID STEP 4: Intelligent Response Selection

**Lines:** 926-959

```python
self.tracer.add_trace("HYBRID", f"Step 4/6: Selecting response using orchestration results", {
    "step": 4,
    "component": "Response Selection",
    "orchestration_available": orchestration_result is not None,
    "facts_available": len(fresh_facts.facts)
})

# Check if student is asking a question
is_student_question = await self._is_student_asking_question(query.message)

if is_student_question:
    # Student asked a question - provide context-aware answer
    next_question = await self._generate_context_aware_response(
        query, fresh_facts, state
    )
elif orchestration_result:
    # Use orchestration results
    next_question = await self._select_response_from_orchestration(
        query, fresh_facts, orchestration_result, state
    )
else:
    # Fallback to original TYPE-080 logic
    next_question = await self._generate_intelligent_question(query, fresh_facts, state)
```

**For "game dev" message:**
- `is_student_question("game dev")` → False (not a question)
- `orchestration_result` → Available
- Flow: `_select_response_from_orchestration()`

**Response Selection Logic:** (`_select_response_from_orchestration()` at line 1520-1633)

```python
async def _select_response_from_orchestration(
    self,
    query: AgentQuery,
    facts: FactSet,
    orchestration_result,
    state: RequestStateManager = None
) -> str:
    """Select response based on orchestration results"""

    # PRIORITY 1: Mode-switching (TYPE-084)
    if orchestration_result.should_switch_mode:
        logger.info(f"[ORCHESTRATE] MODE SWITCH detected")
        if orchestration_result.prescriptive_message:
            return orchestration_result.prescriptive_message

    # PRIORITY 2: IvyScore reveal (TYPE-081)
    if orchestration_result.ivy_score and orchestration_result.phase_completion >= 70:
        logger.info(f"[ORCHESTRATE] IvyScore calculated: {orchestration_result.ivy_score}/100")
        # Future: format IvyScore reveal message

    # PRIORITY 3: Adaptive question (TYPE-080)
    if orchestration_result.adaptive_questions:
        # Use priority-based question selection
        conversation_context = []
        if state and hasattr(state, 'conversation_context'):
            conversation_context = state.conversation_context

        selected_question = await self._select_priority_question(
            orchestration_result.adaptive_questions,
            conversation_history=conversation_context
        )

        if selected_question:
            # Generate smart response suggestions
            self.current_question_suggestions = self._generate_response_suggestions(
                selected_question,
                facts
            )

            # Check if user provided substantial input
            if state and hasattr(state, 'conversation_context') and query.message.strip():
                user_message = query.message.strip()

                if len(user_message) > 10:
                    # Generate context-aware response
                    context_aware_intro = await self._generate_context_acknowledgment(
                        user_message, selected_question, facts, state
                    )

                    if context_aware_intro:
                        return context_aware_intro

            # Apply EQ enhancement
            enhanced_question = await self._apply_eq_enhancement(selected_question, query.student_id)

            return enhanced_question

    # FALLBACK
    return await self._generate_intelligent_question(query, facts, state)
```

**For "game dev" (1 fact, no mode switch, no IvyScore yet):**
- Mode switching: NO
- IvyScore reveal: NO
- Adaptive questions: YES (3-5 questions from TYPE-080)
- Flow: Priority-based question selection

**Priority-Based Question Selection:** (`_select_priority_question()` at line 1341-1471)

```python
async def _select_priority_question(self, adaptive_questions: list, conversation_history: list = None) -> str:
    """Select highest-priority question that hasn't been asked yet"""

    if not adaptive_questions:
        return None

    # Get semantic coverage detector
    from services.semantic_coverage import get_semantic_coverage_detector

    detector = get_semantic_coverage_detector()

    # Analyze semantic coverage
    semantic_coverage = detector.analyze_coverage(
        conversation_history=conversation_history,
        fact_categories=['values', 'activities', 'interests', 'background', 'challenges', 'goals']
    )

    # Log coverage
    logger.info(
        f"[Semantic v3.3.0] Coverage: "
        f"{', '.join(f'{cat}={score:.0%}' for cat, score in semantic_coverage.items())}"
    )

    # Category keywords for filtering
    category_keywords = {
        'values': ['principles', 'values', 'stand for', ...],
        'activities': ['activities', 'extracurricular', ...],
        'interests': ['interests', 'passionate', 'subjects', ...],
        'challenges': ['challenges', 'obstacles', ...],
        'goals': ['goals', 'dream', 'aspirations', ...],
        'background': ['grade', 'school', 'gpa', 'sat', ...]
    }

    # Sort by priority (P0 > P1 > P2)
    sorted_questions = sorted(
        adaptive_questions,
        key=lambda q: (q.priority.value, q.category)
    )

    # Find first question that:
    # 1. Hasn't been asked (question tracker)
    # 2. Topic not semantically covered (>= 50%)
    if self.question_tracker:
        for question_obj in sorted_questions:
            question_text = question_obj.question

            # Check 1: Already asked?
            if self.question_tracker.is_question_asked(question_text):
                logger.info(f"[v3.3.0] SKIP: Already asked")
                continue

            # Check 2: Topic semantically covered?
            question_category = get_question_category(question_text)
            if question_category and semantic_coverage.get(question_category, 0.0) >= 0.5:
                logger.info(f"[v3.3.0] SKIP: Topic '{question_category}' covered")
                continue

            # Question passes both checks - select it!
            logger.info(
                f"[ORCHESTRATE] Selected question - "
                f"Priority: {question_obj.priority.name}, "
                f"Category: {question_obj.category}"
            )

            # Add to tracker
            self.question_tracker.add_question(question_text)
            return question_text

    # If all questions filtered out
    return None
```

**For "game dev" (first interaction after welcome):**
- Semantic coverage: All 0% (conversation just started)
- Question tracker: Empty (no questions asked yet)
- Result: Selects highest priority question (P0)

**Example Selected Question:**
```
"What subjects really light you up in school? I'm curious what draws you in."
```

---

#### 3.7.8 Context-Aware Response Generation

**For "game dev" input:**

**Function:** `_generate_context_acknowledgment()` (called at line 1599)

```python
async def _generate_context_acknowledgment(
    self,
    user_message: str,
    selected_question: str,
    facts: FactSet,
    state: RequestStateManager
) -> str:
    """Generate context-aware response that acknowledges user input"""

    # Use Claude to generate acknowledgment
    system_prompt = f"""You are an expert college admissions coach.

The student just said: "{user_message}"

You have a follow-up question to ask: "{selected_question}"

Generate a brief (1-2 sentences) acknowledgment of what they said, then smoothly transition to your follow-up question.

**Guidelines:**
- Be warm and encouraging
- Show you heard them
- Make it feel like a natural conversation flow
- Keep it concise
- End with your follow-up question

**Example:**
Student: "robotics"
Follow-up: "What drives you to keep pushing forward?"
Response: "Robotics - that's awesome! I love how hands-on and creative it is. What drives you to keep pushing forward in that space?"
"""

    response = self.claude_client.chat(
        system=system_prompt,
        messages=[{
            "role": "user",
            "content": "Generate acknowledgment"
        }],
        max_tokens=200
    )

    return response
```

**For "game dev" message:**

**Claude API Call:**
```
POST https://api.anthropic.com/v1/messages
Body: {
  "model": "claude-sonnet-4-20250514",
  "system": "You are an expert college admissions coach...\nThe student just said: \"game dev\"...",
  "messages": [{"role": "user", "content": "Generate acknowledgment"}],
  "max_tokens": 200
}
```

**Expected Response:**
```
"Game dev - that's such a cool field! There's so much creativity and problem-solving involved. What subjects really light you up in school? I'm curious what draws you in beyond game development."
```

---

#### 3.7.9 HYBRID STEP 5: EQ Enhancement

**Lines:** 1612-1628

```python
# Apply EQ enhancement
self.tracer.add_trace("HYBRID", "Step 5/6: Enhancing question with coaching tone (EQ Service)", {
    "step": 5,
    "component": "EQ Service",
    "file": "backend/services/eq/eq_enhancement_service.py",
    "database": "eq_profile (94 sessions)"
})

enhanced_question = await self._apply_eq_enhancement(selected_question, query.student_id)

self.tracer.add_trace("HYBRID", f"Step 5/6 ✓: Question enhanced with coaching tone", {
    "step": 5,
    "original_length": len(selected_question),
    "enhanced_length": len(enhanced_question),
    "expansion_pct": int((len(enhanced_question) / len(selected_question) - 1) * 100)
})

return enhanced_question
```

**EQ Enhancement Service:** (`_apply_eq_enhancement()` at line 1473-1518)

```python
async def _apply_eq_enhancement(self, question: str, student_id: str) -> str:
    """Apply EQ enhancement to question"""

    if not question:
        return question

    try:
        from services.eq import get_eq_enhancement_service, EQEnhancementRequest, EQContext, AgentType, SessionType, Coach

        # Build EQ context
        eq_context = EQContext(
            agent_type=AgentType.ASSESSMENT,
            session_type=SessionType.INITIAL_ASSESSMENT if len(self.conversation_history) == 0 else SessionType.WEEKLY_CHECKIN,
            coach=Coach.JENNY,
            student_id=student_id,
            session_id=f"{student_id}_assessment",
            phase=self.current_phase,
            layer=self.current_layer,
            facts_collected=self.facts_collected,
            conversation_turn=len(self.conversation_history),
            last_student_message=self.conversation_history[-1] if self.conversation_history else ""
        )

        # Build EQ request
        eq_request = EQEnhancementRequest(
            base_content=question,
            context=eq_context,
            student_message=self.conversation_history[-1] if self.conversation_history else ""
        )

        eq_service = get_eq_enhancement_service()
        eq_response = await eq_service.enhance(eq_request)
        return eq_response.enhanced_content

    except Exception as e:
        logger.warning(f"[EQ] Enhancement failed: {e}, using original question")
        return question
```

**EQ Service Process:**
1. Loads 94 real coaching sessions from `eq_profile` table
2. Uses LLM to analyze coaching patterns
3. Applies warmth, celebration, and specificity cues
4. Returns enhanced question

**For "game dev" response:**

**Original:**
```
"What subjects really light you up in school? I'm curious what draws you in."
```

**After EQ Enhancement:**
```
"I love that you're into game dev! 🎮 What subjects really light you up in school? I'm curious what draws you in beyond the technical side - maybe there's a connection we can explore together."
```

**EQ Metadata:**
- Warmth score: 0.88
- Celebration rate: 0.12
- Specificity score: 0.91
- Confidence: 0.94
- Cues applied: ['warmth', 'celebration', 'specificity']
- Enhancement time: 123ms

---

#### 3.7.10 HYBRID STEP 6: Update Database State

**Lines:** 969-985

```python
self.tracer.add_trace("HYBRID", "Step 6/6: Persisting updated state to PostgreSQL", {
    "step": 6,
    "component": "Database",
    "file": "backend/agents/assessment_agent_v2.py:774-795",
    "table": "conversation_state",
    "phase": self.current_phase,
    "layer": self.current_layer,
    "facts": self.facts_collected
})

await self._update_assessment_state(query.student_id)

self.tracer.add_trace("HYBRID", "Step 6/6 ✓: State persisted successfully", {
    "step": 6,
    "operation": "UPDATE conversation_state",
    "success": True
})

return next_question
```

**Database Update:** (`_update_assessment_state()` at line 1063-1084)

```python
async def _update_assessment_state(self, student_id: str):
    """Update conversation_state after processing message"""

    query = """
        UPDATE conversation_state
        SET
            current_phase = $2,
            current_layer = $3,
            facts_collected = $4,
            message_count = message_count + 1,
            updated_at = NOW()
        WHERE student_id = $1
    """

    await execute_update(
        query,
        student_id,
        self.current_phase,
        self.current_layer,
        self.facts_collected
    )
```

**For "game dev" interaction:**
```sql
UPDATE conversation_state
SET
    current_phase = 1,
    current_layer = 1,
    facts_collected = 1,
    message_count = message_count + 1,
    updated_at = NOW()
WHERE student_id = 'new-huda'
```

---

### 3.8 Response Returned to BaseAgent

**File:** `backend/primitives/base_agent.py`
**Continuing from line 300+**

```python
# STEP 3: Generate response using child agent's implementation
# (Just completed in Section 3.7)
logger.info(f'[RESPONSE] Generating response for query {query.query_id}')
response_text = await self.generate_response(query, state)

# STEP 4: Record assistant message in conversation memory (v3.0)
if self.memory and self.memory.initialized:
    try:
        await self.memory.add_message(
            role='assistant',
            content=response_text,
            metadata={
                'response_id': response_id,
                'query_id': query.query_id,
                'facts_used': facts.get_all_fact_ids()
            }
        )
    except Exception as e:
        logger.warning(f'[MEMORY v3.0] Failed to record assistant message: {e}')

# STEP 5: Create AgentResponse object
elapsed = (datetime.now() - start_time).total_seconds()

return AgentResponse(
    response_id=response_id,
    query_id=query.query_id,
    response_text=response_text,
    intelligence_used=self.UNIVERSAL_INTELLIGENCE_IDS + self.get_domain_intelligence_ids(),
    facts_used=facts.get_all_fact_ids(),
    confidence=1.0,
    metadata={
        'agent_id': self.agent_id,
        'agent_name': self.agent_name,
        'elapsed_seconds': elapsed
    }
)
```

---

### 3.9 AssessmentAgentV2: handle_query() Override - Add Citations

**File:** `backend/agents/assessment_agent_v2.py`
**Lines:** 619-711
**Function:** `handle_query(query: AgentQuery) -> AgentResponse`

```python
async def handle_query(self, query: AgentQuery) -> AgentResponse:
    """Override parent's handle_query to include citations and debug traces"""

    # Initialize tracer
    from intelligence import IntelligenceTracer

    self.tracer = IntelligenceTracer(
        student_id=query.student_id,
        agent_type="assessment",
        db_session=None
    )

    # Log request start
    self.tracer.add_trace("API", f"Processing query: {query.message[:50]}...", {
        "query_id": query.query_id,
        "student_id": query.student_id
    })

    # Call parent implementation first (completed above)
    response = await super().handle_query(query)

    # Log response generation
    self.tracer.add_trace("MESSAGE", f"Generated response: {response.response_text[:50]}...", {
        "response_id": response.response_id,
        "intelligence_used": response.intelligence_used
    })

    # Add citations to metadata
    if response.metadata is None:
        response.metadata = {}

    if 'citations' not in response.metadata:
        try:
            facts_count = self.facts_collected if hasattr(self, 'facts_collected') else 0
            response.metadata['citations'] = self._build_citations(facts_count)

            self.tracer.add_trace("INTEL", "Added citations to response", {
                "facts_count": facts_count,
                "frameworks": len(response.metadata['citations'].get('frameworks_applied', [])),
                "intel_types": len(response.metadata['citations'].get('intel_types', []))
            })
        except Exception as e:
            logger.error(f"[CITATIONS] Failed to add citations: {str(e)}")
            response.metadata['citations'] = {
                'chips_used': [],
                'frameworks_applied': [],
                'eq_profile_applied': False,
                'eq_stats': {},
                'intel_types': [],
                'provenance': []
            }

    # Add debug traces to metadata
    response.metadata['debug_traces'] = self.tracer.get_all_traces()

    # Add smart response suggestions (v3.3.0)
    if hasattr(self, 'current_question_suggestions') and self.current_question_suggestions:
        response.metadata['suggested_responses'] = self.current_question_suggestions
        logger.info(f"[v3.3.0] Added {len(self.current_question_suggestions)} suggested responses")
        self.current_question_suggestions = []

    # Log completion
    self.tracer.add_trace("API", "Request completed successfully", {
        "total_traces": len(self.tracer.traces)
    })

    return response
```

**Citations Built:** (`_build_citations()` at line 456-613)

**Final Response Metadata:**
```python
{
    "agent_id": "assessment",
    "agent_name": "AssessmentAgentV2",
    "elapsed_seconds": 1.234,
    "citations": {
        "chips_used": [],
        "frameworks_applied": [
            {
                "name": "4-Phase Assessment Framework",
                "description": "Structured discovery through 4 phases",
                "current_state": "Phase 1, Layer 1",
                "progress": "1 facts collected across 1 conversation layers",
                "phase_name": "Introduction",
                "phase_goal": "Build rapport and gather basic profile",
                "source_code": "backend/agents/assessment_agent_v2.py",
                "source_line": "74-103"
            },
            {
                "name": "RequestStateManager v2.5.3",
                "description": "Request-scoped state consistency",
                "state_version": "transactional",
                "consistency": "read-your-writes guaranteed"
            },
            {
                "name": "EQ Enhancement Service v2.3.0",
                "description": "Real-time coaching quality enhancement",
                "enhancement_stats": {
                    "warmth": "88%",
                    "celebration": "1.2%",
                    "specificity": "91%",
                    "confidence": "94%"
                },
                "processing_time": "0.1s",
                "examples_used": 5
            }
        ],
        "eq_profile_applied": true,
        "eq_stats": {
            "warmth_score": 0.88,
            "celebration_rate": 0.012,
            "specificity_score": 0.91,
            "confidence": 0.94
        },
        "intel_types": [
            {
                "type": "FACT_EXTRACTION",
                "description": "Extract structured facts from natural conversation",
                "result": "Collected 1 facts total",
                "source_code": "backend/primitives/fact_store.py"
            },
            {
                "type": "PHASE_PROGRESSION",
                "description": "Track conversation through 4-phase framework",
                "result": "Phase 1: Introduction, Layer 1/27",
                "source_code": "backend/agents/assessment_agent_v2.py"
            },
            {
                "type": "TYPE-080",
                "type_id": "TYPE-080",
                "name": "Four-Phase Assessment Flow",
                "description": "Systematic assessment progression",
                "result": "Generated adaptive questions for Phase 1",
                "fidelity": 0.9,
                "sources": 8,
                "framework": "4-Phase Assessment Framework",
                "source_code": "backend/intelligence/types/type_080_assessment_flow.py",
                "database_table": "intelligence_types (type_id='TYPE-080')"
            }
        ],
        "provenance": [
            {
                "type": "EQ_PROFILE",
                "reference": "Jenny's Coaching Style",
                "summary": "Based on 94 real coaching conversations",
                "confidence": 0.92
            },
            {
                "type": "FACT_TAXONOMY",
                "reference": "Universal Types System",
                "summary": "27-layer intelligence framework with 104 fact kinds",
                "confidence": 0.95
            }
        ]
    },
    "debug_traces": [
        {"category": "API", "message": "Processing query: game dev...", "elapsed_ms": 0},
        {"category": "HYBRID", "message": "Step 1/6: Loading conversation state from PostgreSQL", "elapsed_ms": 12},
        {"category": "HYBRID", "message": "Step 1/6 ✓: Loaded phase=1, layer=1, facts=0", "elapsed_ms": 18},
        {"category": "HYBRID", "message": "Step 2/6: Extracting facts from message using Python regex + LLM", "elapsed_ms": 23},
        {"category": "HYBRID", "message": "Step 2/6 ✓: Extracted 1 new facts", "elapsed_ms": 456},
        {"category": "HYBRID", "message": "Step 3/6: Orchestrating all 6 intelligence types", "elapsed_ms": 467},
        {"category": "HYBRID", "message": "Step 3/6 ✓: Orchestrated 2 intelligence types in 235ms", "elapsed_ms": 702},
        {"category": "HYBRID", "message": "Step 4/6: Selecting response using orchestration results", "elapsed_ms": 708},
        {"category": "HYBRID", "message": "Step 4/6 ✓: Question generated (123 chars)", "elapsed_ms": 945},
        {"category": "HYBRID", "message": "Step 5/6: Enhancing question with coaching tone (EQ Service)", "elapsed_ms": 951},
        {"category": "HYBRID", "message": "Step 5/6 ✓: Question enhanced with coaching tone (123ms)", "elapsed_ms": 1074},
        {"category": "HYBRID", "message": "Step 6/6: Persisting updated state to PostgreSQL", "elapsed_ms": 1080},
        {"category": "HYBRID", "message": "Step 6/6 ✓: State persisted successfully", "elapsed_ms": 1095},
        {"category": "MESSAGE", "message": "Generated response: Game dev - that's such a cool field!...", "elapsed_ms": 1101},
        {"category": "INTEL", "message": "Added citations to response", "elapsed_ms": 1115},
        {"category": "API", "message": "Request completed successfully", "elapsed_ms": 1120}
    ],
    "suggested_responses": [
        "Computer Science and Math",
        "Physics and Game Design",
        "I'm interested in programming",
        "I love creative problem-solving"
    ]
}
```

---

### 3.10 API Response Returned to Frontend

**File:** `backend/api/routes/agents.py`
**Lines:** 295-301

```python
return ChatResponse(
    response=response_text,
    agent_type=request.agent_type,
    student_id=request.student_id,
    phase=current_phase,
    metadata=metadata
)
```

**JSON Response:**
```json
{
  "response": "Game dev - that's such a cool field! 🎮 What subjects really light you up in school? I'm curious what draws you in beyond the technical side.",
  "agent_type": "assessment",
  "student_id": "new-huda",
  "phase": "1",
  "metadata": {
    "agent_id": "assessment",
    "agent_name": "AssessmentAgentV2",
    "citations": { ... },
    "debug_traces": [ ... ],
    "suggested_responses": [ ... ]
  }
}
```

---

### 3.11 Frontend Displays Response

**File:** `frontend/app/assessment/page.tsx`
**Lines:** 224-242

```typescript
// Response received from API
const response = await api.agentV2.chat(...);

// Create assistant message
const assistantMessage: ChatMessage = {
  id: `agent-${Date.now()}`,
  role: 'agent',
  content: response.response,
  timestamp: new Date(),
  agentType: 'assessment',
  citations: response.metadata?.citations,
  suggestions: response.metadata?.suggested_responses
};

// Add to messages array
setMessages(prev => [...prev, assistantMessage]);

// Accumulate debug traces
if (response.metadata?.debug_traces) {
  setDebugTraces(prev => [...prev, ...response.metadata.debug_traces]);
}
```

**UI Rendering:**

1. **Chat message displayed:**
   - Avatar: Assessment Agent icon
   - Content: "Game dev - that's such a cool field! 🎮 What subjects really light you up in school?"
   - Timestamp: Just now

2. **Smart response suggestions displayed (v3.3.0):**
   - "Computer Science and Math"
   - "Physics and Game Design"
   - "I'm interested in programming"
   - "I love creative problem-solving"

3. **Citations panel (expandable):**
   - Frameworks Applied: 3
   - Intelligence Types: 3
   - EQ Profile Applied: ✓
   - Provenance: 2 sources

4. **Debug traces (for new-huda only):**
   - Shows all 16 execution steps
   - Color-coded by category
   - Timing information

---

## SECTION 4: OLD/WRONG CODE

### 4.1 Duplicate Files (RULE VIOLATION)

**Found in archives:**
```
./archive/v1.1_pre_perfect_agent_20251110/assessment_agent.py
./archive/backend-archive-20251114_191502/agents/archive_v16/assessment_agent.py
./archive/backend-archive-20251114_191502/agents/backups/assessment_agent_v1_backup_20251111_061557.py
./archive/backend-archive-20251114_191502/agents/backups/assessment_agent_v2_20251111_061557.py
./archive/backend-archive-20251114_191502/agents/backups/assessment_agent_v2_fixed_20251111_061557.py
```

**Status:** ✅ ARCHIVED (not in active codebase)

---

### 4.2 Unused Functions

**File:** `backend/agents/assessment_agent_v2.py`

**Potentially unused:**

1. **`_generate_next_question()` (line 1994-1999)**
   - Old fallback function
   - Replaced by `_generate_intelligent_question()`
   - Should be removed or marked deprecated

2. **`export_data()` (not found)**
   - Referenced in agents.py line 452
   - Missing implementation
   - Should be added or reference removed

---

### 4.3 Dead Code Paths

**File:** `backend/api/routes/agents.py`

**Line 43-88: `reset_test_account()`**
- Uses old database queries
- Not consistent with auth.py reset logic
- Should use same `state_transaction` approach

**Recommendation:** Unify reset logic in one place

---

### 4.4 Wrong Imports

**File:** `backend/agents/assessment_agent_v2.py`

**Line 40: Duplicate TYPE-080 import**
```python
from intelligence.types import TYPE080_FourPhaseAssessmentFlow
```

This class is then instantiated at line 1676, but the orchestrator also uses it.

**Recommendation:** Use orchestrator exclusively, remove direct instantiation

---

### 4.5 Legacy Functions That Shouldn't Be Called

**File:** `backend/agents/assessment_agent_v2.py`

**`_generate_next_question()` (line 1994)**
- Old v1.6 logic
- Should never be called in v2.5+
- Kept only as fallback
- **Action:** Mark as deprecated

---

## SECTION 5: INTELLIGENCE TYPE ARCHITECTURE

### 5.1 Intelligence Type Loading

**File:** `backend/primitives/intelligence_registry.py`

**Singleton Pattern:**
```python
_intelligence_registry = None

def get_intelligence_registry():
    """Get or create singleton IntelligenceRegistry instance"""
    global _intelligence_registry
    if _intelligence_registry is None:
        _intelligence_registry = IntelligenceRegistry()
    return _intelligence_registry
```

**IntelligenceRegistry Class:**
```python
class IntelligenceRegistry:
    """Database-backed registry of intelligence types"""

    def __init__(self):
        self._cache = {}
        self.logger = logging.getLogger('ivylevel.intelligence_registry')

    async def get(self, type_id: str) -> IntelligenceTypeMetadata:
        """Load intelligence type metadata from database"""

        # Check cache
        if type_id in self._cache:
            return self._cache[type_id]

        # Query database
        query = """
            SELECT
                type_id,
                name,
                description,
                category,
                coaching_fidelity_score,
                source_data,
                components,
                version,
                extraction_method,
                confidence_threshold,
                usage_count,
                effectiveness_score,
                active
            FROM intelligence_types
            WHERE type_id = $1 AND active = TRUE
        """

        row = await execute_one(query, type_id)

        if not row:
            return None

        # Build metadata object
        metadata = IntelligenceTypeMetadata(
            type_id=row['type_id'],
            name=row['name'],
            description=row['description'],
            category=row['category'],
            coaching_fidelity_score=row['coaching_fidelity_score'],
            source_data=row['source_data'],
            components=row['components'],
            version=row['version'],
            extraction_method=row['extraction_method'],
            confidence_threshold=row['confidence_threshold'],
            usage_count=row['usage_count'],
            effectiveness_score=row['effectiveness_score'],
            active=row['active']
        )

        # Cache it
        self._cache[type_id] = metadata

        return metadata
```

---

### 5.2 IntelligenceType Class Structure

**File:** `backend/intelligence/types/base_intelligence_type.py`

**Base Class:**
```python
class BaseIntelligenceType(ABC):
    """Abstract base class for all intelligence types"""

    def __init__(self, intelligence_data: IntelligenceTypeMetadata):
        """Initialize with database metadata"""
        self.metadata = intelligence_data
        self.type_id = intelligence_data.type_id
        self.name = intelligence_data.name
        self.fidelity = intelligence_data.coaching_fidelity_score
        self.logger = logging.getLogger(f'ivylevel.intelligence.{self.type_id}')

    @abstractmethod
    async def execute(self, input: IntelligenceInput) -> IntelligenceOutput:
        """Execute intelligence type logic"""
        pass

    @abstractmethod
    def validate_input(self, input: IntelligenceInput) -> bool:
        """Validate input before execution"""
        pass
```

---

### 5.3 Required Methods

**Every intelligence type MUST have:**

1. **`__init__(self, intelligence_data: IntelligenceTypeMetadata)`**
   - Receives database metadata
   - Stores metadata for citations

2. **`async def execute(self, input: IntelligenceInput) -> IntelligenceOutput`**
   - Main execution method
   - Returns standardized output

3. **`def validate_input(self, input: IntelligenceInput) -> bool`**
   - Checks if input is sufficient
   - Returns True/False

---

### 5.4 Why `process()` Method is Missing

**The `process()` method was replaced by `execute()`**

**Reason:** Standardization for v2.0 architecture

**Old way (v1.6):**
```python
result = intelligence_type.process(student_data)
```

**New way (v2.5):**
```python
output = await intelligence_type.execute(intelligence_input)
```

**Key difference:**
- `process()` - Synchronous, custom input/output
- `execute()` - Asynchronous, standardized input/output

---

### 5.5 Active Intelligence Types

**From database `intelligence_types` table:**

**Assessment-Specific (6):**
1. TYPE-080: Four-Phase Assessment Flow (90% fidelity)
2. TYPE-081: IvyScore Calculation (92% fidelity)
3. TYPE-082: Gap Analysis Matrix (88% fidelity)
4. TYPE-083: Potential Indicator Extraction (87% fidelity)
5. TYPE-084: Mode Switching Engine (86% fidelity)
6. TYPE-085: Rubric Scoring Engine (85% fidelity)

**Universal (7):**
- TYPE-005: 3R Rejection Protocol
- TYPE-010: Permission Field
- TYPE-011: Celebration Science
- TYPE-012: Rejection Alchemy
- TYPE-018: Strategic Pivot Protocol
- TYPE-020: Opportunity Pipeline
- TYPE-021: Parent Navigation Matrix

---

## SUMMARY: COMPLETE DATA FLOW

**Login to First Message:**

```
1. User Login (frontend/app/auth/login/page.tsx)
   ↓
2. POST /auth/login (backend/api/routes/auth.py:251)
   ↓
3. Auto-Reset Test Account (backend/api/routes/auth.py:292-380)
   - Clear 10 database tables
   - Reset conversation_state
   - Use state_transaction for guarantee
   ↓
4. Return JWT Tokens (backend/api/routes/auth.py:396-413)
   ↓
5. Frontend Stores Tokens (frontend/lib/auth/AuthContext.tsx:223)
   ↓
6. Redirect to /assessment (frontend/app/assessment/page.tsx:32)
   ↓
7. Load Agent Metadata (frontend/app/assessment/page.tsx:132)
   ↓
8. Fetch Welcome Message (frontend/app/assessment/page.tsx:145)
   - POST /api/agents/v2/chat with empty message
   ↓
9. User Types "game dev" (frontend/app/assessment/page.tsx:190)
   ↓
10. POST /api/agents/v2/chat (backend/api/routes/agents.py:220)
    ↓
11. Get Agent from Cache (backend/api/routes/agents.py:238)
    ↓
12. agent.handle_query() (backend/primitives/base_agent.py:177)
    ↓
13. Create RequestStateManager (backend/primitives/base_agent.py:232)
    ↓
14. Load Conversation Context (backend/primitives/base_agent.py:239)
    ↓
15. agent.generate_response() (backend/agents/assessment_agent_v2.py:741)
    ↓
16. HYBRID STEP 1: Load Database State (line 760)
    - Query conversation_state table
    - Load phase, layer, facts_collected
    ↓
17. HYBRID STEP 2: Fact Extraction (line 831)
    - Regex extraction (no match for "game dev")
    - LLM extraction via Claude API
    - Extract: interests_career_interest = "Game Development"
    - Store to vital_facts table
    ↓
18. HYBRID STEP 3: Multi-Intelligence Orchestration (line 869)
    - Execute TYPE-080 (adaptive questions)
    - Execute TYPE-082 (gap analysis)
    - Generate 3-5 prioritized questions
    ↓
19. HYBRID STEP 4: Response Selection (line 926)
    - Priority-based question selection
    - Semantic coverage filtering
    - Context-aware response generation
    ↓
20. HYBRID STEP 5: EQ Enhancement (line 1612)
    - Load 94 coaching sessions
    - Apply warmth, celebration, specificity
    - Return enhanced question
    ↓
21. HYBRID STEP 6: Update Database (line 969)
    - UPDATE conversation_state
    - Persist phase, layer, facts
    ↓
22. Build Citations (backend/agents/assessment_agent_v2.py:669)
    - Frameworks applied
    - Intelligence types used
    - EQ stats
    - Provenance
    ↓
23. Add Debug Traces (backend/agents/assessment_agent_v2.py:695)
    - All 16 execution steps
    - Timing information
    ↓
24. Return AgentResponse (backend/primitives/base_agent.py:return)
    ↓
25. Return ChatResponse (backend/api/routes/agents.py:295)
    ↓
26. Frontend Receives Response (frontend/app/assessment/page.tsx:212)
    ↓
27. Display Message + Citations + Suggestions (frontend/app/assessment/page.tsx:224)
```

**Total Time:** ~1.2 seconds
**Database Queries:** 8
**Claude API Calls:** 3 (fact extraction, question generation, EQ enhancement)
**Facts Extracted:** 1
**Intelligence Types Executed:** 2 (TYPE-080, TYPE-082)

---

## END OF DOCUMENT

**Document Created:** 2025-11-17
**Last Updated:** 2025-11-17
**Version:** 1.0
**Author:** Claude Code Agent
**Platform Version:** IvyLevel v2.5.3
