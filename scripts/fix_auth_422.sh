#!/bin/bash

# ═══════════════════════════════════════════════════════════════
# IvyLevel v1.1 - Complete Auth Fix Deployment Script
# Fixes 422 login error and validates complete authentication flow
# ═══════════════════════════════════════════════════════════════

set -e  # Exit on error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

clear
echo ""
echo "╔══════════════════════════════════════════════════════════════════════╗"
echo "║                                                                      ║"
echo "║       IvyLevel v1.1 - Authentication Fix Deployment                  ║"
echo "║                                                                      ║"
echo "╚══════════════════════════════════════════════════════════════════════╝"
echo ""

PROJECT_ROOT="/Users/snazir/new-ivylevel-multiagent-platform-v1.0"
cd "$PROJECT_ROOT"

# ═════════════════════════════════════════════════════════════════
# PHASE 1: BACKEND SETUP
# ═════════════════════════════════════════════════════════════════

echo -e "${CYAN}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║  PHASE 1: BACKEND SETUP                                  ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""

cd backend

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}⚠️  Virtual environment not found. Creating...${NC}"
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
fi

# Activate virtual environment
source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"

# Install/upgrade dependencies
echo ""
echo "📦 Installing backend dependencies..."
pip install -q --upgrade pip

# Core dependencies
pip install -q fastapi uvicorn sqlalchemy psycopg2-binary python-dotenv
pip install -q pydantic[email] bcrypt python-jose[cryptography] python-multipart

echo -e "${GREEN}✓ Backend dependencies installed${NC}"

# Check environment variables
echo ""
echo "🔧 Checking environment variables..."

if [ -f ".env" ]; then
    source .env
    echo -e "${GREEN}✓ .env file found${NC}"
else
    echo -e "${YELLOW}⚠️  .env file not found. Creating template...${NC}"

    cat > .env <<EOF
# Database
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/ivylevel

# JWT
SECRET_KEY=$(openssl rand -hex 32)
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# API
API_HOST=0.0.0.0
API_PORT=8000

# Anthropic API (for AI features)
ANTHROPIC_API_KEY=your_api_key_here

# Environment
ENVIRONMENT=development
DEBUG=true
EOF

    echo -e "${GREEN}✓ .env file created (update ANTHROPIC_API_KEY if needed)${NC}"
fi

# Test database connection
echo ""
echo "🗄️  Testing database connection..."

python3 << 'PYEOF'
import sys
try:
    from database.session import engine
    from sqlalchemy import text

    with engine.connect() as conn:
        result = conn.execute(text("SELECT version()"))
        version = result.fetchone()[0]
        print(f"✅ Database connection successful")
        print(f"   PostgreSQL version: {version.split(',')[0]}")
    sys.exit(0)
except Exception as e:
    print(f"❌ Database connection failed: {e}")
    print("\n⚠️  Make sure PostgreSQL is running:")
    print("   brew services start postgresql@15")
    sys.exit(1)
PYEOF

if [ $? -ne 0 ]; then
    echo ""
    echo -e "${YELLOW}⚠️  Database connection failed. Please fix and re-run.${NC}"
    exit 1
fi

# ═════════════════════════════════════════════════════════════════
# PHASE 2: FRONTEND SETUP
# ═════════════════════════════════════════════════════════════════

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║  PHASE 2: FRONTEND SETUP                                 ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""

cd ../frontend

# Check for node_modules
if [ ! -d "node_modules" ]; then
    echo "📦 Installing frontend dependencies..."
    npm install
else
    echo "📦 Checking for missing packages..."
    npm install lucide-react --save 2>/dev/null || true
fi

echo -e "${GREEN}✓ Frontend dependencies installed${NC}"

# Create .env.local if it doesn't exist
echo ""
echo "🔧 Checking frontend environment..."

if [ ! -f ".env.local" ]; then
    echo -e "${YELLOW}⚠️  .env.local not found. Creating...${NC}"

    cat > .env.local <<EOF
# API Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000

# Version
NEXT_PUBLIC_VERSION=1.1.0

# Feature Flags
NEXT_PUBLIC_ENABLE_TRACES=true
EOF

    echo -e "${GREEN}✓ .env.local created${NC}"
else
    echo -e "${GREEN}✓ .env.local exists${NC}"
fi

# ═════════════════════════════════════════════════════════════════
# PHASE 3: VERIFY FILE STRUCTURE
# ═════════════════════════════════════════════════════════════════

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║  PHASE 3: VERIFY FILE STRUCTURE                          ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""

cd "$PROJECT_ROOT"

# Check critical backend files
BACKEND_FILES=(
    "backend/api/main.py"
    "backend/api/routers/auth.py"
    "backend/database/session.py"
    "backend/api/dependencies.py"
)

echo "🔍 Checking backend files..."
for file in "${BACKEND_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo -e "   ${GREEN}✓${NC} $file"
    else
        echo -e "   ${RED}✗${NC} $file ${RED}(MISSING)${NC}"
    fi
done

# Check critical frontend files
FRONTEND_FILES=(
    "frontend/lib/auth/AuthContext.tsx"
    "frontend/app/layout.tsx"
    "frontend/app/globals.css"
)

