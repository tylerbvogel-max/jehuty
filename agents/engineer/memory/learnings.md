# Engineer (Inhert) — Learnings & Reflections

**Purpose:** Self-reflection notes and lessons learned from work on Jehuty.

**Last Updated:** 2026-02-25

---

## Learning: FastAPI Async Patterns

**Context:** Building agent_service.py for spawning and monitoring Claude Code processes.

**Insight:** Async/await in Python requires disciplined handling of database sessions and process monitoring. Blocking I/O on subprocess.run() blocks the entire event loop.

**Improvement:** Use `async_session()` context manager for all DB queries; use `asyncio.create_subprocess_exec()` instead of blocking subprocess calls.

**Date:** 2026-02-10

---

## Learning: SQLite Concurrency Limits

**Context:** Testing Phase 2 with multiple concurrent agent spawns.

**Insight:** SQLite doesn't handle high write concurrency well (locks entire database for writes). This will limit us to single-digit concurrent agents on SQLite.

**Improvement:** Phase 3 migration to PostgreSQL is non-optional for multi-agent support. Document this limitation in KNOWN_GAPS.md.

**Date:** 2026-02-18

---

## Learning: Testing Async Code

**Context:** Attempting to write unit tests for agent_service.py.

**Insight:** Pytest requires `pytest-asyncio` plugin to properly run async tests. Fixtures need `@pytest_asyncio.fixture` decorator, not `@pytest.fixture`.

**Improvement:** Document testing patterns in a new file: `backend/app/tests/conftest.py` with shared fixtures.

**Date:** 2026-02-24

---

## Learning: Event Bus Complexity

**Context:** Designing WebSocket event bus for real-time status updates.

**Insight:** Event bus has subtle race conditions when agent status changes while frontend is disconnecting. Need proper cleanup and deduplication logic.

**Improvement:** Write comprehensive integration tests for WebSocket message ordering and error cases. Consider using `asyncio.Queue` for event buffering.

**Date:** 2026-02-25

---

## Ideas for Next Session

- [ ] Implement request deduplication for token refresh (see engineer handoff)
- [ ] Add comprehensive docstrings to agent_service.py
- [ ] Profile agent spawning for performance bottlenecks
- [ ] Consider using `uvloop` for faster async I/O

---

**Last Reviewed:** 2026-02-25
**Next Review:** 2026-03-01 (weekly)
