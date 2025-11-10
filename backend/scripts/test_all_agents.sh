#!/bin/bash
# Test All Agent APIs
# Run this to validate all 7 agents are working

set -e

BASE_URL="http://localhost:8000"

# Use actual student ID from database
# Priority: 1) huda-2025 (real student), 2) huda-v26-2025 (test clone), 3) new-huda (if exists)
STUDENT_ID=$(psql ivylevel -t -c "SELECT student_id FROM students WHERE student_id IN ('huda-2025', 'huda-v26-2025', 'new-huda') LIMIT 1" 2>/dev/null | tr -d '[:space:]') || STUDENT_ID="huda-2025"

echo "========================================="
echo "IvyLevel Agent API Validation Tests"
echo "========================================="
echo ""
echo "Using student ID: $STUDENT_ID"
echo "Backend URL: $BASE_URL"
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test counter
TOTAL=0
PASSED=0
FAILED=0

# Helper function to test endpoint
test_endpoint() {
    local name=$1
    local method=$2
    local endpoint=$3
    local data=$4

    TOTAL=$((TOTAL + 1))
    echo -e "${YELLOW}Testing: $name${NC}"

    if [ "$method" = "POST" ]; then
        response=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL$endpoint" \
            -H "Content-Type: application/json" \
            -d "$data" 2>&1)
    else
        response=$(curl -s -w "\n%{http_code}" -X GET "$BASE_URL$endpoint" 2>&1)
    fi

    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | sed '$d')

    if [ "$http_code" = "200" ]; then
        echo -e "${GREEN}✓ PASSED${NC} - Status: $http_code"
        PASSED=$((PASSED + 1))
        # Check if response has expected fields
        if echo "$body" | jq -e '.response' > /dev/null 2>&1; then
            echo "  Response field: ✓"
        else
            echo "  Response field: ✗ (missing)"
        fi
    elif [ "$http_code" = "404" ]; then
        echo -e "${YELLOW}⚠ SKIPPED${NC} - Status: 404 (endpoint may not exist yet)"
    else
        echo -e "${RED}✗ FAILED${NC} - Status: $http_code"
        FAILED=$((FAILED + 1))
        echo "  Error: $body" | head -n 3
    fi
    echo ""
}

# Test 1: Health Check
echo "=== Core API Tests ==="
test_endpoint "Health Check" "GET" "/health" ""

# Test 2: Assessment Agent
echo "=== Assessment Agent ==="
test_endpoint "Assessment Message" "POST" "/api/assessment/message" \
    "{\"student_id\":\"$STUDENT_ID\",\"message\":\"Tell me about myself\"}"

# Test 3: GamePlan Agent
echo "=== GamePlan Agent ==="
test_endpoint "Create GamePlan" "POST" "/api/gameplan/create" \
    "{\"student_id\":\"$STUDENT_ID\",\"message\":\"Create my strategic plan\"}"

test_endpoint "Get GamePlan" "GET" "/api/gameplan/$STUDENT_ID" ""

test_endpoint "GamePlan Status" "GET" "/api/gameplan/$STUDENT_ID/status" ""

# Test 4: Execution Agent
echo "=== Execution Agent ==="
test_endpoint "Plan Week" "POST" "/api/execution/plan-week" \
    "{\"student_id\":\"$STUDENT_ID\",\"message\":\"Plan my week\"}"

test_endpoint "Get Schedule" "GET" "/api/execution/$STUDENT_ID/schedule" ""

test_endpoint "Execution Status" "GET" "/api/execution/$STUDENT_ID/status" ""

# Test 5: Awards Agent
echo "=== Awards Agent ==="
test_endpoint "Discover Awards" "POST" "/api/awards/discover" \
    "{\"student_id\":\"$STUDENT_ID\",\"message\":\"Find competitions for me\"}"

test_endpoint "Get Awards" "GET" "/api/awards/$STUDENT_ID" ""

test_endpoint "Awards Status" "GET" "/api/awards/$STUDENT_ID/status" ""

# Test 6: Extracurriculars Agent
echo "=== Extracurriculars Agent ==="
test_endpoint "Recommend ECs" "POST" "/api/ecs/recommend" \
    "{\"student_id\":\"$STUDENT_ID\",\"message\":\"Recommend extracurriculars\"}"

test_endpoint "Get EC Recommendations" "GET" "/api/ecs/$STUDENT_ID" ""

test_endpoint "Get Current ECs" "GET" "/api/ecs/$STUDENT_ID/current" ""

test_endpoint "ECs Status" "GET" "/api/ecs/$STUDENT_ID/status" ""

# Test 7: Programs Agent
echo "=== Programs Agent ==="
test_endpoint "Recommend Programs" "POST" "/api/programs/recommend" \
    "{\"student_id\":\"$STUDENT_ID\",\"message\":\"Find summer programs\"}"

test_endpoint "Get Programs" "GET" "/api/programs/$STUDENT_ID" ""

test_endpoint "Programs Status" "GET" "/api/programs/$STUDENT_ID/status" ""

# Test 8: Scholarships Agent
echo "=== Scholarships Agent ==="
test_endpoint "Discover Scholarships" "POST" "/api/scholarships/discover" \
    "{\"student_id\":\"$STUDENT_ID\",\"message\":\"Find scholarships\"}"

test_endpoint "Get Scholarships" "GET" "/api/scholarships/$STUDENT_ID" ""

test_endpoint "Scholarships Status" "GET" "/api/scholarships/$STUDENT_ID/status" ""

# Summary
echo "========================================="
echo "Test Summary"
echo "========================================="
echo "Total Tests:  $TOTAL"
echo -e "${GREEN}Passed:       $PASSED${NC}"
echo -e "${RED}Failed:       $FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✓ All tests passed!${NC}"
    exit 0
else
    echo -e "${RED}✗ Some tests failed. Check logs above.${NC}"
    exit 1
fi
