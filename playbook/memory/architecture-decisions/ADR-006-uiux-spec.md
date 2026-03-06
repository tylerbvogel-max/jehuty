# ADR-003 Companion: UI/UX Spec — Dynamic Model Scaling

**Related:** ADR-003-dynamic-model-scaling.md
**Date:** 2026-02-25
**Owner:** Ender Resources (Testament)

---

## Current UI State

### Dashboard (Dashboard.tsx)
- **Spawn form:** Dropdown to select `model_tier` (auto/haiku/sonnet/opus)
- **Ender cards:** Tier badge (clickable, cycles through tiers)
- **WebSocket:** Real-time tier change updates

### Chat View (ChatView.tsx)
- **Message input:** Dropdown to force model override per message
- **Message display:** Model badge showing which model processed each message

---

## New UI Elements

### 1. Tier Resolution Indicator (Per Message)

**Location:** Next to the existing model badge on each message

**What it shows:** WHY this model was used — the resolution layer.

```
┌─────────────────────────────────────────────────┐
│ 🤖 Ender response...                             │
│                                                 │
│ [opus ●] via auto-route                         │
│          ^^^^^^^^^^^^                            │
│          NEW: shows resolution layer             │
└─────────────────────────────────────────────────┘
```

**Resolution labels:**
- `via auto-route` — Classifier decided
- `via Ender default` — Ender's configured tier
- `via task policy: critical-tasks` — Policy name
- `via system override` — CTO lockdown
- `via user override` — User forced it
- `via escalation (PM)` — Another Ender requested it

**Interaction:** Click the label → tooltip with full reason from TierChangeLog.

---

### 2. System Override Banner

**Location:** Top of Dashboard, above Ender list. Full-width, attention-grabbing.

**When visible:** Only when a system override is active.

```
┌─────────────────────────────────────────────────────────────────┐
│ ⚠️  SYSTEM OVERRIDE ACTIVE — All Enders locked to Haiku        │
│     Reason: Cost control     Set by: CTO     Expires: 6h       │
│                                              [Deactivate]       │
└─────────────────────────────────────────────────────────────────┘
```

**Colors:**
- Haiku override: Green banner (cost saving mode)
- Sonnet override: Amber banner (moderate mode)
- Opus override: Purple banner (max quality mode)

---

### 3. Escalation Controls (Chat View)

**Location:** Chat header bar, next to existing model override dropdown.

**New button:** "Request Escalation" — for when a user (acting as an Ender role) wants to escalate another Ender.

```
┌─────────────────────────────────────────────────┐
│ Ender: Inhert (Engineer)  [sonnet ●]            │
│ ┌──────────┐  ┌─────────────────────┐           │
│ │ Auto-route▾│ │ 🔺 Request Escalation│          │
│ └──────────┘  └─────────────────────┘           │
└─────────────────────────────────────────────────┘
```

**Click "Request Escalation" → Modal:**

```
┌─────────────────────────────────────────┐
│ Request Model Escalation                │
│                                         │
│ Escalate to:  [Opus ▾]                  │
│                                         │
│ Reason:       [________________________]│
│               [________________________]│
│                                         │
│ Scope:        ○ This message only       │
│               ● This conversation       │
│               ○ Permanent               │
│                                         │
│ Auto-revert after: [5] messages         │
│ (only for conversation scope)           │
│                                         │
│ Requesting as: [PM ▾]                   │
│                                         │
│         [Cancel]  [Request Escalation]  │
└─────────────────────────────────────────┘
```

---

### 4. Ender Card Enhancements (Dashboard)

**Current:** Tier badge (clickable cycle)

**New additions:**

```
┌──────────────────────────────────────────┐
│ Inhert (Engineer)          [opus ●]      │
│ Task: Implement WebSocket...             │
│ Status: Running                          │
│                                         │
│ 📊 Tier: opus (escalated by PM)  ← NEW  │
│ ⏱️  Reverts in: 3 messages       ← NEW  │
│ 📈 Messages today: 24 (8 opus)   ← NEW  │
└──────────────────────────────────────────┘
```

