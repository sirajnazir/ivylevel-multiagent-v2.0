#!/usr/bin/env python3
"""Start uvicorn server with correct sys.path"""
import sys
import os

# Add backend to path
backend_path = '/Users/snazir/new-ivylevel-multiagent-platform-v1.0/backend'
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

# Now import and run
import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "api.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )
