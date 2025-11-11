# 🚀 START HERE - IvyLevel v1.2

**Welcome!** This file ensures **ZERO context loss** across sessions.

---

## ⚡ QUICK START (30 seconds)

```bash
# 1. Check system health
curl http://localhost:8000/health  # Should return {"status":"healthy"}
psql ivylevel -c "SELECT version();"  # Check database

# 2. See what's next
cat IMPLEMENTATION_TRACKER.md | head -30

# 3. Read the rules
cat CLAUDE.md | grep "^## Rule"

# 4. Start coding!
```

---

## 📍 WHERE WE ARE

**Version:** v1.2.0
**Status:** ✅ Production Ready
**Last Major Work:** Perfect Assessment Agent with State Management
**Date:** 2025-11-10

### What's Working
- ✅ Assessment Agent (617 lines, fully tested)
- ✅ State persistence (PostgreSQL)
- ✅ Loop prevention (no repeated questions)
- ✅ Debug tracing (10 categories)
- ✅ Auto-reset for test account
- ✅ 5 API endpoints
- ✅ Database migration complete

### What's Next
1. **TODAY:** Frontend integration (30 min)
2. **THIS WEEK:** User testing + GamePlan Agent start
3. **THIS MONTH:** Complete GamePlan, Execution, IvyScore

---

## 🎯 TOP 3 PRIORITIES

Read `IMPLEMENTATION_TRACKER.md` for details.

### Priority 1: Frontend Integration (30 min)
Integrate DebugTraceViewer into assessment page.

**Why:** Debug traces are created but not visible in UI.

**Files to edit:**
- `frontend/app/assessment/page.tsx`

### Priority 2: User Testing (2 hours)
Test with new-huda account in browser.

**Why:** Validate system works before building next features.

**What to test:**
- Welcome message
- State persistence
- Loop prevention
- Progressive fact collection

### Priority 3: Start GamePlan Agent (8 hours)
Implement next agent in the flow.

**Why:** Assessment → GamePlan → Execution is core flow.

**What to build:**
- GamePlan Agent class
- API endpoints
- Database migration

---

## 📚 CRITICAL DOCUMENTATION

Read these in order:

1. **This file** (START_HERE.md) - Orientation ← YOU ARE HERE
2. **IMPLEMENTATION_TRACKER.md** - What to do next
3. **CLAUDE.md** - Development rules (MUST follow)
4. **docs/specifications/IVYLEVEL_V1.2_SPECIFICATION.md** - What's built
5. **docs/guides/TESTING_GUIDE.md** - How to test

---

## 🏗️ PROJECT STRUCTURE

```
/
├── backend/
│   ├── agents/assessment_agent.py    # ✅ Perfect Agent (617 lines)
│   ├── api/routers/assessment.py     # ✅ 5 endpoints
│   ├── migrations/001_*.py           # ✅ Database schema
│   └── ...
├── frontend/
│   ├── app/assessment/page.tsx       # Assessment UI
│   ├── components/assessment/
│   │   └── DebugTraceViewer.tsx      # ✅ Created (not integrated)
│   └── ...
├── docs/
│   ├── specifications/               # Master specs
│   ├── implementation-complete/      # What's done
│   ├── bug-reports/                  # Issues found
│   ├── validation-reports/           # Proof it works
│   └── guides/                       # How-to docs
├── CLAUDE.md                          # ⚠️ MUST READ
├── IMPLEMENTATION_TRACKER.md          # 📋 TODO list
└── START_HERE.md                      # 👈 This file
```

---

## 🔍 SYSTEM STATUS

### Database
```bash
# Check tables
psql ivylevel -c "\dt"

# Should see:
# - conversation_state
# - question_history
# - assessment_debug_traces
# - vital_facts
# - users
# - students
```

### Backend
```bash
# Health check
curl http://localhost:8000/health

# Start if not running
cd backend && python3 -m uvicorn api.main:app --reload --port 8000
```

