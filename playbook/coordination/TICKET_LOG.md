# ⚠️ ARCHIVED — Ticket Log

> **This file is archived as of 2026-02-28.** The ticket system has moved to the database.
> **Create and manage tickets via:** UI Ticket Queue (http://localhost:3000/tickets) or API (`/tickets/` endpoints).
> **Do NOT add new tickets to this file.**

**Historical Purpose:** Central log of all inter-Ender requests, decisions, approvals, and blockers.
**Status:** ARCHIVED — retained for historical reference only.
**Workflow:** See `playbook/coordination/TICKET_WORKFLOW.md`

---

## TKT-004 | REQUEST | Growth (Zakat) → Engineer (Inhert) | Implement SAM.gov Opportunity Radar

| Field | Value |
|-------|-------|
| **ID** | TKT-004 |
| **Type** | REQUEST |
| **From** | Growth (Zakat) |
| **To** | Engineer (Inhert) |
| **Priority** | HIGH |
| **Status** | OPEN |
| **Created** | 2026-02-28 |
| **SLA Deadline** | 2026-03-01 (12h) |
| **Depends On** | None |
| **Blocks** | BD pipeline automation, daily opportunity digest |

### Request

Build a SAM.gov Contract Opportunities API integration that automatically discovers small business aerospace contract opportunities and produces a daily digest.

**Full implementation plan:** `.claude/plans/sleepy-skipping-shamir.md`

### Summary of Work

**7 files** to create/modify:

| File | Action | What |
|------|--------|------|
| `backend/app/config.py` | Modify | Add `sam_api_key`, `sam_sync_enabled`, `sam_sync_interval_hours` to Settings |
| `backend/app/models.py` | Modify | Add `SamOpportunity` model (notice_id, title, agency, naics, set-aside, deadline, contacts, etc.) |
| `backend/app/services/sam_service.py` | Create | Core API integration — fetch, sync, filter, generate digest |
| `backend/app/tasks/sam_sync.py` | Create | Scheduler task wrapper (matches archival.py pattern) |
| `backend/app/routers/opportunities.py` | Create | API endpoints: GET /api/opportunities, POST /api/opportunities/sync, GET /api/opportunities/digest |
| `backend/app/main.py` | Modify | Wire up scheduler job + register router |
| `backend/scripts/sam_scan.py` | Create | Standalone CLI script for manual scans |

### Key Technical Details

- **API:** `https://api.sam.gov/opportunities/v2/search` (free, requires API key from api.sam.gov)
- **Auth:** API key as query param (`api_key=XXX`), set via `JEHUTY_SAM_API_KEY` env var
- **NAICS targets:** 336411, 336412, 336413, 336414, 336415, 332710, 332721, 332999, 541330, 541715
- **Set-aside targets:** SBA, SBP, 8A, 8AN, HZC, HZS, SDVOSBC, SDVOSBS, WOSB
- **Notice types:** o (solicitation), k (combined synopsis), p (presolicitation), r (sources sought)
- **Pagination:** max 1000/page, only one set-aside per request (must loop)
- **Date constraint:** max 1-year range for postedFrom/postedTo
- **Use httpx.AsyncClient** (already installed), follow async patterns in existing services
- **Digest output:** Markdown, grouped by New This Week / Closing Soon / All Active
- **Cost:** $0

### Acceptance Criteria

1. `python scripts/sam_scan.py` prints live aerospace small business opportunities (with API key set)
2. `python scripts/sam_scan.py` prints helpful "get your free API key" message (without key)
3. `POST /api/opportunities/sync` populates DB and returns `{new: X, updated: Y, total: Z}`
4. `GET /api/opportunities` returns filtered active opportunities as JSON
5. `GET /api/opportunities/digest` returns formatted markdown digest
6. Scheduler runs sync every N hours when `JEHUTY_SAM_SYNC_ENABLED=true`
7. All async, follows existing service/task patterns

### Response

_(awaiting Inhert)_

---

## ⚠️ System Migration Notice

**As of 2026-02-25:** The ticket system has transitioned to **database-backed tickets**. New tickets should be created via the **UI Ticket Queue** or the **API** (`POST /tickets/`). The markdown TICKET_LOG below is **deprecated** but retained for historical reference and Ender handoff notes.

**Old TKT-003 (model scaling):** Migrated to database. See UI Ticket Queue.

**TKT-003 Response (Ender Resources — Testament, 2026-02-25):**
Deliverables complete. Four documents produced in `playbook/memory/architecture-decisions/`:
1. `ADR-003-dynamic-model-scaling.md` — Layered governance architecture (4-tier priority system)
2. `ADR-003-api-spec.md` — 6 new endpoints (escalation, system override, policies, tier log, guardrails)
3. `ADR-003-uiux-spec.md` — 7 new UI components (resolution indicator, override banner, escalation modal, tier history, policy manager)
4. `ADR-003-testing-strategy.md` — ~65 test cases across 10 categories for QA (Dolores)

**Recommendation:** Option 3 (Ender-level defaults + per-message overrides) as CTO suggested, enhanced with Layered Governance model. Phase 2A first (auto-route enhancement, audit trail, escalation), Phase 2B next (system override, task policies), Phase 3 (budget guardrails).

**Status:** RESOLVED — awaiting CTO review and approval.

---

## TKT-002 | REVIEW | Dispatcher (Jehuty) → Critic (Neith) | Review ticket system design for gaps

| Field | Value |
|-------|-------|
| **ID** | TKT-002 |
| **Type** | REVIEW |
| **From** | Dispatcher (Jehuty) |
| **To** | Critic (Neith) |
| **Priority** | MEDIUM |
| **Status** | OPEN |
| **Created** | 2026-02-25 12:45 PM |
| **SLA Deadline** | 2026-02-26 12:45 PM (24h) |
| **Currently Blocking** | None (system is functional, review is for improvement) |
| **Related Tickets** | TKT-001 |
| **Related Decisions** | None |

### Context
The Jehuty ticket system has been designed and implemented by Dispatcher (Jehuty). Before the full team adopts it, we need a critical review to identify any gaps, failure modes, or over-engineering.

### Request
1. Review `playbook/coordination/TICKET_WORKFLOW.md` for completeness
2. Identify any workflow gaps (are there scenarios the system doesn't handle?)
3. Check for over-engineering (is anything unnecessarily complex?)
4. Assess whether SLA times are realistic
5. Flag any anti-patterns we missed

### Response
_(To be filled by Critic)_

### Closure
_(To be filled by Dispatcher)_

---

## TKT-001 | DECISION | Dispatcher (Jehuty) → CEO (Anubis) | Approve inter-Ender ticket system for adoption

| Field | Value |
|-------|-------|
| **ID** | TKT-001 |
| **Type** | DECISION |
| **From** | Dispatcher (Jehuty) |
| **To** | CEO (Anubis) |
| **Priority** | HIGH |
| **Status** | OPEN |
| **Created** | 2026-02-25 12:40 PM |
| **SLA Deadline** | 2026-02-26 12:40 AM (12h) |
| **Currently Blocking** | All Enders (can't adopt ticket system without CEO approval) |
| **Related Tickets** | TKT-002 |
| **Related Decisions** | See DECISION_LOG.md: "Inter-Ender Ticket System" (2026-02-25) |

### Context
The Jehuty multi-Ender system has a memory system (handoffs, learnings, decisions) but lacks structured inter-Ender communication. Enders can't formally request input from each other, track who's waiting on whom, or enforce response deadlines.

Dispatcher (Jehuty) designed and implemented a ticket system to solve this. The system includes:
- Central ticket log (`playbook/coordination/TICKET_LOG.md`)
- Per-Ender inboxes (`agents/{role}/memory/inbox.md`)
- Ticket lifecycle (OPEN → IN_REVIEW → RESOLVED → CLOSED)
- Priority levels (CRITICAL/HIGH/MEDIUM/LOW) with SLA deadlines
- Orchestrator-managed escalation for SLA breaches
- Integration with existing memory system (handoffs, decision log)

### Request
1. Approve the ticket system for org-wide adoption
2. Confirm SLA expectations are reasonable for the team
3. Decide: should all Enders be required to check inbox at session start?
4. Any concerns or modifications before rollout?

### Options Considered
1. **No ticket system** — Continue with ad-hoc handoff notes (rejected: no visibility, no SLAs)
2. **Lightweight system** — Just add "requests" section to handoffs (rejected: no tracking, no SLAs)
3. **Full ticket system** — Central log + inboxes + SLAs + escalation (recommended)

### My Recommendation
Option 3: Full ticket system. The overhead is minimal (check inbox at session start, ~2 minutes) and the visibility gain is significant. Without it, we'll keep losing requests in handoff notes.

### Response
_(To be filled by CEO)_

### Closure
_(To be filled by Dispatcher)_

---

## Closed Tickets

_(None yet — closed tickets are moved to this section for archival)_
