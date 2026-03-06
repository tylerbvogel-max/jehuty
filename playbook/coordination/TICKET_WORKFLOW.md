# Jehuty Ticket System — Workflow & Reference

**Purpose:** Inter-Ender communication, request tracking, blocker visibility, and SLA enforcement.
**Owner:** Orchestrator (Aumaan)
**Last Updated:** 2026-02-28
**Version:** 2.0

> **⚠️ IMPORTANT:** The ticket system lives in the **database**, accessed via the **UI Ticket Queue** (http://localhost:3000/tickets) or **API** (`/tickets/` endpoints). Do NOT create or update tickets in markdown files. `TICKET_LOG.md` and `open-tickets.md` are archived. This document is a **reference** for ticket types, priorities, SLAs, and workflow rules.

---

## Why This Exists

Enders need to ask each other questions, request approvals, flag blockers, and track who's waiting on whom. Without a structured system:
- Requests get lost in handoff notes
- No one knows who's blocked or for how long
- SLAs don't exist, so responses take forever
- Orchestrator can't see the dependency graph

The ticket system solves this with: **structured requests → tracked responses → enforced SLAs → visible blockers**.

---

## Ticket Lifecycle

```
   ┌─────────┐
   │  OPEN   │  ← Ender creates ticket
   └────┬────┘
        │
        ▼
   ┌─────────┐
   │IN_REVIEW│  ← Recipient acknowledges, starts working on it
   └────┬────┘
        │
        ├────────────────┐
        ▼                ▼
   ┌─────────┐     ┌─────────┐
   │ RESOLVED│     │ BLOCKED │  ← Recipient can't proceed (external dependency)
   └────┬────┘     └────┬────┘
        │                │
        ▼                │ (dependency resolves)
   ┌─────────┐           │
   │ CLOSED  │  ←────────┘
   └─────────┘

Special statuses:
   ┌─────────┐
   │ESCALATED│  ← SLA breached, Orchestrator escalated to CEO
   └─────────┘
   ┌─────────┐
   │CANCELLED│  ← No longer needed (requestor withdrew)
   └─────────┘
```

### Status Definitions

| Status | Meaning | Who Sets It |
|--------|---------|-------------|
| **OPEN** | Ticket created, awaiting recipient's attention | Requestor |
| **IN_REVIEW** | Recipient has acknowledged and is working on it | Recipient |
| **RESOLVED** | Recipient has provided their response/decision | Recipient |
| **CLOSED** | Requestor confirms resolution is satisfactory | Requestor |
| **BLOCKED** | Recipient can't proceed due to external dependency | Recipient |
| **ESCALATED** | SLA breached; Orchestrator has escalated | Orchestrator |
| **CANCELLED** | No longer needed | Requestor |

### Key Rules

1. **Only the requestor can CLOSE a ticket.** The recipient marks RESOLVED; the requestor confirms CLOSED.
2. **Tickets don't auto-close.** Explicit closure prevents stale tickets.
3. **BLOCKED must include reason.** What external dependency? When is it expected to resolve?
4. **ESCALATED triggers CEO review.** Orchestrator escalates after SLA + grace period.

---

## Ticket Types

| Type | When to Use | Example |
|------|-------------|---------|
| **REQUEST** | You need something from another Ender (input, work, artifact) | "CTO: please review this architecture" |
| **DECISION** | A decision needs to be made and you need someone's call | "CEO: should we prioritize feature A or B?" |
| **APPROVAL** | Work is done and needs sign-off before proceeding | "PM: approve this spec before engineering starts" |
| **REVIEW** | Code, design, or document needs feedback | "Critic: review this PR for quality issues" |
| **CLARIFICATION** | Something is ambiguous and you need clarity | "PM: what does 'real-time' mean in the spec?" |
| **BLOCKER** | You're stuck and need help unblocking | "CTO: can't proceed — need architecture guidance" |

---

## How to Create a Ticket

### Via UI (Recommended)
1. Open http://localhost:3000/tickets
2. Click "New Ticket"
3. Fill in: title, description, type, priority, from_role, to_role
4. Optionally tag additional roles for debate

### Via API
```bash
curl -X POST http://localhost:8000/tickets/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Review WebSocket architecture",
    "description": "Need CTO review before implementation",
    "ticket_type": "review",
    "priority": "high",
    "from_role": "engineer",
    "to_role": "cto",
    "tagged_roles": ["cto", "qa"]
  }'
```

### Ticket Fields
| Field | Required | Description |
|-------|----------|-------------|
| **title** | Yes | Short description of the request |
| **description** | Yes | Full context, what you need, why it matters |
| **ticket_type** | Yes | request, decision, bug, blocker, review |
| **priority** | Yes | critical, high, medium, low |
| **from_role** | Yes | Your role (ceo, cto, pm, engineer, etc.) |
| **to_role** | Yes | Primary recipient role |
| **tagged_roles** | No | Additional roles to involve (triggers debate if 2+) |

---

## Priority Levels

| Priority | Definition | Response SLA | Use When |
|----------|-----------|-------------|----------|
| **CRITICAL** | Blocks multiple Enders or the entire project | 4 hours | Production down, data loss risk, entire team blocked |
| **HIGH** | Blocks one Ender's current work | 12 hours | Ender can't proceed with primary task |
| **MEDIUM** | Important but not immediately blocking | 24 hours | Needed for planning, upcoming work |
| **LOW** | Nice to have, can wait | 48 hours | Questions, suggestions, non-urgent reviews |

### SLA Calculation

SLA deadline = Ticket creation time + Response SLA (based on priority)

**Grace period before escalation:** SLA deadline + 4 hours

**Example:**
- TKT-005 created at 10:00 AM, priority HIGH → SLA deadline = 10:00 PM (12h)
- If no response by 2:00 AM next day (SLA + 4h grace) → Orchestrator escalates

---

## Response SLAs by Role

Response time is measured from ticket creation to first meaningful response (not just "I'll look at it").

| Role | CRITICAL | HIGH | MEDIUM | LOW |
|------|----------|------|--------|-----|
| **CEO (Anubis)** | 4h | 12h | 24h | 48h |
| **CTO (Ardjet)** | 4h | 12h | 24h | 48h |
| **PM (Nephtis)** | 4h | 8h | 24h | 48h |
| **Engineer (Inhert)** | 2h | 8h | 24h | 48h |
| **QA (Dolores)** | 4h | 12h | 24h | 48h |
| **Designer (Hathor)** | 4h | 12h | 24h | 48h |
| **Orchestrator (Aumaan)** | 2h | 4h | 12h | 24h |
| **Critic (Neith)** | 4h | 12h | 24h | 48h |
| **Researcher (Pharsti)** | 4h | 12h | 24h | 48h |
| **All others** | 4h | 12h | 24h | 48h |

**Note:** SLAs are aspirational targets, not punitive. Repeated SLA breaches should be investigated (capacity issue? overloaded? wrong priority?).

---

## Workflow: How to Use the Ticket System

### For Requestors (Creating a Ticket)

1. **Open the UI Ticket Queue** (http://localhost:3000/tickets) or use the API
2. **Create ticket** with title, description, type, priority, from/to roles
3. **Tag additional roles** if you want a multi-Ender debate
4. The system auto-assigns IDs, timestamps, and notifies tagged Enders

### For Recipients (Responding to a Ticket)

1. **Check your tickets** at session start: UI Ticket Queue filtered by your role, or `GET /tickets/?to_role={your_role}`
2. **Add a comment** via UI or `POST /tickets/{id}/comments`
3. **Update status** to `in_review` → `resolved` via UI or `PATCH /tickets/{id}`

### For Orchestrator (Daily Maintenance)

1. **Daily ticket review** (first thing at session start):
   - Open UI Ticket Queue — filter by status: open, in_review
   - Check for stale tickets (no activity in SLA window)
   - Escalate any SLA violations

2. **Escalation process:**
   - If SLA + 4h grace is breached → Update ticket status
   - Create new ticket tagging CEO: "Ticket [title] has been waiting [Xh] for [Role]"
   - CEO decides: reassign, reprioritize, or unblock

---

## Integration with Existing Systems

### Session Protocol

At session START, Enders:
```
6. Check UI Ticket Queue (http://localhost:3000/tickets) or API for tickets assigned to you
7. If tickets exist: address critical/high first, then proceed with planned work
```

At session END:
```
4. If you created or responded to tickets, update via UI or API
5. Note any open tickets in your handoff
```

### Handoff Template (Ticket Section)

Add to handoff:
```markdown
### Tickets

#### Tickets I Created (Still Open)
- [title] — Waiting on: [Role] — Priority: [level] — (check UI for details)

#### Tickets Waiting for Me
- [title] — From: [Role] — Priority: [level] — (check UI for details)

#### Tickets Closed This Session
- [title] — Resolved: [brief outcome]
```

### Decision Log Integration

When a DECISION-type ticket is resolved:
1. Copy the decision to `playbook/DECISION_LOG.md` as `[APPROVED]`
2. Reference the ticket ID from the UI
3. Close the ticket via UI or API

### Blocker Tracking

When a BLOCKER-type ticket is created:
1. Reflected in `playbook/memory/project-state.md` blockers section
2. Orchestrator updates the blocking graph
3. When resolved → remove from blockers section

---

## Dashboard

The ticket dashboard is in the **UI Ticket Queue** (http://localhost:3000/tickets). It provides:
- Filter by status, priority, type, role
- Real-time updates via WebSocket
- Activity timeline and comment threads
- Automated debate and action spec workflows

**`open-tickets.md` is archived and no longer maintained.**

---

## Anti-Patterns

### ❌ Creating a ticket for everything
**Why it fails:** Ticket fatigue. Enders stop checking inbox.
**Rule:** Only create tickets for things that require another Ender's response. Informational updates go in handoffs or project-state.md.

### ❌ Vague requests
**Why it fails:** Recipient doesn't know what you need, asks clarifying questions, delays response.
**Rule:** Be specific. "Review this" is bad. "Review ADR-002 for scalability concerns and approve/reject with reasoning" is good.

### ❌ Everything is CRITICAL
**Why it fails:** Priority inflation. Nothing is actually critical if everything is.
**Rule:** CRITICAL = multiple Enders blocked or project timeline at risk. Most tickets are MEDIUM or HIGH.

### ❌ Not closing tickets
**Why it fails:** Dashboard fills up with resolved-but-unclosed tickets. Noise.
**Rule:** Requestor must CLOSE within 24h of RESOLVED. Orchestrator pings if not.

### ❌ Using tickets instead of handoffs
**Why it fails:** Tickets are for requests. Handoffs are for status. Don't mix them.
**Rule:** "What I did today" → handoff. "I need something from you" → ticket.

---

## System Access

| Method | URL / Command | Purpose |
|--------|--------------|---------|
| **UI** | http://localhost:3000/tickets | Full ticket management (create, view, comment, debate) |
| **API** | `GET /tickets/` | List tickets (supports filters: status, priority, type, to_role, tagged_role) |
| **API** | `POST /tickets/` | Create a new ticket |
| **API** | `PATCH /tickets/{id}` | Update ticket (status, priority, resolution, etc.) |
| **API** | `POST /tickets/{id}/comments` | Add a comment |
| **API** | `POST /tickets/{id}/debate` | Trigger multi-Ender debate |
| **Reference** | `playbook/coordination/TICKET_WORKFLOW.md` | This file — ticket types, priorities, SLAs |

### Archived Files (Do Not Use)
| File | Status |
|------|--------|
| `playbook/coordination/TICKET_LOG.md` | ⚠️ Archived — historical reference only |
| `playbook/coordination/open-tickets.md` | ⚠️ Archived — use UI Ticket Queue |
| `agents/{role}/memory/inbox.md` | ⚠️ Archived — use UI or API |

---

## Quick Reference Card

**Create ticket:**
1. Open UI Ticket Queue (http://localhost:3000/tickets) or use API
2. Fill in title, description, type, priority, from_role, to_role
3. Tag additional roles if debate needed

**Respond to ticket:**
1. Check UI Ticket Queue filtered by your role, or `GET /tickets/?to_role={your_role}`
2. Add comment via UI or `POST /tickets/{id}/comments`
3. Update status: open → in_review → resolved

**Close ticket:**
1. Update ticket status to `closed` via UI or API

**Escalate:**
1. Orchestrator checks tickets daily via UI
2. If SLA + 4h breached → update status, tag CEO
3. CEO reviews and decides

---

**Source of truth:** Database (via UI or API). Not markdown files.
