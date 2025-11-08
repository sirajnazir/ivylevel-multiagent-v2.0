# IvyLevel v1.0 - Development Rules for Claude Code
**MANDATORY RULES - NO EXCEPTIONS**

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