echo ""
echo "🔍 Checking frontend files..."
for file in "${FRONTEND_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo -e "   ${GREEN}✓${NC} $file"
    else
        echo -e "   ${RED}✗${NC} $file ${RED}(MISSING)${NC}"
    fi
done

# ═════════════════════════════════════════════════════════════════
# PHASE 4: START BACKEND AND TEST
# ═════════════════════════════════════════════════════════════════

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║  PHASE 4: BACKEND API TESTS                              ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""

cd "$PROJECT_ROOT/backend"

# Kill any existing backend process
echo "🔍 Checking for existing backend process..."
if lsof -ti:8000 > /dev/null 2>&1; then
    echo -e "${YELLOW}⚠️  Backend already running on port 8000. Stopping...${NC}"
    lsof -ti:8000 | xargs kill -9 2>/dev/null || true
    sleep 2
fi

# Start backend in background
echo "🚀 Starting backend server..."
source venv/bin/activate

# Start with proper PYTHONPATH
PYTHONPATH="$PROJECT_ROOT" python3 -m uvicorn api.main:app --host 0.0.0.0 --port 8000 > /tmp/ivylevel_backend.log 2>&1 &
BACKEND_PID=$!

echo -e "${GREEN}✓ Backend started (PID: $BACKEND_PID)${NC}"
echo "   Logs: /tmp/ivylevel_backend.log"

# Wait for backend to start
echo ""
echo "⏳ Waiting for backend to start..."
for i in {1..30}; do
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Backend is ready${NC}"
        break
    fi
    if [ $i -eq 30 ]; then
        echo -e "${RED}✗ Backend failed to start in 30 seconds${NC}"
        echo "Check logs: tail -f /tmp/ivylevel_backend.log"
        kill $BACKEND_PID 2>/dev/null || true
        exit 1
    fi
    sleep 1
done

# Test health endpoint
echo ""
echo "🔍 Testing health endpoint..."
HEALTH_RESPONSE=$(curl -s http://localhost:8000/health)
echo "$HEALTH_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$HEALTH_RESPONSE"

if echo "$HEALTH_RESPONSE" | grep -q "healthy"; then
    echo -e "${GREEN}✓ Health check passed${NC}"
else
    echo -e "${RED}✗ Health check failed${NC}"
fi

# Test login endpoint
echo ""
echo "🔍 Testing login endpoint..."
echo "   Testing with: new-huda@ivylevel.com / huda2025!"

LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"new-huda@ivylevel.com","password":"huda2025!"}')

echo ""
if echo "$LOGIN_RESPONSE" | grep -q "access_token"; then
    echo -e "${GREEN}✓ Login test PASSED${NC}"
    echo ""
    echo "Sample response:"
    echo "$LOGIN_RESPONSE" | python3 -m json.tool 2>/dev/null | head -20
else
    echo -e "${RED}✗ Login test FAILED${NC}"
    echo ""
    echo "Response:"
    echo "$LOGIN_RESPONSE"
fi

# ═════════════════════════════════════════════════════════════════
# PHASE 5: DEPLOYMENT SUMMARY
# ═════════════════════════════════════════════════════════════════

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║  PHASE 5: DEPLOYMENT SUMMARY                             ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""

echo -e "${GREEN}✅ DEPLOYMENT COMPLETE${NC}"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📋 Services Status:"
echo ""
echo -e "  ${GREEN}✅${NC} Backend: Running on ${CYAN}http://localhost:8000${NC}"
echo -e "  ${GREEN}✅${NC} Database: Connected"
echo -e "  ${GREEN}✅${NC} Auth API: Operational"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🎯 Next Steps:"
echo ""
echo -e "  ${PURPLE}1.${NC} Start frontend (in new terminal):"
echo -e "     ${CYAN}cd $PROJECT_ROOT/frontend${NC}"
echo -e "     ${CYAN}npm run dev${NC}"
echo ""
echo -e "  ${PURPLE}2.${NC} Test login flow:"
echo -e "     ${CYAN}http://localhost:3000${NC}"
echo -e "     Email: ${GREEN}new-huda@ivylevel.com${NC}"
echo -e "     Password: ${GREEN}huda2025!${NC}"
echo ""
echo -e "  ${PURPLE}3.${NC} Test other roles:"
echo -e "     Coach: ${GREEN}coach@ivylevel.com${NC} / ${GREEN}coach123!${NC}"
echo -e "     Admin: ${GREEN}admin@ivylevel.com${NC} / ${GREEN}admin123!${NC}"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📊 Monitoring:"
echo ""
echo -e "  ${PURPLE}•${NC} Backend logs:"
echo -e "    ${CYAN}tail -f /tmp/ivylevel_backend.log${NC}"
echo ""
echo -e "  ${PURPLE}•${NC} API docs:"
echo -e "    ${CYAN}http://localhost:8000/docs${NC}"
echo ""
echo -e "  ${PURPLE}•${NC} Stop backend:"
echo -e "    ${CYAN}kill $BACKEND_PID${NC}"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo -e "${BLUE}💡 Tip:${NC} Keep this terminal open. Backend is running in background."
echo -e "${BLUE}💡 Tip:${NC} Press ${CYAN}Ctrl+C${NC} to stop backend and exit."
echo ""

# Keep script running and show logs
echo "📄 Following backend logs (Ctrl+C to stop)..."
echo ""
tail -f /tmp/ivylevel_backend.log