**New info lines:**
- **Tier source:** Shows who/what set the current tier
- **Revert countdown:** If escalation has expiry
- **Usage stats:** Quick glance at tier distribution

---

### 5. Tier History Panel

**Location:** New tab/panel in Ender Detail view (alongside Chat).

**Purpose:** Show the full TierChangeLog for this Ender.

```
┌─────────────────────────────────────────────────────┐
│ Tier History — Inhert (Engineer)                     │
│                                                     │
│ ┌─────────┬──────────┬────────────┬────────────────┐│
│ │ Time    │ Tier     │ Layer      │ Triggered By   ││
│ ├─────────┼──────────┼────────────┼────────────────┤│
│ │ 20:15   │ opus     │ auto-route │ classifier     ││
│ │ 20:12   │ haiku    │ auto-route │ classifier     ││
│ │ 20:10   │ opus     │ escalation │ PM (Nephtis)   ││
│ │ 20:05   │ sonnet   │ ender def  │ user           ││
│ │ 19:50   │ auto     │ spawn      │ user           ││
│ └─────────┴──────────┴────────────┴────────────────┘│
│                                                     │
│ 📊 Session stats: 60% haiku, 25% opus, 15% sonnet  │
└─────────────────────────────────────────────────────┘
```

---

### 6. Task Policy Manager (Settings/Admin)

**Location:** New "Policies" section in Settings or Admin panel.

```
┌─────────────────────────────────────────────────────┐
│ Model Scaling Policies                               │
│                                                     │
│ [+ New Policy]                                      │
│                                                     │
│ ┌─────────────────────────────────────────────────┐ │
│ │ 🟢 critical-tasks              [opus]  P:100   │ │
│ │ When: task contains "architecture" OR "security"│ │
│ │                          [Edit] [Disable] [Del] │ │
│ ├─────────────────────────────────────────────────┤ │
│ │ 🟢 code-review                 [sonnet] P:50   │ │
│ │ When: role = "critic"                           │ │
│ │                          [Edit] [Disable] [Del] │ │
│ ├─────────────────────────────────────────────────┤ │
│ │ 🔴 budget-saver (disabled)     [haiku]  P:200  │ │
│ │ When: all Enders                                │ │
│ │                          [Edit] [Enable]  [Del] │ │
│ └─────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────┘
```

---

### 7. System Override Control (Admin Only)

**Location:** Settings → System section, or accessible via keyboard shortcut.

```
┌─────────────────────────────────────────┐
│ System Override                          │
│                                         │
│ Status: ○ Inactive                      │
│                                         │
│ Force all Enders to: [Haiku ▾]          │
│ Reason: [________________________]      │
│ Auto-expire after:   [6 hours ▾]        │
│                                         │
│ ⚠️  This overrides ALL Ender settings   │
│    and task policies. User per-message  │
│    overrides still work.                │
│                                         │
│              [Activate Override]         │
└─────────────────────────────────────────┘
```

---

## Implementation Priority

| Component | Phase | Effort | Dependencies |
|-----------|-------|--------|-------------|
| Tier resolution indicator | 2A | S | TierChangeLog API |
| System override banner | 2B | S | System override API |
| Escalation modal | 2A | M | Escalation API |
| Ender card enhancements | 2A | S | TierChangeLog API |
| Tier history panel | 2A | M | TierChangeLog API |
| Task policy manager | 2B | L | Policy CRUD API |
| System override control | 2B | S | System override API |

**S** = Small (< 1 day), **M** = Medium (1-2 days), **L** = Large (2-3 days)

---

## Design Principles

1. **Progressive disclosure** — Basic users see tier badges. Power users find escalation, policies, history.
2. **No surprises** — Always show WHY a tier was chosen. Resolution layer is visible.
3. **Escape hatch** — Per-message override always works, regardless of system state.
4. **Color consistency** — Green = Haiku, Amber = Sonnet, Purple = Opus, Gray = Auto. Everywhere.
5. **Real-time** — All tier changes reflected immediately via WebSocket.

---

**Next:** Testing strategy (ADR-003-testing-strategy.md)
