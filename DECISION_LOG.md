# DECISION_LOG.md

## Active Decisions

### [APPROVED] Phase 2 Development Priority Order
- **Owner:** CTO (Ardjet)
- **Context:** Determining next development steps after Phase 1 MVP completion
- **Participants:** CTO (Ardjet), PM (Nebula), Engineer (Viper)
- **Decided:** 2026-02-24
- **Decision:** Execute Phase 2 in the following order:
  1. **CLI Research Spike** [2 days, timeboxed] — Resolve the 5 open Claude Code integration questions from REQUIREMENTS.md §10
  2. **PM Writes Phase 2 Specs** [parallel with spike] — Given/When/Then acceptance criteria for all Phase 2 items
  3. **WebSocket Real-Time Updates** — Implement event bus in service layer, push agent status changes to frontend
  4. **Alembic Migrations + Pytest Infrastructure** — Schema migration support, integration tests for core flows (spawn, message, status)
  5. **Error Handling Improvements** — Better error display across frontend and backend
  6. **Agent Output Log Viewer** — Streaming output display for active agents
- **Reasoning:**
  - Research spike must come first because integration unknowns (how Claude CLI exposes state, stdin routing, output format) determine architectural choices for everything else
  - WebSocket is highest user-value item — transforms static dashboard into live control panel
  - Alembic prevents schema migration pain before real data accumulates
  - Tests enable fast iteration without manual QA on every change
  - Error handling and log viewer are incremental improvements that build on the above
- **Input From:**
  - PM (Nebula): Prioritized by user value — real-time updates, error handling, log viewer are top 3. Accepted research spike as prerequisite. Will write specs in parallel.
  - Engineer (Viper): Flagged need for event bus architecture in service layer, Alembic for schema evolution, and pytest infrastructure. Zero test coverage is a risk for Phase 2 velocity.
  - CTO (Ardjet): Pushed for research spike before UI work to avoid building on unreliable integration. Flagged missing archive_service.py and archival.py modules.
- **Dissenters:** None (consensus reached after discussion)
- **Next Steps:** Begin CLI research spike immediately. PM writes specs in parallel.

---

### [APPROVED] Claude Code CLI Integration Approach
- **Owner:** CTO (Ardjet)
- **Context:** 5 critical unknowns from REQUIREMENTS.md §10 block architectural decisions
- **Requested:** 2026-02-24
- **Decided:** 2026-02-24
- **Status:** Research Complete
- **Findings:** See RESEARCH.md
- **Key Conclusions:**
  1. Claude Code CLI is subprocess-per-message with session-based history
  2. No real-time state API; agents are idle/processing/error/completed (user-facing only)
  3. Input via `-p` flag, sessions via `--session-id`/`--resume`
  4. Current agent_service.py implementation is architecturally sound
  5. **No long-lived processes** — each message is request-response cycle
- **Decision:** Proceed with WebSocket real-time updates using event bus in agent_service.py
- **Rationale:** Claude Code can't expose internal state, so Jehuty must track user-facing state and emit updates when status changes
- **Next Step:** Implement event bus + WebSocket push mechanism in Phase 2

---

### [APPROVED] Layered Memory System
- **Owner:** Dispatcher (Jehuty)
- **Decided:** 2026-02-25
- **Decision:** Implement persistent memory for all agents: per-agent memory (handoff, learnings, decisions), shared knowledge base (project-state, decision log, ADRs, glossary), CLAUDE.md boot loader
- **Reasoning:** 15 min onboarding saves 30+ min context re-explanation per session
- **Next Steps:** All agents adopt; Orchestrator maintains project-state daily

---

### [APPROVED] Inter-Agent Ticket System
- **Owner:** Dispatcher (Jehuty)
- **Decided:** 2026-02-25
- **Decision:** Implement structured inter-agent communication via ticket system with central log, per-agent inboxes, priority-based SLAs, and Orchestrator-managed escalation
- **Reasoning:** Without structured requests, inter-agent communication gets lost in handoffs with no tracking, deadlines, or visibility
- **Key Design:** Database-backed tickets via UI Ticket Queue (http://localhost:3000/tickets) or API (`/tickets/` endpoints) + SLAs (CRITICAL 4h, HIGH 8-12h, MEDIUM 24h, LOW 48h) + escalation (SLA + 4h grace → CEO)
- **Reference:** `playbook/coordination/TICKET_WORKFLOW.md` (types, priorities, SLAs)
- **⚠️ UPDATE (2026-02-28):** Migrated from markdown files to database as single source of truth. `TICKET_LOG.md`, `open-tickets.md`, and `inbox.md` are archived.

---

## Resolved Decisions

_(none yet)_
