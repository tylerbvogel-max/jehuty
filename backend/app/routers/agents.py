from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.config import MODEL_INFO, VALID_MODEL_IDS
from app.schemas import RoleActivate, AgentUpdate, AgentResponse, ModelInfoResponse, RoleSkillsUpdate, VALID_ROLES
from app.services import agent_service, reflect_service

router = APIRouter(prefix="/agents", tags=["agents"])


# --- Model catalog endpoint ---

@router.get("/models/", response_model=dict[str, ModelInfoResponse])
async def list_models():
    """Return all available models with pricing and metadata."""
    return MODEL_INFO


# --- Role-based endpoints ---

@router.post("/roles/activate", response_model=AgentResponse)
async def activate_role(data: RoleActivate, db: AsyncSession = Depends(get_db)):
    if data.role not in VALID_ROLES:
        raise HTTPException(status_code=400, detail=f"Invalid role: {data.role}")
    if data.model_id not in VALID_MODEL_IDS:
        raise HTTPException(status_code=400, detail=f"Invalid model_id: {data.model_id}. Valid: {VALID_MODEL_IDS}")
    agent = await agent_service.activate_role(db, data.role, data.model_id, data.project_dir)
    return agent


@router.get("/roles/", response_model=list[AgentResponse])
async def list_roles(db: AsyncSession = Depends(get_db)):
    return await agent_service.get_all_agents(db)


@router.get("/roles/{role_key}", response_model=AgentResponse)
async def get_role(role_key: str, db: AsyncSession = Depends(get_db)):
    if role_key not in VALID_ROLES:
        raise HTTPException(status_code=400, detail=f"Invalid role: {role_key}")
    agent = await agent_service.get_agent_by_role(db, role_key)
    if not agent:
        raise HTTPException(status_code=404, detail="Role not activated")
    return agent


@router.patch("/roles/{role_key}", response_model=AgentResponse)
async def update_role(role_key: str, data: AgentUpdate, db: AsyncSession = Depends(get_db)):
    agent = await agent_service.get_agent_by_role(db, role_key)
    if not agent:
        raise HTTPException(status_code=404, detail="Role not activated")
    if data.model_id is not None:
        if data.model_id not in VALID_MODEL_IDS:
            raise HTTPException(status_code=400, detail=f"Invalid model_id: {data.model_id}")
        agent = await agent_service.update_agent_model(db, agent.id, data.model_id)
    if data.max_output_tokens is not None:
        if data.max_output_tokens < 0:
            raise HTTPException(status_code=400, detail="Invalid max_output_tokens")
        agent = await agent_service.update_agent_max_tokens(db, agent.id, data.max_output_tokens)
    return agent


@router.delete("/roles/{role_key}")
async def deactivate_role(role_key: str, db: AsyncSession = Depends(get_db)):
    agent = await agent_service.get_agent_by_role(db, role_key)
    if not agent:
        raise HTTPException(status_code=404, detail="Role not activated")
    await agent_service.dismiss_agent(db, agent.id)
    return {"status": "deactivated"}


# --- Skills management endpoints ---

@router.get("/skills/")
async def list_skills():
    """Return all available skills and current role mappings."""
    available = agent_service.get_available_skills()
    mappings = agent_service.get_all_skill_mappings()
    return {"available_skills": available, "role_skills": mappings}


@router.put("/roles/{role_key}/skills")
async def set_role_skills(role_key: str, data: RoleSkillsUpdate):
    if role_key not in VALID_ROLES:
        raise HTTPException(status_code=400, detail=f"Invalid role: {role_key}")
    agent_service.update_role_skills(role_key, data.skills)
    return {"role": role_key, "skills": data.skills}


@router.get("/skills/{skill_id}/content")
async def get_skill_content(skill_id: str):
    """Return the full SKILL.md content for a given skill."""
    # Sanitize skill_id to prevent path traversal
    if ".." in skill_id or "/" in skill_id or "\\" in skill_id:
        raise HTTPException(status_code=400, detail="Invalid skill ID")

    # Look in .claude/skills/{skill_id}/SKILL.md
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    skill_path = project_root / ".claude" / "skills" / skill_id / "SKILL.md"

    if not skill_path.exists():
        raise HTTPException(status_code=404, detail=f"Skill file not found: {skill_id}")

    content = skill_path.read_text(encoding="utf-8")
    return {"skill_id": skill_id, "content": content}


# --- Legacy agent endpoints (backwards compat) ---

@router.get("/", response_model=list[AgentResponse])
async def list_agents(db: AsyncSession = Depends(get_db)):
    return await agent_service.get_all_agents(db)


@router.get("/{agent_id}", response_model=AgentResponse)
async def get_agent(agent_id: str, db: AsyncSession = Depends(get_db)):
    agent = await agent_service.get_agent(db, agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent


@router.patch("/{agent_id}", response_model=AgentResponse)
async def update_agent(agent_id: str, data: AgentUpdate, db: AsyncSession = Depends(get_db)):
    agent = await agent_service.get_agent(db, agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    if data.model_id is not None:
        if data.model_id not in VALID_MODEL_IDS:
            raise HTTPException(status_code=400, detail=f"Invalid model_id: {data.model_id}")
        agent = await agent_service.update_agent_model(db, agent.id, data.model_id)
    if data.max_output_tokens is not None:
        if data.max_output_tokens < 0:
            raise HTTPException(status_code=400, detail="Invalid max_output_tokens")
        agent = await agent_service.update_agent_max_tokens(db, agent.id, data.max_output_tokens)
    return agent


@router.post("/{agent_id}/stop")
async def stop_agent(agent_id: str, db: AsyncSession = Depends(get_db)):
    agent = await agent_service.get_agent(db, agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    await agent_service.stop_agent(db, agent_id)
    return {"status": "stopped"}


@router.delete("/{agent_id}")
async def dismiss_agent(agent_id: str, db: AsyncSession = Depends(get_db)):
    agent = await agent_service.get_agent(db, agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    await agent_service.dismiss_agent(db, agent.id)
    return {"status": "dismissed"}


@router.delete("/")
async def dismiss_all_agents(db: AsyncSession = Depends(get_db)):
    count = await agent_service.dismiss_all_agents(db)
    return {"status": "dismissed", "count": count}


@router.post("/{agent_id}/reflect")
async def self_reflect(agent_id: str, db: AsyncSession = Depends(get_db)):
    try:
        response = await reflect_service.self_reflect(db, agent_id)
        return {"status": "completed", "response": response}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
