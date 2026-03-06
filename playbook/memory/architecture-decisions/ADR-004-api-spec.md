# ADR-003 Companion: API Spec — Dynamic Model Scaling

**Related:** ADR-003-dynamic-model-scaling.md
**Date:** 2026-02-25
**Owner:** Ender Resources (Testament)

---

## Summary of Changes

### Existing Endpoints (No Changes)
These continue to work as-is:
- `POST /agents/spawn` — `model_tier` field unchanged
- `PATCH /agents/{id}` — `model_tier` update unchanged
- `POST /agents/{id}/chat` — `model_override` field unchanged

### New Endpoints

---

### 1. Inter-Ender Escalation

```
POST /agents/{agent_id}/escalate
```

**Purpose:** Allow Enders or users to request a tier change for a specific Ender.

**Request Body:**
```json
{
    "requested_tier": "opus",           // Required: "haiku", "sonnet", "opus"
    "reason": "Critical architecture decision",  // Required: human-readable
    "requested_by": "pm",              // Required: role key of requester
    "scope": "conversation",           // Optional: "message" | "conversation" | "permanent" (default: "conversation")
    "expires_after_messages": 5        // Optional: auto-revert after N messages (only for "conversation" scope)
}
```

**Response (200):**
```json
{
    "escalation_id": "uuid",
    "agent_id": "uuid",
    "previous_tier": "auto",
    "new_tier": "opus",
    "scope": "conversation",
    "expires_after_messages": 5,
    "created_at": "2026-02-25T20:00:00Z"
}
```

**Response (400):**
```json
{
    "detail": "Invalid tier. Must be one of: haiku, sonnet, opus"
}
```

**Response (404):**
```json
{
    "detail": "Ender not found"
}
```

**Response (409):**
```json
{
    "detail": "System override active — cannot escalate while override is in effect",
    "override_tier": "haiku",
    "override_reason": "Cost control lockdown"
}
```

**Side Effects:**
- Creates entry in `TierChangeLog`
- Emits WebSocket event: `{"type": "agent_tier_escalated", "agent_id": "...", "new_tier": "opus"}`

---

### 2. De-escalation (Revert)

```
DELETE /agents/{agent_id}/escalate
```

**Purpose:** Revert an active escalation back to the Ender's default tier.

**Response (200):**
```json
{
    "agent_id": "uuid",
    "reverted_from": "opus",
    "reverted_to": "auto",
    "reason": "Escalation expired or manually reverted"
}
```

---

### 3. System Override (CTO/Admin)

```
POST /system/override
```

**Purpose:** Force all Enders to a specific tier. Only CTO or admin should use this.

**Request Body:**
```json
{
    "forced_tier": "haiku",                    // Required
    "reason": "Cost control — budget exceeded", // Required
    "set_by": "cto",                           // Required
    "expires_at": "2026-02-26T00:00:00Z"       // Optional: auto-expire
}
```

**Response (200):**
```json
{
    "override_id": "uuid",
    "forced_tier": "haiku",
    "active": true,
    "expires_at": "2026-02-26T00:00:00Z"
}
```

**Side Effects:**
- All Enders immediately resolve to this tier (except per-message user overrides)
- WebSocket broadcast: `{"type": "system_override_activated", "forced_tier": "haiku"}`

```
DELETE /system/override
```

**Purpose:** Remove active system override.

**Response (200):**
```json
{
    "message": "System override deactivated",
    "previous_tier": "haiku"
}
```

---

### 4. Task Policies (CRUD)

```
GET    /policies                    # List all task policies
POST   /policies                    # Create new policy
PATCH  /policies/{id}               # Update policy
DELETE /policies/{id}               # Delete policy
```

**Create Request:**
```json
{
    "name": "critical-tasks",
    "match_rules": {
        "conditions": [
            {"field": "task_contains", "value": "architecture"},
            {"field": "task_contains", "value": "security"}
        ],
        "operator": "OR"
    },
    "forced_tier": "opus",
    "priority": 100,
    "active": true
}
```

