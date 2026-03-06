import logging
import os
import signal
import time
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from apscheduler.schedulers.asyncio import AsyncIOScheduler
import asyncio
import httpx
from app.config import settings
from app.database import init_db, async_session
from app.routers import agents, analytics, benchmarks, chat, neurons, opportunities, project, tickets
from app.ws_manager import ws_manager
from app.services.archive_service import archive_old_conversations
from app.tasks.sam_sync import sync_sam_opportunities
from app.middleware.response_timer import ResponseTimerMiddleware

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("/tmp/jehuty_response_times.log"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    logger.info("Database initialized.")

    # Reset any agents stuck in 'running' from a previous crash/restart
    from app.models import Agent
    from sqlalchemy import update
    async with async_session() as db:
        result = await db.execute(
            update(Agent).where(Agent.status == "running").values(status="idle")
        )
        if result.rowcount:
            await db.commit()
            logger.info(f"Reset {result.rowcount} stale agent(s) from 'running' to 'idle'.")

    scheduler.add_job(
        archive_old_conversations,
        "cron",
        hour=settings.archive_cron_hour,
        id="archival",
    )

    # SAM.gov opportunity sync (only if enabled and key configured)
    if settings.sam_sync_enabled and settings.sam_api_key:
        scheduler.add_job(
            sync_sam_opportunities,
            "interval",
            hours=settings.sam_sync_interval_hours,
            id="sam_sync",
        )
        logger.info(f"SAM.gov sync scheduled every {settings.sam_sync_interval_hours}h")

    scheduler.start()
    logger.info("Scheduler started.")

    # Warm up RAG: pre-load embedding model and ChromaDB collection in background
    async def _warmup_rag():
        try:
            from app.services import rag_service
            rag_service.get_embedding_model()
            rag_service.get_collection()
            logger.info("RAG warmup complete.")
        except Exception as e:
            logger.warning(f"RAG warmup skipped (install chromadb/fastembed): {e}")

    asyncio.create_task(_warmup_rag())

    yield

    scheduler.shutdown()
    logger.info("Scheduler shut down.")


app = FastAPI(title="Jehuty", version="0.1.0", lifespan=lifespan)

# CORS — allow Vite dev server and LAN access (personal-only, no auth needed)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Response time logging (Caching Strategy Action Spec — measure before deciding)
app.add_middleware(ResponseTimerMiddleware)

# Routers
app.include_router(agents.router)
app.include_router(analytics.router)
app.include_router(benchmarks.router)
app.include_router(chat.router)
app.include_router(neurons.router)
app.include_router(project.router)
app.include_router(tickets.router)
app.include_router(opportunities.router)


# WebSocket endpoint
@app.websocket("/ws/agents")
async def websocket_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            msg = await websocket.receive_text()
            if msg == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "jehuty"}


@app.post("/admin/restart")
async def restart_server():
    """Restart the backend server.

    Strategy: If running with --reload (dev mode), touch a watched file to trigger
    uvicorn's auto-reload. Otherwise, send SIGTERM after a brief delay so the
    response can return first. The process manager (systemd, nohup loop, etc.)
    is responsible for restarting the process.
    """
    # Check if uvicorn is running with --reload by looking for the reload watcher
    is_reload_mode = os.environ.get("WATCHFILES_FORCE_POLLING") is not None or \
        any("--reload" in arg for arg in getattr(os, '_argv', []))

    # Touch this file to trigger reload watcher (works in --reload mode)
    trigger_file = Path(__file__).parent / "_restart_trigger.py"
    trigger_file.write_text(f"# Restart triggered at {time.time()}\n")

    async def _delayed_kill():
        await asyncio.sleep(0.5)
        logger.info("Restart: sending SIGTERM to self (pid=%d)", os.getpid())
        os.kill(os.getpid(), signal.SIGTERM)

    # Also schedule a SIGTERM as fallback (in case --reload isn't active)
    asyncio.create_task(_delayed_kill())

    logger.info("Restart requested.")
    return {"status": "restarting", "message": "Server will restart momentarily."}


# Claude status proxy (cached 2 min)
_status_cache: dict = {"data": None, "ts": 0}

@app.get("/api/claude-status")
async def claude_status():
    now = time.time()
    if _status_cache["data"] and now - _status_cache["ts"] < 120:
        return _status_cache["data"]
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get("https://status.claude.com/history.atom")
            resp.raise_for_status()
        # Parse atom feed for recent incidents
        import re
        entries = re.findall(r"<entry>(.*?)</entry>", resp.text, re.DOTALL)
        incidents = []
        for entry in entries[:3]:
            title = re.search(r"<title>(.*?)</title>", entry)
            updated = re.search(r"<updated>(.*?)</updated>", entry)
            content = re.search(r"<content[^>]*>(.*?)</content>", entry, re.DOTALL)
            status = "unknown"
            if content:
                c = content.group(1)
                if "Resolved" in c:
                    status = "resolved"
                elif "Monitoring" in c:
                    status = "monitoring"
                elif "Identified" in c:
                    status = "identified"
                elif "Investigating" in c:
                    status = "investigating"
            incidents.append({
                "title": title.group(1) if title else "Unknown",
                "updated": updated.group(1) if updated else "",
                "status": status,
            })
        # If the most recent incident is resolved and older than 1 hour, all clear
        all_ok = len(incidents) == 0 or incidents[0]["status"] == "resolved"
        result = {"ok": all_ok, "incidents": incidents}
        _status_cache["data"] = result
        _status_cache["ts"] = now
        return result
    except Exception as e:
        logger.error(f"Failed to fetch Claude status: {e}")
        return {"ok": True, "incidents": [], "error": str(e)}


# Serve frontend static files if built
frontend_dist = Path(__file__).parent.parent.parent / "frontend" / "dist"
if frontend_dist.exists():
    # Mount assets at /assets so JS/CSS/images are served
    assets_dir = frontend_dist / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    # SPA catch-all: serve index.html for any non-API route
    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        # Try to serve the exact file first (e.g. vite.svg)
        file_path = frontend_dist / full_path
        if full_path and file_path.exists() and file_path.is_file():
            return FileResponse(str(file_path))
        return FileResponse(str(frontend_dist / "index.html"))
