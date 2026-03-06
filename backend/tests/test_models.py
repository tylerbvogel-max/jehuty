"""Tests for ORM models — verify schema creates correctly and basic operations work."""
import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Agent, Conversation, Message, Ticket, TicketComment


async def test_create_agent(db: AsyncSession):
    agent = Agent(name="TestBot", role="engineer", model_id="claude-haiku-4-5")
    db.add(agent)
    await db.commit()

    result = await db.execute(select(Agent).where(Agent.role == "engineer"))
    found = result.scalar_one()
    assert found.name == "TestBot"
    assert found.status == "idle"
    assert found.id is not None


async def test_agent_conversation_relationship(db: AsyncSession):
    agent = Agent(name="TestBot", role="cto")
    db.add(agent)
    await db.commit()

    conv = Conversation(agent_id=agent.id, title="Test Conv")
    db.add(conv)
    await db.commit()

    # Eager-load the relationship (lazy load doesn't work in async)
    result = await db.execute(
        select(Agent).where(Agent.id == agent.id).options(selectinload(Agent.conversations))
    )
    loaded = result.scalar_one()
    assert len(loaded.conversations) == 1
    assert loaded.conversations[0].title == "Test Conv"


async def test_message_belongs_to_conversation(db: AsyncSession):
    conv = Conversation(title="Chat")
    db.add(conv)
    await db.commit()

    msg = Message(conversation_id=conv.id, role="user", content="Hello")
    db.add(msg)
    await db.commit()

    result = await db.execute(
        select(Conversation).where(Conversation.id == conv.id).options(selectinload(Conversation.messages))
    )
    loaded = result.scalar_one()
    assert len(loaded.messages) == 1
    assert loaded.messages[0].content == "Hello"


async def test_ticket_with_comment(db: AsyncSession):
    ticket = Ticket(title="Bug report", from_role="qa", to_role="engineer")
    db.add(ticket)
    await db.commit()

    comment = TicketComment(ticket_id=ticket.id, from_role="engineer", content="On it")
    db.add(comment)
    await db.commit()

    result = await db.execute(
        select(Ticket).where(Ticket.id == ticket.id).options(selectinload(Ticket.comments))
    )
    loaded = result.scalar_one()
    assert len(loaded.comments) == 1
    assert loaded.comments[0].content == "On it"


async def test_agent_defaults(db: AsyncSession):
    agent = Agent(name="Defaults")
    db.add(agent)
    await db.commit()

    assert agent.status == "idle"
    assert agent.model_id == "claude-opus-4-6"
    assert agent.max_output_tokens == 0
    assert agent.message_count == 0
