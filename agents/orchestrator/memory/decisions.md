# Orchestrator (Aumaan) — Key Decisions

**Purpose:** Decisions made by the Orchestrator in coordinating Jehuty development.

**Last Updated:** 2026-02-25

---

## [2026-02-25] Decision: Implement Layered Memory System

**Status:** [APPROVED]
**Owned By:** Orchestrator + CEO
**Context:** Without persistent memory, agents lose context between sessions, requiring re-explanation of problems and decisions.

**Decision:** Implement layered memory system:
- Agent memory (learnings, decisions, handoff per role)
- Shared knowledge base (project state, decisions, architecture)
- Session handoffs (structured summaries)

**Rationale:**
- Prevents context loss between sessions
- Single source of truth for decisions and status
- Enables asynchronous coordination
- Minimal overhead (15 min onboarding per session, 10 min handoff per session)

**Trade-Offs:**
- ✅ Context preserved → ❌ Overhead of writing handoffs
- ✅ Better coordination → ❌ More documentation to maintain
- ✅ Audit trail of decisions → ❌ Git history becomes longer

**Alternatives Considered:**
1. No memory system — Too much context loss, re-explanation tax
2. Single shared document — Would become unwieldy and outdated
3. Database-backed system — Overkill for a text-based project

**Next Steps:**
- All agents adopt memory system from this session forward
- Orchestrator maintains project-state.md daily
- All agents write handoffs at end of session

**Supersedes:** None (new system)
**Superseded By:** (none yet)

---

## [2026-02-24] Decision: Phase 2 Development Priority Order

*(See playbook/DECISION_LOG.md for full entry)*

**Status:** [APPROVED]
**Owned By:** CTO (Ardjet)

**Decision Order:**
1. CLI Research Spike (done)
2. PM Writes Phase 2 Specs (done)
3. WebSocket Real-Time Updates (in progress)
4. Alembic Migrations + Pytest Infrastructure
5. Error Handling Improvements
6. Agent Output Log Viewer

**Rationale:** Research unknowns first, then build in order of user value.

---

**Last Reviewed:** 2026-02-25
**Next Review:** 2026-03-01
