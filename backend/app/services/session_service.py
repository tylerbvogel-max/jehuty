import logging
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import SharedSession, Agent, Conversation, Message, new_uuid

logger = logging.getLogger(__name__)


async def get_shared_session(db: AsyncSession) -> SharedSession:
    """Get or create the singleton shared CLI session."""
    result = await db.execute(select(SharedSession).where(SharedSession.id == 1))
    session = result.scalar_one_or_none()
    if not session:
        session = SharedSession(id=1)
        db.add(session)
        await db.flush()
        logger.info(f"Created shared session: {session.session_uuid}")
    return session


async def get_shared_conversation(db: AsyncSession) -> Conversation:
    """Get or create the shared conversation (agent_id=NULL, not archived)."""
    result = await db.execute(
        select(Conversation)
        .where(Conversation.agent_id.is_(None), Conversation.archived_at.is_(None))
        .order_by(Conversation.created_at.desc())
        .limit(1)
    )
    conv = result.scalar_one_or_none()
    if not conv:
        conv = Conversation(agent_id=None, title="Shared Conversation")
        db.add(conv)
        await db.flush()
        logger.info(f"Created shared conversation: {conv.id}")
    return conv


async def is_first_message(db: AsyncSession) -> bool:
    """Check if the shared session has received any messages yet."""
    session = await get_shared_session(db)
    return session.message_count == 0


async def increment_message_count(db: AsyncSession):
    """Increment the shared session message count."""
    session = await get_shared_session(db)
    session.message_count += 1
    await db.flush()


async def reset_session(db: AsyncSession) -> SharedSession:
    """Reset the shared session (for archival). Creates a new session UUID."""
    result = await db.execute(select(SharedSession).where(SharedSession.id == 1))
    session = result.scalar_one_or_none()
    if session:
        session.session_uuid = new_uuid()
        session.message_count = 0
    else:
        session = SharedSession(id=1)
        db.add(session)
    await db.flush()
    logger.info(f"Reset shared session: {session.session_uuid}")
    return session


# --- Per-agent session helpers ---


async def _get_agent(db: AsyncSession, role_key: str) -> Agent:
    """Get agent by role key, raising if not found."""
    from app.services import agent_service
    agent = await agent_service.get_agent_by_role(db, role_key)
    if not agent:
        raise ValueError(f"No agent found for role: {role_key}")
    return agent


async def get_agent_session_uuid(db: AsyncSession, role_key: str) -> str:
    """Return the agent's own session UUID."""
    agent = await _get_agent(db, role_key)
    return agent.session_uuid


async def is_first_agent_message(db: AsyncSession, role_key: str) -> bool:
    """Check if this agent has sent any messages yet (message_count == 0)."""
    agent = await _get_agent(db, role_key)
    return agent.message_count == 0


async def increment_agent_message_count(db: AsyncSession, role_key: str):
    """Bump the agent's message count."""
    agent = await _get_agent(db, role_key)
    agent.message_count += 1
    await db.flush()


async def get_or_create_role_conversation(db: AsyncSession, agent: Agent) -> Conversation:
    """Get or create a per-agent conversation (using agent_id FK)."""
    result = await db.execute(
        select(Conversation)
        .where(
            Conversation.agent_id == agent.id,
            Conversation.archived_at.is_(None),
        )
        .order_by(Conversation.created_at.desc())
        .limit(1)
    )
    conv = result.scalar_one_or_none()
    if not conv:
        role_name = (agent.role or agent.name).upper()
        conv = Conversation(
            agent_id=agent.id,
            title=f"{role_name} Conversation",
        )
        db.add(conv)
        await db.flush()
        logger.info(f"Created per-agent conversation for {role_name}: {conv.id}")
    return conv


async def reset_agent_session(db: AsyncSession, role_key: str):
    """Reset a specific agent's session (new UUID, zero message count)."""
    agent = await _get_agent(db, role_key)
    agent.session_uuid = new_uuid()
    agent.message_count = 0
    await db.flush()
    logger.info(f"Reset session for agent {role_key}: {agent.session_uuid}")
