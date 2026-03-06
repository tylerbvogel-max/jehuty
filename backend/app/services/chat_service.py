import asyncio
import logging
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models import Conversation, Message, SkillUsage
from app.services import agent_service, router_service, session_service
from app.ws_manager import ws_manager
from app.schemas import ClassificationResult
from app.config import settings
from app.database import async_session

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Neuron outcome signal detection
# ---------------------------------------------------------------------------

_NEGATIVE_SIGNALS = frozenset({"wrong", "no", "incorrect", "try again", "that's not", "redo", "not right", "fix this"})
_POSITIVE_SIGNALS = frozenset({"thanks", "good", "perfect", "yes", "exactly", "great", "nice", "excellent", "correct"})


async def _detect_outcome_signal(db: AsyncSession, session_uuid: str, user_message: str) -> None:
    """Detect implicit feedback in user messages and update neuron firing outcomes.

    Positive signals ("thanks", "perfect") → outcome 0.9
    Negative signals ("wrong", "try again") → outcome 0.2
    High engagement (long follow-up) → outcome +0.15 bonus
    """
    from app.services import neuron_service

    msg_lower = user_message.lower()
    outcome: float | None = None

    # Check for explicit signals
    for signal in _NEGATIVE_SIGNALS:
        if signal in msg_lower:
            outcome = 0.2
            break

    if outcome is None:
        for signal in _POSITIVE_SIGNALS:
            if signal in msg_lower:
                outcome = 0.9
                break

    # High engagement bonus: long user messages suggest deep engagement
    if outcome is None and len(user_message.split()) > 50:
        outcome = 0.7  # engaged but neutral-positive

    if outcome is not None:
        # Find the most recent task_hash for this session
        from app.models import NeuronFiring
        result = await db.execute(
            select(NeuronFiring)
            .where(NeuronFiring.session_id == session_uuid)
            .order_by(NeuronFiring.created_at.desc())
            .limit(1)
        )
        last_firing = result.scalar_one_or_none()
        if last_firing and last_firing.task_hash:
            updated = await neuron_service.update_outcome(
                db, session_uuid, last_firing.task_hash, outcome,
            )
            if updated > 0:
                logger.info(
                    f"Neuron outcome signal: {outcome:.1f} for session {session_uuid} "
                    f"({updated} firings updated)"
                )
                await db.commit()


async def get_role_conversation(db: AsyncSession, role_key: str) -> Conversation:
    """Get the per-agent conversation for a role."""
    from app.services import agent_service
    agent = await agent_service.get_agent_by_role(db, role_key)
    if not agent:
        agent = await agent_service.activate_role(db, role_key)
    return await session_service.get_or_create_role_conversation(db, agent)


async def get_conversation_with_messages(db: AsyncSession, conversation_id: str) -> Conversation | None:
    result = await db.execute(
        select(Conversation)
        .where(Conversation.id == conversation_id)
        .options(selectinload(Conversation.messages))
    )
    return result.scalar_one_or_none()


async def get_messages_for_role(db: AsyncSession, role_key: str | None = None) -> list[Message]:
    """Get all messages from the agent's own conversation."""
    if not role_key:
        return []
    conv = await get_role_conversation(db, role_key)
    result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conv.id)
        .order_by(Message.created_at)
    )
    return list(result.scalars().all())


async def _update_synopsis(
    conv_id: str,
    user_message: str,
    response_text: str,
    previous_synopsis: str | None,
):
    """Generate and store a synopsis in the background."""
    try:
        synopsis = await router_service.generate_synopsis(
            user_message, response_text, previous_synopsis,
        )
        if synopsis:
            async with async_session() as db:
                conv = await db.get(Conversation, conv_id)
                if conv:
                    conv.synopsis = synopsis
                    await db.commit()
                    logger.info(f"Synopsis updated for conversation {conv_id}")
    except Exception as e:
        logger.warning(f"Background synopsis update failed: {e}")


