#!/bin/bash

#############################################################################
# IvyLevel Backend Validation Script
#
# Validates backend functionality including:
# - Server is running
# - Database connectivity  
# - Test student exists
# - Basic API endpoints respond
#
# Usage: ./scripts/validate-backend.sh
#############################################################################

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
BOLD='\033[1m'
NC='\033[0m'

# Counters
TOTAL_TESTS=0
PASSED_TESTS=0
FAILED_TESTS=0

log_test() {
    local name=$1
    local status=$2
    local message=$3
    
    TOTAL_TESTS=$((TOTAL_TESTS + 1))
    
    if [ "$status" = "PASS" ]; then
        PASSED_TESTS=$((PASSED_TESTS + 1))
        echo -e "${GREEN}✅ $name: $message${NC}"
    elif [ "$status" = "FAIL" ]; then
        FAILED_TESTS=$((FAILED_TESTS + 1))
        echo -e "${RED}❌ $name: $message${NC}"
    else
        echo -e "${YELLOW}⚠️  $name: $message${NC}"
    fi
}

print_header() {
    echo ""
    echo -e "${BLUE}${BOLD}============================================================${NC}"
    echo -e "${BLUE}${BOLD}$1${NC}"
    echo -e "${BLUE}${BOLD}============================================================${NC}"
    echo ""
}

print_header "IVYLEVEL BACKEND VALIDATION"

# Get project root
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

BACKEND_URL="http://localhost:8000"

#############################################################################
# CHECK PREREQUISITES
#############################################################################

print_header "CHECKING PREREQUISITES"

# Check if PostgreSQL is running
if pg_isready > /dev/null 2>&1; then
    log_test "PostgreSQL" "PASS" "Database server is running"
else
    log_test "PostgreSQL" "FAIL" "Database server not running"
    echo ""
    echo "Start PostgreSQL with: brew services start postgresql@15"
    exit 1
fi

# Check if database exists
if psql -lqt | cut -d \| -f 1 | grep -qw ivylevel; then
    log_test "Database" "PASS" "Database 'ivylevel' exists"
else
    log_test "Database" "FAIL" "Database 'ivylevel' does not exist"
    echo ""
    echo "Create database with: createdb ivylevel"
    exit 1
fi

# Check if backend is running
if curl -s "$BACKEND_URL/health" > /dev/null 2>&1; then
    log_test "Backend Server" "PASS" "Running on port 8000"
else
    log_test "Backend Server" "FAIL" "Not running on port 8000"
    echo ""
    echo "Start backend with:"
    echo "  cd backend"
    echo "  source venv/bin/activate"
    echo "  uvicorn api.main:app --reload --port 8000"
    exit 1
fi

#############################################################################
# TEST DATABASE
#############################################################################

print_header "TESTING DATABASE"

# Check if students table exists
TABLE_CHECK=$(psql -d ivylevel -t -c "SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name='students')" 2>/dev/null | tr -d ' ')
if [ "$TABLE_CHECK" = "t" ]; then
    log_test "Students Table" "PASS" "Table exists"
else
    log_test "Students Table" "FAIL" "Table does not exist"
fi

# Check if test student exists
STUDENT_CHECK=$(psql -d ivylevel -t -c "SELECT COUNT(*) FROM students WHERE email='new-huda@test.ivylevel.com'" 2>/dev/null | tr -d ' ')
if [ "$STUDENT_CHECK" -ge "1" ]; then
    log_test "Test Student" "PASS" "Student 'new-huda' exists"
else
    log_test "Test Student" "FAIL" "Student 'new-huda' not found"
    echo ""
    echo "Create test student with:"
    echo "  cd backend"
    echo "  python scripts/create_test_student.py"
fi

#############################################################################
# TEST API ENDPOINTS
#############################################################################

print_header "TESTING API ENDPOINTS"

# Health check
HEALTH_RESPONSE=$(curl -s "$BACKEND_URL/health" 2>/dev/null)
if echo "$HEALTH_RESPONSE" | grep -q "ok\|healthy\|status"; then
    log_test "Health Endpoint" "PASS" "Endpoint responding"
else
    log_test "Health Endpoint" "FAIL" "Endpoint not responding correctly"
fi

# Root endpoint
ROOT_STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$BACKEND_URL/" 2>/dev/null)
if [ "$ROOT_STATUS" = "200" ]; then
    log_test "Root Endpoint" "PASS" "API accessible"
else
    log_test "Root Endpoint" "WARNING" "Status code: $ROOT_STATUS"
fi

#############################################################################
# SUMMARY
#############################################################################

print_header "VALIDATION SUMMARY"

echo "Total Tests:    $TOTAL_TESTS"
echo -e "${GREEN}Passed:         $PASSED_TESTS${NC}"
echo -e "${RED}Failed:         $FAILED_TESTS${NC}"

if [ $FAILED_TESTS -eq 0 ]; then
    echo ""
    echo -e "${GREEN}${BOLD}✅ ALL VALIDATION CHECKS PASSED${NC}"
    echo ""
    echo "Backend is ready for development!"
    echo ""
    exit 0
else
    echo ""
    echo -e "${RED}${BOLD}❌ VALIDATION FAILED${NC}"
    echo ""
    echo "Fix the failed checks before proceeding."
    echo ""
    exit 1
fi
