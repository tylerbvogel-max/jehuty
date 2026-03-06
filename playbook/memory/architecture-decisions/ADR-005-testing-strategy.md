# ADR-003 Companion: Testing Strategy — Dynamic Model Scaling

**Related:** ADR-003-dynamic-model-scaling.md
**Date:** 2026-02-25
**Owner:** Ender Resources (Testament)
**For:** QA (Dolores)

---

## Overview

This document specifies what QA must verify for the dynamic model scaling system. Tests are organized by the layered governance model (Layers 1–4) plus cross-cutting concerns.

---

## 1. Layer 1: Auto-Route (Enhanced Classifier)

### Unit Tests

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| AR-01 | Simple greeting → classify | Returns `"haiku"` |
| AR-02 | "Write a function to sort an array" → classify | Returns `"sonnet"` |
| AR-03 | "Design the authentication architecture for a multi-tenant SaaS" → classify | Returns `"opus"` |
| AR-04 | Classification with synopsis context | Synopsis influences tier choice |
| AR-05 | Classification returns confidence score | 0.0–1.0, well-calibrated |
| AR-06 | Empty message → classify | Returns `"haiku"` (safe default) |
| AR-07 | Very long message (>10k chars) → classify | Doesn't timeout, returns valid tier |

### Integration Tests

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| AR-10 | Send message with Ender on `auto` → check model used | Model matches classifier output |
| AR-11 | Send 3 messages → verify synopsis generated after Opus turn | Synopsis exists in DB |
| AR-12 | Sonnet classification → resolve_model returns Sonnet model ID | Correct model ID string |

---

## 2. Layer 2: Ender Default

### Unit Tests

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| AD-01 | Ender with `model_tier="haiku"` → resolve | Always returns Haiku, skips classifier |
| AD-02 | Ender with `model_tier="sonnet"` → resolve | Always returns Sonnet |
| AD-03 | Ender with `model_tier="opus"` → resolve | Always returns Opus |
| AD-04 | Ender with `model_tier="auto"` → resolve | Falls through to Layer 1 |
| AD-05 | PATCH Ender tier from "auto" to "sonnet" | Subsequent messages use Sonnet |
| AD-06 | Cycle tier: auto → haiku → sonnet → opus → auto | Each step updates correctly |

### Integration Tests

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| AD-10 | Spawn Ender with `model_tier="sonnet"` → send message | Message processed by Sonnet |
| AD-11 | Change Ender tier mid-conversation | Next message uses new tier |
| AD-12 | WebSocket event emitted on tier change | Client receives `agent_tier_change` event |

---

## 3. Layer 3: Task Policy

### Unit Tests

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| TP-01 | Create policy: task contains "architecture" → opus | Policy saved in DB |
| TP-02 | Ender task matches policy | resolve_model returns policy tier |
| TP-03 | Ender task does NOT match policy | Falls through to Layer 2 |
| TP-04 | Multiple policies match → highest priority wins | Correct policy applied |
| TP-05 | Disabled policy → should not match | Falls through |
| TP-06 | Policy with role_equals condition | Only matches specified role |
| TP-07 | Policy with OR conditions | Matches if any condition true |
| TP-08 | Policy with AND conditions | Matches only if all conditions true |
| TP-09 | Delete policy → no longer matches | Falls through |

### Integration Tests

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| TP-10 | Create policy → spawn Ender matching policy → send message | Message uses policy tier |
| TP-11 | Create policy → spawn Ender NOT matching → send message | Message uses Ender default or auto |
| TP-12 | Update policy priority → re-evaluate | New priority order respected |

---

## 4. Layer 4: System Override

### Unit Tests

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| SO-01 | Activate system override → haiku | All Enders resolve to Haiku |
| SO-02 | Activate override → Ender with explicit tier | Override wins over Ender tier |
| SO-03 | Activate override → task policy exists | Override wins over policy |
| SO-04 | Deactivate override | Enders revert to normal resolution |
| SO-05 | Override with expiry → time passes | Auto-deactivates after expiry |
| SO-06 | Activate override → user per-message override | User override STILL wins |
| SO-07 | Try to escalate Ender while override active | Returns 409 conflict |

### Integration Tests

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| SO-10 | Activate override → send messages to 3 different Enders | All use override tier |
| SO-11 | WebSocket broadcast on override activation | All clients receive event |
| SO-12 | Override banner displayed in frontend | Banner shows with correct info |
| SO-13 | Deactivate override → WebSocket broadcast | Clients receive deactivation event |

---

## 5. Inter-Ender Escalation

### Unit Tests

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| IE-01 | POST escalation with valid data | 200, escalation created |
| IE-02 | POST escalation with invalid tier | 400 error |
| IE-03 | POST escalation for nonexistent Ender | 404 error |
| IE-04 | POST escalation while system override active | 409 conflict |
| IE-05 | Escalation with scope="message" | Only affects next message |
| IE-06 | Escalation with scope="conversation" | Affects all messages until revert |
| IE-07 | Escalation with expires_after_messages=5 | Reverts after 5th message |
| IE-08 | DELETE escalation (manual revert) | Ender returns to previous tier |
| IE-09 | Escalation with scope="permanent" | Changes agent.model_tier in DB |