async def send_message(
    db: AsyncSession,
    role_key: str,
    content: str,
    model_override: str | None = None,
    retrieval_mode: str | None = None,
) -> Message:
    """Send a message as a role and kick off response in background. Returns user_msg."""
    # Ensure role is activated
    agent = await agent_service.get_agent_by_role(db, role_key)
    if not agent:
        agent = await agent_service.activate_role(db, role_key)

    # Get per-agent conversation and session
    conv = await session_service.get_or_create_role_conversation(db, agent)
    session_uuid = agent.session_uuid
    is_first = agent.message_count == 0

    # Detect outcome signal from user's message (feedback on prior response)
    try:
        await _detect_outcome_signal(db, session_uuid, content)
    except Exception as e:
        logger.debug(f"Outcome signal detection skipped: {e}")

    # Store user message with role_context
    user_msg = Message(
        conversation_id=conv.id,
        role="user",
        content=content,
        role_context=role_key,
    )
    db.add(user_msg)
    await db.flush()

    # Determine model
    effective_model = model_override or agent.model_id
    classification: ClassificationResult | None = None

    if effective_model == "auto":
        classification = await router_service.classify_message(content, conv.synopsis)
        logger.info(f"Classification: {classification} (synopsis: {bool(conv.synopsis)})")

    model = router_service.resolve_model(effective_model, classification)

    # Update role status
    await agent_service.update_agent_status(db, agent.id, "running")
    await db.commit()

    # Broadcast user message with content
    await ws_manager.broadcast({
        "type": "new_message",
        "role_key": role_key,
        "agent_id": agent.id,
        "role": "user",
        "message": {
            "id": user_msg.id,
            "conversation_id": user_msg.conversation_id,
            "content": user_msg.content,
            "role": "user",
            "model_used": None,
            "role_context": role_key,
            "thinking_text": None,
            "input_tokens": None,
            "output_tokens": None,
            "cache_read_tokens": None,
            "cache_creation_tokens": None,
            "created_at": user_msg.created_at,
        },
    })

    # Spawn background task for response
    asyncio.create_task(_process_agent_response(
        role_key, agent.id, conv.id, session_uuid,
        content, model, is_first, conv.synopsis,
        agent.max_output_tokens, agent.project_dir,
        retrieval_mode,
    ))

    return user_msg


async def _process_agent_response(
    role_key: str,
    agent_id: str,
    conv_id: str,
    session_uuid: str,
    content: str,
    model: str,
    is_first: bool,
    synopsis: str | None,
    max_output_tokens: int,
    project_dir: str | None,
    retrieval_mode: str | None = None,
):
    """Run CLI and store response in background."""
    try:
        async with async_session() as db:
            result = await agent_service.run_claude_cli(
                session_uuid, role_key, content, model, is_first,
                max_output_tokens, project_dir, db=db,
                retrieval_mode=retrieval_mode,
            )

            # Increment per-agent message count
            await session_service.increment_agent_message_count(db, role_key)

            assistant_msg = Message(
                conversation_id=conv_id,
                role="assistant",
                content=result.text,
                model_used=model,
                role_context=role_key,
                thinking_text=result.thinking or None,
                input_tokens=result.input_tokens or None,
                output_tokens=result.output_tokens or None,
                cache_read_tokens=result.cache_read_tokens or None,
                cache_creation_tokens=result.cache_creation_tokens or None,
            )
            db.add(assistant_msg)
            await db.commit()

            # Log skill usage
            db.add(SkillUsage(role_key=role_key, context_type="direct_chat", model_used=model))
            await db.commit()

            await ws_manager.broadcast({
                "type": "new_message",
                "role_key": role_key,
                "agent_id": agent_id,
                "role": "assistant",
                "message": {
                    "id": assistant_msg.id,
                    "conversation_id": assistant_msg.conversation_id,
                    "content": assistant_msg.content,
                    "role": "assistant",
                    "model_used": model,
                    "role_context": role_key,
                    "thinking_text": result.thinking or None,
                    "input_tokens": result.input_tokens or None,
                    "output_tokens": result.output_tokens or None,
                    "cache_read_tokens": result.cache_read_tokens or None,
                    "cache_creation_tokens": result.cache_creation_tokens or None,
                    "created_at": assistant_msg.created_at,
                },
            })
            await ws_manager.broadcast({
                "type": "response_complete",
                "role_key": role_key,
                "agent_id": agent_id,
            })
            await agent_service.update_agent_status(db, agent_id, "idle")

            # Generate synopsis in the background after Opus turns
            if model == settings.default_model_opus:
                asyncio.create_task(_update_synopsis(
                    conv_id, content, result.text, synopsis,
                ))

    except Exception as e:
        logger.error(f"Background agent response failed: {e}")
        try:
            async with async_session() as db:
                await agent_service.update_agent_status(db, agent_id, "error")

                error_text = f"Error: {str(e)}"
                assistant_msg = Message(
                    conversation_id=conv_id,
                    role="assistant",
                    content=error_text,
                    model_used=model,
                    role_context=role_key,
                )
                db.add(assistant_msg)
                await db.commit()

                await ws_manager.broadcast({
                    "type": "agent_error",
                    "agent_id": agent_id,
                    "role_key": role_key,
                    "error": error_text,
                })
                await ws_manager.broadcast({
                    "type": "new_message",
                    "role_key": role_key,
                    "agent_id": agent_id,
                    "role": "assistant",
                    "message": {
                        "id": assistant_msg.id,
                        "conversation_id": assistant_msg.conversation_id,
                        "content": error_text,
                        "role": "assistant",
                        "model_used": model,
                        "role_context": role_key,
                        "thinking_text": None,
                        "input_tokens": None,
                        "output_tokens": None,
                        "cache_read_tokens": None,
                        "cache_creation_tokens": None,
                        "created_at": assistant_msg.created_at,
                    },
                })
        except Exception as inner:
            logger.error(f"Failed to record error message: {inner}")
