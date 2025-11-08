"""FastAPI application"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="IvyLevel v1.0", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "IvyLevel Multi-Agent Platform v1.0"}

@app.get("/health")
async def health():
    return {"status": "healthy", "version": "1.0.0"}

from backend.api.routers import assessment

app.include_router(assessment.router)
