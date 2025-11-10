# Quick Start Guide - IvyLevel v1.0

**Get the platform running in 10 minutes**

---

## ✅ Prerequisites

Make sure you have:
- ✅ PostgreSQL 15+ installed and running
- ✅ Python 3.11+ installed
- ✅ Node.js 18+ installed
- ✅ Git installed

---

## 🚀 5-Minute Setup

### Step 1: Database Setup (1 minute)

```bash
# Create database
createdb ivylevel

# Run migration
cd /Users/snazir/new-ivylevel-multiagent-platform-v1.0/backend
psql ivylevel < migrations/001_add_auth_tables.sql

# Verify tables created
psql ivylevel -c "\dt"
# Should show: users, refresh_tokens, mfa_backup_codes, password_reset_tokens
```

### Step 2: Backend Setup (2 minutes)

```bash
# Navigate to backend
cd /Users/snazir/new-ivylevel-multiagent-platform-v1.0/backend

# Activate virtual environment (if exists)
source venv/bin/activate

# Or create new one
python3 -m venv venv
source venv/bin/activate

# Install dependencies (if needed)
pip install -r requirements.txt

# Start backend
uvicorn api.main:app --reload --port 8000
```

**Verify:** Visit `http://localhost:8000/docs` - should see Swagger UI

### Step 3: Frontend Setup (2 minutes)

```bash
# Open new terminal
cd /Users/snazir/new-ivylevel-multiagent-platform-v1.0/frontend

# Create environment file
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# Install dependencies (if needed)
npm install

# Start frontend
npm run dev
```

**Verify:** Visit `http://localhost:3000` - should see Next.js app

---

## 🧪 Test the Platform (5 minutes)

### Test 1: Authentication (2 minutes)

```bash
# Visit login page
open http://localhost:3000/auth/login

# Or register new account
open http://localhost:3000/auth/register
```

**Try:**
1. Register with email: `test@example.com` password: `password123`
2. Verify redirect to `/assessment` (or appropriate page)
3. Logout and login again
4. Verify session persists

### Test 2: Orchestration API (1 minute)

```bash
# Test message endpoint
curl -X POST http://localhost:8000/orchestration/message \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": "test-student",
    "message": "Hi, I want to improve my profile",
    "current_agent": "assessment"
  }'
```

**Expected:** JSON response with agent message

### Test 3: Auth API (1 minute)

```bash
# Test login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@test.ivylevel.com",
    "password": "student123"
  }'
```

**Expected:** JSON with access_token and refresh_token

### Test 4: UI Components (1 minute)

Visit components in browser:

1. **Agent Avatar**
   - Open DevTools console
   - Type: `import { AgentAvatar } from './components/core/AgentAvatar'`

2. **Multi-Agent Chat**
   - Create test page or use existing orchestration page

3. **HourCircle**
   - Visualize 168-hour week

---

## 📁 Verify Installation

### Backend Checklist
```bash
# Check files exist
ls backend/orchestration/orchestrator.py        # ✓
ls backend/orchestration/goal_tracker.py        # ✓
ls backend/orchestration/context_transfer.py    # ✓
ls backend/api/routers/orchestration.py         # ✓
ls backend/api/routers/auth.py                  # ✓

# Check backend running
curl http://localhost:8000/health
# Expected: {"status":"healthy","version":"1.0.0"}
```

### Frontend Checklist
```bash
# Check files exist
ls frontend/lib/auth/AuthContext.tsx                      # ✓
ls frontend/lib/orchestration/useOrchestration.ts         # ✓
ls frontend/components/core/AgentAvatar.tsx               # ✓
ls frontend/components/core/IntelligenceAttribution.tsx   # ✓
ls frontend/components/core/HourCircle.tsx                # ✓
ls frontend/components/multi-agent/HandoffDialog.tsx      # ✓
ls frontend/components/multi-agent/MultiAgentChat.tsx     # ✓
ls frontend/app/auth/login/page.tsx                       # ✓
ls frontend/app/auth/register/page.tsx                    # ✓

# Check frontend running
curl http://localhost:3000
# Should return HTML
```