### Frontend
```bash
# Start if not running
cd frontend && npm run dev

# Should be on http://localhost:3000
```

---

## 🧪 TEST ACCOUNT

**Email:** new-huda@ivylevel.com
**Password:** ivylevel123

**⚠️ IMPORTANT:** This account auto-resets on EVERY login!
- All conversation state deleted
- All questions cleared
- All traces removed
- Clean slate for testing

---

## 📖 COMMON TASKS

### Start Development Servers
```bash
# Terminal 1: Backend
cd backend && python3 -m uvicorn api.main:app --reload --port 8000

# Terminal 2: Frontend
cd frontend && npm run dev
```

### Run Tests
```bash
# E2E test
./test_assessment_e2e.sh

# Manual API test
curl -X POST http://localhost:8000/api/assessment/message \
  -H "Content-Type: application/json" \
  -d '{"student_id":"new-huda","message":"Hi"}'
```

### Check Database
```bash
# Conversation state
psql ivylevel -c "SELECT * FROM conversation_state LIMIT 5;"

# Debug traces
psql ivylevel -c "SELECT COUNT(*), trace_category FROM assessment_debug_traces GROUP BY trace_category;"
```

### Git Workflow
```bash
# See recent changes
git log -5 --oneline

# Commit your work
git add .
git commit -m "feat: what you did"
```

---

## ⚠️ CRITICAL RULES

From `CLAUDE.md`:

1. **No duplicate files** - Edit in place, never create _v2, _new, _old
2. **Sacred file structure** - Only create files in approved directories
3. **Test before commit** - All changes must work
4. **One .env file** - No .env.local, .env.dev, etc.
5. **Documentation organization** - Use docs/ subdirectories
6. **Bug reports first** - Never auto-fix, create report first
7. **Keep root clean** - Only 4 .md files in root

---

## 🆘 TROUBLESHOOTING

### "Backend won't start"
```bash
# Check port
lsof -i :8000

# Kill if needed
kill -9 $(lsof -t -i:8000)

# Check database
pg_isready
```

### "Frontend won't start"
```bash
# Clear Next.js cache
rm -rf frontend/.next

# Reinstall
cd frontend && npm install
```

### "Database connection failed"
```bash
# Start PostgreSQL
brew services start postgresql@15  # macOS
sudo systemctl start postgresql    # Linux

# Check connection
psql ivylevel -c "SELECT 1;"
```

### "State not persisting"
```bash
# Check conversation_state table
psql ivylevel -c "SELECT * FROM conversation_state WHERE student_id='new-huda';"

# Should see updated_at changing after each message
```

---

## 🎓 FOR AI AGENTS

If you're an AI agent starting a new session:

1. ✅ Read this file (START_HERE.md)
2. ✅ Read IMPLEMENTATION_TRACKER.md
3. ✅ Read CLAUDE.md (development rules)
4. ✅ Check system health (database, servers)
5. ✅ Pick highest priority task
6. ✅ Follow CLAUDE.md rules strictly
7. ✅ Update IMPLEMENTATION_TRACKER.md when done
8. ✅ Git commit with clear message

**You have FULL context.** No questions needed. Start coding!

---

## 📊 PROGRESS

**Overall:** 14% complete (1/7 agents)

| Component | Status |
|-----------|--------|
| Assessment Agent | ✅ 100% |
| GamePlan Agent | 🔴 0% |
| Execution Agent | 🔴 0% |
| Awards Agent | 🔴 0% |
| Programs Agent | 🔴 0% |
| Scholarships Agent | 🔴 0% |
| Extracurriculars Agent | 🔴 0% |

**Next Milestone:** v1.3.0 (GamePlan Agent) - ETA: 1 week

---

## 🚀 LET'S BUILD!

**Everything you need is documented.**

Pick a task from `IMPLEMENTATION_TRACKER.md` and start coding!

Good luck! 🎉
