"""
API routes for creating and checking analysis sessions.

Design note: agent analysis can take 20-60+ seconds (4 sequential LLM calls).
We don't want the client's HTTP request to hang that whole time, so:
  1. POST /sessions creates a session with status="pending" and returns immediately
  2. A background task runs the actual crew and updates the session when done
  3. The client polls GET /sessions/{id} until status is "completed" or "failed"
This is a common, interview-friendly pattern for long-running AI tasks.
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from datetime import datetime
from app.models.session import Session, SessionCreate, AgentOutput
from app.services.database import sessions_collection
from app.agents.crew import run_analysis

router = APIRouter(prefix="/api/sessions", tags=["sessions"])


async def _run_and_store(session_id: str, job_description: str, resume_text: str):
    """Background task: runs the agent crew, then updates the DB record."""
    await sessions_collection.update_one(
        {"id": session_id}, {"$set": {"status": "running", "updated_at": datetime.utcnow()}}
    )
    try:
        result = run_analysis(job_description, resume_text)
        await sessions_collection.update_one(
            {"id": session_id},
            {"$set": {
                "status": "completed",
                "result": result,
                "updated_at": datetime.utcnow(),
            }},
        )
    except Exception as e:
        await sessions_collection.update_one(
            {"id": session_id},
            {"$set": {
                "status": "failed",
                "error": str(e),
                "updated_at": datetime.utcnow(),
            }},
        )


@router.post("", response_model=Session)
async def create_session(payload: SessionCreate, background_tasks: BackgroundTasks):
    if not payload.job_description.strip() or not payload.resume_text.strip():
        raise HTTPException(status_code=400, detail="Both job description and resume text are required.")

    session = Session(job_description=payload.job_description, resume_text=payload.resume_text)
    await sessions_collection.insert_one(session.model_dump())

    background_tasks.add_task(_run_and_store, session.id, session.job_description, session.resume_text)

    return session


@router.get("/{session_id}", response_model=Session)
async def get_session(session_id: str):
    doc = await sessions_collection.find_one({"id": session_id})
    if not doc:
        raise HTTPException(status_code=404, detail="Session not found.")
    doc.pop("_id", None)
    return doc


@router.get("", response_model=list[Session])
async def list_sessions(limit: int = 20):
    docs = await sessions_collection.find().sort("created_at", -1).limit(limit).to_list(length=limit)
    for d in docs:
        d.pop("_id", None)
    return docs
