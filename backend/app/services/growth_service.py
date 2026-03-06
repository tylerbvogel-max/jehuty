import logging
import re
from datetime import datetime, timezone
from pathlib import Path
from sqlalchemy import select
from app.database import async_session
from app.models import Ticket, TicketComment, TicketTaggedRole, SkillUsage
from app.ws_manager import ws_manager

logger = logging.getLogger(__name__)

SKILLS_DIR = Path(__file__).parent.parent.parent.parent / ".claude" / "skills"

ROLE_NAMES: dict[str, str] = {
    "ceo": "Jehuty", "cto": "Anubis", "pm": "Nephtis",
    "engineer": "Inhert", "qa": "Dolores", "designer": "Hathor",
    "growth": "Zakat", "sales": "Tyrant", "ops-finance": "Isis",
    "critic": "Neith", "researcher": "Anubis", "orchestrator": "Aumaan",
    "dispatcher": "Ardjet", "agent-resources": "Testament",
}

REVIEW_PROMPT = """You are Testament, reviewing a completed ticket for skill growth.

Ticket: {title}
Description: {description}
Resolution: {resolution}
Participants: {roles_list}

Full discussion:
{all_comments}

For EACH participating role, extract:
### {role_headers}

For each role section, provide:
**Strengths:** What this Ender did well (specific, actionable)
**Improvements:** What could be better next time
**Learning:** One concise paragraph summarizing the key takeaway for this Ender's expertise growth
"""


async def run_post_resolution_review(ticket_id: str):
    """Run Testament's post-resolution review and update SKILL.md files."""
    from app.services import agent_service, session_service

    try:
        async with async_session() as db:
            ticket = await db.get(Ticket, ticket_id)
            if not ticket:
                logger.error(f"Growth review: ticket {ticket_id} not found")
                return

            # Load comments
            result = await db.execute(
                select(TicketComment)
                .where(TicketComment.ticket_id == ticket_id)
                .order_by(TicketComment.created_at)
            )
            comments = list(result.scalars().all())

            # Load tagged roles
            result = await db.execute(
                select(TicketTaggedRole)
                .where(TicketTaggedRole.ticket_id == ticket_id)
            )
            tagged = list(result.scalars().all())
            participating_roles = [t.role for t in tagged]

            if not participating_roles:
                logger.info(f"Growth review: no participants for ticket {ticket_id}")
                return

            # Format comments
            comment_lines = []
            for c in comments:
                role_name = ROLE_NAMES.get(c.from_role, c.from_role) if c.from_role else "User"
                round_label = f" [Round {c.debate_round + 1}]" if c.debate_round is not None else ""
                comment_lines.append(f"--- {role_name} ({c.from_role or 'user'}){round_label} ---\n{c.content}")

            all_comments_text = "\n\n".join(comment_lines) if comment_lines else "No comments."
            roles_list = ", ".join(f"{ROLE_NAMES.get(r, r)} ({r})" for r in participating_roles)
            role_headers = "\n### ".join(f"{r}" for r in participating_roles)

            review_prompt = REVIEW_PROMPT.format(
                title=ticket.title,
                description=ticket.description,
                resolution=ticket.resolution or "(no resolution text)",
                roles_list=roles_list,
                all_comments=all_comments_text,
                role_headers=role_headers,
            )

            # Ensure agent-resources is activated
            agent = await agent_service.get_agent_by_role(db, "agent-resources")
            if not agent:
                agent = await agent_service.activate_role(db, "agent-resources")

            session_uuid = agent.session_uuid
            is_first = agent.message_count == 0

        # Run CLI as Testament
        response_text = await agent_service.run_claude_cli(
            session_uuid,
            "agent-resources",
            review_prompt,
            "claude-haiku-4-5-20251001",  # Use haiku for growth reviews
            is_first,
        )

        async with async_session() as db:
            await session_service.increment_agent_message_count(db, "agent-resources")

            # Store Testament's review as a comment on the ticket
            review_comment = TicketComment(
                ticket_id=ticket_id,
                from_role="agent-resources",
                content=response_text,
            )
            db.add(review_comment)

            # Log skill usage
            db.add(SkillUsage(
                role_key="agent-resources",
                context_type="growth_review",
                context_id=ticket_id,
                model_used="claude-haiku-4-5-20251001",
            ))
            await db.commit()

        # Parse response and update SKILL.md files
        _update_skill_files(response_text, participating_roles, ticket.title)

        await ws_manager.broadcast({
            "type": "ticket_change",
            "action": "growth_review_complete",
            "ticket_id": ticket_id,
        })
        logger.info(f"Growth review complete for ticket {ticket_id}")

    except Exception as e:
        logger.error(f"Growth review failed for ticket {ticket_id}: {e}")


def _update_skill_files(review_text: str, roles: list[str], ticket_title: str):
    """Parse Testament's review and append growth log entries to SKILL.md files."""
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    for role_key in roles:
        # Extract the learning text for this role
        learning = _extract_learning(review_text, role_key)
        if not learning:
            logger.info(f"No learning extracted for {role_key}")
            continue

        skill_path = SKILLS_DIR / role_key / "SKILL.md"
        if not skill_path.exists():
            logger.warning(f"SKILL.md not found for {role_key} at {skill_path}")
            continue

        try:
            content = skill_path.read_text()

            # Ensure Growth Log section exists
            if "## Growth Log" not in content:
                content = content.rstrip() + "\n\n## Growth Log\n"

            # Append entry
            entry = f"\n### {today} — {ticket_title}\n{learning}\n"
            content += entry

            skill_path.write_text(content)
            logger.info(f"Updated SKILL.md growth log for {role_key}")

        except Exception as e:
            logger.error(f"Failed to update SKILL.md for {role_key}: {e}")


def _extract_learning(review_text: str, role_key: str) -> str | None:
    """Extract the **Learning:** text for a specific role from Testament's review."""
    # Look for ### role_key section, then find **Learning:** within it
    pattern = rf"###\s*{re.escape(role_key)}.*?(?=###|\Z)"
    match = re.search(pattern, review_text, re.DOTALL | re.IGNORECASE)
    if not match:
        return None

    section = match.group(0)

    # Extract **Learning:** content
    learning_match = re.search(
        r"\*\*Learning:\*\*\s*(.*?)(?=\*\*[A-Z]|\Z)",
        section,
        re.DOTALL,
    )
    if learning_match:
        return learning_match.group(1).strip()

    return None
