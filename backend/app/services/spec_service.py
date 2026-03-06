import asyncio
import logging
from sqlalchemy import select
from app.database import async_session
from app.models import Ticket, TicketComment, TicketTaggedRole, SkillUsage
from app.ws_manager import ws_manager

logger = logging.getLogger(__name__)

ROLE_NAMES: dict[str, str] = {
    "ceo": "Jehuty", "cto": "Anubis", "pm": "Nephtis",
    "engineer": "Inhert", "qa": "Dolores", "designer": "Hathor",
    "growth": "Zakat", "sales": "Tyrant", "ops-finance": "Isis",
    "critic": "Neith", "researcher": "Anubis", "orchestrator": "Aumaan",
    "dispatcher": "Ardjet", "agent-resources": "Testament",
}

SPEC_PROMPT = """You are Nephtis (PM). A ticket debate has concluded and reached consensus.
Generate a structured Action Spec that bridges the debate conclusions into executable work.

Ticket: {title}
Description: {description}
Participants: {roles_list}

Full debate discussion:
{all_comments}

Generate a structured Action Spec in this format:

## Decision Summary
One paragraph summarizing what was decided.

## Action Items
For each action item:
- **Task:** What needs to be done
- **Assigned to:** Which role should execute this
- **Acceptance Criteria:** How we know it's done

## Risks
Any risks or edge cases identified during the debate.

## Estimated Scope
Small / Medium / Large — with brief justification.

Be concise and actionable. Extract the real decisions from the debate, don't rehash arguments."""

EXECUTION_PROMPT = """You have been assigned to execute the following approved Action Spec.

Ticket: {title}
Description: {description}

## Approved Action Spec:
{action_spec}

Execute the action items assigned to your role. Be thorough and report what you did."""


async def generate_action_spec(ticket_id: str):
    """Generate an action spec from a completed debate using Nephtis (PM) via Haiku."""
    from app.services import agent_service, session_service

    try:
        async with async_session() as db:
            ticket = await db.get(Ticket, ticket_id)
            if not ticket:
                logger.error(f"Spec generation: ticket {ticket_id} not found")
                return

            ticket.spec_status = "generating"
            await db.commit()

        await ws_manager.broadcast({
            "type": "ticket_change",
            "action": "spec_generating",
            "ticket_id": ticket_id,
        })

        async with async_session() as db:
            ticket = await db.get(Ticket, ticket_id)
            if not ticket:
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

            # Format comments
            comment_lines = []
            for c in comments:
                role_name = ROLE_NAMES.get(c.from_role, c.from_role) if c.from_role else "User"
                round_label = f" [Round {c.debate_round + 1}]" if c.debate_round is not None else ""
                comment_lines.append(f"--- {role_name} ({c.from_role or 'user'}){round_label} ---\n{c.content}")

            all_comments_text = "\n\n".join(comment_lines) if comment_lines else "No comments."
            roles_list = ", ".join(f"{ROLE_NAMES.get(r, r)} ({r})" for r in participating_roles)

            prompt = SPEC_PROMPT.format(
                title=ticket.title,
                description=ticket.description,
                roles_list=roles_list,
                all_comments=all_comments_text,
            )

            # Ensure PM role is activated
            agent = await agent_service.get_agent_by_role(db, "pm")
            if not agent:
                agent = await agent_service.activate_role(db, "pm")

            session_uuid = agent.session_uuid
            is_first = agent.message_count == 0

        # Run CLI as Nephtis (PM) with Haiku
        cli_result = await agent_service.run_claude_cli(
            session_uuid,
            "pm",
            prompt,
            "claude-haiku-4-5-20251001",
            is_first,
        )
        response_text = cli_result.text

        async with async_session() as db:
            await session_service.increment_agent_message_count(db, "pm")

            ticket = await db.get(Ticket, ticket_id)
            if ticket:
                ticket.action_spec = response_text
                ticket.spec_status = "ready"
                await db.commit()

            # Log skill usage
            db.add(SkillUsage(
                role_key="pm",
                context_type="spec_generation",
                context_id=ticket_id,
                model_used="claude-haiku-4-5-20251001",
            ))
            await db.commit()

        await ws_manager.broadcast({
            "type": "ticket_change",
            "action": "spec_ready",
            "ticket_id": ticket_id,
        })
        logger.info(f"Action spec generated for ticket {ticket_id}")

    except Exception as e:
        logger.error(f"Spec generation failed for ticket {ticket_id}: {e}")
        async with async_session() as db:
            ticket = await db.get(Ticket, ticket_id)
            if ticket:
                ticket.spec_status = None
                await db.commit()


