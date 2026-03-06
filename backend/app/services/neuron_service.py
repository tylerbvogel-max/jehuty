"""Neuron Graph — Biomimetic context management for Jehuty.

Decomposes flat skill files into a hierarchical graph of composable
micro-capabilities (neurons). Uses five reinforcement signals inspired
by biological memory to select the most relevant neurons for each task.

Architecture mirrors hippocampal indexing + cortical storage:
- Graph structure (nodes, edges, weights) → traversed computationally, zero tokens
- Neuron content (heuristics, examples) → loaded only for selected neurons
- Firing history (invocation logs) → drives learning and association

Core flow:
1. Task arrives → keyword matching + activation scoring select top-k neurons
2. Selected neurons compose a focused system prompt (750-3000 tokens vs 2000-5000)
3. After execution, record firings, update co-fire edges, adjust utility scores
4. Periodic consolidation prunes dormant neurons, decays stale weights
"""
import asyncio
import hashlib
import json
import logging
import math
from pathlib import Path

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Neuron, NeuronEdge, NeuronFiring, NeuronSystemState
from app.roles import ROLE_DISPLAY, ROLE_NAMES

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

CONSOLIDATION_INTERVAL = 500_000  # tokens between consolidation passes
NOVELTY_WINDOW = 50_000  # tokens before novelty boost expires
DECAY_HALF_LIFE = 100_000  # tokens for exponential recency decay
BURST_WINDOW = 10_000  # tokens to check for rapid repetition
MAX_BURST_COUNT = 5  # cap burst at this many firings
PRUNE_MIN_AGE = 200_000  # tokens old before prunable
PRUNE_MIN_INVOCATIONS = 3  # must have at least this many firings to survive

# Stop words for keyword matching
_STOP_WORDS = frozenset({
    "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could",
    "should", "may", "might", "can", "shall", "to", "of", "in", "for",
    "on", "with", "at", "by", "from", "this", "that", "it", "i", "you",
    "we", "they", "me", "my", "your", "what", "how", "when", "where",
    "why", "which", "and", "or", "but", "not", "if", "then", "so",
    "about", "up", "out", "just", "also", "than", "more", "some", "any",
})


def _jehuty_root() -> Path:
    return Path(__file__).parent.parent.parent.parent


# ---------------------------------------------------------------------------
# System state (global token counter)
# ---------------------------------------------------------------------------

async def _get_system_state(db: AsyncSession) -> NeuronSystemState:
    """Get or create the singleton system state row."""
    state = await db.get(NeuronSystemState, 1)
    if not state:
        state = NeuronSystemState(id=1, global_token_counter=0, last_consolidation_at=0)
        db.add(state)
        await db.flush()
    return state


async def get_global_token_counter(db: AsyncSession) -> int:
    state = await _get_system_state(db)
    return state.global_token_counter


async def increment_global_tokens(db: AsyncSession, token_count: int) -> int:
    """Atomically increment the global token counter. Returns new value."""
    state = await _get_system_state(db)
    state.global_token_counter += token_count
    await db.flush()
    return state.global_token_counter


# ---------------------------------------------------------------------------
# Scoring — The five reinforcement signals
# ---------------------------------------------------------------------------

