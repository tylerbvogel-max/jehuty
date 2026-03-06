# QA (Dolores) — Testing Learnings & Insights

**Purpose:** Testing patterns, bug findings, and quality insights.

**Last Updated:** 2026-02-25

---

## Learning: Zero Test Coverage Risk

**Context:** Phase 1 shipped with no automated tests. Phase 2 requires building test infrastructure.

**Insight:** Manual testing is unsustainable for the velocity we need in Phase 2. Need:
- Unit tests for services (agent_service.py, chat_service.py, etc.)
- Integration tests for full flows (spawn → chat → archive)
- Async test fixtures (pytest-asyncio)
- Mock Claude Code subprocess for deterministic testing

**Improvement:** Implement pytest infrastructure as Phase 2 item #2 (after WebSocket). Target: 80%+ coverage on critical paths.

**Date:** 2026-02-15

---

## Learning: Archival Job Edge Cases

**Context:** Testing 10-day conversation archival logic.

**Insight:** Found edge case: if archival job runs while user is viewing conversation, UI shows stale data. Need:
- Optimistic locking on conversation update
- Frontend refresh after archive job
- Or: defer archival until user is offline

**Improvement:** Implement conversation versioning in database so frontend can detect stale data and refresh.

**Date:** 2026-02-18

---

## Ideas for Next Session

- [ ] Set up pytest conftest.py with shared async fixtures
- [ ] Write first test: `test_spawn_agent()`
- [ ] Plan mock strategy for Claude Code subprocess
- [ ] Estimate full test suite build time (Phase 2 item #2)

---

**Last Reviewed:** 2026-02-25
**Next Review:** 2026-03-01
