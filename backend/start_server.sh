#!/bin/bash
# Start backend server with correct PYTHONPATH

cd /Users/snazir/new-ivylevel-multiagent-platform-v1.0/backend

# Kill any existing server
lsof -ti:8000 | xargs kill -9 2>/dev/null || true

# Start server with PYTHONPATH and venv
PYTHONPATH=/Users/snazir/new-ivylevel-multiagent-platform-v1.0/backend ./venv/bin/uvicorn api.main:app --reload --port 8000
