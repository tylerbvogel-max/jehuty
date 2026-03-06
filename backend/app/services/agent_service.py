"""Agent lifecycle management and role CRUD.

CLI subprocess execution is delegated to cli_runner.py.
This module handles: role activation, agent status, skills management,
system prompt building, and exposes run_claude_cli as a convenience
wrapper that builds the system prompt before delegating.
"""
import asyncio
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import settings
from app.models import Agent, Conversation
from app.roles import ROLE_DISPLAY, ROLE_NAMES, VALID_ROLES
from app.ws_manager import ws_manager

# Re-export for backward compatibility — callers import these from agent_service
from app.services.cli_runner import CliResult, active_processes
from app.services import cli_runner

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Skills management
# ---------------------------------------------------------------------------

# Default skills per role — used as fallback if role_skills.json doesn't exist
_DEFAULT_ROLE_SKILLS: dict[str, list[str]] = {
    "ceo": ["ceo"],
    "cto": ["cto", "security", "claude-developer-platform"],
    "pm": ["pm", "documentation"],
    "engineer": ["engineer", "git-operations", "database", "debugging", "performance"],
    "qa": ["qa", "testing", "compliance-qa"],
    "designer": ["designer", "keybindings-help"],
    "growth": ["growth"],
    "sales": ["sales", "compliance-bd"],
    "ops-finance": ["ops-finance", "deployment", "compliance-audit", "compliance-operations", "compliance-contracts", "compliance-manufacturing"],
    "critic": ["critic"],
    "researcher": ["researcher", "compliance-design"],
    "orchestrator": ["orchestrator"],
    "dispatcher": ["dispatcher"],
    "agent-resources": ["agent-resources"],
}

def _jehuty_root() -> Path:
    return Path(__file__).parent.parent.parent.parent

def _role_skills_path() -> Path:
    return _jehuty_root() / "backend" / "role_skills.json"

def _load_role_skills() -> dict[str, list[str]]:
    p = _role_skills_path()
    if p.exists():
        try:
            return json.loads(p.read_text())
        except (json.JSONDecodeError, OSError):
            pass
    return dict(_DEFAULT_ROLE_SKILLS)

def _save_role_skills(data: dict[str, list[str]]) -> None:
    _role_skills_path().write_text(json.dumps(data, indent=2))

# Live skills mapping — loaded from disk (or defaults)
ROLE_SKILLS: dict[str, list[str]] = _load_role_skills()

def get_available_skills() -> list[str]:
    """Scan .claude/skills/ for all skill directories with a SKILL.md."""
    skills_dir = _jehuty_root() / ".claude" / "skills"
    if not skills_dir.exists():
        return []
    return sorted([d.name for d in skills_dir.iterdir() if d.is_dir() and (d / "SKILL.md").exists()])

def get_all_skill_mappings() -> dict[str, list[str]]:
    return dict(ROLE_SKILLS)

def update_role_skills(role_key: str, skills: list[str]) -> None:
    """Assign skills to a role. Skills can be shared across multiple Enders."""
    global ROLE_SKILLS
    ROLE_SKILLS[role_key] = skills
    _save_role_skills(ROLE_SKILLS)

# ---------------------------------------------------------------------------
# Agent CRUD
# ---------------------------------------------------------------------------

async def activate_role(db: AsyncSession, role: str, model_id: str = "claude-opus-4-6", project_dir: str | None = None) -> Agent:
    """Ensure a role config record exists. Returns the agent record."""
    existing = await get_agent_by_role(db, role)
    if existing:
        return existing

    name = ROLE_NAMES.get(role, role.title())
    agent = Agent(
        name=name,
        model_id=model_id,
        role=role,
        project_dir=project_dir,
    )
    db.add(agent)
    await db.commit()
    await db.refresh(agent)

    await ws_manager.broadcast({
        "type": "agent_status",
        "agent_id": agent.id,
        "role_key": role,
        "status": agent.status,
    })

    return agent


async def get_agent(db: AsyncSession, agent_id: str) -> Agent | None:
    return await db.get(Agent, agent_id)


async def get_agent_by_role(db: AsyncSession, role: str) -> Agent | None:
    result = await db.execute(
        select(Agent).where(Agent.role == role, Agent.status != "dismissed").order_by(Agent.created_at.desc()).limit(1)
    )
    return result.scalar_one_or_none()


async def get_all_agents(db: AsyncSession) -> list[Agent]:
    result = await db.execute(
        select(Agent).where(Agent.status != "dismissed").order_by(Agent.created_at.desc())
    )
    return list(result.scalars().all())


async def update_agent_model(db: AsyncSession, agent_id: str, model_id: str):
    agent = await db.get(Agent, agent_id)
    if not agent:
        return None
    agent.model_id = model_id
    agent.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await ws_manager.broadcast({
        "type": "agent_model_change",
        "agent_id": agent_id,
        "role_key": agent.role,
        "model_id": model_id,
    })
    return agent


