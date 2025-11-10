#!/bin/bash

#############################################################################
# IvyLevel - Integration Testing Script
#
# Validates complete integration between frontend and backend.
# Run this before manual UI testing to ensure everything is connected.
#
# Usage: ./scripts/test-integration.sh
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

#############################################################################
# CHECK PREREQUISITES
#############################################################################

print_header "CHECKING PREREQUISITES"

# Check if backend is running
if lsof -i :8000 > /dev/null 2>&1; then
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

# Check if frontend is running
if lsof -i :3000 > /dev/null 2>&1; then
    log_test "Frontend Server" "PASS" "Running on port 3000"
else
    log_test "Frontend Server" "FAIL" "Not running on port 3000"
    echo ""
    echo "Start frontend with:"
    echo "  cd frontend"
    echo "  npm run dev"
    exit 1
fi

# Check database
if pg_isready > /dev/null 2>&1; then
    log_test "PostgreSQL" "PASS" "Database server is running"
else
    log_test "PostgreSQL" "FAIL" "Database server not running"
    exit 1
fi

#############################################################################
# TEST BACKEND API
#############################################################################

print_header "TESTING BACKEND API"

# Health check
HEALTH_RESPONSE=$(curl -s http://localhost:8000/health 2>/dev/null)
if echo "$HEALTH_RESPONSE" | grep -q "ok\|healthy\|status"; then
    log_test "Health Endpoint" "PASS" "Backend is healthy"
else
    log_test "Health Endpoint" "FAIL" "Backend health check failed"
fi

# Check if API responds
API_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/ 2>/dev/null)
if [ "$API_STATUS" = "200" ]; then
    log_test "API Root" "PASS" "API is accessible"
else
    log_test "API Root" "WARNING" "API returned status $API_STATUS"
fi

#############################################################################
# TEST FRONTEND
#############################################################################

print_header "TESTING FRONTEND"

# Homepage
HOMEPAGE_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3000 2>/dev/null)
if [ "$HOMEPAGE_STATUS" = "200" ]; then
    log_test "Homepage" "PASS" "Frontend accessible"
else
    log_test "Homepage" "FAIL" "Frontend returned $HOMEPAGE_STATUS"
fi

# Check if frontend can build (type check)
cd frontend
if npx tsc --noEmit > /dev/null 2>&1; then
    log_test "TypeScript" "PASS" "No type errors"
else
    log_test "TypeScript" "WARNING" "Type errors detected"
fi
cd ..

#############################################################################
# TEST DATA FLOW
#############################################################################

print_header "TESTING DATA FLOW"

# Check database has test student
STUDENT_EXISTS=$(psql -d ivylevel -t -c "SELECT COUNT(*) FROM students WHERE email='new-huda@test.ivylevel.com'" 2>/dev/null | tr -d ' ')
if [ "$STUDENT_EXISTS" -ge "1" ]; then
    log_test "Test Student Data" "PASS" "Test student exists in database"
else
    log_test "Test Student Data" "FAIL" "Test student not found in database"
fi

#############################################################################
# SUMMARY
#############################################################################

print_header "TEST SUMMARY"

echo "Total Tests:    $TOTAL_TESTS"
echo -e "${GREEN}Passed:         $PASSED_TESTS${NC}"
echo -e "${RED}Failed:         $FAILED_TESTS${NC}"

if [ $FAILED_TESTS -eq 0 ]; then
    echo ""
    echo -e "${GREEN}${BOLD}✅ ALL INTEGRATION TESTS PASSED${NC}"
    echo ""
    echo "You can now:"
    echo "  1. Open http://localhost:3000 in your browser"
    echo "  2. Start manual UI testing"
    echo "  3. Verify all features work end-to-end"
    echo ""
    exit 0
else
    echo ""
    echo -e "${RED}${BOLD}❌ INTEGRATION TESTS FAILED${NC}"
    echo ""
    echo "Fix the failed tests before proceeding with manual UI testing."
    echo ""
    exit 1
fi
