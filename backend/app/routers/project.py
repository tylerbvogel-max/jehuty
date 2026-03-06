from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone
from app.database import get_db
from app.models import Project
from app.schemas import ProjectSelect, ProjectContext, ProjectContextFile

router = APIRouter(prefix="/project", tags=["project"])

CONTEXT_FILES = ["CLAUDE.md", ".claude/settings.json", "README.md", "ROLES.md"]


@router.post("/select", response_model=ProjectContext)
async def select_project(data: ProjectSelect, db: AsyncSession = Depends(get_db)):
    path = Path(data.path).expanduser().resolve()
    if not path.is_dir():
        raise HTTPException(status_code=400, detail=f"Directory not found: {path}")

    # Upsert project record
    result = await db.execute(select(Project).where(Project.path == str(path)))
    project = result.scalar_one_or_none()
    if project:
        project.last_used = datetime.now(timezone.utc)
    else:
        project = Project(path=str(path), name=path.name)
        db.add(project)
    await db.commit()

    # Scan for context files
    context_files = []
    for filename in CONTEXT_FILES:
        filepath = path / filename
        if filepath.exists() and filepath.is_file():
            try:
                content = filepath.read_text(encoding="utf-8")
                context_files.append(ProjectContextFile(
                    name=filename,
                    path=str(filepath),
                    content=content,
                ))
            except Exception:
                pass

    return ProjectContext(
        path=str(path),
        name=path.name,
        context_files=context_files,
    )


@router.get("/context")
async def get_recent_projects(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Project).order_by(Project.last_used.desc()).limit(10)
    )
    projects = result.scalars().all()
    return [{"path": p.path, "name": p.name, "last_used": p.last_used} for p in projects]
