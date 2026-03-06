# CTO (Ardjet) — Key Technical Decisions

**Purpose:** Major technical and architectural decisions made by the CTO.

**Last Updated:** 2026-02-25

---

## [2026-02-24] Decision: WebSocket Event Bus for Real-Time Updates

**Status:** [APPROVED]

See `playbook/memory/architecture-decisions/ADR-002-websocket-event-bus.md` for full details.

**Summary:**
- Use WebSocket + async event bus for real-time agent status updates
- Backend emits events when agent status changes
- Frontend listens and updates UI immediately
- Sub-second latency, efficient, scalable to 10+ agents

**Rationale:**
- Claude Code CLI has no state API, so we must infer state and push updates
- Polling is inefficient and latent
- WebSocket is industry standard for real-time apps

**Decision Date:** 2026-02-24
**Phase:** 2 (Priority #3)
**Blocking:** No other Phase 2 items

---

## [2026-02-20] Decision: Research Claude Code CLI Integration

**Status:** [APPROVED]

**Summary:**
- Conducted 2-day research spike on Claude Code CLI
- Findings documented in RESEARCH.md
- Conclusion: Current agent_service.py architecture is sound

**Key Findings:**
1. Claude Code is subprocess-per-message with session history
2. No real-time state API; state is user-facing only
3. Input via `-p` flag, sessions via `--session-id` / `--resume`
4. No long-lived processes; each message is request-response cycle

**Implication:**
Jehuty must track state externally and emit updates via WebSocket (not relying on Claude Code internals)

**Decision Date:** 2026-02-24
**Owner:** CTO (Ardjet) + Engineer (Inhert)

---

**Last Reviewed:** 2026-02-25
**Next Review:** 2026-03-05 (weekly CTO sync)
