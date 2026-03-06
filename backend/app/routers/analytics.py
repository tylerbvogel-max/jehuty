import json
import logging
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Agent, Message, SkillUsage

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/analytics", tags=["analytics"])

JSONL_DIR = Path.home() / ".claude" / "projects" / ("-" + str(Path.home() / "Projects" / "jehuty").replace("/", "-").lstrip("-"))


# ─── Skill Usage Analytics (new) ─────────────────────────────────────────────

@router.get("/skill-usage")
async def get_skill_usage(
    days: int = Query(default=14, ge=1, le=90),
    db: AsyncSession = Depends(get_db),
):
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)

    result = await db.execute(
        select(SkillUsage).where(SkillUsage.created_at >= cutoff)
    )
    entries = list(result.scalars().all())

    # Build per-skill summary
    skill_totals: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for e in entries:
        skill_totals[e.role_key][e.context_type] += 1

    skills = []
    for role_key, by_context in sorted(skill_totals.items()):
        total = sum(by_context.values())
        skills.append({
            "role_key": role_key,
            "total": total,
            "by_context": dict(by_context),
        })

    # Build daily breakdown
    daily_map: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for e in entries:
        day = e.created_at.strftime("%Y-%m-%d")
        daily_map[day][e.role_key] += 1

    # Generate all days in range
    now = datetime.now(timezone.utc)
    cursor = cutoff.replace(hour=0, minute=0, second=0, microsecond=0)
    daily = []
    while cursor <= now:
        day_str = cursor.strftime("%Y-%m-%d")
        day_entries = [
            {"role_key": rk, "count": cnt}
            for rk, cnt in daily_map.get(day_str, {}).items()
        ]
        daily.append({"date": day_str, "entries": day_entries})
        cursor += timedelta(days=1)

    return {"skills": skills, "daily": daily}


# ─── Token Matrix (Ender × Model bubble grid) ────────────────────────────────

@router.get("/context-usage")
async def get_context_usage(db: AsyncSession = Depends(get_db)):
    """
    Return the current context window usage per role.
    Uses input_tokens from the last assistant message for each role
    as a proxy for how much of the context window is consumed.
    """
    from sqlalchemy import and_

    # Subquery: max message ID per role_context for assistant messages
    subq = (
        select(
            Message.role_context,
            func.max(Message.id).label("max_id"),
        )
        .where(
            Message.role == "assistant",
            Message.role_context.isnot(None),
            Message.input_tokens.isnot(None),
        )
        .group_by(Message.role_context)
        .subquery()
    )

    result = await db.execute(
        select(
            Message.role_context,
            Message.input_tokens,
            Message.output_tokens,
            Message.cache_read_tokens,
            Message.cache_creation_tokens,
            Message.model_used,
        ).join(
            subq,
            and_(
                Message.role_context == subq.c.role_context,
                Message.id == subq.c.max_id,
            ),
        )
    )
    rows = result.all()

    usage = {}
    for row in rows:
        usage[row.role_context] = {
            "input_tokens": row.input_tokens or 0,
            "output_tokens": row.output_tokens or 0,
            "cache_read_tokens": row.cache_read_tokens or 0,
            "cache_creation_tokens": row.cache_creation_tokens or 0,
            "model": row.model_used,
        }

    return {"usage": usage}


