# 📚 Student Onboarding Guide - IvyLevel v1.0

**Purpose:** Step-by-step guide to onboard a new student and validate all agents

**Status:** ✅ Both servers running
- Backend: http://localhost:8000
- Frontend: http://localhost:3000

---

## 🎯 Overview

This guide covers:
1. Creating a new student in the database
2. Testing the assessment agent
3. Validating the multi-agent system
4. Checking memory systems
5. Verifying intelligence types

---

## Part 1: Create a New Student

### Step 1.1: Add Student to Database

```sql
-- Connect to database
psql -d ivylevel_v1

-- Create new student
INSERT INTO students (email, first_name, last_name, graduation_year, current_phase)
VALUES ('sarah.chen@student.com', 'Sarah', 'Chen', 2026, 'assessment')
RETURNING id;

-- Expected output: UUID like '123e4567-e89b-12d3-a456-426614174000'
-- SAVE THIS ID - you'll need it!

-- Verify student was created
SELECT * FROM students WHERE email = 'sarah.chen@student.com';

-- Exit psql
\q
```

### Step 1.2: Verify Student in Database

```bash
# Quick verification
psql -d ivylevel_v1 -c "SELECT id, first_name, last_name, email FROM students;"

# Expected output:
#                   id                  | first_name | last_name |           email
# --------------------------------------+------------+-----------+---------------------------
# e86fbc5e-c3f4-4eae-89c7-2b577e99a994 | Huda       | NextGen   | huda.nextgen@ivylevel.com
# 123e4567-e89b-12d3-a456-426614174000 | Sarah      | Chen      | sarah.chen@student.com
```

---

## Part 2: Test Assessment Agent (API)

### Step 2.1: Test Health Endpoint

```bash
curl http://localhost:8000/health | python3 -m json.tool

# Expected:
{
    "status": "healthy",
    "version": "1.0.0"
}
```

### Step 2.2: Test Assessment Message Endpoint

**IMPORTANT:** Replace `YOUR_STUDENT_ID` with the UUID from Step 1.1

```bash
# Test 1: Initial greeting
curl -X POST http://localhost:8000/api/assessment/message \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": "YOUR_STUDENT_ID",
    "message": "Hi, I want to get into Stanford"
  }' | python3 -m json.tool

# Expected response structure:
{
    "response": "Hi Sarah! It's great to meet you...",
    "agent": "assessment",
    "facts_collected": 0
}
```

### Step 2.3: Test Conversation Flow

```bash
# Test 2: Provide GPA info
curl -X POST http://localhost:8000/api/assessment/message \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": "YOUR_STUDENT_ID",
    "message": "My GPA is 3.9 unweighted"
  }' | python3 -m json.tool

# Test 3: Provide test scores
curl -X POST http://localhost:8000/api/assessment/message \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": "YOUR_STUDENT_ID",
    "message": "I got 1520 on SAT"
  }' | python3 -m json.tool

# Test 4: Discuss extracurriculars
curl -X POST http://localhost:8000/api/assessment/message \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": "YOUR_STUDENT_ID",
    "message": "I am president of robotics club and started a coding nonprofit"
  }' | python3 -m json.tool
```

### Step 2.4: Check Assessment Status

```bash
curl http://localhost:8000/api/assessment/status/YOUR_STUDENT_ID | python3 -m json.tool

# Expected:
{
    "student_id": "YOUR_STUDENT_ID",
    "status": "in_progress",
    "facts_collected": 0
}
```

---

## Part 3: Test Frontend Chat UI

### Step 3.1: Access Chat Interface

1. **Open Browser:** http://localhost:3000
2. **You should see:** Landing page with "Start Assessment with Coach Jenny"
3. **Click:** "Start Assessment with Coach Jenny" button

### Step 3.2: Update Student ID in Chat UI

**Current Issue:** The chat page is hardcoded to Huda's ID.

**Quick Fix:**

```typescript
// Edit: frontend/app/chat/page.tsx
// Line 13: Change the studentId

const [studentId] = useState('YOUR_STUDENT_ID') // Replace with your new student UUID
```

**OR use Huda NextGen's existing ID for testing:**
```
e86fbc5e-c3f4-4eae-89c7-2b577e99a994
```

### Step 3.3: Test Chat Conversation

1. **Type:** "Hi, I'm Sarah and I want to apply to Stanford"
2. **Click:** Send
3. **Expect:** AI response within 2-3 seconds from Coach Jenny
4. **Continue conversation:**
   - Share your GPA
   - Share test scores
   - Discuss extracurriculars
   - Ask about college recommendations

### Step 3.4: Verify Chat Functionality

**Check these features:**
- ✅ Messages appear in correct order
- ✅ User messages show on right (blue background)
- ✅ Assistant messages show on left (gray background)
- ✅ Loading indicator shows while waiting
- ✅ Input clears after sending
- ✅ Can send message with Enter key
- ✅ Send button disabled while loading