async def update_agent_max_tokens(db: AsyncSession, agent_id: str, max_output_tokens: int):
    agent = await db.get(Agent, agent_id)
    if not agent:
        return None
    agent.max_output_tokens = max_output_tokens
    agent.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await ws_manager.broadcast({
        "type": "agent_max_tokens_change",
        "agent_id": agent_id,
        "role_key": agent.role,
        "max_output_tokens": max_output_tokens,
    })
    return agent


async def update_agent_status(db: AsyncSession, agent_id: str, status: str):
    agent = await db.get(Agent, agent_id)
    if agent:
        agent.status = status
        agent.updated_at = datetime.now(timezone.utc)
        await db.commit()
        await ws_manager.broadcast({
            "type": "agent_status",
            "agent_id": agent_id,
            "role_key": agent.role,
            "status": status,
        })

# ---------------------------------------------------------------------------
# System prompt building
# ---------------------------------------------------------------------------

def _load_skill_content(jehuty_root: Path, skill_key: str) -> str | None:
    """Load a single skill file, stripping YAML frontmatter."""
    skill_file = jehuty_root / ".claude" / "skills" / skill_key / "SKILL.md"
    if not skill_file.exists():
        return None
    content = skill_file.read_text()
    # Strip YAML frontmatter
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            return parts[2].strip()
    return content.strip()


def _build_system_prompt_legacy(role_key: str, max_output_tokens: int = 0) -> str | None:
    """Legacy: Build a system prompt from ALL skill files assigned to a role.

    Used as fallback when neuron graph has no decomposed neurons for the
    role's skills. Loads entire SKILL.md files.
    """
    if not role_key:
        return None

    role_label = ROLE_DISPLAY.get(role_key, role_key)
    frame_name = ROLE_NAMES.get(role_key, role_key)
    jehuty_root = Path(__file__).parent.parent.parent.parent

    # Get all skills for this role; fall back to just the primary role skill
    skill_keys = ROLE_SKILLS.get(role_key, [role_key])

    # Load primary skill (first in list, should match role_key)
    primary_key = skill_keys[0] if skill_keys else role_key
    primary_doc = _load_skill_content(jehuty_root, primary_key)

    if not primary_doc:
        # Fallback to playbook roles
        role_file = jehuty_root / "playbook" / "roles" / f"{role_key}.md"
        if role_file.exists():
            primary_doc = role_file.read_text()

    prompt = f"You are {frame_name}, the {role_label} in the Jehuty multi-agent system.\n\n{primary_doc or ''}"

    # Append cross-cutting skills (skip the primary, it's already included)
    for skill_name in skill_keys[1:]:
        skill_content = _load_skill_content(jehuty_root, skill_name)
        if skill_content:
            prompt += f"\n\n---\n\n## Additional Skill: {skill_name}\n\n{skill_content}"

    if max_output_tokens > 0:
        approx_words = int(max_output_tokens * 0.75)
        prompt += (
            f"\n\nKeep your response under approximately {max_output_tokens} tokens "
            f"(~{approx_words} words). Be concise and direct."
        )

    return prompt

# ---------------------------------------------------------------------------
# CLI invocation (delegates to cli_runner)
# ---------------------------------------------------------------------------

