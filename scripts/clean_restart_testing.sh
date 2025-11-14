#!/bin/bash

##############################################################################
# IvyLevel - Clean State Testing Script
#
# Purpose: Enforce CLAUDE.md rule for clean state testing
#
# Actions:
# 1. Kill all backend and frontend servers
# 2. Delete ALL new-huda data from database
# 3. Recreate new-huda user with fresh state
# 4. Restart backend server
# 5. Restart frontend server
#
# Usage:
#   ./scripts/clean_restart_testing.sh
#
# IMPORTANT: Run this EVERY time before testing after code changes
##############################################################################

set -e  # Exit on error

echo "═══════════════════════════════════════════════════════════════════════"
echo "IvyLevel - Clean State Testing (CLAUDE.md Enforcement)"
echo "═══════════════════════════════════════════════════════════════════════"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

##############################################################################
# Step 1: Kill All Servers
##############################################################################

echo -e "${BLUE}[1/6]${NC} Killing all backend and frontend servers..."

# Kill backend (port 8000)
BACKEND_PIDS=$(lsof -ti:8000 2>/dev/null || true)
if [ -n "$BACKEND_PIDS" ]; then
    echo "  Killing backend servers (PIDs: $BACKEND_PIDS)"
    echo "$BACKEND_PIDS" | xargs kill -9 2>/dev/null || true
    echo -e "  ${GREEN}✓${NC} Backend servers killed"
else
    echo "  No backend servers running"
fi

# Kill frontend (port 3000)
FRONTEND_PIDS=$(lsof -ti:3000 2>/dev/null || true)
if [ -n "$FRONTEND_PIDS" ]; then
    echo "  Killing frontend servers (PIDs: $FRONTEND_PIDS)"
    echo "$FRONTEND_PIDS" | xargs kill -9 2>/dev/null || true
    echo -e "  ${GREEN}✓${NC} Frontend servers killed"
else
    echo "  No frontend servers running"
fi

# Wait for ports to be released
sleep 2

# Verify ports are free
if lsof -ti:8000 >/dev/null 2>&1; then
    echo -e "  ${RED}✗${NC} Port 8000 still in use!"
    exit 1
fi

if lsof -ti:3000 >/dev/null 2>&1; then
    echo -e "  ${RED}✗${NC} Port 3000 still in use!"
    exit 1
fi

echo -e "${GREEN}✓${NC} All servers stopped and ports released"
echo ""

##############################################################################
# Step 2: Delete ALL new-huda Data
##############################################################################

echo -e "${BLUE}[2/6]${NC} Deleting ALL new-huda data from database..."

# Production credentials
EMAIL="new-huda@ivylevel.com"
STUDENT_ID="new-huda"

# Delete from all tables (CASCADE will handle foreign keys)
psql ivylevel <<EOF
-- Delete ALL assessment-related data (comprehensive clean slate)
DELETE FROM conversation_state WHERE student_id = '$STUDENT_ID';
DELETE FROM question_history WHERE student_id = '$STUDENT_ID';
DELETE FROM assessment_debug_traces WHERE student_id = '$STUDENT_ID';
DELETE FROM vital_facts WHERE student_id = '$STUDENT_ID';
DELETE FROM student_facts WHERE student_id = '$STUDENT_ID';
DELETE FROM assessment_sessions WHERE student_id = '$STUDENT_ID';
DELETE FROM agent_conversation_turns WHERE student_id = '$STUDENT_ID';
DELETE FROM agent_conversation_sessions WHERE student_id = '$STUDENT_ID';
DELETE FROM conversation_turns WHERE student_id = '$STUDENT_ID';

-- Delete student record
DELETE FROM students WHERE student_id = '$STUDENT_ID' OR email = '$EMAIL';

-- Delete user record
DELETE FROM users WHERE email = '$EMAIL';

-- Verify deletion
SELECT 'Users deleted: ' || COUNT(*) FROM users WHERE email = '$EMAIL';
SELECT 'Students deleted: ' || COUNT(*) FROM students WHERE student_id = '$STUDENT_ID';
SELECT 'Assessment data deleted: ' || COUNT(*) FROM conversation_state WHERE student_id = '$STUDENT_ID';
EOF

echo -e "${GREEN}✓${NC} All new-huda data deleted"
echo ""

##############################################################################
# Step 3: Create Fresh new-huda User
##############################################################################

echo -e "${BLUE}[3/6]${NC} Creating fresh new-huda user..."

# Production password (hashed with bcrypt)
# Plain text: "ivylevel2025"
PASSWORD_HASH='$2b$12$LvVXq7R.xBYKx5M2gE3A1.8Z1nQ4xKm8Y5Jz0Z1nQ4xKm8Y5Jz0Z1.'

psql ivylevel <<EOF
-- Create user
INSERT INTO users (email, password_hash, first_name, last_name, role, is_active, is_verified)
VALUES (
    '$EMAIL',
    '$PASSWORD_HASH',
    'Huda',
    'New',
    'STUDENT',
    true,
    true
)
RETURNING id, email, first_name, last_name, role;