---

## Part 4: Validate Memory Systems

### Step 4.1: Check Hot Memory (Redis)

**Note:** This requires Redis to be running.

```bash
# Check if Redis is running
redis-cli ping

# Expected: PONG

# View stored conversations (if Redis is working)
redis-cli
> KEYS conversation:*
> LRANGE conversation:YOUR_STUDENT_ID 0 -1
> EXIT
```

**If Redis is not running:** Hot memory will fail gracefully but agent will still work.

### Step 4.2: Check Warm Memory (PostgreSQL)

```sql
-- Connect to database
psql -d ivylevel_v1

-- Check for conversations
SELECT
    id,
    student_id,
    agent_name,
    role,
    LEFT(content, 50) as content_preview,
    created_at
FROM conversations
WHERE student_id = 'YOUR_STUDENT_ID'
ORDER BY created_at DESC
LIMIT 10;

-- Check for facts (when fact extraction is implemented)
SELECT * FROM facts WHERE student_id = 'YOUR_STUDENT_ID';

-- Check for goals (when goal tracking is implemented)
SELECT * FROM goals WHERE student_id = 'YOUR_STUDENT_ID';

-- Exit
\q
```

### Step 4.3: Check Student Progress View

```sql
psql -d ivylevel_v1 -c "SELECT * FROM student_progress WHERE id = 'YOUR_STUDENT_ID';"

# Expected output:
#      id      | first_name | last_name | current_phase | total_messages | total_facts | total_goals | completed_goals
# -------------+------------+-----------+---------------+----------------+-------------+-------------+-----------------
# YOUR_ID     | Sarah      | Chen      | assessment    |              4 |           0 |           0 |               0
```

---

## Part 5: Validate Agent Intelligence

### Step 5.1: Test Intelligence Registry

```python
# Python test script
python3 << 'EOF'
import sys
sys.path.insert(0, '/Users/snazir/new-ivylevel-multiagent-platform-v1.0')

from backend.intelligence.registry import intelligence_registry

# List all registered intelligence types
print("Registered Intelligence Types:")
print("-" * 50)
for code, info in intelligence_registry.list_all().items():
    print(f"{code}: {info['name']}")

print("\n")
print(f"Total Intelligence Types: {len(intelligence_registry.types)}")

# Get assessment agent intelligence types
assessment_types = intelligence_registry.get_by_agent('assessment')
print(f"\nAssessment Agent Intelligence Types: {list(assessment_types.keys())}")
EOF
```

**Expected Output:**
```
Registered Intelligence Types:
--------------------------------------------------
TYPE-082: Gap Analysis Engine

Total Intelligence Types: 1

Assessment Agent Intelligence Types: ['TYPE-082']
```

### Step 5.2: Test TYPE-082 Gap Analysis Engine

```python
python3 << 'EOF'
import sys
import asyncio
sys.path.insert(0, '/Users/snazir/new-ivylevel-multiagent-platform-v1.0')

from backend.intelligence.types.gap_analysis import GapAnalysisEngine

async def test_gap_analysis():
    engine = GapAnalysisEngine()

    # Test student profile
    input_data = {
        'student_gpa': 3.9,
        'sat_score': 1520,
        'target_tier': 'ivy',
        'activities': [
            {'name': 'Robotics Club President'},
            {'name': 'Coding Nonprofit Founder'},
            {'name': 'Math Team Captain'}
        ]
    }

    result = await engine.execute(input_data)

    print("Gap Analysis Results:")
    print("-" * 50)
    print(f"Overall Assessment: {result['overall_assessment']}")
    print(f"Number of Gaps: {result['gap_count']}")
    print(f"Priority Order: {result['priority_order']}")
    print("\nDetailed Gaps:")
    for gap in result['gaps']:
        print(f"  - {gap['dimension']}: {gap.get('severity', 'N/A')} severity")
        print(f"    {gap.get('recommendation', 'No recommendation')}")

asyncio.run(test_gap_analysis())
EOF
```

**Expected Output:**
```
Gap Analysis Results:
--------------------------------------------------
Overall Assessment: No significant gaps identified - on track for target tier
Number of Gaps: 0
Priority Order: []

Detailed Gaps:
```

---

## Part 6: End-to-End Validation Checklist

### ✅ Backend Validation

- [ ] Backend server running on port 8000
- [ ] Health endpoint returns healthy
- [ ] Assessment message endpoint responds
- [ ] Responses contain valid JSON
- [ ] Agent name is "assessment"
- [ ] No error logs in backend console

### ✅ Database Validation

- [ ] New student created successfully
- [ ] Student has valid UUID
- [ ] Student appears in students table
- [ ] Student appears in student_progress view
- [ ] Conversations table ready (empty initially)
- [ ] Facts table ready (empty initially)
- [ ] Goals table ready (empty initially)

