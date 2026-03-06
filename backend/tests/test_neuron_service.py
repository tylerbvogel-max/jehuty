"""Tests for the neuron graph — scoring, retrieval, firing, consolidation.

These tests use an in-memory SQLite database (see conftest.py).
Decomposition is NOT tested here (requires Claude CLI).
"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Neuron, NeuronEdge, NeuronFiring, NeuronSystemState
from app.services import neuron_service


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

async def _create_neuron(
    db: AsyncSession,
    label: str = "test-neuron",
    layer: int = 3,
    node_type: str = "leaf",
    skill_origin: str = "test-skill",
    parent_id: str | None = None,
    content: str | None = "Test heuristic content.",
    summary: str | None = "A test neuron.",
    avg_utility: float = 0.5,
) -> Neuron:
    neuron = Neuron(
        label=label, layer=layer, node_type=node_type,
        skill_origin=skill_origin, parent_id=parent_id,
        content=content, summary=summary, avg_utility=avg_utility,
    )
    db.add(neuron)
    await db.flush()
    return neuron


async def _create_domain_tree(db: AsyncSession, skill_origin: str = "test-skill") -> list[Neuron]:
    """Create a minimal domain > skillset > task > leaf tree. Returns all 4 neurons."""
    domain = await _create_neuron(db, "Test Domain", 0, "domain", skill_origin)
    skillset = await _create_neuron(db, "Test Skillset", 1, "skillset", skill_origin, domain.id)
    task = await _create_neuron(db, "Test Task", 2, "task", skill_origin, skillset.id)
    leaf = await _create_neuron(db, "Test Leaf", 3, "leaf", skill_origin, task.id,
                                 content="When testing, always verify edge cases.", summary="Edge case testing")
    await db.commit()
    return [domain, skillset, task, leaf]


# ---------------------------------------------------------------------------
# System state
# ---------------------------------------------------------------------------

async def test_get_system_state_creates_singleton(db: AsyncSession):
    state = await neuron_service._get_system_state(db)
    assert state is not None
    assert state.global_token_counter == 0


async def test_increment_global_tokens(db: AsyncSession):
    await neuron_service.increment_global_tokens(db, 1000)
    counter = await neuron_service.get_global_token_counter(db)
    assert counter == 1000

    await neuron_service.increment_global_tokens(db, 500)
    counter = await neuron_service.get_global_token_counter(db)
    assert counter == 1500


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------

async def test_activation_score_no_firings(db: AsyncSession):
    neuron = await _create_neuron(db)
    score = neuron_service.compute_activation_score(neuron, [], global_token_counter=0)
    # Should return a small positive score (novelty floor)
    assert score > 0
    assert score < 0.5


async def test_activation_score_with_recent_firing(db: AsyncSession):
    neuron = await _create_neuron(db)
    firing = NeuronFiring(
        neuron_id=neuron.id, session_id="s1", context_type="direct_chat",
        outcome=0.8, global_token_offset=9500,
    )
    db.add(firing)
    await db.flush()

    score = neuron_service.compute_activation_score(neuron, [firing], global_token_counter=10000)
    # Recent firing + good outcome should give a decent score
    assert score > 0.3


async def test_activation_score_decays_with_age(db: AsyncSession):
    neuron = await _create_neuron(db)
    firing = NeuronFiring(
        neuron_id=neuron.id, session_id="s1", context_type="direct_chat",
        outcome=0.5, global_token_offset=0,
    )
    db.add(firing)
    await db.flush()

    score_recent = neuron_service.compute_activation_score(neuron, [firing], global_token_counter=1000)
    score_old = neuron_service.compute_activation_score(neuron, [firing], global_token_counter=500_000)

    assert score_recent > score_old, "Score should decay as tokens pass"


async def test_activation_score_burst_boost(db: AsyncSession):
    neuron = await _create_neuron(db)

    # Single firing
    single = [NeuronFiring(
        neuron_id=neuron.id, session_id="s1", context_type="direct_chat",
        outcome=0.5, global_token_offset=9000,
    )]

    # Burst: 4 firings in quick succession
    burst = [
        NeuronFiring(neuron_id=neuron.id, session_id=f"s{i}", context_type="direct_chat",
                      outcome=0.5, global_token_offset=9000 + i * 100)
        for i in range(4)
    ]
    for f in single + burst:
        db.add(f)
    await db.flush()

    score_single = neuron_service.compute_activation_score(neuron, single, global_token_counter=10000)
    score_burst = neuron_service.compute_activation_score(neuron, burst, global_token_counter=10000)

    assert score_burst > score_single, "Burst firing should boost score"


# ---------------------------------------------------------------------------
# Keyword relevance
# ---------------------------------------------------------------------------

def test_keyword_relevance_exact_match():
    score = neuron_service.keyword_relevance(
        "How do I handle contract disputes?",
        "contract disputes resolution",
        "Resolving contract disputes through negotiation",
    )
    assert score > 0.3


def test_keyword_relevance_no_match():
    score = neuron_service.keyword_relevance(
        "What is the weather today?",
        "contract disputes resolution",
        "Resolving contract disputes",
    )
    assert score == 0.0 or score < 0.1


def test_keyword_relevance_partial_match():
    score_full = neuron_service.keyword_relevance(
        "contract disputes budget allocation",
        "contract disputes resolution",
        "Handle disputes in contracts",
    )
    score_partial = neuron_service.keyword_relevance(
        "budget allocation timeline",
        "contract disputes resolution",
        "Handle disputes in contracts",
    )
    assert score_full > score_partial


# ---------------------------------------------------------------------------
# Selection
# ---------------------------------------------------------------------------

async def test_select_neurons_returns_empty_when_no_neurons(db: AsyncSession):
    result = await neuron_service.select_neurons_for_task(
        db, "ceo", "test message", ["nonexistent-skill"],
    )
    assert result == []


async def test_select_neurons_returns_leaves(db: AsyncSession):
    neurons = await _create_domain_tree(db)
    leaf = neurons[3]

    result = await neuron_service.select_neurons_for_task(
        db, "ceo", "testing edge cases", ["test-skill"],
    )
    assert len(result) > 0
    assert any(n.id == leaf.id for n in result)


async def test_select_neurons_respects_max(db: AsyncSession):
    # Create 20 leaves
    domain = await _create_neuron(db, "D", 0, "domain", "big-skill")
    for i in range(20):
        await _create_neuron(db, f"Leaf {i}", 3, "leaf", "big-skill", domain.id,
                              content=f"Heuristic {i}", summary=f"Summary {i}")
    await db.commit()

    result = await neuron_service.select_neurons_for_task(
        db, "ceo", "anything", ["big-skill"], max_neurons=5,
    )
    assert len(result) <= 5


# ---------------------------------------------------------------------------
# Prompt composition
# ---------------------------------------------------------------------------

async def test_compose_neuron_prompt(db: AsyncSession):
    neurons = await _create_domain_tree(db)
    leaf = neurons[3]

    prompt = await neuron_service.compose_neuron_prompt(
        db, [leaf], "ceo", max_output_tokens=0,
    )
    assert "Anubis" in prompt  # CEO frame name
    assert "Vision Coherence Officer" in prompt  # CEO role label
    assert "edge cases" in prompt  # leaf content


async def test_compose_neuron_prompt_with_token_limit(db: AsyncSession):
    neurons = await _create_domain_tree(db)
    leaf = neurons[3]

    prompt = await neuron_service.compose_neuron_prompt(
        db, [leaf], "ceo", max_output_tokens=4096,
    )
    assert "4096 tokens" in prompt
    assert "3072 words" in prompt  # 4096 * 0.75


# ---------------------------------------------------------------------------
# Firing & Learning
# ---------------------------------------------------------------------------

async def test_record_firing_creates_records(db: AsyncSession):
    neurons = await _create_domain_tree(db)
    leaf = neurons[3]

    await neuron_service.record_firing(
        db,
        neuron_ids=[leaf.id],
        session_id="test-session",
        context_type="direct_chat",
        message="test message",
        token_count=1000,
    )
    await db.commit()

    # Check invocation count
    refreshed = await db.get(Neuron, leaf.id)
    assert refreshed.invocations == 1

    # Check global token counter
    counter = await neuron_service.get_global_token_counter(db)
    assert counter == 1000


async def test_record_firing_creates_cofire_edges(db: AsyncSession):
    leaf1 = await _create_neuron(db, "Leaf A", skill_origin="s1")
    leaf2 = await _create_neuron(db, "Leaf B", skill_origin="s1")
    await db.commit()

    await neuron_service.record_firing(
        db,
        neuron_ids=[leaf1.id, leaf2.id],
        session_id="test-session",
        context_type="direct_chat",
        message="test",
    )
    await db.commit()

    # Check edge exists
    a, b = (leaf1.id, leaf2.id) if leaf1.id < leaf2.id else (leaf2.id, leaf1.id)
    edge = await db.get(NeuronEdge, (a, b))
    assert edge is not None
    assert edge.co_fire_count == 1
    assert edge.weight == 0.05


async def test_record_firing_increments_cofire(db: AsyncSession):
    leaf1 = await _create_neuron(db, "Leaf A", skill_origin="s1")
    leaf2 = await _create_neuron(db, "Leaf B", skill_origin="s1")
    await db.commit()

    for _ in range(3):
        await neuron_service.record_firing(
            db,
            neuron_ids=[leaf1.id, leaf2.id],
            session_id="test-session",
            context_type="direct_chat",
            message="test",
        )
    await db.commit()

    a, b = (leaf1.id, leaf2.id) if leaf1.id < leaf2.id else (leaf2.id, leaf1.id)
    edge = await db.get(NeuronEdge, (a, b))
    assert edge.co_fire_count == 3
    assert edge.weight == 3 / 20.0  # 0.15


# ---------------------------------------------------------------------------
# Outcome updates
# ---------------------------------------------------------------------------

async def test_update_outcome(db: AsyncSession):
    leaf = await _create_neuron(db, avg_utility=0.5)
    await db.commit()

    await neuron_service.record_firing(
        db,
        neuron_ids=[leaf.id],
        session_id="s1",
        context_type="direct_chat",
        message="hello world",
    )
    await db.commit()

    t_hash = neuron_service.task_hash("hello world")
    updated = await neuron_service.update_outcome(db, "s1", t_hash, 0.9)
    await db.commit()

    assert updated == 1
    refreshed = await db.get(Neuron, leaf.id)
    # EMA: (1-0.3)*0.5 + 0.3*0.9 = 0.35 + 0.27 = 0.62
    assert abs(refreshed.avg_utility - 0.62) < 0.01


# ---------------------------------------------------------------------------
# Consolidation
# ---------------------------------------------------------------------------

async def test_consolidation_not_triggered_too_early(db: AsyncSession):
    result = await neuron_service.maybe_consolidate(db)
    assert result is False


async def test_consolidation_prunes_dormant(db: AsyncSession):
    leaf = await _create_neuron(db, "Dormant Leaf")
    leaf.invocations = 1  # below threshold of 3
    await db.commit()

    # Set global counter well past prune threshold
    state = await neuron_service._get_system_state(db)
    state.global_token_counter = neuron_service.CONSOLIDATION_INTERVAL + neuron_service.PRUNE_MIN_AGE + 1
    state.last_consolidation_at = 0
    await db.commit()

    result = await neuron_service.maybe_consolidate(db)
    assert result is True

    refreshed = await db.get(Neuron, leaf.id)
    assert refreshed.is_active is False, "Dormant neuron should be pruned"


async def test_consolidation_keeps_active_neurons(db: AsyncSession):
    leaf = await _create_neuron(db, "Active Leaf")
    leaf.invocations = 10  # above threshold

    # Add a recent firing
    firing = NeuronFiring(
        neuron_id=leaf.id, session_id="s1", context_type="direct_chat",
        outcome=0.8, global_token_offset=neuron_service.CONSOLIDATION_INTERVAL + 100,
    )
    db.add(firing)
    await db.commit()

    state = await neuron_service._get_system_state(db)
    state.global_token_counter = neuron_service.CONSOLIDATION_INTERVAL + 200
    state.last_consolidation_at = 0
    await db.commit()

    await neuron_service.maybe_consolidate(db)

    refreshed = await db.get(Neuron, leaf.id)
    assert refreshed.is_active is True, "Active neuron should survive consolidation"


# ---------------------------------------------------------------------------
# Stats
# ---------------------------------------------------------------------------

async def test_get_neuron_stats(db: AsyncSession):
    await _create_domain_tree(db)

    stats = await neuron_service.get_neuron_stats(db)
    assert stats["total_neurons"] == 4
    assert stats["by_layer"]["domain"] == 1
    assert stats["by_layer"]["leaf"] == 1
    assert stats["decomposed_skills"] == ["test-skill"]


# ---------------------------------------------------------------------------
# Tree query
# ---------------------------------------------------------------------------

async def test_get_neuron_tree(db: AsyncSession):
    await _create_domain_tree(db)

    tree = await neuron_service.get_neuron_tree(db)
    assert len(tree) == 1  # one domain
    assert tree[0]["label"] == "Test Domain"
    assert len(tree[0]["children"]) == 1  # one skillset
    assert len(tree[0]["children"][0]["children"]) == 1  # one task
    assert len(tree[0]["children"][0]["children"][0]["children"]) == 1  # one leaf