### Integration Tests

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| IE-10 | Escalate Ender → send message → verify model | Correct model used |
| IE-11 | Escalate with expiry → send N+1 messages | N+1th message uses original tier |
| IE-12 | WebSocket event on escalation | Clients receive `agent_tier_escalated` |

---

## 6. Tier Resolution Priority (Cross-Layer)

These tests verify the full resolution stack works correctly when multiple layers conflict.

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| PR-01 | User override + system override + policy + Ender default all set | User override wins |
| PR-02 | System override + policy + Ender default (no user override) | System override wins |
| PR-03 | Policy + Ender default (no override) | Policy wins |
| PR-04 | Ender default only (no policy, no override) | Ender default used |
| PR-05 | All layers empty → auto | Auto-route classifier runs |
| PR-06 | System override active + user sends with model_override | User override wins |

---

## 7. TierChangeLog (Audit Trail)

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| TL-01 | Send message → check TierChangeLog | Entry created with correct fields |
| TL-02 | Log entry has correct resolution_layer | Matches actual layer that decided |
| TL-03 | Log entry has correct triggered_by | Shows who/what triggered |
| TL-04 | GET /tier-log with agent_id filter | Returns only that Ender's entries |
| TL-05 | GET /tier-log with resolution_layer filter | Returns only matching entries |
| TL-06 | GET /tier-log with since filter | Returns only entries after timestamp |
| TL-07 | GET /tier-log pagination | Limit and offset work correctly |

---

## 8. Cost Guardrails (Phase 3 — Documented for Future)

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| CG-01 | Set max_opus_per_hour=5 → send 6 opus messages | 6th triggers guardrail action |
| CG-02 | Guardrail action="warn" | Warning logged, message still sent |
| CG-03 | Guardrail action="downgrade" | 6th message auto-downgrades to Sonnet |
| CG-04 | Guardrail action="block" | 6th message rejected with error |
| CG-05 | Alert threshold at 80% | Alert fired at message 4 of 5 |
| CG-06 | WebSocket event on guardrail trigger | Clients receive `guardrail_alert` |

---

## 9. Edge Cases & Error Handling

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| EC-01 | Invalid model_tier value in PATCH | 400 error, no state change |
| EC-02 | Escalation to same tier Ender is already on | 200 but no-op (idempotent) |
| EC-03 | Two system overrides activated simultaneously | Only one active at a time (latest wins) |
| EC-04 | Delete policy that's currently matching an Ender | Next message falls through |
| EC-05 | Ender deleted while escalation active | Escalation cleaned up |
| EC-06 | Very rapid tier changes (10/second) | No race conditions, log is consistent |
| EC-07 | WebSocket client disconnects during override broadcast | No errors, other clients unaffected |
| EC-08 | Database unavailable during tier resolution | Graceful fallback to Haiku (safe default) |

---

## 10. Performance Tests

| Test ID | Description | Target |
|---------|-------------|--------|
| PF-01 | resolve_model_tier() latency (no DB hits) | <5ms |
| PF-02 | resolve_model_tier() latency (with policy check) | <20ms |
| PF-03 | TierChangeLog write latency | <10ms |
| PF-04 | GET /tier-log with 1000 entries | <100ms |
| PF-05 | 10 concurrent Enders, all resolving simultaneously | No deadlocks, <50ms each |

---

## Test Infrastructure Notes

### Fixtures Needed
- `agent_with_tier(tier)` — Create Ender with specific model_tier
- `system_override(tier)` — Activate system override
- `task_policy(name, rules, tier)` — Create task policy
- `escalation(agent_id, tier, scope)` — Create escalation

### Mocking
- **Classifier:** Mock `classify_message()` to return deterministic results for unit tests
- **WebSocket:** Use FastAPI TestClient WebSocket support for event verification
- **Time:** Mock datetime for expiry tests

### Test Data
- Maintain a set of messages with known classification outcomes
- Cover all three tiers: simple (haiku), moderate (sonnet), complex (opus)

---

## Acceptance Criteria

**Minimum for Phase 2A launch:**
- [ ] All Layer 1 tests pass (AR-*)
- [ ] All Layer 2 tests pass (AD-*)
- [ ] All escalation tests pass (IE-*)
- [ ] All priority resolution tests pass (PR-*)
- [ ] All TierChangeLog tests pass (TL-*)
- [ ] All edge case tests pass (EC-*)
- [ ] Performance targets met (PF-*)

**Minimum for Phase 2B launch:**
- [ ] All Layer 3 tests pass (TP-*)
- [ ] All Layer 4 tests pass (SO-*)

**Phase 3:**
- [ ] All guardrail tests pass (CG-*)

---

**Total test count:** ~65 tests across all phases
**Estimated QA effort:** 3-4 days for Phase 2A, 2 days for Phase 2B

---

**For:** QA (Dolores) — please review and flag any gaps
**Approved by:** Pending CTO (Ardjet) review
