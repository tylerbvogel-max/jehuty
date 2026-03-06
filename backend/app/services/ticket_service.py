import asyncio
import logging
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, joinedload
from app.models import Ticket, TicketTaggedRole, TicketComment, TicketActivity, SkillUsage
from app.schemas import (
    TicketCreate, TicketUpdate, TicketCommentCreate,
    VALID_TICKET_TYPES, VALID_PRIORITIES, VALID_TICKET_STATUSES, VALID_ROLES,
)
from app.ws_manager import ws_manager
from app.database import async_session

logger = logging.getLogger(__name__)

ROLE_NAMES: dict[str, str] = {
    "ceo": "Jehuty", "cto": "Anubis", "pm": "Nephtis",
    "engineer": "Inhert", "qa": "Dolores", "designer": "Hathor",
    "growth": "Zakat", "sales": "Tyrant", "ops-finance": "Isis",
    "critic": "Neith", "researcher": "Anubis", "orchestrator": "Aumaan",
    "dispatcher": "Ardjet", "agent-resources": "Testament",
}


def _ticket_query():
    """Base query that eagerly loads tagged_roles and comments."""
    return select(Ticket).options(
        selectinload(Ticket.tagged_roles),
        selectinload(Ticket.comments),
    )


async def _log_activity(
    db: AsyncSession,
    ticket_id: str,
    action_type: str,
    actor_role: str | None = None,
    old_value: str | None = None,
    new_value: str | None = None,
    detail: str | None = None,
) -> TicketActivity:
    """Record an activity event and broadcast via WebSocket."""
    activity = TicketActivity(
        ticket_id=ticket_id,
        action_type=action_type,
        actor_role=actor_role,
        old_value=old_value,
        new_value=new_value,
        detail=detail,
    )
    db.add(activity)
    await db.flush()

    await ws_manager.broadcast({
        "type": "ticket_activity",
        "activity_id": activity.id,
        "ticket_id": ticket_id,
        "action_type": action_type,
        "actor_role": actor_role,
    })

    return activity


async def create_ticket(db: AsyncSession, data: TicketCreate) -> Ticket:
    ticket = Ticket(
        title=data.title,
        description=data.description,
        ticket_type=data.ticket_type,
        priority=data.priority,
        from_role=data.from_role,
        to_role=data.to_role,
    )
    db.add(ticket)
    await db.flush()

    for role in data.tagged_roles:
        if role in VALID_ROLES:
            tag = TicketTaggedRole(ticket_id=ticket.id, role=role)
            db.add(tag)

    await db.commit()

    await _log_activity(db, ticket.id, "created", actor_role=data.from_role, detail=ticket.title)
    await db.commit()

    result = await db.execute(_ticket_query().where(Ticket.id == ticket.id))
    ticket = result.scalar_one()

    await ws_manager.broadcast({
        "type": "ticket_change",
        "action": "created",
        "ticket_id": ticket.id,
    })
    logger.info(f"Ticket created: {ticket.id} — {ticket.title}")

    # If 2+ tagged roles, auto-start debate; otherwise just notify
    if len(data.tagged_roles) >= 2:
        from app.services import debate_service
        asyncio.create_task(debate_service.start_ticket_debate(ticket.id, data.tagged_roles))
    elif data.tagged_roles:
        asyncio.create_task(_notify_tagged_agents(
            ticket.id, ticket.title, ticket.description, ticket.priority,
            ticket.ticket_type, ticket.from_role, data.tagged_roles,
        ))

    return ticket


async def get_all_tickets(
    db: AsyncSession,
    status: str | None = None,
    priority: str | None = None,
    ticket_type: str | None = None,
    to_role: str | None = None,
    tagged_role: str | None = None,
) -> list[Ticket]:
    stmt = _ticket_query().order_by(desc(Ticket.created_at))
    if status:
        stmt = stmt.where(Ticket.status == status)
    if priority:
        stmt = stmt.where(Ticket.priority == priority)
    if ticket_type:
        stmt = stmt.where(Ticket.ticket_type == ticket_type)
    if to_role:
        stmt = stmt.where(Ticket.to_role == to_role)
    if tagged_role:
        stmt = stmt.where(
            Ticket.id.in_(
                select(TicketTaggedRole.ticket_id).where(TicketTaggedRole.role == tagged_role)
            )
        )
    result = await db.execute(stmt)
    return list(result.scalars().unique().all())


async def get_ticket(db: AsyncSession, ticket_id: str) -> Ticket | None:
    result = await db.execute(_ticket_query().where(Ticket.id == ticket_id))
    return result.scalar_one_or_none()


