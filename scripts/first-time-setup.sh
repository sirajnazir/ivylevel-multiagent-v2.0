#!/bin/bash

#############################################################################
# IvyLevel Platform - First Time Setup Script
#
# This script sets up the complete development environment for both
# frontend and backend. Run this ONCE when setting up the project.
#
# Usage: ./scripts/first-time-setup.sh
#############################################################################

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Header
echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                                                                ║"
echo "║         IvyLevel Platform - First Time Setup                  ║"
echo "║                                                                ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Get the project root directory
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

#############################################################################
# 1. CHECK PREREQUISITES
#############################################################################

log_info "Checking prerequisites..."

# Check Node.js
if ! command -v node &> /dev/null; then
    log_error "Node.js not found. Please install Node.js 18+ from https://nodejs.org/"
    exit 1
fi
NODE_VERSION=$(node --version)
log_success "Node.js $NODE_VERSION"

# Check npm
if ! command -v npm &> /dev/null; then
    log_error "npm not found. Please install npm."
    exit 1
fi
NPM_VERSION=$(npm --version)
log_success "npm $NPM_VERSION"

# Check Python
if ! command -v python3 &> /dev/null; then
    log_error "Python not found. Please install Python 3.11+ from https://python.org/"
    exit 1
fi
PYTHON_VERSION=$(python3 --version)
log_success "$PYTHON_VERSION"

# Check PostgreSQL
if ! command -v psql &> /dev/null; then
    log_error "PostgreSQL not found. Please install PostgreSQL 15+ from https://postgresql.org/"
    exit 1
fi
log_success "PostgreSQL installed"

# Check if PostgreSQL is running
if ! pg_isready &> /dev/null; then
    log_warning "PostgreSQL is not running. Attempting to start..."

    # Try to start PostgreSQL (varies by OS)
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        brew services start postgresql@15 || brew services start postgresql || true
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        sudo systemctl start postgresql || true
    fi

    sleep 2

    if ! pg_isready &> /dev/null; then
        log_error "Could not start PostgreSQL. Please start it manually."
        exit 1
    fi
fi
log_success "PostgreSQL is running"

echo ""

#############################################################################
# 2. CREATE DIRECTORY STRUCTURE
#############################################################################

log_info "Creating directory structure..."

# Create logs directories
mkdir -p logs/frontend
mkdir -p logs/backend

# Create frontend directories
mkdir -p frontend/public/sounds
mkdir -p frontend/public/icons

# Create backend directories
mkdir -p backend/logs
mkdir -p backend/scripts

log_success "Directory structure created"

#############################################################################
# 3. SETUP FRONTEND
#############################################################################

log_info "Setting up frontend..."

cd frontend

# Create .env.local if it doesn't exist
if [ ! -f .env.local ]; then
    log_info "Creating frontend/.env.local..."
    cat > .env.local << 'EOF'
# IvyLevel Frontend Environment Variables
# DO NOT COMMIT THIS FILE TO GIT

# API Endpoints
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000

# Version Display
NEXT_PUBLIC_VERSION=1.0.0-alpha.1
NEXT_PUBLIC_BUILD_DATE=2025-01-15T10:30:00Z

# Feature Flags
NEXT_PUBLIC_ENABLE_TRACES=true
NEXT_PUBLIC_ENABLE_SOUNDS=false
NEXT_PUBLIC_ENABLE_ANALYTICS=false

# Default Test Student
NEXT_PUBLIC_DEFAULT_STUDENT=new-huda

# App Configuration
NEXT_PUBLIC_APP_NAME=IvyLevel
NEXT_PUBLIC_ENVIRONMENT=development
EOF
    log_success "Created frontend/.env.local"
else
    log_warning "frontend/.env.local already exists, skipping"
fi

# Install dependencies if node_modules doesn't exist
if [ ! -d node_modules ]; then
    log_info "Installing frontend dependencies (this may take a few minutes)..."
    npm install
    log_success "Frontend dependencies installed"
else
    log_warning "node_modules already exists, skipping npm install"
fi

cd ..

#############################################################################
# 4. SETUP BACKEND
#############################################################################

log_info "Setting up backend..."

cd backend

# Create .env if it doesn't exist
if [ ! -f .env ]; then
    log_info "Creating backend/.env..."
    cat > .env << 'EOF'
# IvyLevel Backend Environment Variables
# DO NOT COMMIT THIS FILE TO GIT

# Database Configuration
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/ivylevel
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=0

# Anthropic API
ANTHROPIC_API_KEY=your_anthropic_api_key_here
ANTHROPIC_MODEL=claude-sonnet-4-20250514

# Application Settings
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=INFO

# Security
SECRET_KEY=ivylevel-dev-secret-key-change-in-production
CORS_ORIGINS=http://localhost:3000

# Server Configuration
HOST=0.0.0.0
PORT=8000

# Trace Logging
ENABLE_TRACE_LOGGING=true
TRACE_LOG_TO_FILE=true
EOF
    log_success "Created backend/.env"
else
    log_warning "backend/.env already exists, skipping"
fi

# Create or activate virtual environment
if [ ! -d venv ]; then
    log_info "Creating Python virtual environment..."
    python3 -m venv venv
    log_success "Virtual environment created"
else
    log_warning "Virtual environment already exists"
fi

# Activate virtual environment
log_info "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
log_info "Upgrading pip..."
pip install --upgrade pip --quiet

