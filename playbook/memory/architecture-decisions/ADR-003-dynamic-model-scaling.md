# ADR-003: Dynamic Model Scaling Strategy

**Status:** Proposed
**Date:** 2026-02-25
**Owner:** Ender Resources (Testament), requested by CTO (Ardjet)
**Related Issue:** TKT-003 — Design dynamic model scaling strategy
**Relates to:** ADR-002 (WebSocket Event Bus), DECISION_LOG.md

---

## Context

**Problem:** Jehuty supports three model tiers (Haiku, Sonnet, Opus) plus auto-routing. Currently users can:
- Set Ender-level `model_tier` at spawn time (`auto`, `haiku`, `sonnet`, `opus`)
- Cycle tiers on the dashboard via badge click
- Override per-message in chat UI (`model_override`)
- Auto-route uses Haiku to classify and escalate to Opus when needed

**What's missing:** There is no *system-level strategy* for when/why Enders should scale between tiers. Decisions are fully manual or fully automatic (auto-route), with nothing in between. There's no:
- Inter-Ender escalation (PM can't tell Engineer to use Opus for a critical task)
- CTO-level override (force all Enders to a tier)
- Task-based defaults (critical tasks → Opus, routine → Haiku)
- Cost-aware guardrails (budget limits, spend alerts)
- Audit trail for tier decisions (who changed what, when, why)

**Goal:** A coherent scaling strategy that balances cost efficiency, output quality, and user control.

---

## Decision

Implement **Layered Model Governance** — a 4-tier priority system where higher layers override lower ones:

```
Priority (highest to lowest):
┌─────────────────────────────────────────┐
│ Layer 4: SYSTEM OVERRIDE (CTO/admin)    │  ← Force tier across all Enders
│ Layer 3: TASK POLICY (per-task rules)   │  ← Critical task → Opus
│ Layer 2: ENDER DEFAULT (per-Ender)      │  ← Engineer defaults to Sonnet
│ Layer 1: AUTO-ROUTE (classifier)        │  ← Haiku classifies, escalates
└─────────────────────────────────────────┘
```

Each message resolves its model tier by walking down from Layer 4:
1. **System override active?** → Use that tier (CTO locked all Enders to Haiku for cost control)
2. **Task policy matches?** → Use policy tier (task flagged "critical" → Opus)
3. **Ender has explicit tier?** → Use Ender tier (not `auto`)
4. **Otherwise** → Auto-route (existing classifier)

Per-message `model_override` in chat UI **always wins** — it's the user's escape hatch.

---

## Architecture

### Resolution Flow

```
User sends message
       │
       ▼
┌──────────────────┐
│ model_override    │──── set? ──→ Use override tier
│ (per-message)     │
└──────┬───────────┘
       │ not set
       ▼
┌──────────────────┐
│ System Override   │──── active? ──→ Use system tier
│ (Layer 4)        │
└──────┬───────────┘
       │ not active
       ▼
┌──────────────────┐
│ Task Policy      │──── match? ──→ Use policy tier
│ (Layer 3)        │
└──────┬───────────┘
       │ no match
       ▼
┌──────────────────┐
│ Ender Default    │──── not auto? ──→ Use Ender tier
│ (Layer 2)        │
└──────┬───────────┘
       │ auto
       ▼
┌──────────────────┐
│ Auto-Route       │──→ Classify with Haiku
│ (Layer 1)        │    → "handle" = Haiku
│                  │    → "escalate" = Opus (or Sonnet)
└──────────────────┘
```

### Data Model Changes

```python
# New: SystemOverride (Layer 4)
class SystemOverride(Base):
    __tablename__ = "system_overrides"
    id: Mapped[str]               # UUID
    forced_tier: Mapped[str]      # "haiku", "sonnet", "opus"
    reason: Mapped[str]           # Why was this override set?
    set_by: Mapped[str]           # "cto", "admin", Ender role
    active: Mapped[bool]          # Is this override currently active?
    created_at: Mapped[datetime]
    expires_at: Mapped[datetime | None]  # Optional auto-expiry

# New: TaskPolicy (Layer 3)
class TaskPolicy(Base):
    __tablename__ = "task_policies"
    id: Mapped[str]               # UUID
    name: Mapped[str]             # "critical-tasks", "code-review"
    match_rules: Mapped[str]      # JSON: conditions that trigger this policy
    forced_tier: Mapped[str]      # "haiku", "sonnet", "opus"
    priority: Mapped[int]         # Higher = evaluated first
    active: Mapped[bool]
    created_at: Mapped[datetime]

# New: TierChangeLog (audit trail)
class TierChangeLog(Base):
    __tablename__ = "tier_change_log"
    id: Mapped[str]               # UUID
    agent_id: Mapped[str]         # Which Ender was affected
    message_id: Mapped[str | None]  # Which message triggered this (if any)
    previous_tier: Mapped[str]    # What tier was active before
    new_tier: Mapped[str]         # What tier was resolved
    resolution_layer: Mapped[str] # Which layer decided: "override", "policy", "agent", "auto", "user"
    reason: Mapped[str | None]    # Why (human-readable)
    triggered_by: Mapped[str]     # Who/what: "user", "cto", "policy:critical-tasks", "auto-route"
    created_at: Mapped[datetime]
```

### Modified: router_service.py

```python
async def resolve_model_tier(
    db: AsyncSession,
    agent: Agent,
    message_content: str,
    model_override: str | None = None,
    synopsis: str | None = None,
) -> tuple[str, str]:
    """
    Resolve model tier using layered governance.
    Returns (resolved_model_id, resolution_layer).
    """
    # User escape hatch — always wins
    if model_override:
        return _tier_to_model(model_override), "user_override"

    # Layer 4: System override
    override = await get_active_system_override(db)
    if override:
        return _tier_to_model(override.forced_tier), "system_override"

    # Layer 3: Task policy
    policy = await match_task_policy(db, agent, message_content)
    if policy:
        return _tier_to_model(policy.forced_tier), "task_policy"

    # Layer 2: Ender default
    if agent.model_tier != "auto":
        return _tier_to_model(agent.model_tier), "agent_default"

    # Layer 1: Auto-route (existing classifier)
    classification = await classify_message(message_content, synopsis)
    if classification and classification.action == "handle":
        return settings.default_model_haiku, "auto_route"
    return settings.default_model_opus, "auto_route"
```

---

## Auto-Route Enhancement: Sonnet as Middle Tier

Current auto-route is binary: Haiku (handle) or Opus (escalate). With Sonnet available, the classifier should output three actions:

```python
class ClassificationResult(BaseModel):
    action: Literal["haiku", "sonnet", "opus"]
    confidence: float  # 0.0–1.0
    reasoning: str     # Why this tier?

# Classification prompt update:
# - "haiku": Simple Q&A, status checks, formatting, trivial tasks
# - "sonnet": Moderate complexity — code changes, debugging, analysis
# - "opus": High complexity — architecture, multi-file refactors, critical decisions
```

This is a backward-compatible enhancement to the existing auto-route system.

---

## Inter-Ender Escalation

Enders (or the Orchestrator) can request tier changes for other Enders:

```
POST /agents/{agent_id}/escalate
{
    "requested_tier": "opus",
    "reason": "Critical architecture decision needs Opus-level reasoning",
    "requested_by": "pm",           // Which role is requesting
    "scope": "conversation",        // "message", "conversation", or "permanent"
    "expires_after_messages": 5     // Optional: auto-revert after N messages
}
```

This creates a temporary Layer 3 policy scoped to that Ender/conversation.

---

## Cost Guardrails

```python
# New: BudgetGuardrail
class BudgetGuardrail(Base):
    __tablename__ = "budget_guardrails"
    id: Mapped[str]
    scope: Mapped[str]            # "system", "ender:{id}"
    max_opus_messages_per_hour: Mapped[int | None]
    max_opus_messages_per_day: Mapped[int | None]
    max_sonnet_messages_per_hour: Mapped[int | None]
    alert_threshold_pct: Mapped[int]   # Alert at N% of limit
    action_on_breach: Mapped[str]      # "warn", "downgrade", "block"
    active: Mapped[bool]
```

When a guardrail is breached:
- `"warn"`: Log + emit WebSocket event (UI shows warning badge)
- `"downgrade"`: Auto-downgrade to next lower tier
- `"block"`: Reject messages until reset window

---

## Alternatives Considered

### 1. Manual-Only (Status Quo+)
- ✅ Simple, predictable
- ❌ No guardrails, no inter-Ender coordination, no audit trail
- **Rejected:** Doesn't scale with team

### 2. Fully Automatic (AI decides everything)
- ✅ Zero user effort
- ❌ Hard to debug, unpredictable costs, black box
- **Rejected:** Premature — need more data on usage patterns first

### 3. Orchestrator-Mediated (all tier decisions go through Orchestrator)
- ✅ Centralized control
- ❌ Single point of failure, adds latency, Orchestrator becomes bottleneck
- **Rejected:** Over-centralized for current team size

### 4. Layered Governance (Our Choice)
- ✅ Clear priority hierarchy — easy to reason about
- ✅ Backward-compatible — existing auto-route and manual controls still work
- ✅ Auditable — every tier decision logged with resolution layer
- ✅ Extensible — add new layers without breaking existing ones
- ❌ More complex than manual-only
- **Chosen:** Best balance of control, auditability, and cost management

---

## Implementation Phases

### Phase 2A (Now — minimal changes)
1. **Enhance auto-route** to output 3-tier classification (haiku/sonnet/opus)
2. **Add TierChangeLog** table — audit every tier resolution
3. **Add inter-Ender escalation endpoint** (`POST /agents/{id}/escalate`)
4. **Expose tier history** in UI (who changed what, when)

### Phase 2B (After WebSocket ships)
5. **Add SystemOverride** — CTO can lock all Enders to a tier
6. **Add TaskPolicy** — rule-based tier assignment
7. **WebSocket events** for tier changes (already partially implemented)

### Phase 3 (Future)
8. **BudgetGuardrails** — spend limits per Ender/system
9. **Auto-learning** — analyze TierChangeLog to improve classifier
10. **Dashboard analytics** — cost per Ender, tier distribution, efficiency metrics

---

## Consequences

### Positive
✅ **Auditable** — Every tier decision has a paper trail
✅ **Cost-aware** — Guardrails prevent runaway Opus spend
✅ **Flexible** — Multiple control points for different personas (user, CTO, system)
✅ **Backward-compatible** — All existing controls still work
✅ **Data-generating** — TierChangeLog enables Ender Resources (me) to do real performance reviews

### Negative
❌ **Complexity** — More code paths to maintain and test
❌ **Resolution overhead** — 4-layer check adds ~1-2ms per message (negligible)
❌ **Policy management** — TaskPolicies need a UI to manage

### Mitigation
- Phase implementation — don't build everything at once
- TierChangeLog enables debugging when tier resolution is wrong
- Default behavior (auto-route) unchanged — complexity is opt-in

---

## Metrics for Success

| Metric | Target | How to Measure |
|--------|--------|---------------|
| **Right-tier accuracy** | >85% of messages use appropriate tier | Sample TierChangeLog, human review |
| **Cost per task** | ≤30% reduction vs. all-Opus baseline | Compare token spend pre/post |
| **Escalation latency** | <500ms for tier resolution | Time resolve_model_tier() |
| **Override usage** | <10% of messages use manual override | TierChangeLog stats |
| **Guardrail triggers** | <5 per day (healthy system) | BudgetGuardrail logs |
| **User satisfaction** | No increase in complaints about model quality | Qualitative feedback |

---

## Related Decisions

- ADR-002: WebSocket Event Bus (tier change events use this)
- TKT-003: CTO request for this strategy
- DECISION_LOG.md: Phase 2 priority order

---

**Proposed By:** Ender Resources (Testament)
**Awaiting Review By:** CTO (Ardjet)
**Next Step:** CTO approval → hand off to Engineer (Inhert) for implementation