### ✅ Frontend Validation

- [ ] Frontend server running on port 3000
- [ ] Landing page loads successfully
- [ ] "Start Assessment" button works
- [ ] Chat page loads
- [ ] Can send messages
- [ ] Receives responses from backend
- [ ] Messages display correctly
- [ ] No console errors in browser

### ✅ Memory System Validation

- [ ] Hot Memory (Redis) - Optional for now
- [ ] Warm Memory (PostgreSQL) - Tables created
- [ ] Cold Memory (Pinecone) - Configured (not tested yet)
- [ ] Unified Memory System - Code present

### ✅ Agent System Validation

- [ ] BaseAgent class working
- [ ] Assessment Agent responding
- [ ] Intelligence Registry functional
- [ ] TYPE-082 Gap Analysis working
- [ ] LLM (Claude) API calls succeed

---

## Part 7: Common Issues & Solutions

### Issue 1: Backend Won't Start

```bash
# Check Python version
python --version  # Should be 3.13+

# Check dependencies
cd backend
source venv/bin/activate
pip list | grep fastapi

# Reinstall if needed
pip install -r requirements.txt
```

### Issue 2: Frontend Won't Start

```bash
# Check Node version
node --version  # Should be 18+

# Reinstall dependencies
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Issue 3: Database Connection Error

```bash
# Check PostgreSQL running
pg_isready

# Check database exists
psql -l | grep ivylevel_v1

# Restart PostgreSQL if needed
brew services restart postgresql@14
```

### Issue 4: Claude API Error

```bash
# Check API key is set
grep ANTHROPIC_API_KEY .env

# Test API key
curl https://api.anthropic.com/v1/messages \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d '{"model":"claude-sonnet-4-20250514","max_tokens":10,"messages":[{"role":"user","content":"Hi"}]}'
```

### Issue 5: Redis Not Available

**This is OK for now!** The system will work without Redis. Hot memory will fail gracefully.

To start Redis later:
```bash
# macOS
brew services start redis

# or run directly
redis-server
```

---

## Part 8: Next Steps After Validation

### Immediate Tasks

1. **Implement Fact Extraction**
   - Add fact extraction logic to Assessment Agent
   - Parse student responses for facts
   - Store facts in warm memory (PostgreSQL)
   - Target: Extract 105 facts during assessment

2. **Add More Intelligence Types**
   - Implement TYPE-080 (Four Phase Assessment Flow)
   - Implement TYPE-081 (Ivy Score Calculation)
   - Implement TYPE-083 through TYPE-086

3. **Enhance Assessment Agent**
   - Add question generation logic
   - Implement conversation state management
   - Add progress tracking
   - Build handover validation for GamePlan agent

### Medium-Term Tasks

4. **Build GamePlan Agent**
   - Translate 6 intelligence types
   - Implement strategic roadmap creation
   - Add goal setting functionality

5. **Build Execution Agent**
   - Translate 15 intelligence types
   - Implement weekly task management
   - Add progress monitoring

6. **Complete Multi-Agent System**
   - Build remaining 4 agents (Awards, ECs, Programs, Scholarships)
   - Implement agent-to-agent handoffs
   - Add agent orchestration layer

---

## 📊 Success Metrics

**After completing this guide, you should have:**

✅ **1 New Student** created in database
✅ **4+ Messages** exchanged via API
✅ **1 Chat Session** completed in UI
✅ **0 Errors** in backend logs
✅ **0 Errors** in frontend console
✅ **1 Intelligence Type** validated (TYPE-082)
✅ **1 Agent** fully functional (Assessment)

---

## 🎓 Student Profiles for Testing

### Profile 1: Sarah Chen (High Achiever)
```
GPA: 3.9 UW / 4.3 W
SAT: 1520
Target: Stanford, MIT, UC Berkeley
Activities: Robotics President, Coding Nonprofit Founder
Strengths: STEM, Leadership
Gaps: Limited humanities awards
```

### Profile 2: Marcus Johnson (Athlete-Scholar)
```
GPA: 3.7 UW / 4.1 W
SAT: 1380
Target: Duke, UNC, UVA
Activities: Varsity Basketball Captain, Peer Tutor
Strengths: Athletics, Community Service
Gaps: Test scores, academic rigor
```

### Profile 3: Priya Patel (Well-Rounded)
```
GPA: 3.95 UW / 4.5 W
SAT: 1490
Target: Yale, Columbia, Northwestern
Activities: Debate Team, Student Government, Research Intern
Strengths: Balanced profile, strong academics
Gaps: Need signature achievement
```

---

**Ready to onboard students and validate the platform!** 🚀

Follow each step in order and check off the validation items as you go.
