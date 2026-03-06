# ADR: Jehuty Tech Standards & Best Practices

**Status:** Active
**Date:** 2026-02-26
**Owner:** CTO (Anubis)

## Overview

This ADR documents the specific technical standards and best practices for Jehuty. Use this as reference when reviewing code, making architecture decisions, or questioning whether we're using the tech stack correctly.

## Backend Standards (FastAPI + Python)

### API Design (REST)
- All endpoints should return consistent error schemas: `{ "error": string, "code": string, "details": object }`
- Use HTTP status codes correctly: 200 (OK), 201 (Created), 400 (client error), 404 (not found), 500 (server error)
- Pagination: Use `?limit=20&offset=0` query params for list endpoints, return `{ "data": [...], "total": number }`
- Versioning: Start with `/api/v1`, bump to `/api/v2` only for breaking changes
- Rate limiting: Plan for it. Currently not needed, but design endpoints to be rate-limitable

### Database (SQLite + SQLAlchemy)
- Migrations: Use Alembic. Every schema change goes through `alembic revision --autogenerate`
- Naming: Tables are `snake_case`. Foreign keys are `{table}_id`. Booleans start with `is_`
- Constraints: Add `NOT NULL`, `UNIQUE`, `CHECK` at schema level, not app level
- Indexes: Add only after measuring slow queries. Don't pre-optimize
- Soft deletes: Use `deleted_at` timestamp, not boolean. Allows recovery and audit trails

### Async Patterns
- Use async/await consistently. Don't mix sync and async code
- Long-running tasks (like processing Ender output) should use `APScheduler` or background jobs, not blocking endpoints
- WebSocket updates: Subscribe via `wsClient`, broadcast via `WebSocketManager`

### Error Handling
- Explicit error paths: Don't silently fail. Raise exceptions with context
- Logging: Use structured logging with severity levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Validation: Pydantic schemas validate input at the door. No garbage in the handler
- Recovery: For transient errors (network, timeouts), implement exponential backoff retry

### Testing (Pytest)
- Unit tests: Fast, isolated, mock external dependencies
- Integration tests: Real database (test.db), real API calls to our own endpoints
- Fixtures: Use `conftest.py` for shared test data
- Coverage: Aim for 80%+ on critical paths. Not 100% everywhere

### Performance
- Response time baseline: `/agents/` should be <150ms at p95 (see `backend/BASELINE_MEASUREMENT.md`)
- Caching: Only cache if we measure a performance problem first
- Queries: Use `select()` with explicit columns, not `select(*)`
- Pagination: Always paginate large result sets

## Frontend Standards (React + TypeScript)

### Type Safety
- All props are typed. No `any` without a TODO comment explaining why
- Custom hooks return explicit types: `const [state, setState] = useState<Type>(init)`
- API responses are typed: `const res: ApiResponse<Ticket[]> = await getTickets()`
- Errors are typed: Catch errors as `unknown`, narrow to `Error` with `instanceof`

### Component Structure
- Functional components only. No class components
- Props are destructured: `function MyComponent({ title, onClose }: MyComponentProps) {}`
- Custom hooks extract logic: `useEnders()`, `useWebSocket()`, not inline in render
- No prop drilling: Use context for global state (agents, theme, etc)

### Styling
- No CSS-in-JS libraries (Tailwind, styled-components). Use inline styles with `React.CSSProperties`
- Design system: Colors in variables (dark theme, blues, greens, reds)
- Animations: CSS `@keyframes` in `index.css` for reusable animations
- Responsive: Use flexbox. Test on mobile

### State Management
- Local state (useState): Component-level UI state
- Context API: Global state (agents, tickets, theme)
- WebSocket: Real-time updates via `wsClient.subscribe()`
- LocalStorage: Persist user preferences (collapsed sections, theme, etc)

### Network
- API client: `services/api.ts` exports functions like `getAgents()`, `getTickets()`
- Error handling: Catch errors, show toasts or inline messages. Don't let errors silently fail
- Retry: Browser retry is automatic. For critical operations, add explicit retry
- WebSocket: Auto-reconnect on disconnect. Log connection state