@router.get("/token-matrix")
async def get_token_matrix(
    days: int = Query(default=30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """
    Return token usage aggregated by (role_context, model_used).
    Used to power the Ender × Model bubble grid in the analytics view.
    """
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)

    result = await db.execute(
        select(
            Message.role_context,
            Message.model_used,
            func.coalesce(func.sum(Message.input_tokens), 0).label("input_tokens"),
            func.coalesce(func.sum(Message.output_tokens), 0).label("output_tokens"),
            func.count(Message.id).label("message_count"),
        )
        .where(
            Message.created_at >= cutoff,
            Message.role_context.isnot(None),
            Message.model_used.isnot(None),
            Message.role == "assistant",
        )
        .group_by(Message.role_context, Message.model_used)
    )
    rows = result.all()

    cells = [
        {
            "role": row.role_context,
            "model": row.model_used,
            "input_tokens": int(row.input_tokens),
            "output_tokens": int(row.output_tokens),
            "total_tokens": int(row.input_tokens) + int(row.output_tokens),
            "messages": int(row.message_count),
        }
        for row in rows
    ]

    # Derive sorted axis lists from the data
    roles = sorted({c["role"] for c in cells})
    models = sorted({c["model"] for c in cells})

    return {"cells": cells, "roles": roles, "models": models}


# ─── Token Usage (deprecated — kept for backwards compat) ────────────────────

def parse_session_usage(
    session_uuid: str, cutoff: datetime, granularity: str = "day",
) -> dict[str, dict[str, int]]:
    """Parse a JSONL session file and return usage grouped by time bucket."""
    path = JSONL_DIR / f"{session_uuid}.jsonl"
    if not path.exists():
        return {}

    usage_by_bucket: dict[str, dict[str, int]] = defaultdict(
        lambda: {"input_tokens": 0, "output_tokens": 0}
    )

    try:
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue

                if entry.get("type") != "assistant":
                    continue

                timestamp_str = entry.get("timestamp")
                usage = entry.get("message", {}).get("usage")
                if not timestamp_str or not usage:
                    continue

                ts = datetime.fromisoformat(timestamp_str.replace("Z", "+00:00"))
                if ts < cutoff:
                    continue

                if granularity == "hour":
                    bucket = ts.strftime("%Y-%m-%dT%H:00")
                else:
                    bucket = ts.strftime("%Y-%m-%d")

                usage_by_bucket[bucket]["input_tokens"] += (
                    usage.get("input_tokens", 0)
                    + usage.get("cache_creation_input_tokens", 0)
                    + usage.get("cache_read_input_tokens", 0)
                )
                usage_by_bucket[bucket]["output_tokens"] += usage.get("output_tokens", 0)
    except Exception:
        logger.exception("Failed to parse session file %s", path)

    return dict(usage_by_bucket)


@router.get("/token-usage")
async def get_token_usage(
    days: int = Query(default=14, ge=1, le=90),
    granularity: str = Query(default="day", pattern="^(day|hour)$"),
    db: AsyncSession = Depends(get_db),
):
    """Deprecated: Use /analytics/skill-usage instead."""
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)

    result = await db.execute(select(Agent))
    agents = result.scalars().all()

    all_sessions: list[str] = []
    if JSONL_DIR.exists():
        all_sessions = [f.stem for f in JSONL_DIR.glob("*.jsonl")]

    agent_list = []
    seen_ids: set[str] = set()
    bucket_agent_usage: dict[str, dict[str, dict[str, int]]] = defaultdict(dict)

    for session_uuid in all_sessions:
        usage_by_bucket = parse_session_usage(session_uuid, cutoff, granularity)
        if not usage_by_bucket:
            continue

        # Try to find the agent — but agents no longer have session_uuid
        # This endpoint is deprecated and may return empty
        continue

    now = datetime.now(timezone.utc)
    all_buckets: list[str] = []
    if granularity == "hour":
        cursor = cutoff.replace(minute=0, second=0, microsecond=0)
        while cursor <= now:
            all_buckets.append(cursor.strftime("%Y-%m-%dT%H:00"))
            cursor += timedelta(hours=1)
    else:
        cursor = cutoff.replace(hour=0, minute=0, second=0, microsecond=0)
        while cursor <= now:
            all_buckets.append(cursor.strftime("%Y-%m-%d"))
            cursor += timedelta(days=1)

    days_list = []
    for bucket in all_buckets:
        usage = []
        for agent_id, tokens in bucket_agent_usage.get(bucket, {}).items():
            usage.append({
                "agent_id": agent_id,
                "input_tokens": tokens["input_tokens"],
                "output_tokens": tokens["output_tokens"],
            })
        days_list.append({"date": bucket, "usage": usage})

    return {"agents": agent_list, "days": days_list}


# ─── Testament Evaluation ────────────────────────────────────────────────────

class EvaluateRequest(BaseModel):
    days: int = 14


@router.post("/evaluate")
async def evaluate_skills(
    req: EvaluateRequest,
    db: AsyncSession = Depends(get_db),
):
    """Have Testament evaluate recent skill usage patterns."""
    from app.services import agent_service, session_service, router_service

    cutoff = datetime.now(timezone.utc) - timedelta(days=req.days)

    result = await db.execute(
        select(SkillUsage).where(SkillUsage.created_at >= cutoff)
    )
    entries = list(result.scalars().all())

    if not entries:
        return {"evaluation": "No skill usage data found for the selected period."}

    # Build summary
    skill_totals: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for e in entries:
        skill_totals[e.role_key][e.context_type] += 1

    summary_lines = [f"Skill usage summary for the last {req.days} days:\n"]
    for role_key, by_context in sorted(skill_totals.items()):
        total = sum(by_context.values())
        ctx_parts = [f"{k}: {v}" for k, v in by_context.items()]
        summary_lines.append(f"- {role_key}: {total} total ({', '.join(ctx_parts)})")

    summary_text = "\n".join(summary_lines)

    prompt = (
        "You are Testament, evaluating the Jehuty Ender team's recent activity.\n\n"
        f"{summary_text}\n\n"
        "Provide a brief evaluation:\n"
        "1. Which Enders are most/least active and why that matters\n"
        "2. Are debate activities balanced across roles?\n"
        "3. Any recommendations for better team utilization\n"
        "Be concise and actionable."
    )

    # Ensure agent-resources role is activated
    agent = await agent_service.get_agent_by_role(db, "agent-resources")
    if not agent:
        agent = await agent_service.activate_role(db, "agent-resources")

    session_uuid = agent.session_uuid
    is_first = agent.message_count == 0

    try:
        response = await agent_service.run_claude_cli(
            session_uuid,
            "agent-resources",
            prompt,
            "claude-haiku-4-5-20251001",  # Use haiku for evaluation
            is_first,
        )
        await session_service.increment_agent_message_count(db, "agent-resources")

        # Log skill usage
        db.add(SkillUsage(role_key="agent-resources", context_type="growth_review", model_used="claude-haiku-4-5-20251001"))
        await db.commit()

        return {"evaluation": response}
    except Exception as e:
        logger.error(f"Testament evaluation failed: {e}")
        return {"evaluation": f"Evaluation failed: {str(e)}"}