async def run_claude_cli(
    session_uuid: str,
    role_key: str | None,
    message: str,
    model: str,
    is_first_message: bool,
    max_output_tokens: int = 0,
    project_dir: str | None = None,
    db: AsyncSession | None = None,
    retrieval_mode: str | None = None,
) -> CliResult:
    """Run claude CLI — builds system prompt, then delegates to cli_runner.

    retrieval_mode controls context selection strategy:
    - "legacy": skip neurons, use flat SKILL.md loading
    - "neuron": biomimetic activation scoring only (original behavior)
    - "rag": pure vector RAG retrieval via ChromaDB (no learning signal)
    - "hybrid": RAG retrieval + neuron activation re-ranking (best of both)
    - "auto" (default): hybrid if indexed, else neuron, else legacy

    Returns CliResult and, as a side-effect when using neurons, records
    neuron firings for the learning loop.
    """
    mode = retrieval_mode or "auto"
    system_prompt = None
    selected_neuron_ids: list[str] = []

    if role_key:
        skill_keys = ROLE_SKILLS.get(role_key, [role_key])

        # Determine effective retrieval strategy
        if mode == "legacy":
            system_prompt = _build_system_prompt_legacy(role_key, max_output_tokens)

        elif mode == "rag" and db:
            from app.services import rag_service, neuron_service
            neurons = await rag_service.select_neurons_via_rag(
                db, role_key, message, skill_keys,
            )
            if neurons:
                system_prompt = await neuron_service.compose_neuron_prompt(
                    db, neurons, role_key, max_output_tokens,
                )
                selected_neuron_ids = [n.id for n in neurons]
                logger.info(
                    f"RAG prompt for {role_key}: {len(neurons)} neurons selected"
                )

        elif mode == "hybrid" and db:
            from app.services import rag_service, neuron_service
            neurons = await rag_service.select_neurons_hybrid(
                db, role_key, message, skill_keys,
            )
            if neurons:
                system_prompt = await neuron_service.compose_neuron_prompt(
                    db, neurons, role_key, max_output_tokens,
                )
                selected_neuron_ids = [n.id for n in neurons]
                logger.info(
                    f"Hybrid prompt for {role_key}: {len(neurons)} neurons selected"
                )

        elif mode == "neuron" and db:
            from app.services import neuron_service
            neurons = await neuron_service.select_neurons_for_task(
                db, role_key, message, skill_keys,
            )
            if neurons:
                system_prompt = await neuron_service.compose_neuron_prompt(
                    db, neurons, role_key, max_output_tokens,
                )
                selected_neuron_ids = [n.id for n in neurons]
                logger.info(
                    f"Neuron prompt for {role_key}: {len(neurons)} neurons selected"
                )

        elif mode == "auto" and db:
            # Auto: hybrid if indexed, else neuron, else legacy
            from app.services import rag_service, neuron_service
            if rag_service.is_indexed():
                neurons = await rag_service.select_neurons_hybrid(
                    db, role_key, message, skill_keys,
                )
                if neurons:
                    system_prompt = await neuron_service.compose_neuron_prompt(
                        db, neurons, role_key, max_output_tokens,
                    )
                    selected_neuron_ids = [n.id for n in neurons]
                    logger.info(
                        f"Auto-hybrid prompt for {role_key}: {len(neurons)} neurons selected"
                    )

            if not system_prompt:
                neurons = await neuron_service.select_neurons_for_task(
                    db, role_key, message, skill_keys,
                )
                if neurons:
                    system_prompt = await neuron_service.compose_neuron_prompt(
                        db, neurons, role_key, max_output_tokens,
                    )
                    selected_neuron_ids = [n.id for n in neurons]
                    logger.info(
                        f"Auto-neuron prompt for {role_key}: {len(neurons)} neurons selected"
                    )

        # Final fallback to legacy if nothing else worked
        if not system_prompt:
            system_prompt = _build_system_prompt_legacy(role_key, max_output_tokens)

    result = await cli_runner.run_claude_cli(
        session_uuid=session_uuid,
        role_key=role_key,
        message=message,
        model=model,
        is_first_message=is_first_message,
        max_output_tokens=max_output_tokens,
        project_dir=project_dir,
        system_prompt=system_prompt,
    )

    # Record neuron firings if we used the neuron graph
    if db and selected_neuron_ids:
        from app.services import neuron_service
        token_count = (result.input_tokens or 0) + (result.output_tokens or 0)
        try:
            await neuron_service.record_firing(
                db,
                neuron_ids=selected_neuron_ids,
                session_id=session_uuid,
                context_type="direct_chat",
                message=message,
                token_count=token_count,
            )
            await neuron_service.maybe_consolidate(db)
            await db.commit()
        except Exception as e:
            logger.warning(f"Failed to record neuron firing: {e}")

    return result

# ---------------------------------------------------------------------------
# Agent lifecycle (dismiss / stop)
# ---------------------------------------------------------------------------

async def dismiss_agent(db: AsyncSession, agent_id: str) -> bool:
    """Soft-delete a role config (status=dismissed)."""
    agent = await db.get(Agent, agent_id)
    if not agent:
        return False

    # Stop any active process for this role
    proc_id = agent.role or agent_id
    proc = active_processes.get(proc_id)
    if proc and proc.returncode is None:
        proc.terminate()
        try:
            await asyncio.wait_for(proc.wait(), timeout=5)
        except asyncio.TimeoutError:
            proc.kill()
        active_processes.pop(proc_id, None)

    agent.status = "dismissed"
    agent.updated_at = datetime.now(timezone.utc)
    await db.commit()

    await ws_manager.broadcast({
        "type": "agent_dismissed",
        "agent_id": agent_id,
        "role_key": agent.role,
    })
    return True


async def dismiss_all_agents(db: AsyncSession) -> int:
    agents = await get_all_agents(db)
    count = 0
    for agent in agents:
        if await dismiss_agent(db, agent.id):
            count += 1
    return count


async def stop_agent(db: AsyncSession, agent_id: str) -> bool:
    agent = await db.get(Agent, agent_id)
    if not agent:
        return False

    proc_id = agent.role or agent_id
    proc = active_processes.get(proc_id)
    if proc and proc.returncode is None:
        proc.terminate()
        try:
            await asyncio.wait_for(proc.wait(), timeout=5)
        except asyncio.TimeoutError:
            proc.kill()
        active_processes.pop(proc_id, None)

    await update_agent_status(db, agent_id, "idle")
    return True