### Performance
- Lazy load routes: `React.lazy(() => import('./pages/TicketQueueView'))`
- Memoization: Use sparingly. Profile first, then memoize if needed
- List rendering: Key by stable ID, not index
- Images: Use `<img>` with `alt` text. Optimize for web
- Bundle size: Monitor. Warn if single package adds >50KB

## Data Standards

### Tickets (Debates & Decisions)
- Every ticket has `title`, `description`, `ticket_type`, `priority`, `status`, `tagged_roles`
- Status flow: `open` → `debating` → `in_review` → `resolved` → `closed`
- Action specs: Auto-generated after debate, capture consensus as structured data
- Comments: Debate rounds are comments with `debate_round` field

### Agents (Enders)
- Every agent has `role`, `status`, `model_tier`, `max_output_tokens`
- Status flow: `idle` → `running` → `idle` (or `error`)
- Spawn: Create via `activateRole(roleKey, model_tier, projectDir)`
- Kill: Deactivate via `deactivateRole(roleKey)`

### Conversation Storage
- Messages are persisted in database: `role`, `author`, `content`, `created_at`
- Archival: Conversations older than 10 days are archived (soft delete)
- Retrieval: Archive page can search/filter by date, role, keywords

## Security Standards

### Auth (Phase 2+)
- All endpoints require auth (except `/api/status`)
- Auth scheme: JWT tokens, short-lived (1 hour), refresh tokens (7 days)
- Secrets: Store in `.env`, never commit
- CORS: Only allow same-origin requests. Tighten later if needed

### Input Validation
- All user input is validated: Pydantic on backend, TypeScript types on frontend
- SQL injection: Use SQLAlchemy ORM exclusively, never raw SQL
- XSS: React escapes HTML by default. Manual `dangerouslySetInnerHTML` requires review
- CSRF: Implicit (same-origin requests). Add CSRF tokens if we add state-changing APIs

### Dependency Management
- Audit: `pip audit` and `npm audit` weekly
- Updates: Security patches within 1 week. Minor updates monthly. Major updates quarterly
- Lockfiles: Commit `package-lock.json` and `requirements.txt` (pinned versions)

## Monitoring & Observability

### Logging
- Backend: Use Python `logging` module. Structure logs with fields: `endpoint`, `method`, `response_time_ms`, `status`, `user_id`
- Frontend: Log to browser console in dev, to backend in production
- Levels: DEBUG (dev only), INFO (important events), WARNING (something unexpected), ERROR (bad, needs attention)

### Metrics
- Response times: Middleware logs all endpoints (see `backend/app/middleware/response_timer.py`)
- Errors: Count by type, severity, endpoint
- Business metrics: Tickets created/closed, Enders spawned, average debate duration
- Baselines: Establish and track (see `backend/BASELINE_MEASUREMENT.md`)

### Dashboards (Phase 3+)
- System health: Response time, error rate, uptime
- Ender health: Active agents, model tiers, recent activities
- Ticket flow: Open, debating, resolved counts

## Common Pitfalls to Avoid

1. **Premature optimization**: Measure first, optimize second
2. **Silent failures**: Every error should be logged and surfaced
3. **Mixing async/sync**: Commit fully to async
4. **Over-engineering UI**: If it's not complex, don't make it complex
5. **Ignoring edge cases**: Null, empty list, timeout, permission denied all matter
6. **Tight coupling**: Separate concerns. Test in isolation
7. **Accumulating technical debt**: Refactor proactively, don't wait for a crisis

## Decision Points for CTO Review

Before approving architecture:
1. **Can a junior engineer maintain this without expert help?**
2. **If this breaks at 3am, can someone debug it?**
3. **If we 10x in scale, what breaks first?**
4. **Is this the simplest thing that solves the problem?**
5. **Have we measured before adding complexity?**

If the answer to #1, #2, or #4 is "no", push back.

---

**Last reviewed:** 2026-02-26
**Next review:** When Phase 2 work begins (approximately mid-March)
