"""
FastAPI application entrypoint.
Run with: uvicorn app.main:app --reload
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.services.database import ping_database
from app.routes import sessions, resume

app = FastAPI(
    title="AI Job Application Assistant",
    description="Multi-agent CrewAI system that analyzes resume-job fit and drafts tailored summaries.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(sessions.router)
app.include_router(resume.router)


@app.get("/")
async def root():
    return {"message": "AI Job Application Assistant API is running.", "docs": "/docs"}


@app.get("/health")
async def health_check():
    db_ok = await ping_database()
    return {"status": "ok" if db_ok else "degraded", "database_connected": db_ok}