**Match Rule Fields:**
- `task_contains` — Ender's task description contains string
- `role_equals` — Ender's role matches
- `agent_name_contains` — Ender name matches pattern
- `message_length_gt` — Message longer than N characters

**Response (200):**
```json
{
    "id": "uuid",
    "name": "critical-tasks",
    "match_rules": { "..." },
    "forced_tier": "opus",
    "priority": 100,
    "active": true,
    "created_at": "2026-02-25T20:00:00Z"
}
```

---

### 5. Tier Change Log (Read-Only)

```
GET /tier-log
```

**Query Parameters:**
- `agent_id` — Filter by Ender (optional)
- `resolution_layer` — Filter by layer: "user_override", "system_override", "task_policy", "agent_default", "auto_route" (optional)
- `since` — ISO datetime (optional)
- `limit` — Max results (default 50, max 200)

**Response (200):**
```json
{
    "entries": [
        {
            "id": "uuid",
            "agent_id": "uuid",
            "message_id": "uuid",
            "previous_tier": "auto",
            "new_tier": "opus",
            "resolution_layer": "auto_route",
            "reason": "Classifier escalated: architecture decision detected",
            "triggered_by": "auto-route",
            "created_at": "2026-02-25T20:15:00Z"
        }
    ],
    "total": 142,
    "limit": 50,
    "offset": 0
}
```

---

### 6. Budget Guardrails (Phase 3)

```
GET    /guardrails                  # List guardrails
POST   /guardrails                  # Create guardrail
PATCH  /guardrails/{id}             # Update guardrail
DELETE /guardrails/{id}             # Delete guardrail
```

**Create Request:**
```json
{
    "scope": "system",
    "max_opus_messages_per_hour": 20,
    "max_opus_messages_per_day": 100,
    "max_sonnet_messages_per_hour": 50,
    "alert_threshold_pct": 80,
    "action_on_breach": "downgrade"
}
```

_Deferred to Phase 3 — documented here for completeness._

---

## WebSocket Events (New)

These events are broadcast via the existing WebSocket event bus (ADR-002):

| Event Type | Payload | When |
|------------|---------|------|
| `agent_tier_escalated` | `{agent_id, new_tier, requested_by, reason, scope}` | Inter-Ender escalation |
| `agent_tier_reverted` | `{agent_id, reverted_from, reverted_to}` | Escalation reverted |
| `system_override_activated` | `{forced_tier, reason, set_by, expires_at}` | CTO activates override |
| `system_override_deactivated` | `{previous_tier}` | Override removed |
| `guardrail_alert` | `{scope, metric, current_value, threshold, action}` | Budget threshold hit |

---

## Schema Changes (Pydantic)

```python
# New schemas to add to backend/app/schemas.py

class EscalationRequest(BaseModel):
    requested_tier: str          # "haiku", "sonnet", "opus"
    reason: str
    requested_by: str            # role key
    scope: str = "conversation"  # "message", "conversation", "permanent"
    expires_after_messages: int | None = None

class EscalationResponse(BaseModel):
    escalation_id: str
    agent_id: str
    previous_tier: str
    new_tier: str
    scope: str
    expires_after_messages: int | None
    created_at: datetime

class SystemOverrideRequest(BaseModel):
    forced_tier: str
    reason: str
    set_by: str
    expires_at: datetime | None = None

class SystemOverrideResponse(BaseModel):
    override_id: str
    forced_tier: str
    active: bool
    expires_at: datetime | None

class TaskPolicyCreate(BaseModel):
    name: str
    match_rules: dict
    forced_tier: str
    priority: int = 0
    active: bool = True

class TaskPolicyResponse(BaseModel):
    id: str
    name: str
    match_rules: dict
    forced_tier: str
    priority: int
    active: bool
    created_at: datetime

class TierLogEntry(BaseModel):
    id: str
    agent_id: str
    message_id: str | None
    previous_tier: str
    new_tier: str
    resolution_layer: str
    reason: str | None
    triggered_by: str
    created_at: datetime

class TierLogResponse(BaseModel):
    entries: list[TierLogEntry]
    total: int
    limit: int
    offset: int
```

---

**Next:** UI/UX spec (ADR-003-uiux-spec.md)