def compute_activation_score(
    neuron: Neuron,
    firings: list[NeuronFiring],
    global_token_counter: int,
) -> float:
    """Combine 5 biomimetic reinforcement signals into a single activation score.

    Signals:
    1. Burst (0.15) — rapid repetition in recent token window
    2. Impact (0.30) — running average utility from outcomes
    3. Practice distribution (0.15) — regularity of usage across time
    4. Novelty (0.15) — boost for newly created neurons
    5. Recency decay (0.25) — exponential decay since last firing

    Returns a float in [0, 1].
    """
    if not firings:
        # Never fired — novelty-only score based on creation time
        # Estimate age from global counter (conservative: assume created recently)
        novelty = max(0.0, 1.0 - (global_token_counter / max(NOVELTY_WINDOW, 1)))
        return 0.15 * max(novelty, 0.3)  # floor at 0.045 so new neurons aren't invisible

    sorted_firings = sorted(firings, key=lambda f: f.global_token_offset, reverse=True)
    latest_offset = sorted_firings[0].global_token_offset

    # 1. Burst: firings in recent token window
    burst_count = sum(
        1 for f in sorted_firings
        if global_token_counter - f.global_token_offset < BURST_WINDOW
    )
    burst = min(1.0, burst_count / MAX_BURST_COUNT)

    # 2. Impact: running average utility
    impact = neuron.avg_utility

    # 3. Practice distribution: regularity of firing gaps
    if len(sorted_firings) >= 3:
        offsets = [f.global_token_offset for f in sorted_firings]
        gaps = [offsets[i] - offsets[i + 1] for i in range(len(offsets) - 1)]
        mean_gap = sum(gaps) / len(gaps)
        if mean_gap > 0:
            variance = sum((g - mean_gap) ** 2 for g in gaps) / len(gaps)
            cv = (variance ** 0.5) / mean_gap  # coefficient of variation
            practice = max(0.0, 1.0 - min(cv, 2.0) / 2.0)
        else:
            practice = 0.5
    else:
        practice = 0.3  # not enough data

    # 4. Novelty: boost for recent neurons, decays over NOVELTY_WINDOW tokens
    earliest_offset = sorted_firings[-1].global_token_offset
    age_tokens = global_token_counter - earliest_offset
    novelty = max(0.0, 1.0 - (age_tokens / NOVELTY_WINDOW))

    # 5. Recency decay: exponential decay since last firing
    tokens_since_last = global_token_counter - latest_offset
    decay = math.exp(-tokens_since_last / DECAY_HALF_LIFE)

    # Weighted combination
    score = (
        0.15 * burst
        + 0.30 * impact
        + 0.15 * practice
        + 0.15 * novelty
        + 0.25 * decay
    )
    return min(1.0, score)


# ---------------------------------------------------------------------------
# Keyword relevance (Phase 1 — no embeddings)
# ---------------------------------------------------------------------------

def keyword_relevance(message: str, label: str, summary: str | None) -> float:
    """Simple word overlap between message and neuron label+summary.

    Returns 0.0-1.0. No external dependencies — just set intersection.
    """
    msg_words = set(message.lower().split()) - _STOP_WORDS
    neuron_text = f"{label} {summary or ''}".lower()
    neuron_words = set(neuron_text.split()) - _STOP_WORDS

    if not msg_words or not neuron_words:
        return 0.0

    overlap = msg_words & neuron_words
    # Jaccard-ish: overlap relative to message length (what fraction of the
    # query does this neuron address?)
    return len(overlap) / max(len(msg_words), 1)


# ---------------------------------------------------------------------------
# Retrieval — select neurons for a task
# ---------------------------------------------------------------------------

async def select_neurons_for_task(
    db: AsyncSession,
    role_key: str,
    message: str,
    skill_keys: list[str],
    max_neurons: int = 15,
) -> list[Neuron]:
    """Select the most relevant leaf neurons for a given task.

    Algorithm:
    1. Load all active leaf neurons for the role's skill origins
    2. Compute activation_score (5 signals) for each
    3. Compute keyword_relevance for each
    4. Combined score = 0.6 * activation + 0.4 * keyword_relevance
    5. Take top-k by combined score
    6. Associative expansion: boost neurons that co-fire with selected set

    Returns empty list if no neurons exist for these skills.
    """
    # Load all active leaf neurons for this role's skills
    result = await db.execute(
        select(Neuron)
        .where(
            Neuron.skill_origin.in_(skill_keys),
            Neuron.node_type == "leaf",
            Neuron.is_active == True,  # noqa: E712
        )
        .options(selectinload(Neuron.firings))
    )
    leaves = list(result.scalars().all())

    if not leaves:
        return []

    global_counter = await get_global_token_counter(db)

    # Score each leaf
    scored: list[tuple[float, Neuron]] = []
    for neuron in leaves:
        activation = compute_activation_score(neuron, neuron.firings, global_counter)
        kw_score = keyword_relevance(message, neuron.label, neuron.summary)
        combined = 0.6 * activation + 0.4 * kw_score
        scored.append((combined, neuron))

    scored.sort(key=lambda x: x[0], reverse=True)

    # Initial selection: top candidates
    initial_count = min(max_neurons - 3, len(scored))  # leave room for associative expansion
    selected = [n for _, n in scored[:initial_count]]
    selected_ids = {n.id for n in selected}

    # Associative expansion: find co-fired neurons not yet selected
    if selected_ids:
        id_list = list(selected_ids)
        edge_result = await db.execute(
            select(NeuronEdge)
            .where(
                NeuronEdge.source_id.in_(id_list) | NeuronEdge.target_id.in_(id_list),
                NeuronEdge.weight > 0.3,
            )
        )
        edges = list(edge_result.scalars().all())

        # Find candidate IDs from edges
        assoc_candidates: dict[str, float] = {}
        for edge in edges:
            other_id = edge.target_id if edge.source_id in selected_ids else edge.source_id
            if other_id not in selected_ids:
                assoc_candidates[other_id] = max(
                    assoc_candidates.get(other_id, 0.0), edge.weight
                )

        # Load and add top associated neurons
        if assoc_candidates:
            top_assoc_ids = sorted(assoc_candidates, key=assoc_candidates.get, reverse=True)[:3]
            assoc_result = await db.execute(
                select(Neuron).where(
                    Neuron.id.in_(top_assoc_ids),
                    Neuron.is_active == True,  # noqa: E712
                )
            )
            for neuron in assoc_result.scalars().all():
                selected.append(neuron)

    return selected[:max_neurons]


