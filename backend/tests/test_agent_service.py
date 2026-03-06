"""Tests for agent_service — CRUD and lifecycle operations.

CLI invocation is NOT tested here (requires a real Claude binary).
These tests cover role activation, status updates, dismissal, and
the skills management functions.
"""
from unittest.mock import AsyncMock, patch

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Agent
from app.services import agent_service


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def _mock_ws(monkeypatch):
    """Prevent WebSocket broadcasts during tests."""
    mock = AsyncMock()
    monkeypatch.setattr(agent_service, "ws_manager", mock)
    return mock


# ---------------------------------------------------------------------------
# activate_role
# ---------------------------------------------------------------------------

async def test_activate_role_creates_agent(db: AsyncSession):
    agent = await agent_service.activate_role(db, "ceo")
    assert agent is not None
    assert agent.role == "ceo"
    assert agent.name == "Anubis"
    assert agent.status == "idle"


async def test_activate_role_is_idempotent(db: AsyncSession):
    a1 = await agent_service.activate_role(db, "cto")
    a2 = await agent_service.activate_role(db, "cto")
    assert a1.id == a2.id, "Should return the same agent on second call"


async def test_activate_role_respects_model_id(db: AsyncSession):
    agent = await agent_service.activate_role(db, "engineer", model_id="claude-haiku-4-5")
    assert agent.model_id == "claude-haiku-4-5"


# ---------------------------------------------------------------------------
# get_agent / get_agent_by_role / get_all_agents
# ---------------------------------------------------------------------------

async def test_get_agent_by_id(db: AsyncSession):
    created = await agent_service.activate_role(db, "pm")
    found = await agent_service.get_agent(db, created.id)
    assert found is not None
    assert found.id == created.id


async def test_get_agent_returns_none_for_missing(db: AsyncSession):
    found = await agent_service.get_agent(db, "nonexistent-id")
    assert found is None


async def test_get_agent_by_role(db: AsyncSession):
    await agent_service.activate_role(db, "qa")
    found = await agent_service.get_agent_by_role(db, "qa")
    assert found is not None
    assert found.role == "qa"


async def test_get_all_agents(db: AsyncSession):
    await agent_service.activate_role(db, "ceo")
    await agent_service.activate_role(db, "cto")
    agents = await agent_service.get_all_agents(db)
    assert len(agents) == 2


# ---------------------------------------------------------------------------
# update_agent_model / update_agent_max_tokens / update_agent_status
# ---------------------------------------------------------------------------

async def test_update_agent_model(db: AsyncSession):
    agent = await agent_service.activate_role(db, "engineer")
    updated = await agent_service.update_agent_model(db, agent.id, "claude-sonnet-4-6")
    assert updated is not None
    assert updated.model_id == "claude-sonnet-4-6"


async def test_update_agent_model_missing(db: AsyncSession):
    result = await agent_service.update_agent_model(db, "nonexistent", "claude-haiku-4-5")
    assert result is None


async def test_update_agent_max_tokens(db: AsyncSession):
    agent = await agent_service.activate_role(db, "critic")
    updated = await agent_service.update_agent_max_tokens(db, agent.id, 4096)
    assert updated is not None
    assert updated.max_output_tokens == 4096


async def test_update_agent_status(db: AsyncSession):
    agent = await agent_service.activate_role(db, "designer")
    await agent_service.update_agent_status(db, agent.id, "running")
    refreshed = await agent_service.get_agent(db, agent.id)
    assert refreshed.status == "running"


# ---------------------------------------------------------------------------
# dismiss_agent / dismiss_all_agents / stop_agent
# ---------------------------------------------------------------------------

async def test_dismiss_agent(db: AsyncSession):
    agent = await agent_service.activate_role(db, "growth")
    result = await agent_service.dismiss_agent(db, agent.id)
    assert result is True
    # After dismissal, get_agent_by_role should not find it
    found = await agent_service.get_agent_by_role(db, "growth")
    assert found is None


async def test_dismiss_agent_missing(db: AsyncSession):
    result = await agent_service.dismiss_agent(db, "nonexistent")
    assert result is False


async def test_dismiss_all_agents(db: AsyncSession):
    await agent_service.activate_role(db, "ceo")
    await agent_service.activate_role(db, "cto")
    await agent_service.activate_role(db, "pm")
    count = await agent_service.dismiss_all_agents(db)
    assert count == 3
    remaining = await agent_service.get_all_agents(db)
    assert len(remaining) == 0


async def test_stop_agent(db: AsyncSession):
    agent = await agent_service.activate_role(db, "researcher")
    await agent_service.update_agent_status(db, agent.id, "running")
    result = await agent_service.stop_agent(db, agent.id)
    assert result is True
    refreshed = await agent_service.get_agent(db, agent.id)
    assert refreshed.status == "idle"


async def test_stop_agent_missing(db: AsyncSession):
    result = await agent_service.stop_agent(db, "nonexistent")
    assert result is False


# ---------------------------------------------------------------------------
# Skills management
# ---------------------------------------------------------------------------

def test_get_available_skills():
    """Should return a list (may be empty in test env, but shouldn't crash)."""
    skills = agent_service.get_available_skills()
    assert isinstance(skills, list)


def test_get_all_skill_mappings():
    mappings = agent_service.get_all_skill_mappings()
    assert isinstance(mappings, dict)
    assert "ceo" in mappings


def test_build_system_prompt_returns_string():
    prompt = agent_service._build_system_prompt_legacy("ceo")
    # Should return a string containing the role name
    assert prompt is not None
    assert "Anubis" in prompt


def test_build_system_prompt_none_for_empty():
    prompt = agent_service._build_system_prompt_legacy("")
    assert prompt is None
