"""FastAPI application"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import json
from datetime import datetime
from config.version import get_platform_title, PLATFORM_VERSION, get_version_info

app = FastAPI(title=get_platform_title(), version=PLATFORM_VERSION)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": f"IvyLevel Multi-Agent Platform v{PLATFORM_VERSION}"}

@app.get("/health")
async def health():
    return {"status": "healthy", "version": PLATFORM_VERSION}

@app.get("/api/version")
async def get_version():
    """Get complete version information for all platform components."""
    return get_version_info()

# V1.6 routers archived - now using v2.0 universal API
from api.routes import (
    students,
    auth,
    intelligence_trace,
    traces
)

# V2.0 Agent Routes
from api.routes.agents import router as agents_v2_router

# v3.2.0 Intake Form Routes (MVA Optimization)
from api.routes.intake import router as intake_router

# app.include_router(assessment.router)  # v1.6 - archived
app.include_router(students.router)
# app.include_router(gameplan.router)  # v1.6 - archived
# app.include_router(execution.router)  # v1.6 - archived
# app.include_router(awards.router)  # v1.6 - archived
# app.include_router(extracurriculars.router)  # v1.6 - archived
# app.include_router(programs.router)  # v1.6 - archived
# app.include_router(scholarships.router)  # v1.6 - archived
# app.include_router(orchestration.router)  # v1.6 - archived
app.include_router(auth.router)
app.include_router(traces.router)
app.include_router(intelligence_trace.router)

# V2.0 Agent Routes (Universal API for all 7 agents)
app.include_router(agents_v2_router)

# v3.2.0 Intake Form Routes
app.include_router(intake_router)


# WebSocket endpoint for real-time updates
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Basic WebSocket endpoint for real-time communication."""
    await websocket.accept()

    try:
        # Send connection confirmation
        await websocket.send_json({
            "type": "connection",
            "payload": {
                "status": "connected",
                "timestamp": datetime.utcnow().isoformat()
            }
        })

        # Keep connection alive and handle messages
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)

            # Echo back for now (would handle different message types in production)
            await websocket.send_json({
                "type": "echo",
                "payload": message,
                "timestamp": datetime.utcnow().isoformat()
            })

    except WebSocketDisconnect:
        print("WebSocket client disconnected")
    except Exception as e:
        print(f"WebSocket error: {e}")


@app.websocket("/ws/{student_id}")
async def websocket_student_endpoint(websocket: WebSocket, student_id: str):
    """WebSocket endpoint for student-specific real-time updates."""
    await websocket.accept()

    try:
        # Send connection confirmation with student context
        await websocket.send_json({
            "type": "connection",
            "payload": {
                "status": "connected",
                "studentId": student_id,
                "timestamp": datetime.utcnow().isoformat()
            }
        })

        # Keep connection alive
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)

            # Handle different message types
            if message.get("type") == "ping":
                await websocket.send_json({
                    "type": "pong",
                    "timestamp": datetime.utcnow().isoformat()
                })
            else:
                # Echo back for now
                await websocket.send_json({
                    "type": "echo",
                    "payload": message,
                    "studentId": student_id,
                    "timestamp": datetime.utcnow().isoformat()
                })

    except WebSocketDisconnect:
        print(f"WebSocket client disconnected: {student_id}")
    except Exception as e:
        print(f"WebSocket error for {student_id}: {e}")