# ---------------------------------------------------------------------------
# Prompt composition
# ---------------------------------------------------------------------------

async def compose_neuron_prompt(
    db: AsyncSession,
    neurons: list[Neuron],
    role_key: str,
    max_output_tokens: int = 0,
) -> str:
    """Compose selected neurons into a system prompt.

    Groups neurons by their parent chain for structural context.
    Includes role identity header.
    """
    role_label = ROLE_DISPLAY.get(role_key, role_key)
    frame_name = ROLE_NAMES.get(role_key, role_key)

    # Build ancestor path for each neuron for grouping
    # Load parents for structural context
    parent_ids = {n.parent_id for n in neurons if n.parent_id}
    grandparent_ids: set[str] = set()
    parent_map: dict[str, Neuron] = {}

    if parent_ids:
        result = await db.execute(
            select(Neuron).where(Neuron.id.in_(list(parent_ids)))
        )
        for p in result.scalars().all():
            parent_map[p.id] = p
            if p.parent_id:
                grandparent_ids.add(p.parent_id)

    # Load grandparents (skillset/domain labels)
    if grandparent_ids:
        result = await db.execute(
            select(Neuron).where(Neuron.id.in_(list(grandparent_ids)))
        )
        for gp in result.scalars().all():
            parent_map[gp.id] = gp

    # Group neurons by domain > skillset path
    groups: dict[str, list[Neuron]] = {}
    for neuron in neurons:
        path_parts = []
        pid = neuron.parent_id
        # Walk up 2 levels max
        for _ in range(3):
            if pid and pid in parent_map:
                path_parts.insert(0, parent_map[pid].label)
                pid = parent_map[pid].parent_id
            else:
                break
        group_key = " > ".join(path_parts) if path_parts else "General"
        groups.setdefault(group_key, []).append(neuron)

    # Build prompt
    lines = [f"You are {frame_name}, the {role_label} in the Jehuty multi-agent system.\n"]
    lines.append("The following capabilities are loaded based on task relevance:\n")

    for group_path, group_neurons in sorted(groups.items()):
        lines.append(f"\n## {group_path}\n")
        for neuron in group_neurons:
            lines.append(f"### {neuron.label}")
            if neuron.content:
                lines.append(neuron.content)
            lines.append("")  # blank line separator

    if max_output_tokens > 0:
        approx_words = int(max_output_tokens * 0.75)
        lines.append(
            f"\nKeep your response under approximately {max_output_tokens} tokens "
            f"(~{approx_words} words). Be concise and direct."
        )

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Firing & Learning
# ---------------------------------------------------------------------------

def task_hash(message: str) -> str:
    """Generate a short hash fingerprint for a task/message."""
    return hashlib.sha256(message.encode()).hexdigest()[:16]