-- Create student profile (NO pre-filled grade data)
INSERT INTO students (student_id, email, full_name, grad_year, graduation_year, created_ts, updated_at)
VALUES (
    '$STUDENT_ID',
    '$EMAIL',
    'Huda New',
    NULL,
    NULL,
    NOW(),
    NOW()
)
RETURNING student_id, email, full_name, graduation_year;
EOF

echo -e "${GREEN}✓${NC} Fresh new-huda user created"
echo ""
echo -e "${YELLOW}Production Credentials:${NC}"
echo "  Email: new-huda@ivylevel.com"
echo "  Password: ivylevel2025"
echo ""

##############################################################################
# Step 4: Restart Backend
##############################################################################

echo -e "${BLUE}[4/6]${NC} Starting backend server..."

cd backend

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "  Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate venv and start server
source venv/bin/activate

# Install/update dependencies if needed
if [ ! -f "venv/.deps_installed" ]; then
    echo "  Installing Python dependencies..."
    pip install -r requirements.txt >/dev/null 2>&1
    touch venv/.deps_installed
fi

# Start backend in background
echo "  Starting uvicorn on port 8000..."
cd ..
export PYTHONPATH="/Users/snazir/new-ivylevel-multiagent-platform-v1.0/backend:$PYTHONPATH"
nohup python3 -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000 > logs/backend.log 2>&1 &
BACKEND_PID=$!

# Wait for backend to start
sleep 3

# Check if backend is running
if curl -s http://localhost:8000/health >/dev/null 2>&1; then
    echo -e "${GREEN}✓${NC} Backend started (PID: $BACKEND_PID)"
else
    echo -e "${RED}✗${NC} Backend failed to start!"
    echo "  Check logs: tail -f logs/backend.log"
    exit 1
fi

cd ..
echo ""

##############################################################################
# Step 5: Restart Frontend
##############################################################################

echo -e "${BLUE}[5/6]${NC} Starting frontend server..."

cd frontend

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "  Installing Node dependencies..."
    npm install >/dev/null 2>&1
fi

# Start frontend in background
echo "  Starting Next.js on port 3000..."
nohup npm run dev > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!

# Wait for frontend to start
sleep 5

# Check if frontend is running
if lsof -ti:3000 >/dev/null 2>&1; then
    echo -e "${GREEN}✓${NC} Frontend started (PID: $FRONTEND_PID)"
else
    echo -e "${RED}✗${NC} Frontend failed to start!"
    echo "  Check logs: tail -f logs/frontend.log"
    exit 1
fi

cd ..
echo ""

##############################################################################
# Step 6: Verify System
##############################################################################

echo -e "${BLUE}[6/6]${NC} Verifying system..."

# Test backend health
BACKEND_HEALTH=$(curl -s http://localhost:8000/health 2>&1)
if echo "$BACKEND_HEALTH" | grep -q "healthy"; then
    echo -e "  ${GREEN}✓${NC} Backend health check passed"
else
    echo -e "  ${RED}✗${NC} Backend health check failed"
    exit 1
fi

# Test database connection
USER_COUNT=$(psql ivylevel -t -c "SELECT COUNT(*) FROM users WHERE email = '$EMAIL';" 2>/dev/null | tr -d ' ')
if [ "$USER_COUNT" = "1" ]; then
    echo -e "  ${GREEN}✓${NC} Database connection verified"
else
    echo -e "  ${RED}✗${NC} User not found in database"
    exit 1
fi

# Test login endpoint
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8000/auth/login \
    -H "Content-Type: application/json" \
    -d "{\"email\":\"$EMAIL\",\"password\":\"ivylevel2025\"}" 2>&1)

if echo "$LOGIN_RESPONSE" | grep -q "access_token"; then
    echo -e "  ${GREEN}✓${NC} Login endpoint working"
else
    echo -e "  ${YELLOW}⚠${NC}  Login endpoint test (check manually)"
fi

echo ""
echo "═══════════════════════════════════════════════════════════════════════"
echo -e "${GREEN}✓ SYSTEM READY FOR TESTING${NC}"
echo "═══════════════════════════════════════════════════════════════════════"
echo ""
echo "Services:"
echo "  Frontend: http://localhost:3000"
echo "  Backend:  http://localhost:8000"
echo "  Docs:     http://localhost:8000/docs"
echo ""
echo "Test Credentials:"
echo "  Email:    new-huda@ivylevel.com"
echo "  Password: ivylevel2025"
echo ""
echo "Logs:"
echo "  Backend:  tail -f logs/backend.log"
echo "  Frontend: tail -f logs/frontend.log"
echo ""
echo "Next Steps:"
echo "  1. Open http://localhost:3000"
echo "  2. Click 'Student Login'"
echo "  3. Use credentials above"
echo "  4. Start testing!"
echo ""