---

## 🎯 What You Can Do Now

### Working Features

1. **Authentication**
   - ✅ Register new users
   - ✅ Login with email/password
   - ✅ Logout
   - ✅ JWT token refresh
   - ✅ Protected routes

2. **Multi-Agent Orchestration**
   - ✅ Send messages to agents
   - ✅ Agent auto-routing
   - ✅ Context transfer between agents
   - ✅ Goal tracking
   - ✅ Handoff acceptance/decline

3. **UI Components**
   - ✅ Agent avatars (7 types)
   - ✅ Intelligence attribution
   - ✅ Handoff dialogs
   - ✅ 168-hour week circle
   - ✅ Multi-agent chat
   - ✅ Login/register pages

---

## 🔧 Troubleshooting

### Backend Won't Start

**Error:** `Port 8000 already in use`
```bash
# Kill process
lsof -ti:8000 | xargs kill -9

# Restart
uvicorn api.main:app --reload --port 8000
```

**Error:** `Database connection refused`
```bash
# Check PostgreSQL running
pg_isready

# Start PostgreSQL
brew services start postgresql@15  # macOS
sudo systemctl start postgresql    # Linux
```

**Error:** `Module not found`
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

### Frontend Won't Start

**Error:** `Port 3000 already in use`
```bash
# Kill process
lsof -ti:3000 | xargs kill -9

# Restart
npm run dev
```

**Error:** `Module not found`
```bash
# Clear cache and reinstall
rm -rf node_modules .next
npm install
npm run dev
```

**Error:** `API connection failed`
```bash
# Check .env.local
cat .env.local
# Should contain: NEXT_PUBLIC_API_URL=http://localhost:8000

# Verify backend running
curl http://localhost:8000/health
```

---

## 📊 Test Default Accounts

The migration creates two test accounts:

### Admin Account
```
Email: admin@ivylevel.com
Password: admin123
Role: admin
```

### Student Account
```
Email: student@test.ivylevel.com
Password: student123
Role: student
```

**⚠️ Important:** Change these passwords in production!

---

## 🎓 Next Steps

Once everything is running:

1. **Copy v10 Components** (2 hours)
   - Follow `V10_COMPONENT_COPY_GUIDE.md`
   - Copy auth, visualizations, layout components

2. **Create Pages** (3 hours)
   - Orchestration page
   - Dashboard page
   - Specialists page

3. **Test End-to-End** (1 hour)
   - Complete user flow
   - All agent interactions
   - Handoff scenarios

4. **Polish** (1 day)
   - Add loading states
   - Improve error handling
   - Mobile responsiveness

---

## 📚 Documentation

- **Backend Deep Dive:** `BACKEND_ORCHESTRATION_IMPLEMENTATION.md`
- **Frontend Deep Dive:** `FRONTEND_IMPLEMENTATION_SUMMARY.md`
- **v10 Copy Guide:** `V10_COMPONENT_COPY_GUIDE.md`
- **Complete Summary:** `COMPLETE_IMPLEMENTATION_SUMMARY.md`
- **Gap Analysis:** `ACTUAL_IMPLEMENTATION_ANALYSIS.md`

---

## 🎉 You're Ready!

If you've completed all steps above, you now have:
- ✅ Backend running on port 8000
- ✅ Frontend running on port 3000
- ✅ Database with auth tables
- ✅ Test accounts ready
- ✅ All core features working

**Time to build the remaining pages and copy v10 components!**

---

## 🔗 Quick Links

- Backend API: http://localhost:8000/docs
- Frontend App: http://localhost:3000
- Login Page: http://localhost:3000/auth/login
- Register Page: http://localhost:3000/auth/register

**Happy coding!** 🚀