async def record_firing(
    db: AsyncSession,
    neuron_ids: list[str],
    session_id: str,
    context_type: str,
    message: str,
    token_count: int = 0,
    outcome: float = 0.5,
) -> None:
    """Record that neurons were activated. Updates counters, creates firing
    records, and maintains co-fire edges between all pairs.
    """
    if not neuron_ids:
        return

    state = await _get_system_state(db)
    global_offset = state.global_token_counter
    t_hash = task_hash(message)

    # Create firing records and update invocation counts
    for nid in neuron_ids:
        firing = NeuronFiring(
            neuron_id=nid,
            session_id=session_id,
            context_type=context_type,
            task_hash=t_hash,
            outcome=outcome,
            global_token_offset=global_offset,
        )
        db.add(firing)

        neuron = await db.get(Neuron, nid)
        if neuron:
            neuron.invocations += 1

    # Update co-fire edges for all pairs
    for i, src in enumerate(neuron_ids):
        for tgt in neuron_ids[i + 1:]:
            a, b = (src, tgt) if src < tgt else (tgt, src)
            edge = await db.get(NeuronEdge, (a, b))
            if edge:
                edge.co_fire_count += 1
                edge.weight = min(1.0, edge.co_fire_count / 20.0)
            else:
                db.add(NeuronEdge(
                    source_id=a, target_id=b,
                    co_fire_count=1, weight=0.05,
                ))

    # Increment global token counter
    if token_count > 0:
        state.global_token_counter += token_count

    await db.flush()


async def update_outcome(
    db: AsyncSession,
    session_id: str,
    t_hash: str,
    outcome: float,
) -> int:
    """Update outcome for firings matching a session+task_hash.

    Recalculates avg_utility on affected neurons using exponential moving average.
    Returns count of updated firings.
    """
    result = await db.execute(
        select(NeuronFiring).where(
            NeuronFiring.session_id == session_id,
            NeuronFiring.task_hash == t_hash,
        )
    )
    firings = list(result.scalars().all())

    affected_neuron_ids = set()
    for firing in firings:
        firing.outcome = outcome
        affected_neuron_ids.add(firing.neuron_id)

    # Update avg_utility using exponential moving average (alpha=0.3)
    alpha = 0.3
    for nid in affected_neuron_ids:
        neuron = await db.get(Neuron, nid)
        if neuron:
            neuron.avg_utility = (1 - alpha) * neuron.avg_utility + alpha * outcome

    await db.flush()
    return len(firings)


# ---------------------------------------------------------------------------
# Consolidation (the "sleep" cycle)
# ---------------------------------------------------------------------------

async def maybe_consolidate(db: AsyncSession) -> bool:
    """Check if consolidation is due. If so, prune dormant neurons and decay weights.

    Triggered by token count, not time or events.
    Returns True if consolidation ran.
    """
    state = await _get_system_state(db)
    if state.global_token_counter - state.last_consolidation_at < CONSOLIDATION_INTERVAL:
        return False

    logger.info(
        f"Neuron consolidation triggered at {state.global_token_counter} tokens "
        f"(last: {state.last_consolidation_at})"
    )

    # 1. Identify dormant neurons: old, low invocations, novelty expired
    all_neurons = await db.execute(
        select(Neuron).where(
            Neuron.node_type == "leaf",
            Neuron.is_active == True,  # noqa: E712
        )
    )
    pruned = 0
    decayed = 0
    for neuron in all_neurons.scalars().all():
        # Check last firing
        last_firing_result = await db.execute(
            select(NeuronFiring)
            .where(NeuronFiring.neuron_id == neuron.id)
            .order_by(NeuronFiring.global_token_offset.desc())
            .limit(1)
        )
        last_firing = last_firing_result.scalar_one_or_none()

        if last_firing:
            tokens_since = state.global_token_counter - last_firing.global_token_offset
        else:
            tokens_since = state.global_token_counter  # never fired

        # Prune: old + low invocations
        if tokens_since > PRUNE_MIN_AGE and neuron.invocations < PRUNE_MIN_INVOCATIONS:
            neuron.is_active = False
            pruned += 1
            # Remove from ChromaDB vector index
            try:
                from app.services.rag_service import remove_neuron
                remove_neuron(neuron.id)
            except Exception:
                pass  # ChromaDB not initialized yet is fine
        # Decay: reduce avg_utility by 5% for neurons not fired since last consolidation
        elif last_firing and last_firing.global_token_offset < state.last_consolidation_at:
            neuron.avg_utility = max(0.05, neuron.avg_utility * 0.95)
            decayed += 1

    state.last_consolidation_at = state.global_token_counter
    await db.flush()

    logger.info(f"Consolidation complete: {pruned} pruned, {decayed} decayed")
    return True


# ---------------------------------------------------------------------------
# Decomposition — LLM-assisted skill → neuron graph
# ---------------------------------------------------------------------------

