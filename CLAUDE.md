# IvyLevel Development Rules for Claude Code
**Version:** 2.0 | **Last Updated:** 2025-11-12 | **MANDATORY - NO EXCEPTIONS**

---

## 🚨 RULE 0.0: SUPREME LAW - Self-Enforcement

**Before EVERY action, run this checklist:**

```
□ Creating duplicate files? (Rule 1) → STOP, use existing
□ Following file structure? (Rule 2) → STOP, use correct location
□ Tested before commit? (Rule 3) → STOP, test first
□ Multiple .env files? (Rule 4) → STOP, only ONE allowed
□ Updated specs? (Rule 0.1) → STOP, update now
□ Auto-fixing without report? (Rule 0) → STOP, create report
□ Using ClaudeClient? (Rule 0.6) → STOP, never direct API
□ Hardcoding frontend? (Frontend Rule 4) → STOP, fetch from API
```

**Post-Action Verification:**
```bash
# Check violations
find . -name "*_v2*" -o -name "*_backup*" | grep -v "backups/"
find . -name ".env*" | grep -v "backend/.env" | grep -v "frontend/.env.local"
git diff docs/specifications/IVYLEVEL_V*.md
```

**If violations found:** STOP → Fix → Document → Resume

---

## 📋 CORE RULES

### Rule 0: Bug Reports ONLY - No Auto-Fixing
- ❌ Never apply fixes automatically
- ✅ Always create `docs/bug-reports/BUG_REPORT_XXX.md` first
- ✅ Wait for explicit approval
- **Exception:** Syntax errors and build failures

### Rule 0.1: Incremental Specification Updates
**After EVERY code change:**
1. Update `docs/specifications/IVYLEVEL_V{current}_SPECIFICATION.md`
2. Update `IMPLEMENTATION_TRACKER.md`
3. Create session summary if major milestone

**Update for:** Features, fixes, refactoring, infrastructure, logging, DB changes, API changes

### Rule 0.5: Environment Variables - Single Source
**Backend:** `backend/.env` ONLY
**Frontend:** `frontend/.env.local` ONLY
**Config:** `backend/core/env_config.py` (single source of truth)

```python
# ✅ CORRECT
from core.env_config import ANTHROPIC_API_KEY

# ❌ WRONG
import os
from dotenv import load_dotenv
load_dotenv()
api_key = os.getenv("ANTHROPIC_API_KEY")
```

### Rule 0.6: Anthropic API - ClaudeClient Only
```python
# ✅ CORRECT
from utils.claude_client import get_claude_client
claude_client = get_claude_client()
response = claude_client.chat(
    system="You are helpful",
    messages=[{"role": "user", "content": "Hello"}]
)

# ❌ WRONG - Direct API calls
from anthropic import Anthropic
client = Anthropic(api_key=API_KEY)
```

**Critical:** System prompts are **top-level parameter**, NOT in messages array

### Rule 0.7: Frontend Lazy Loading
```typescript
// ✅ CORRECT - Empty initial state, fetch from backend
const [messages, setMessages] = useState<ChatMessage[]>([]);
useEffect(() => {
  fetchWelcomeMessage();
}, []);

// ❌ WRONG - Hardcoded messages
const [messages, setMessages] = useState([
  { role: 'assistant', content: "Hi!" }  // Never hardcode
]);
```

### Rule 1: No Duplicate Files
❌ Never: `*_v2.py`, `*_new.py`, `*_old.py`, `*_backup.py`
✅ Always: Edit existing OR create in `/v2/` subdirectory
```bash
find . -name "*_v2*" -o -name "*_new*"  # Should return nothing
```

### Rule 2: Sacred File Structure
**Only create files in:**
- `backend/agents/`, `backend/api/`, `backend/intelligence/`, `backend/models/`, `backend/services/`, `backend/tests/`
- `frontend/app/`, `frontend/components/`, `frontend/lib/`
- `data/`, `database/`, `docs/`

**Never:** `backend2/`, `old_backend/`, `test_versions/`

### Rule 3: Test Before Commit
```bash
pytest backend/tests -v
npm run type-check  # Frontend
git add . && git commit -m "feat: description"
```

### Rule 4: One .env File
- Backend: `backend/.env` ONLY
- Frontend: `frontend/.env.local` ONLY
- Never: `.env.dev`, `.env.production`, `.env` in root

### Rule 5: Track Everything
`IMPLEMENTATION_TRACKER.md` auto-updates after each commit

### Rule 6: Incremental Development
1. Write method (20-50 lines)
2. Write test
3. Test passes
4. Commit
5. Repeat

### Rule 7: No Bespoke Fixes
Fix root cause, not symptoms. Never hide errors with try/catch.

---

## 🎨 FRONTEND RULES

### Frontend Rule 1: Port Configuration - NEVER CHANGE
```
Frontend: http://localhost:3000  # FIXED
Backend:  http://localhost:8000  # FIXED
```

### Frontend Rule 2: Real Testing Only
✅ Test at `http://localhost:3000`
❌ Never create bespoke test UIs or HTML files

### Frontend Rule 3: Version Display Mandatory
Every page footer must show: `IvyLevel v{version}`

### Frontend Rule 4: Zero Hardcoding
❌ Never hardcode: Student names, agent responses, IvyScores, recommendations
✅ Always fetch from backend APIs

### Frontend Rule 5: Intelligence-Driven
Every feature maps to intelligence types (TYPE-001 through TYPE-045)