async def update_ticket(db: AsyncSession, ticket_id: str, data: TicketUpdate) -> Ticket | None:
    ticket = await get_ticket(db, ticket_id)
    if not ticket:
        return None

    actor = data.actor_role
    pending_activities: list[tuple[str, str | None, str | None, str | None]] = []

    if data.title is not None and data.title != ticket.title:
        pending_activities.append(("title_changed", ticket.title, data.title, None))
        ticket.title = data.title
    if data.description is not None and data.description != ticket.description:
        pending_activities.append(("description_changed", None, None, None))
        ticket.description = data.description
    if data.ticket_type is not None and data.ticket_type in VALID_TICKET_TYPES and data.ticket_type != ticket.ticket_type:
        pending_activities.append(("type_changed", ticket.ticket_type, data.ticket_type, None))
        ticket.ticket_type = data.ticket_type
    if data.priority is not None and data.priority in VALID_PRIORITIES and data.priority != ticket.priority:
        pending_activities.append(("priority_changed", ticket.priority, data.priority, None))
        ticket.priority = data.priority
    if data.status is not None and data.status in VALID_TICKET_STATUSES and data.status != ticket.status:
        old_status = ticket.status
        if data.status == "resolved":
            action = "resolved"
        elif data.status == "closed":
            action = "closed"
        elif data.status == "open" and old_status in ("debating", "in_review", "resolved", "closed"):
            action = "reopened"
        else:
            action = "status_changed"
        detail = data.resolution[:200] if action == "resolved" and data.resolution else None
        pending_activities.append((action, old_status, data.status, detail))
        ticket.status = data.status
        # Trigger growth review when resolved
        if data.status == "resolved":
            from app.services import growth_service
            asyncio.create_task(growth_service.run_post_resolution_review(ticket_id))
    if data.from_role is not None:
        ticket.from_role = data.from_role
    if data.to_role is not None and data.to_role != ticket.to_role:
        old_to = ticket.to_role
        if data.to_role:
            pending_activities.append(("assigned", old_to, data.to_role, None))
        else:
            pending_activities.append(("unassigned", old_to, None, None))
        ticket.to_role = data.to_role
    if data.resolution is not None:
        ticket.resolution = data.resolution

    await db.commit()

    for action_type, old_val, new_val, detail in pending_activities:
        await _log_activity(db, ticket_id, action_type, actor_role=actor, old_value=old_val, new_value=new_val, detail=detail)
    if pending_activities:
        await db.commit()

    await db.refresh(ticket)
    await ws_manager.broadcast({
        "type": "ticket_change",
        "action": "updated",
        "ticket_id": ticket.id,
    })
    logger.info(f"Ticket updated: {ticket.id} — status={ticket.status}")

    return await get_ticket(db, ticket_id)


async def delete_ticket(db: AsyncSession, ticket_id: str) -> bool:
    ticket = await get_ticket(db, ticket_id)
    if not ticket:
        return False
    await db.delete(ticket)
    await db.commit()
    await ws_manager.broadcast({
        "type": "ticket_change",
        "action": "deleted",
        "ticket_id": ticket_id,
    })
    logger.info(f"Ticket deleted: {ticket_id}")
    return True


# ─── Tagged Roles ────────────────────────────────────────────────────────────

async def add_tagged_role(db: AsyncSession, ticket_id: str, role: str, notify: bool = True) -> TicketTaggedRole | None:
    ticket = await get_ticket(db, ticket_id)
    if not ticket:
        return None

    existing = [t for t in ticket.tagged_roles if t.role == role]
    if existing:
        return existing[0]

    tag = TicketTaggedRole(ticket_id=ticket_id, role=role)
    db.add(tag)
    await db.commit()
    await db.refresh(tag)

    await ws_manager.broadcast({
        "type": "ticket_change",
        "action": "tagged",
        "ticket_id": ticket_id,
        "role": role,
    })
    logger.info(f"Tagged {role} on ticket {ticket_id}")

    if notify:
        asyncio.create_task(_notify_tagged_agents(
            ticket.id, ticket.title, ticket.description, ticket.priority,
            ticket.ticket_type, ticket.from_role, [role],
        ))

    return tag


async def remove_tagged_role(db: AsyncSession, ticket_id: str, role: str) -> bool:
    ticket = await get_ticket(db, ticket_id)
    if not ticket:
        return False

    for tag in ticket.tagged_roles:
        if tag.role == role:
            await db.delete(tag)
            await db.commit()
            await ws_manager.broadcast({
                "type": "ticket_change",
                "action": "untagged",
                "ticket_id": ticket_id,
                "role": role,
            })
            return True
    return False


async def get_tagged_roles(db: AsyncSession, ticket_id: str) -> list[str]:
    ticket = await get_ticket(db, ticket_id)
    if not ticket:
        return []
    return [t.role for t in ticket.tagged_roles]


