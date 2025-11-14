#!/bin/bash
# Automatic CLAUDE.md Compliance Checker
# Run before ending any development session

cd "$(dirname "$0")/.."

echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║     CLAUDE.MD COMPLIANCE CHECK - Rule 0.0 Enforcement         ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

VIOLATIONS=0

# =============================================================================
# 1. CHECK FOR DUPLICATE FILES (Rule 1)
# =============================================================================
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "1. Checking for duplicate files (Rule 1)..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

duplicates=$(find . -type f \( \
    -name "*_v2*" -o \
    -name "*_v3*" -o \
    -name "*_new*" -o \
    -name "*_old*" -o \
    -name "*_fixed*" -o \
    -name "*_temp*" -o \
    -name "*_copy*" \
\) | grep -v "/backups/" | grep -v "/archive/" | grep -v "/.backup$" | grep -v "/node_modules/" | grep -v "/__pycache__/")

if [ -n "$duplicates" ]; then
    echo "❌ VIOLATION: Duplicate files found"
    echo ""
    echo "$duplicates"
    echo ""
    echo "Moving to backups/..."
    
    while IFS= read -r file; do
        if [ -f "$file" ]; then
            dir=$(dirname "$file")
            filename=$(basename "$file")
            mkdir -p "$dir/backups"
            timestamp=$(date +%Y%m%d_%H%M%S)
            mv "$file" "$dir/backups/${filename}_${timestamp}"
            echo "  ✓ Moved: $file"
        fi
    done <<< "$duplicates"
    
    VIOLATIONS=$((VIOLATIONS + 1))
    echo ""
    echo "✓ Fixed - files moved to backups/"
else
    echo "✓ No duplicate files found"
fi

echo ""

# =============================================================================
# 2. CHECK FOR SESSION BACKUP FILES (cleanup after session)
# =============================================================================
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "2. Checking for session backup files..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

session_backups=$(find . -name "*.backup" | grep -v "/backups/" | grep -v "/archive/")

if [ -n "$session_backups" ]; then
    echo "⚠️  Session backup files found (should be moved to backups/):"
    echo ""
    echo "$session_backups"
    echo ""
    
    while IFS= read -r file; do
        if [ -f "$file" ]; then
            dir=$(dirname "$file")
            filename=$(basename "$file" .backup)
            mkdir -p "$dir/backups"
            timestamp=$(date +%Y%m%d_%H%M%S)
            mv "$file" "$dir/backups/${filename}_session_${timestamp}.backup"
            echo "  ✓ Moved: $file"
        fi
    done <<< "$session_backups"
    
    echo ""
    echo "✓ Session backups archived"
else
    echo "✓ No session backup files"
fi

echo ""

# =============================================================================
# 3. CHECK FOR EXTRA .ENV FILES (Rule 4, Rule 0.5)
# =============================================================================
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "3. Checking for extra .env files (Rule 4, Rule 0.5)..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

extra_envs=$(find . -name ".env*" | \
    grep -v "backend/.env$" | \
    grep -v "frontend/.env.local$" | \
    grep -v ".env.example" | \
    grep -v "/node_modules/" | \
    grep -v "/.next/")

if [ -n "$extra_envs" ]; then
    echo "❌ VIOLATION: Extra .env files found"
    echo ""
    echo "$extra_envs"
    echo ""
    echo "⚠️  MANUAL ACTION REQUIRED:"
    echo "   Review these files and delete if not needed"
    echo "   Only backend/.env and frontend/.env.local are allowed"
    echo ""
    VIOLATIONS=$((VIOLATIONS + 1))
else
    echo "✓ No extra .env files"
fi

echo ""

# =============================================================================
# 4. CHECK IF SPECIFICATIONS UPDATED (Rule 0.1)
# =============================================================================
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "4. Checking if specifications updated (Rule 0.1)..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ -d ".git" ]; then
    spec_changes=$(git diff --name-only docs/specifications/IVYLEVEL_V*.md IMPLEMENTATION_TRACKER.md 2>/dev/null)
    
    if [ -z "$spec_changes" ]; then
        echo "⚠️  Specifications NOT updated"
        echo "   If code changes were made, update:"
        echo "   - docs/specifications/IVYLEVEL_V{current}_SPECIFICATION.md"
        echo "   - IMPLEMENTATION_TRACKER.md"
        echo ""
    else
        echo "✓ Specifications updated:"
        echo "$spec_changes" | sed 's/^/  /'
    fi
else
    echo "⚠️  Not a git repository - cannot check spec updates"
fi

echo ""

# =============================================================================
# 5. CHECK FOR FILES IN WRONG LOCATIONS (Rule 2)
# =============================================================================
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "5. Checking for files in wrong locations (Rule 2)..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Check for Python files in root that should be in backend/
root_py_files=$(find . -maxdepth 1 -name "*.py" | grep -v "__")

if [ -n "$root_py_files" ]; then
    echo "⚠️  Python files in project root:"
    echo "$root_py_files" | sed 's/^/  /'
    echo "   Consider moving to backend/ or scripts/"
    echo ""
fi

# Check for React components outside frontend/
misplaced_components=$(find backend -name "*.tsx" -o -name "*.jsx" 2>/dev/null)

if [ -n "$misplaced_components" ]; then
    echo "❌ VIOLATION: React components in backend/"
    echo "$misplaced_components" | sed 's/^/  /'
    VIOLATIONS=$((VIOLATIONS + 1))
    echo ""
else
    echo "✓ No misplaced React components"
fi

echo ""

# =============================================================================
# 6. COUNT BACKUP FILES (informational)
# =============================================================================
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "6. Backup files summary..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

backup_count=$(find . -path "*/backups/*" | wc -l)
archive_count=$(find . -path "*/archive/*" | wc -l)

echo "✓ Backup files: $backup_count (in backups/ directories)"
echo "✓ Archive files: $archive_count (in archive/ directories)"

if [ $backup_count -gt 50 ]; then
    echo ""
    echo "⚠️  WARNING: Over 50 backup files"
    echo "   Consider cleaning old backups older than 30 days:"
    echo "   find . -path '*/backups/*' -mtime +30 -delete"
fi

echo ""

# =============================================================================
# FINAL SUMMARY
# =============================================================================
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║                    COMPLIANCE SUMMARY                          ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

if [ $VIOLATIONS -eq 0 ]; then
    echo "✅ PASS - All checks passed"
    echo ""
    echo "Your code follows CLAUDE.md rules:"
    echo "  ✓ No duplicate files"
    echo "  ✓ Correct .env configuration"
    echo "  ✓ Files in correct locations"
    echo "  ✓ Ready for commit"
    echo ""
    exit 0
else
    echo "❌ FAIL - $VIOLATIONS violation(s) found"
    echo ""
    echo "Fix violations before committing!"
    echo "See details above for remediation steps."
    echo ""
    exit 1
fi
