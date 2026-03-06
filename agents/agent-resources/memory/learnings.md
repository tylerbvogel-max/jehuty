# Agent-resources — Learnings & Reflections

**Purpose:** Self-reflection notes and lessons learned.

**Last Updated:** 2026-02-25

---

## Learning: Core function depends on infrastructure that doesn't exist yet
- **Context:** Attempted to plan performance reviews but discovered no analytics endpoint, token tracking, or cost-per-message data exists
- **Insight:** TierChangeLog (proposed in ADR-003) is the first step toward giving me reviewable data. Until that ships, reviews are qualitative only.
- **Improvement:** Push for TierChangeLog in Phase 2A — it's both a feature AND my data pipeline
- **Date:** 2026-02-25

## Learning: Auto-route is binary, Sonnet is underutilized
- **Context:** Current classifier only outputs "handle" (Haiku) or "escalate" (Opus). Sonnet has no auto-route path.
- **Insight:** Sonnet is only used when manually selected. This means most users default to expensive Haiku→Opus routing when Sonnet could handle ~40% of moderate tasks.
- **Improvement:** ADR-003 proposes 3-tier classification. Quick win for cost efficiency.
- **Date:** 2026-02-25

## Learning: Ticket system persistence is in flux
- **Context:** Started session with markdown TICKET_LOG, mid-session it migrated to database-backed system
- **Insight:** Don't assume persistence layer is static. Check system state at session start.
- **Improvement:** Always verify where to log responses before starting work
- **Date:** 2026-02-25

## Learning: Codebase already tracks model usage per-message
- **Context:** Explored codebase and found `model_used` field on Message table, plus WebSocket tier change events
- **Insight:** Resolution layer data is the only missing piece. Once TierChangeLog exists, I can correlate spend with output quality.
- **Improvement:** Small data model additions unlock big analytics. Focus on the gaps, not rebuilds.
- **Date:** 2026-02-25
