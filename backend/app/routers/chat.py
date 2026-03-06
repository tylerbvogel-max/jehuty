import os
import uuid
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.schemas import ChatMessage, MessageResponse, ArchivedConversationResponse, VALID_ROLES
from app.services import chat_service, archive_service

router = APIRouter(tags=["chat"])

# Uploads directory - accessible to Claude Code
UPLOADS_DIR = Path(__file__).resolve().parent.parent.parent.parent / "uploads"


# --- Role-based endpoints ---

@router.post("/roles/{role_key}/chat", response_model=MessageResponse)
async def send_role_chat(role_key: str, msg: ChatMessage, db: AsyncSession = Depends(get_db)):
    if role_key not in VALID_ROLES:
        raise HTTPException(status_code=400, detail=f"Invalid role: {role_key}")
    try:
        user_msg = await chat_service.send_message(
            db, role_key, msg.content, msg.model_override, msg.retrieval_mode,
        )
        return user_msg
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/roles/{role_key}/messages", response_model=list[MessageResponse])
async def get_role_messages(role_key: str, db: AsyncSession = Depends(get_db)):
    if role_key not in VALID_ROLES:
        raise HTTPException(status_code=400, detail=f"Invalid role: {role_key}")
    return await chat_service.get_messages_for_role(db, role_key)


# --- Legacy agent-based endpoints (thin redirects) ---

@router.post("/agents/{agent_id}/chat", response_model=MessageResponse)
async def send_chat(agent_id: str, msg: ChatMessage, db: AsyncSession = Depends(get_db)):
    """Legacy: routes to role-based chat via agent lookup."""
    from app.services import agent_service
    agent = await agent_service.get_agent(db, agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    if not agent.role:
        raise HTTPException(status_code=400, detail="Agent has no role assigned")
    try:
        user_msg = await chat_service.send_message(
            db, agent.role, msg.content, msg.model_override, msg.retrieval_mode,
        )
        return user_msg
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/agents/{agent_id}/messages", response_model=list[MessageResponse])
async def get_messages(agent_id: str, db: AsyncSession = Depends(get_db)):
    """Legacy: returns shared conversation messages."""
    return await chat_service.get_messages_for_role(db)


# --- Archives ---

@router.get("/archives", response_model=list[ArchivedConversationResponse])
async def list_archives(db: AsyncSession = Depends(get_db)):
    return await archive_service.get_archives(db)


@router.get("/archives/{archive_id}", response_model=ArchivedConversationResponse)
async def get_archive(archive_id: str, db: AsyncSession = Depends(get_db)):
    archive = await archive_service.get_archive(db, archive_id)
    if not archive:
        raise HTTPException(status_code=404, detail="Archive not found")
    return archive


@router.post("/admin/archive-now")
async def trigger_archive():
    count = await archive_service.archive_old_conversations()
    return {"archived": count}


# --- File Uploads ---

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """
    Upload an image file to the uploads directory.
    Returns the file path that Claude Code can access.
    """
    # Validate file type
    allowed_types = {"image/png", "image/jpeg", "image/gif", "image/webp", "image/svg+xml"}
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"File type {file.content_type} not allowed. Allowed: {', '.join(allowed_types)}"
        )

    # Create uploads directory if it doesn't exist
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

    # Generate unique filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    ext = Path(file.filename or "image").suffix or ".png"
    unique_id = str(uuid.uuid4())[:8]
    filename = f"{timestamp}-{unique_id}{ext}"
    filepath = UPLOADS_DIR / filename

    # Save the file
    try:
        contents = await file.read()
        with open(filepath, "wb") as f:
            f.write(contents)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

    return {
        "filename": filename,
        "path": str(filepath),
        "size": len(contents),
        "content_type": file.content_type,
    }