---

## 🗂️ DOCUMENTATION RULES

### Clean Root - Only 4 Files Allowed
```
/
├── CLAUDE.md                    # This file
├── README.md                    # Project overview
├── START_HERE.md                # Session orientation
├── IMPLEMENTATION_TRACKER.md    # Current work
└── docs/                        # Everything else
    ├── specifications/
    ├── implementation-complete/
    ├── bug-reports/
    ├── validation-reports/
    ├── guides/
    └── architecture/
```

**Cleanup:**
```bash
find . -maxdepth 1 -name "BUG_REPORT_*.md" -exec mv {} docs/bug-reports/ \;
find . -maxdepth 1 -name "*_COMPLETE.md" -exec mv {} docs/validation-reports/ \;
find . -maxdepth 1 -name "*_GUIDE.md" -exec mv {} docs/guides/ \;
```

---

## 🔧 ASSESSMENT AGENT RULES (v1.2)

### Never Modify Without Approval
- `conversation_state` table schema
- `question_history` table schema
- `PhaseManager` class logic
- QuestionTracker similarity threshold (70%)
- 27-layer phase progression gates

### State Persistence Requirements
Every interaction MUST:
1. Load state from database
2. Update conversation history
3. Save state after interaction
4. Track all questions (normalized)
5. Record debug traces (10 categories)

### Conversation History - Full Context Required
```python
# ✅ CORRECT
messages = [
    {"role": "system", "content": system_prompt},
    *self.conversation_history,  # ALL previous messages
    {"role": "user", "content": user_message}
]

# ❌ WRONG - Missing history
messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": user_message}
]
```

### Phase Gates - No Jumping
| Phase | Layers | Facts | Transition |
|-------|--------|-------|------------|
| 1→2   | 1-7→8  | 25+   | Complete layers 1-7 |
| 2→3   | 8-15→16| 50+   | Complete layers 8-15 |
| 3→4   | 16-21→22| 85+  | Complete layers 16-21 |

### Loop Prevention - Always Check
```python
# ✅ CORRECT
if not self.question_tracker.is_question_asked(question):
    self.question_tracker.add_question(question)
    return question
```

### Debug Tracing - 10 Categories
`STATE`, `INTEL`, `PHASE`, `DB`, `LLM`, `QUESTION`, `FACT`, `WELCOME`, `MESSAGE`, `API`

---

## 🚀 MIGRATION TO v2.0 (VXPro v1.0)

**See detailed migration docs:**
- `MASTER_EXECUTION_GUIDE.md` - Complete workflow
- `ENHANCED_MASTER_PROMPT_v2.0_MIGRATION.md` - Full specifications
- `CRITICAL_RULES_File_and_Doc_Management.md` - File/doc rules
- `OFFICIAL_NAMING_CONVENTIONS.md` - v1.6, v2.0, VXPro v1.0

**Quick reference:**
- **v1.6** = Current platform
- **v2.0** = Target platform
- **VXPro v1.0** = Migration specifications

**Migration approach:** Side-by-side (NOT replacement)
- Build v2.0 NEXT TO v1.6
- Feature flags enable toggle
- Zero production risk

---

## ⚡ QUICK COMMANDS

```bash
# Check compliance
find . -name "*_v2*" | grep -v "backups/"
find . -name ".env*" | grep -v "backend/.env"

# Test
pytest backend/tests -v
npm run type-check

# Start dev
./scripts/start-dev.sh

# Stop dev
./scripts/stop-dev.sh

# Validate setup
cd backend && python scripts/validate_backend.py
```

---

## 📊 PRE-COMMIT CHECKLIST

Before EVERY commit:
- [ ] Tests written and passing?
- [ ] No duplicate files?
- [ ] Files in correct location?
- [ ] Specs updated?
- [ ] Using ClaudeClient (not direct API)?
- [ ] No hardcoded frontend data?
- [ ] Commit format: `<type>(<scope>): <subject>`

**Types:** feat, fix, test, refactor, docs

---

## 🆘 COMMON ISSUES

### Backend won't connect
```bash
lsof -i :8000                    # Check if running
cd backend && uvicorn main:app --reload --port 8000
curl http://localhost:8000/health
```

### Database connection refused
```bash
pg_isready                       # Check PostgreSQL
brew services start postgresql@15  # macOS
psql -l | grep ivylevel          # Verify DB exists
```

### Port already in use
```bash
lsof -i :3000                    # Find process
kill -9 <PID>                    # Kill process
./scripts/stop-dev.sh            # Or use script
```

### Student data undefined
```bash
psql ivylevel -c "SELECT * FROM students WHERE email='new-huda@test.ivylevel.com'"
cd backend && python scripts/create_test_student.py
```

---

## 📚 EXTERNAL REFERENCES

**For detailed information, see:**
- Migration workflow → `MASTER_EXECUTION_GUIDE.md`
- File/doc management → `CRITICAL_RULES_File_and_Doc_Management.md`
- Naming conventions → `OFFICIAL_NAMING_CONVENTIONS.md`
- ClaudeClient usage → `backend/utils/claude_client.py` (docstrings)
- Environment config → `backend/core/env_config.py` (docstrings)
- Assessment Agent → `docs/specifications/IVYLEVEL_V1.2_SPECIFICATION.md`

---

**END OF CLAUDE.md - Keep this file under 40k characters**