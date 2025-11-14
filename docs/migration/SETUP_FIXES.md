# Setup Fixes: .zshrc & Claude Code Auth

**Date:** 2025-11-12  
**Purpose:** Fix environment setup issues

---

## Issue 1: .zshrc Syntax Error

### Error Message
```
/Users/snazir/.zshrc:22: no such file or directory: /dev/nullexport
```

### Root Cause
Line 22 in `.zshrc` has malformed syntax. Likely missing newline between redirect and export.

### Fix

**Step 1: Open .zshrc**
```bash
code ~/.zshrc
# OR
nano ~/.zshrc
```

**Step 2: Find Line 22**
Look for something like:
```bash
# ❌ WRONG
some_command > /dev/nullexport SOME_VAR=value

# ✅ CORRECT
some_command > /dev/null
export SOME_VAR=value
```

**Step 3: Fix the syntax**
Add newline between redirect and export, or separate commands with `;`

**Step 4: Reload**
```bash
source ~/.zshrc
```

**Step 5: Verify**
```bash
# Should see no errors
echo $?  # Should return 0
```

---

## Issue 2: Claude Code Auth Conflict

### Error Message
```
⚠Auth conflict: Both a token (claude.ai) and an API key (ANTHROPIC_API_KEY) are set.
```

### What's Happening
Claude Code can use EITHER:
- **Option A:** claude.ai token (web login)
- **Option B:** ANTHROPIC_API_KEY (direct API)

You have BOTH configured, causing conflict.

### Decision: Which to Use?

#### Option A: Use claude.ai Token (RECOMMENDED)
**Pros:**
- No API key management
- Usage tracking via claude.ai
- Easier setup

**Cons:**
- Requires web login
- Tied to personal account

**Setup:**
```bash
# 1. Unset API key from environment
nano ~/.zshrc
# Remove or comment out: export ANTHROPIC_API_KEY=...

# 2. Reload shell
source ~/.zshrc

# 3. Verify API key removed
echo $ANTHROPIC_API_KEY  # Should be empty

# 4. Login to claude.ai
claude /logout
claude  # Will prompt to login

# 5. Follow web login flow
```

#### Option B: Use ANTHROPIC_API_KEY (For Direct Billing)
**Pros:**
- Direct API billing
- Team/organization key
- More control

**Cons:**
- Manual key management
- Need to track API usage separately

**Setup:**
```bash
# 1. Logout from claude.ai
claude /logout

# 2. When prompted "Use API key?", say YES

# 3. Verify API key is set
echo $ANTHROPIC_API_KEY
# Should show: sk-ant-api03-...

# 4. Test Claude Code
claude
# Should connect without warnings
```

---

## Issue 3: Large CLAUDE.md Warning

### Error Message
```
⚠Large CLAUDE.md will impact performance (66.9k chars > 40.0k)
```

### Fix

**Step 1: Backup current CLAUDE.md**
```bash
cd /Users/snazir/new-ivylevel-multiagent-platform-v1.0
cp CLAUDE.md CLAUDE.md.backup
```

**Step 2: Replace with optimized version**
```bash
# Copy optimized CLAUDE.md from outputs
cp /path/to/CLAUDE_OPTIMIZED.md CLAUDE.md
```

**Step 3: Verify size**
```bash
wc -c CLAUDE.md
# Should be < 40,000 characters
```

**Step 4: Move detailed docs to external files**
```bash
# Create detailed guides in docs/
mkdir -p docs/guides

# Move verbose content to:
# - docs/guides/CLAUDE_CLIENT_GUIDE.md
# - docs/guides/ENVIRONMENT_SETUP_GUIDE.md
# - docs/guides/FRONTEND_RULES_DETAILED.md
```

---

## Recommended Setup (Best Practice)

### For IvyLevel Development

**1. Use claude.ai token for Claude Code**
```bash
# Remove API key from environment
nano ~/.zshrc
# Comment out: # export ANTHROPIC_API_KEY=...

source ~/.zshrc
claude /logout
claude  # Login via web
```

**2. Keep API key ONLY in backend/.env**
```bash
# backend/.env
ANTHROPIC_API_KEY=sk-ant-api03-your-key-here
```

**3. Backend uses env_config.py**
```python
# backend/core/env_config.py loads from backend/.env
from core.env_config import ANTHROPIC_API_KEY
```

**Why this works:**
- Claude Code uses claude.ai token (no env var needed)
- Backend uses API key from `backend/.env`
- No conflict, both work independently

---

## Verification Steps

**After fixes, verify everything works:**

### 1. Check .zshrc
```bash
source ~/.zshrc
echo $?  # Should be 0 (no errors)
```

