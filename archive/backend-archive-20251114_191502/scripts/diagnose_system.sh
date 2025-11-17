#!/bin/bash
# IvyLevel System Diagnostic Script
# Checks database, backend, and test student availability

set -e

echo "================================================================"
echo "IvyLevel v1.0 - System Diagnostic"
echo "================================================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check PostgreSQL
echo "1. PostgreSQL Status"
echo "--------------------"
if pg_isready -q 2>/dev/null; then
    echo -e "${GREEN}✅ PostgreSQL is running${NC}"
else
    echo -e "${RED}❌ PostgreSQL is NOT running${NC}"
    echo "   Start with: brew services start postgresql@15"
    exit 1
fi
echo ""

# Check database exists
echo "2. Database Connection"
echo "----------------------"
if psql -lqt ivylevel 2>/dev/null | cut -d \| -f 1 | grep -qw ivylevel; then
    echo -e "${GREEN}✅ Database 'ivylevel' exists${NC}"
else
    echo -e "${RED}❌ Database 'ivylevel' NOT found${NC}"
    echo "   Create with: createdb ivylevel"
    exit 1
fi
echo ""

# Check students table
echo "3. Students Table"
echo "-----------------"
if psql ivylevel -c "\d students" >/dev/null 2>&1; then
    echo -e "${GREEN}✅ Students table exists${NC}"

    # Count students
    STUDENT_COUNT=$(psql ivylevel -t -c "SELECT COUNT(*) FROM students" 2>/dev/null | tr -d '[:space:]')
    echo "   Total students: $STUDENT_COUNT"

    if [ "$STUDENT_COUNT" -eq 0 ]; then
        echo -e "${YELLOW}   ⚠️  No students found${NC}"
    fi
else
    echo -e "${RED}❌ Students table NOT found${NC}"
    echo "   Run database migrations first"
    exit 1
fi
echo ""

# Check for test students
echo "4. Test Students"
echo "----------------"
TEST_STUDENTS=$(psql ivylevel -t -c "SELECT student_id, email FROM students WHERE student_id IN ('new-huda', 'huda-2025', 'huda-v26-2025')" 2>/dev/null)

if [ -n "$TEST_STUDENTS" ]; then
    echo -e "${GREEN}✅ Test students found:${NC}"
    echo "$TEST_STUDENTS" | while read -r line; do
        if [ -n "$line" ]; then
            echo "   - $line"
        fi
    done
else
    echo -e "${YELLOW}⚠️  No test students found${NC}"
    echo "   Create one with: python backend/scripts/create_test_student.py"
fi
echo ""

# Check backend is running
echo "5. Backend Server"
echo "-----------------"
if curl -s http://localhost:8000/health >/dev/null 2>&1; then
    echo -e "${GREEN}✅ Backend server is running${NC}"

    # Get version
    VERSION=$(curl -s http://localhost:8000/health | jq -r '.version' 2>/dev/null || echo "unknown")
    echo "   Version: $VERSION"
    echo "   URL: http://localhost:8000"
else
    echo -e "${YELLOW}⚠️  Backend server is NOT running${NC}"
    echo "   Start with: cd backend && uvicorn main:app --reload --port 8000"
fi
echo ""

# Check frontend (if running)
echo "6. Frontend Server"
echo "------------------"
if curl -s http://localhost:3000 >/dev/null 2>&1; then
    echo -e "${GREEN}✅ Frontend server is running${NC}"
    echo "   URL: http://localhost:3000"
else
    echo -e "${YELLOW}⚠️  Frontend server is NOT running${NC}"
    echo "   Start with: cd frontend && npm run dev"
fi
echo ""

# Check environment file
echo "7. Environment Configuration"
echo "----------------------------"
if [ -f "backend/.env" ]; then
    echo -e "${GREEN}✅ backend/.env exists${NC}"

    # Check critical variables
    if grep -q "DATABASE_URL" backend/.env 2>/dev/null; then
        echo "   ✓ DATABASE_URL is set"
    else
        echo -e "${YELLOW}   ⚠️  DATABASE_URL not found${NC}"
    fi

    if grep -q "ANTHROPIC_API_KEY" backend/.env 2>/dev/null; then
        echo "   ✓ ANTHROPIC_API_KEY is set"
    else
        echo -e "${YELLOW}   ⚠️  ANTHROPIC_API_KEY not found${NC}"
    fi
else
    echo -e "${YELLOW}⚠️  backend/.env NOT found${NC}"
    echo "   Copy from: cp backend/.env.example backend/.env"
fi
echo ""

# Summary
echo "================================================================"
echo "Diagnostic Summary"
echo "================================================================"
echo ""

# Determine overall status
CRITICAL_ISSUES=0

if ! pg_isready -q 2>/dev/null; then
    ((CRITICAL_ISSUES++))
fi

if ! psql -lqt ivylevel 2>/dev/null | cut -d \| -f 1 | grep -qw ivylevel; then
    ((CRITICAL_ISSUES++))
fi

if ! psql ivylevel -c "\d students" >/dev/null 2>&1; then
    ((CRITICAL_ISSUES++))
fi

if [ $CRITICAL_ISSUES -eq 0 ]; then
    echo -e "${GREEN}✅ System is operational${NC}"
    echo ""
    echo "Next steps:"
    echo "  1. Ensure backend is running: cd backend && uvicorn main:app --reload"
    echo "  2. Ensure frontend is running: cd frontend && npm run dev"
    echo "  3. Run API tests: cd backend && ./scripts/test_all_agents.sh"
else
    echo -e "${RED}❌ System has critical issues (${CRITICAL_ISSUES})${NC}"
    echo ""
    echo "Please fix the issues above before continuing."
fi

echo ""
echo "================================================================"