# ─── Comments ────────────────────────────────────────────────────────────────

async def add_comment(db: AsyncSession, ticket_id: str, data: TicketCommentCreate) -> TicketComment | None:
    ticket = await get_ticket(db, ticket_id)
    if not ticket:
        return None

    comment = TicketComment(
        ticket_id=ticket_id,
        from_role=data.from_role,
        content=data.content,
    )
    db.add(comment)
    await db.commit()
    await db.refresh(comment)

    await ws_manager.broadcast({
        "type": "ticket_change",
        "action": "comment_added",
        "ticket_id": ticket_id,
        "from_role": data.from_role,
    })
    logger.info(f"Comment added to ticket {ticket_id} by {data.from_role or 'user'}")

    asyncio.create_task(_notify_comment_agents(
        ticket_id=ticket_id,
        ticket_title=ticket.title,
        comment_content=data.content,
        comment_from_role=data.from_role,
        ticket=ticket,
    ))

    return comment


async def get_comments(db: AsyncSession, ticket_id: str) -> list[TicketComment]:
    result = await db.execute(
        select(TicketComment)
        .where(TicketComment.ticket_id == ticket_id)
        .order_by(TicketComment.created_at)
    )
    return list(result.scalars().all())


# ─── Ender Notification (via shared session) ──────────────────────────────────

async def _notify_tagged_agents(
    ticket_id: str,
    title: str,
    description: str,
    priority: str,
    ticket_type: str,
    from_role: str | None,
    roles: list[str],
):
    """Send a notification message to each tagged role via the shared session."""
    from app.services import agent_service, chat_service

    from_name = ROLE_NAMES.get(from_role, from_role) if from_role else "User"
    from_label = from_role or "user"

    notification = (
        f"[TICKET NOTIFICATION — {priority.upper()} {ticket_type.upper()}]\n"
        f"Title: {title}\n"
        f"From: {from_name} ({from_label})\n"
        f"Tagged roles: {', '.join(roles)}\n\n"
        f"{description}\n\n"
        f"Please respond to this ticket in the Ticket Queue UI (/tickets). "
        f"Post a comment with your assessment, then coordinate with the other tagged Enders if needed."
    )

    for role in roles:
        if role not in VALID_ROLES:
            continue

        try:
            async with async_session() as db:
                # Ensure the role is activated
                agent = await agent_service.get_agent_by_role(db, role)
                if not agent:
                    agent = await agent_service.activate_role(db, role)
                    logger.info(f"Activated {role} for ticket notification")

                # Send via the shared session as this role
                await chat_service.send_message(db, role, notification)
                logger.info(f"Notified {role} about ticket {ticket_id}")

                # Log skill usage for notification
                db.add(SkillUsage(role_key=role, context_type="notification", context_id=ticket_id))
                await db.commit()

        except Exception as e:
            logger.error(f"Failed to notify {role} about ticket {ticket_id}: {e}")


async def _notify_comment_agents(
    ticket_id: str,
    ticket_title: str,
    comment_content: str,
    comment_from_role: str | None,
    ticket: Ticket,
):
    """Send notification to relevant roles when a comment is added."""
    from app.services import agent_service, chat_service

    recipient_roles = set()

    for tag in ticket.tagged_roles:
        recipient_roles.add(tag.role)
    if ticket.to_role:
        recipient_roles.add(ticket.to_role)
    if ticket.from_role:
        recipient_roles.add(ticket.from_role)

    if comment_from_role:
        recipient_roles.discard(comment_from_role)

    if not recipient_roles:
        return

    from_name = ROLE_NAMES.get(comment_from_role, comment_from_role) if comment_from_role else "User"
    from_label = comment_from_role or "user"

    preview = comment_content
    if len(preview) > 500:
        preview = preview[:497] + "..."

    notification = (
        f"[TICKET COMMENT — {ticket_title}]\n"
        f"From: {from_name} ({from_label})\n\n"
        f"{preview}\n\n"
        f"View full comment and respond in the Ticket Queue UI (/tickets)."
    )

    for role in recipient_roles:
        if role not in VALID_ROLES:
            continue

        try:
            async with async_session() as db:
                agent = await agent_service.get_agent_by_role(db, role)
                if not agent:
                    agent = await agent_service.activate_role(db, role)
                    logger.info(f"Activated {role} for ticket comment notification")

                await chat_service.send_message(db, role, notification)
                logger.info(f"Notified {role} about comment on ticket {ticket_id}")

        except Exception as e:
            logger.error(f"Failed to notify {role} about comment on ticket {ticket_id}: {e}")