# Install dependencies
if [ -f requirements.txt ]; then
    log_info "Installing backend dependencies (this may take a few minutes)..."
    pip install -r requirements.txt --quiet
    log_success "Backend dependencies installed"
else
    log_warning "requirements.txt not found, skipping dependency installation"
fi

cd ..

#############################################################################
# 5. SETUP DATABASE
#############################################################################

log_info "Setting up database..."

# Check if database exists
if psql -lqt | cut -d \| -f 1 | grep -qw ivylevel; then
    log_warning "Database 'ivylevel' already exists"

    read -p "Do you want to drop and recreate the database? (yes/no): " DROP_DB

    if [ "$DROP_DB" = "yes" ]; then
        log_info "Dropping existing database..."
        dropdb ivylevel || true

        log_info "Creating new database..."
        createdb ivylevel
        log_success "Database 'ivylevel' created"
    else
        log_info "Using existing database"
    fi
else
    log_info "Creating database 'ivylevel'..."
    createdb ivylevel
    log_success "Database 'ivylevel' created"
fi

#############################################################################
# 6. CREATE TEST STUDENT
#############################################################################

log_info "Creating test student account..."

cd backend
source venv/bin/activate

# Check if create_test_student.py exists
if [ -f "scripts/create_test_student.py" ]; then
    python scripts/create_test_student.py
    log_success "Test student created"
else
    log_warning "scripts/create_test_student.py not found, skipping test student creation"
    log_info "You'll need to create this script manually"
fi

cd ..

#############################################################################
# 7. CREATE START SCRIPTS
#############################################################################

log_info "Creating start scripts..."

# Create start-dev.sh
cat > scripts/start-dev.sh << 'EOF'
#!/bin/bash

# IvyLevel - Start Development Servers

echo "Starting IvyLevel Development Environment..."
echo ""

# Get project root
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

# Kill any existing processes
echo "Cleaning up old processes..."
lsof -ti:3000 | xargs kill -9 2>/dev/null || true
lsof -ti:8000 | xargs kill -9 2>/dev/null || true

# Start backend
echo "Starting backend on port 8000..."
cd backend
source venv/bin/activate
uvicorn main:app --reload --host 0.0.0.0 --port 8000 > ../logs/backend/uvicorn.log 2>&1 &
BACKEND_PID=$!

# Wait for backend to start
sleep 3

# Start frontend
echo "Starting frontend on port 3000..."
cd ../frontend
npm run dev > ../logs/frontend/nextjs.log 2>&1 &
FRONTEND_PID=$!

echo ""
echo "✅ Development servers started!"
echo ""
echo "Frontend: http://localhost:3000"
echo "Backend:  http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
echo ""
echo "Logs:"
echo "  Backend:  tail -f logs/backend/uvicorn.log"
echo "  Frontend: tail -f logs/frontend/nextjs.log"
echo ""
echo "Press Ctrl+C to stop (or use ./scripts/stop-dev.sh)"
echo ""

# Save PIDs
echo $BACKEND_PID > /tmp/ivylevel-backend.pid
echo $FRONTEND_PID > /tmp/ivylevel-frontend.pid

# Wait for interrupt
trap "echo 'Stopping servers...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT
wait
EOF

chmod +x scripts/start-dev.sh
log_success "Created scripts/start-dev.sh"

# Create stop-dev.sh
cat > scripts/stop-dev.sh << 'EOF'
#!/bin/bash

# IvyLevel - Stop Development Servers

echo "Stopping IvyLevel Development Servers..."

# Kill processes on ports
lsof -ti:3000 | xargs kill -9 2>/dev/null || true
lsof -ti:8000 | xargs kill -9 2>/dev/null || true

# Kill by PID files
if [ -f /tmp/ivylevel-backend.pid ]; then
    kill $(cat /tmp/ivylevel-backend.pid) 2>/dev/null || true
    rm /tmp/ivylevel-backend.pid
fi

if [ -f /tmp/ivylevel-frontend.pid ]; then
    kill $(cat /tmp/ivylevel-frontend.pid) 2>/dev/null || true
    rm /tmp/ivylevel-frontend.pid
fi

# Kill by process name
pkill -f "next-server" || true
pkill -f "uvicorn" || true

echo "✅ All servers stopped"
EOF

chmod +x scripts/stop-dev.sh
log_success "Created scripts/stop-dev.sh"

#############################################################################
# 8. FINAL INSTRUCTIONS
#############################################################################

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                                                                ║"
echo "║                   Setup Complete! ✅                           ║"
echo "║                                                                ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
log_info "Next steps:"
echo ""
echo "  1. Update your Anthropic API key in backend/.env:"
echo "     ANTHROPIC_API_KEY=your_actual_api_key"
echo ""
echo "  2. Start development servers:"
echo "     ./scripts/start-dev.sh"
echo ""
echo "  3. Open your browser:"
echo "     Frontend: http://localhost:3000"
echo "     Backend:  http://localhost:8000/docs"
echo ""
echo "  4. Log in with test student:"
echo "     ID: new-huda"
echo ""
log_info "Useful commands:"
echo ""
echo "  Start servers:  ./scripts/start-dev.sh"
echo "  Stop servers:   ./scripts/stop-dev.sh"
echo "  View logs:      tail -f logs/backend/*.log"
echo ""
log_success "Happy coding! 🚀"
echo ""