DECOMPOSE_PROMPT = """You are decomposing a skill document into a hierarchical neuron graph for a context management system.

Given the following skill document, produce a JSON hierarchy with this structure:
- One domain node (the skill's overall subject area)
- 2-6 skillset nodes (major sub-areas within the domain)
- 2-5 task nodes per skillset (specific capabilities)
- 1-4 leaf nodes per task (atomic, actionable micro-capabilities)

Each leaf node MUST contain:
- "label": short name (5-10 words)
- "content": 200-500 tokens of actionable heuristic + context + example. This must be SELF-CONTAINED — it should make sense without the parent tree.
- "summary": 1 sentence description

Rules:
- Content should be ACTIONABLE (heuristics, decision criteria, procedures) not descriptive
- Do NOT include meta-commentary or document structure information
- Each leaf should independently guide an AI agent on that specific sub-task
- Output ONLY valid JSON, no markdown fences, no commentary

Structure:
{
  "domain": "domain-label",
  "skillsets": [
    {
      "label": "Skillset Name",
      "tasks": [
        {
          "label": "Task Name",
          "leaves": [
            {
              "label": "Leaf Name",
              "content": "200-500 token actionable heuristic with context and example...",
              "summary": "One sentence description"
            }
          ]
        }
      ]
    }
  ]
}

SKILL DOCUMENT:
---
%s
---

Output the JSON:"""


def _load_skill_content(skill_key: str) -> str | None:
    """Load a skill file, stripping YAML frontmatter."""
    skill_file = _jehuty_root() / ".claude" / "skills" / skill_key / "SKILL.md"
    if not skill_file.exists():
        return None
    content = skill_file.read_text()
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            return parts[2].strip()
    return content.strip()


async def decompose_skill(db: AsyncSession, skill_key: str) -> list[Neuron]:
    """Decompose a SKILL.md into neurons via Claude CLI.

    Returns the created neurons. Skips if neurons already exist for this skill.
    """
    # Check if already decomposed
    existing = await db.execute(
        select(func.count()).select_from(Neuron).where(Neuron.skill_origin == skill_key)
    )
    if existing.scalar() > 0:
        logger.info(f"Skill '{skill_key}' already decomposed, skipping")
        return []

    # Load skill content
    content = _load_skill_content(skill_key)
    if not content:
        logger.warning(f"No SKILL.md found for '{skill_key}'")
        return []

    # Build decomposition prompt
    prompt = DECOMPOSE_PROMPT % content

    # Direct subprocess call — bypasses session lock so decomposition
    # can run even when an agent conversation is active.
    from app.config import settings

    cmd = [
        settings.claude_cli_path,
        "-p", prompt,
        "--output-format", "json",
        "--model", "claude-haiku-4-5",
        "--max-turns", "1",
        "--permission-mode", "bypassPermissions",
        "--system-prompt", "You are a technical analyst. Output only valid JSON. No markdown, no commentary.",
    ]
    jehuty_root = str(Path(__file__).parent.parent.parent.parent)

    # Strip Claude session env vars so the CLI doesn't think it's nested
    import os
    clean_env = {k: v for k, v in os.environ.items()
                  if not k.startswith("CLAUDE_") and k != "CLAUDECODE"}

    logger.info(f"Decomposing skill '{skill_key}' via direct CLI subprocess")
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        cwd=jehuty_root,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        env=clean_env,
    )
    stdout, stderr = await proc.communicate()

    if proc.returncode != 0:
        logger.error(f"CLI failed for '{skill_key}': {stderr.decode()[:500]}")
        return []

    # Parse the JSON output from claude CLI
    try:
        cli_output = json.loads(stdout.decode())
        response_text = cli_output.get("result", "").strip()
    except (json.JSONDecodeError, KeyError):
        # Fallback: treat stdout as raw text
        response_text = stdout.decode().strip()
    # Try to extract JSON if wrapped in code fences
    if "```" in response_text:
        parts = response_text.split("```")
        for part in parts:
            stripped = part.strip()
            if stripped.startswith("json"):
                stripped = stripped[4:].strip()
            if stripped.startswith("{"):
                response_text = stripped
                break

    try:
        data = json.loads(response_text)
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse decomposition JSON for '{skill_key}': {e}")
        logger.error(f"Response was: {response_text[:500]}")
        return []

    # Build neuron tree from parsed JSON
    created: list[Neuron] = []

    domain_label = data.get("domain", skill_key)
    domain = Neuron(
        layer=0, node_type="domain", label=domain_label,
        summary=f"Domain: {domain_label}", skill_origin=skill_key,
    )
    db.add(domain)
    await db.flush()
    created.append(domain)

    for ss_data in data.get("skillsets", []):
        skillset = Neuron(
            parent_id=domain.id, layer=1, node_type="skillset",
            label=ss_data["label"], summary=ss_data.get("summary"),
            skill_origin=skill_key,
        )
        db.add(skillset)
        await db.flush()
        created.append(skillset)

        for task_data in ss_data.get("tasks", []):
            task = Neuron(
                parent_id=skillset.id, layer=2, node_type="task",
                label=task_data["label"], summary=task_data.get("summary"),
                skill_origin=skill_key,
            )
            db.add(task)
            await db.flush()
            created.append(task)

            for leaf_data in task_data.get("leaves", []):
                leaf = Neuron(
                    parent_id=task.id, layer=3, node_type="leaf",
                    label=leaf_data["label"],
                    content=leaf_data.get("content", ""),
                    summary=leaf_data.get("summary"),
                    skill_origin=skill_key,
                )
                db.add(leaf)
                created.append(leaf)

    await db.commit()
    logger.info(f"Decomposed '{skill_key}' into {len(created)} neurons")
    return created