### 2. Check Claude Code auth
```bash
claude
# Should start without warnings
# Check for: ✓ Connected to claude.ai OR ✓ Using ANTHROPIC_API_KEY
```

### 3. Check CLAUDE.md size
```bash
wc -c CLAUDE.md
# Should be < 40,000
```

### 4. Check backend can access API key
```bash
cd backend
source venv/bin/activate
python3 -c "from core.env_config import ANTHROPIC_API_KEY; print('✓ API key loaded')"
```

### 5. Test full stack
```bash
./scripts/start-dev.sh
curl http://localhost:8000/health
curl http://localhost:3000
```

---

## Complete Fix Script

**Run this to fix everything:**

```bash
#!/bin/bash
# fix-setup-issues.sh

echo "🔧 Fixing IvyLevel setup issues..."

# 1. Fix .zshrc (manual step)
echo "
Step 1: Fix .zshrc
- Open: code ~/.zshrc
- Find line 22
- Separate commands with newline
- Save and reload: source ~/.zshrc
"
read -p "Press Enter after fixing .zshrc..."

# 2. Remove API key from environment
echo "
Step 2: Removing ANTHROPIC_API_KEY from .zshrc..."
if grep -q "ANTHROPIC_API_KEY" ~/.zshrc; then
    # Comment out the line
    sed -i.bak 's/^export ANTHROPIC_API_KEY=/#export ANTHROPIC_API_KEY=/' ~/.zshrc
    echo "✓ Commented out ANTHROPIC_API_KEY in .zshrc"
else
    echo "✓ No ANTHROPIC_API_KEY in .zshrc"
fi

# 3. Reload shell
source ~/.zshrc
echo "✓ Reloaded .zshrc"

# 4. Replace CLAUDE.md
echo "
Step 3: Replacing CLAUDE.md with optimized version..."
if [ -f "CLAUDE.md" ]; then
    cp CLAUDE.md CLAUDE.md.backup
    echo "✓ Backed up CLAUDE.md"
fi

# Copy optimized version
# (You'll need to copy CLAUDE_OPTIMIZED.md manually)
echo "
⚠️ Manual step: Replace CLAUDE.md with CLAUDE_OPTIMIZED.md
cp /path/to/CLAUDE_OPTIMIZED.md CLAUDE.md
"

# 5. Verify backend API key
echo "
Step 4: Verifying backend API key..."
if [ -f "backend/.env" ]; then
    if grep -q "ANTHROPIC_API_KEY" backend/.env; then
        echo "✓ API key found in backend/.env"
    else
        echo "❌ API key missing from backend/.env"
        echo "Add: ANTHROPIC_API_KEY=sk-ant-api03-..."
    fi
else
    echo "❌ backend/.env not found"
    echo "Create: cp backend/.env.example backend/.env"
fi

# 6. Logout Claude Code
echo "
Step 5: Resetting Claude Code auth..."
claude /logout 2>/dev/null

echo "
Step 6: Login to Claude Code
Run: claude
Then: Login via claude.ai
"

echo "
🎉 Setup fixes complete!

Next steps:
1. claude (login via web)
2. ./scripts/start-dev.sh
3. Open http://localhost:3000
"
```

**Usage:**
```bash
chmod +x fix-setup-issues.sh
./fix-setup-issues.sh
```

---

## Summary: What You Need to Do

### Quick Fix (5 minutes)

1. **Fix .zshrc line 22:**
   ```bash
   code ~/.zshrc
   # Find line 22, add newline between redirect and export
   source ~/.zshrc
   ```

2. **Remove API key from environment:**
   ```bash
   nano ~/.zshrc
   # Comment out: # export ANTHROPIC_API_KEY=...
   source ~/.zshrc
   ```

3. **Replace CLAUDE.md:**
   ```bash
   cp CLAUDE.md CLAUDE.md.backup
   cp /path/to/CLAUDE_OPTIMIZED.md CLAUDE.md
   ```

4. **Reset Claude Code auth:**
   ```bash
   claude /logout
   claude  # Login via web
   ```

5. **Verify everything:**
   ```bash
   ./scripts/start-dev.sh
   ```

**Done!** ✅

---

## Need Help?

**If issues persist:**

1. Check logs:
   ```bash
   tail -f logs/backend/uvicorn.log
   tail -f logs/frontend/nextjs.log
   ```

2. Verify ports free:
   ```bash
   lsof -i :3000
   lsof -i :8000
   ```

3. Test backend API key:
   ```bash
   cd backend
   python3 -c "from core.env_config import ANTHROPIC_API_KEY; print(ANTHROPIC_API_KEY[:20])"
   ```

4. Check Claude Code config:
   ```bash
   cat ~/.config/claude/config.json
   ```

**END OF SETUP FIXES**