import asyncio
import logging
from sqlalchemy import select
from app.database import async_session
from app.models import Ticket, TicketComment, TicketTaggedRole, SkillUsage
from app.ws_manager import ws_manager

logger = logging.getLogger(__name__)

DEBATE_ROUNDS = 3

ROLE_NAMES: dict[str, str] = {
    "ceo": "Jehuty", "cto": "Anubis", "pm": "Nephtis",
    "engineer": "Inhert", "qa": "Dolores", "designer": "Hathor",
    "growth": "Zakat", "sales": "Tyrant", "ops-finance": "Isis",
    "critic": "Neith", "researcher": "Anubis", "orchestrator": "Aumaan",
    "dispatcher": "Ardjet", "agent-resources": "Testament",
}

DEBATE_DIRECTIVE = """[TICKET DEBATE — {priority} {ticket_type}]
Ticket: {title}
Description: {description}
Participants: {participant_list}
Round {round_num} of {total_rounds}

{previous_discussion}

RULES:
- Challenge proposals you find weak. Be specific about WHY.
- If you agree, build on the idea — don't just say "I agree."
- Propose concrete alternatives when you disagree.
- Focus on your area of expertise ({your_role}).
- Be direct and substantive. No pleasantries.
[END TICKET DEBATE]"""


async def start_ticket_debate(ticket_id: str, tagged_roles: list[str], rounds: int = DEBATE_ROUNDS):
    """Set ticket to debating status and spawn the debate background task."""
    async with async_session() as db:
        ticket = await db.get(Ticket, ticket_id)
        if not ticket:
            logger.error(f"Debate: ticket {ticket_id} not found")
            return
        ticket.status = "debating"
        await db.commit()

    await ws_manager.broadcast({
        "type": "ticket_change",
        "action": "debate_started",
        "ticket_id": ticket_id,
    })

    asyncio.create_task(_run_debate(ticket_id, tagged_roles, rounds))


async def _run_debate(ticket_id: str, tagged_roles: list[str], rounds: int):
    """Run the round-robin debate across all tagged roles."""
    from app.services import agent_service, router_service, session_service

    try:
        for round_num in range(rounds):
            for role_key in tagged_roles:
                # Load ticket + existing comments fresh each turn
                async with async_session() as db:
                    ticket = await db.get(Ticket, ticket_id)
                    if not ticket:
                        logger.error(f"Debate: ticket {ticket_id} disappeared mid-debate")
                        return

                    # Load existing comments for context
                    result = await db.execute(
                        select(TicketComment)
                        .where(TicketComment.ticket_id == ticket_id)
                        .order_by(TicketComment.created_at)
                    )
                    existing_comments = list(result.scalars().all())

                    # Build previous discussion text
                    if existing_comments:
                        discussion_lines = []
                        for c in existing_comments:
                            role_name = ROLE_NAMES.get(c.from_role, c.from_role) if c.from_role else "User"
                            round_label = f" [Round {c.debate_round + 1}]" if c.debate_round is not None else ""
                            discussion_lines.append(f"--- {role_name} ({c.from_role}){round_label} ---\n{c.content}")
                        previous_discussion = "Previous discussion:\n" + "\n\n".join(discussion_lines)
                    else:
                        previous_discussion = "No previous discussion yet. You are the first to respond."

                    participant_names = [f"{ROLE_NAMES.get(r, r)} ({r})" for r in tagged_roles]

                    debate_context = DEBATE_DIRECTIVE.format(
                        priority=ticket.priority.upper(),
                        ticket_type=ticket.ticket_type.upper(),
                        title=ticket.title,
                        description=ticket.description,
                        participant_list=", ".join(participant_names),
                        round_num=round_num + 1,
                        total_rounds=rounds,
                        previous_discussion=previous_discussion,
                        your_role=role_key,
                    )

                    # Ensure role is activated
                    agent = await agent_service.get_agent_by_role(db, role_key)
                    if not agent:
                        agent = await agent_service.activate_role(db, role_key)

                    # Get per-agent session
                    session_uuid = agent.session_uuid
                    is_first = agent.message_count == 0

                    # Auto-classify to determine model
                    classification = await router_service.classify_message(debate_context, None)
                    model = router_service.resolve_model("auto", classification)

                    # Update status to running
                    await agent_service.update_agent_status(db, agent.id, "running")
                    await db.commit()

                try:
                    # Call CLI
                    response_text = await agent_service.run_claude_cli(
                        session_uuid,
                        role_key,
                        debate_context + "\n\nRespond now.",
                        model,
                        is_first,
                    )

                    # Store response and update state
                    async with async_session() as db:
                        await session_service.increment_agent_message_count(db, role_key)

                        comment = TicketComment(
                            ticket_id=ticket_id,
                            from_role=role_key,
                            content=response_text,
                            debate_round=round_num,
                        )
                        db.add(comment)

                        # Log skill usage
                        db.add(SkillUsage(
                            role_key=role_key,
                            context_type="debate",
                            context_id=ticket_id,
                            model_used=model,
                        ))

                        agent = await agent_service.get_agent_by_role(db, role_key)
                        if agent:
                            await agent_service.update_agent_status(db, agent.id, "idle")

                        await db.commit()

                    await ws_manager.broadcast({
                        "type": "ticket_change",
                        "action": "debate_response",
                        "ticket_id": ticket_id,
                        "from_role": role_key,
                        "round": round_num,
                    })
                    logger.info(f"Debate round {round_num + 1}, {role_key} responded on ticket {ticket_id}")

                except Exception as e:
                    logger.error(f"Debate error for {role_key} round {round_num}: {e}")
                    async with async_session() as db:
                        agent = await agent_service.get_agent_by_role(db, role_key)
                        if agent:
                            await agent_service.update_agent_status(db, agent.id, "error")
                            await db.commit()

                        # Store error as comment
                        comment = TicketComment(
                            ticket_id=ticket_id,
                            from_role=role_key,
                            content=f"[Debate error: {str(e)}]",
                            debate_round=round_num,
                        )
                        db.add(comment)
                        await db.commit()

        # Debate complete — transition to in_review
        async with async_session() as db:
            ticket = await db.get(Ticket, ticket_id)
            if ticket:
                ticket.status = "in_review"
                await db.commit()

        await ws_manager.broadcast({
            "type": "ticket_change",
            "action": "debate_complete",
            "ticket_id": ticket_id,
        })
        logger.info(f"Debate complete for ticket {ticket_id}")

        # Auto-generate action spec from debate conclusions
        from app.services import spec_service
        asyncio.create_task(spec_service.generate_action_spec(ticket_id))

    except Exception as e:
        logger.error(f"Debate failed for ticket {ticket_id}: {e}")
        async with async_session() as db:
            ticket = await db.get(Ticket, ticket_id)
            if ticket:
                ticket.status = "open"
                await db.commit()