async def decompose_all_skills(db: AsyncSession, skill_keys: list[str]) -> dict[str, int]:
    """Decompose all skills that haven't been decomposed yet.

    Returns {skill_key: neuron_count}.
    """
    results = {}
    for key in skill_keys:
        neurons = await decompose_skill(db, key)
        results[key] = len(neurons)
    return results


# ---------------------------------------------------------------------------
# Query helpers
# ---------------------------------------------------------------------------

async def get_neuron_tree(db: AsyncSession, skill_origin: str | None = None) -> list[dict]:
    """Return the neuron hierarchy as nested dicts for visualization."""
    query = select(Neuron).where(Neuron.layer == 0)
    if skill_origin:
        query = query.where(Neuron.skill_origin == skill_origin)

    result = await db.execute(query)
    domains = list(result.scalars().all())

    trees = []
    for domain in domains:
        trees.append(await _build_tree_node(db, domain))
    return trees


async def _build_tree_node(db: AsyncSession, neuron: Neuron) -> dict:
    """Recursively build a tree dict from a neuron."""
    node = {
        "id": neuron.id,
        "label": neuron.label,
        "node_type": neuron.node_type,
        "layer": neuron.layer,
        "invocations": neuron.invocations,
        "avg_utility": neuron.avg_utility,
        "is_active": neuron.is_active,
        "skill_origin": neuron.skill_origin,
        "content": neuron.content,
        "summary": neuron.summary,
        "children": [],
    }

    result = await db.execute(
        select(Neuron).where(Neuron.parent_id == neuron.id).order_by(Neuron.label)
    )
    for child in result.scalars().all():
        node["children"].append(await _build_tree_node(db, child))

    return node


async def get_neuron_stats(db: AsyncSession) -> dict:
    """Return graph statistics."""
    total = (await db.execute(select(func.count()).select_from(Neuron))).scalar()
    active = (await db.execute(
        select(func.count()).select_from(Neuron).where(Neuron.is_active == True)  # noqa
    )).scalar()
    total_firings = (await db.execute(select(func.count()).select_from(NeuronFiring))).scalar()
    total_edges = (await db.execute(select(func.count()).select_from(NeuronEdge))).scalar()

    # Count by layer
    layer_counts = {}
    for layer_num, label in [(0, "domain"), (1, "skillset"), (2, "task"), (3, "leaf")]:
        count = (await db.execute(
            select(func.count()).select_from(Neuron).where(Neuron.layer == layer_num)
        )).scalar()
        layer_counts[label] = count

    # Decomposed skills
    decomposed_result = await db.execute(
        select(Neuron.skill_origin).where(Neuron.layer == 0).distinct()
    )
    decomposed = [r[0] for r in decomposed_result.all() if r[0]]

    state = await _get_system_state(db)

    return {
        "total_neurons": total,
        "active_neurons": active,
        "by_layer": layer_counts,
        "total_firings": total_firings,
        "total_edges": total_edges,
        "decomposed_skills": decomposed,
        "global_token_counter": state.global_token_counter,
        "last_consolidation_at": state.last_consolidation_at,
    }