async def approve_spec(ticket_id: str):
    """Approve and execute the action spec for a ticket."""
    from app.services import agent_service, router_service, session_service

    try:
        async with async_session() as db:
            ticket = await db.get(Ticket, ticket_id)
            if not ticket or ticket.spec_status != "ready":
                logger.error(f"Spec approve: ticket {ticket_id} not ready")
                return

            ticket.spec_status = "approved"
            await db.commit()

        async with async_session() as db:
            ticket = await db.get(Ticket, ticket_id)
            if not ticket:
                return

            ticket.spec_status = "executing"
            await db.commit()

            # Load tagged roles to pick executor
            result = await db.execute(
                select(TicketTaggedRole)
                .where(TicketTaggedRole.ticket_id == ticket_id)
            )
            tagged = list(result.scalars().all())
            tagged_role_keys = [t.role for t in tagged]

            # Pick executing role: to_role > "engineer" if tagged > first tagged role
            exec_role = ticket.to_role
            if not exec_role and "engineer" in tagged_role_keys:
                exec_role = "engineer"
            if not exec_role and tagged_role_keys:
                exec_role = tagged_role_keys[0]
            if not exec_role:
                exec_role = "engineer"

            action_spec_text = ticket.action_spec or ""
            ticket_title = ticket.title
            ticket_description = ticket.description

        await ws_manager.broadcast({
            "type": "ticket_change",
            "action": "spec_executing",
            "ticket_id": ticket_id,
        })

        async with async_session() as db:
            # Ensure executing role is activated
            agent = await agent_service.get_agent_by_role(db, exec_role)
            if not agent:
                agent = await agent_service.activate_role(db, exec_role)

            session_uuid = agent.session_uuid
            is_first = agent.message_count == 0

        prompt = EXECUTION_PROMPT.format(
            title=ticket_title,
            description=ticket_description,
            action_spec=action_spec_text,
        )

        # Auto-route model (may escalate to Opus for coding tasks)
        classification = await router_service.classify_message(prompt, None)
        model = router_service.resolve_model("auto", classification)

        cli_result = await agent_service.run_claude_cli(
            session_uuid,
            exec_role,
            prompt,
            model,
            is_first,
        )
        response_text = cli_result.text

        async with async_session() as db:
            await session_service.increment_agent_message_count(db, exec_role)

            # Store execution result as comment
            comment = TicketComment(
                ticket_id=ticket_id,
                from_role=exec_role,
                content=f"**[Action Spec Execution]**\n\n{response_text}",
            )
            db.add(comment)

            ticket = await db.get(Ticket, ticket_id)
            if ticket:
                ticket.spec_status = "executed"

            # Log skill usage
            db.add(SkillUsage(
                role_key=exec_role,
                context_type="spec_execution",
                context_id=ticket_id,
                model_used=model,
            ))
            await db.commit()

        await ws_manager.broadcast({
            "type": "ticket_change",
            "action": "spec_executed",
            "ticket_id": ticket_id,
        })
        logger.info(f"Action spec executed for ticket {ticket_id} by {exec_role}")

    except Exception as e:
        logger.error(f"Spec execution failed for ticket {ticket_id}: {e}")
        async with async_session() as db:
            ticket = await db.get(Ticket, ticket_id)
            if ticket:
                ticket.spec_status = "ready"  # Revert to ready on failure
                await db.commit()


async def reject_spec(ticket_id: str):
    """Reject and clear the action spec."""
    async with async_session() as db:
        ticket = await db.get(Ticket, ticket_id)
        if not ticket:
            return
        ticket.action_spec = None
        ticket.spec_status = None
        await db.commit()

    await ws_manager.broadcast({
        "type": "ticket_change",
        "action": "spec_rejected",
        "ticket_id": ticket_id,
    })
    logger.info(f"Action spec rejected for ticket {ticket_id}")
