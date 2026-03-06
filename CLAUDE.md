# Jehuty — Project Context for Claude Code

**Last Updated:** 2026-02-25
**Status:** Phase 1 MVP — Core infrastructure built, now hardening auth and implementing Phase 2 features

---

## 🚀 Quick Start

### What is Jehuty?
A local web UI for spawning and monitoring Claude Code Enders without API costs. Currently at MVP with basic Ender spawning, chat, and archival working. Building Phase 2 features: real-time updates, error handling, logging.

### Backend (Python + FastAPI)
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend (React)
```bash
cd frontend
npm start  # localhost:3000
```

### Database Setup (SQLite)
```bash
# Database is auto-created on first run
# Migrations: see backend/alembic/versions/
```

---

## 🎯 Critical Design Constraints

**These constraints define how Jehuty is built. Do not forget them:**

1. **Personal-only interface** — Jehuty will NEVER be multi-user. It's Tyler's personal AI agent UI. No multi-tenancy, no auth beyond local, no concurrent users. Design for simplicity.
2. **Restarts are acceptable** — If something breaks, Tyler can open a terminal and restart. Zero-downtime is NOT a requirement. Simplify architecture accordingly.
3. **Visible execution only** — If you say "it's done" or "it's implemented," it must be:
   - Committed to the repo (visible in `git log`)
   - Deployed to the running server (visible in the UI)
   - NOT generated in some hidden interface or side process
   - If work is "done" but not in the repo, that's a **complete failure**
4. **No dev/QA/prod distinction** — Because it's personal-only, don't separate environments. One codebase, one database, one server. If a feature breaks, restart.
5. **Consolidate when simpler** — Don't over-engineer for scale/multi-user. Serve frontend from FastAPI if it simplifies things. Don't add separate servers or services unless there's a real reason.

---

## 📋 Project Status

### Phase 1: MVP (Complete ✅)
- [x] Ender spawning via UI
- [x] Real-time status display
- [x] Chat interface with persistence
- [x] Auto-archival after 10 days
- [x] Retrieved archived conversations

### Phase 2: Hardening & Real-Time (In Progress 🔄)
- [ ] WebSocket real-time updates (design done, awaiting implementation)
- [ ] Better error display + handling
- [ ] Ender output log viewer (streaming)
- [ ] Alembic migrations + pytest coverage
- [ ] CLAUDE.md context passing to Enders

### Phase 3: Advanced UX & Features (Planned 🔮)
- [ ] Task-centric dashboard (organize by goals, not Enders)
- [ ] Decision journal (track decisions + reasoning)
- [ ] Ender collaboration graph (dependencies, blocking chains)
- [ ] Performance dashboard (token efficiency per Ender)
- [ ] Context versioning (which Ender got which CLAUDE.md version)

### Phase 4: Multi-LLM & Integrations (Planned 🔮)
- [ ] **Claude Skills integration** — Research cost, capabilities, and alternatives
- [ ] Multi-LLM support (Claude API, local models, other providers)
- [ ] Custom system prompts per role
- [ ] Workflow definitions / orchestration
- [ ] File browser for project selection

**See `playbook/memory/project-state.md` for current blockers and priorities.**

---

## 📁 Key Files to Know

| File | Purpose |
|------|---------|
| `REQUIREMENTS.md` | Full project spec + acceptance criteria |
| `RESEARCH.md` | Claude Code CLI research findings |
| `playbook/DECISION_LOG.md` | All major decisions (architecture, priority order, tech stack) |
| `playbook/ROLES.md` | Ender roles and responsibilities |
| `playbook/memory/MEMORY_CONVENTIONS.md` | How to use persistent memory system |
| `playbook/memory/HANDOFF_TEMPLATE.md` | Session handoff format |
| `playbook/coordination/TICKET_WORKFLOW.md` | Ticket system reference (types, priorities, SLAs) |
| `playbook/memory/architecture-decisions/` | ADRs for major tech decisions |
| `backend/app/main.py` | FastAPI entrypoint |
| `backend/app/services/agent_service.py` | Ender spawning & monitoring logic |
| `frontend/src/App.tsx` | React root component |
| `frontend/src/components/Dashboard.tsx` | Main UI (Enders list + spawn form) |

---

## 🎯 Current Phase Focus: Real-Time Updates + Testing

### Immediate Next Steps (in priority order)
1. **WebSocket implementation** — Event bus in agent_service.py + frontend WebSocket client
2. **Pytest infrastructure** — Unit tests for auth, Ender spawning, chat
3. **Error display improvements** — Better UX for failures
4. **Ender output logging** — Stream live output to frontend

### Blockers
- None currently. Design complete, architecture clear, proceed with coding.

### What Enders Should Do

**If you're working on Phase 2:**
1. Read `playbook/DECISION_LOG.md` entry "Phase 2 Development Priority Order" (2026-02-24)
2. Check `playbook/memory/project-state.md` for current blockers
3. Check Ender-specific `agents/{role}/memory/handoff.md` for last session status
4. Write a handoff at end of session → `agents/{role}/memory/handoff.md`

**If you're starting a new feature:**
1. Create ADR in `playbook/memory/architecture-decisions/`
2. Add decision to `playbook/DECISION_LOG.md`
3. Link from `playbook/memory/project-state.md`

---

## 🔧 Tech Stack

| Layer | Tech | Why |
|-------|------|-----|
| Backend | FastAPI + Python 3.11+ | Async-first, type-safe, perfect for process monitoring |
| Database | SQLite + SQLAlchemy | Local, zero setup, sufficient for single-user |
| Frontend | React + TypeScript | Interactive, responsive, Tyler knows it |
| Process Mgmt | Python subprocess | Standard library, simple, no external deps |
| Migrations | Alembic | Version-controlled schema changes, rollback support |
| Tests | Pytest | Standard Python testing, async-friendly |
| Real-Time | WebSocket | Better than polling for live Ender updates |
| Scheduling | APScheduler | Background jobs (conversation archival) |

---

## 🗂️ Project Structure

```
jehuty/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entrypoint, CORS, lifespan
│   │   ├── config.py            # Settings from .env
│   │   ├── database.py          # SQLAlchemy async setup
│   │   ├── models/              # ORM models
│   │   ├── routers/             # API endpoints
│   │   ├── services/            # Business logic
│   │   │   ├── agent_service.py # Spawn, monitor Enders (event bus here)
│   │   │   ├── chat_service.py  # Message routing
│   │   │   └── archive_service.py # Conversation archival
│   │   ├── tasks/               # Background jobs
│   │   │   └── sam_sync.py      # SAM.gov sync scheduler
│   │   ├── schemas.py           # Pydantic DTOs
│   │   └── tests/               # Pytest test suite
│   ├── alembic/                 # Database migrations (Alembic)
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── App.tsx              # React root, routes
│   │   ├── components/
│   │   │   ├── Dashboard.tsx    # Ender list + spawn form
│   │   │   ├── ChatView.tsx     # Chat interface
│   │   │   ├── ArchiveView.tsx  # Archive viewer
│   │   │   ├── TicketQueueView.tsx # Ticket management
│   │   │   ├── SkillView.tsx    # Skill configuration
│   │   │   └── UsageView.tsx    # Token usage analytics
│   │   ├── hooks/               # React hooks
│   │   └── services/            # API client
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── playbook/
│   ├── ROLES.md                 # Ender roles (CEO, CTO, Engineer, etc.)
│   ├── DECISION_LOG.md          # All major decisions
│   ├── STATUS.md                # Project health snapshot
│   ├── MANIFEST.md              # File manifest
│   ├── KNOWN_GAPS.md            # Known issues
│   ├── roles/                   # Individual role definitions
│   ├── coordination/            # TICKET SYSTEM REFERENCE (tickets live in DB)
│   │   ├── TICKET_WORKFLOW.md        # Ticket types, priorities, SLAs reference
│   │   ├── TICKET_LOG.md            # ⚠️ ARCHIVED — historical only
│   │   └── open-tickets.md          # ⚠️ ARCHIVED — use UI Ticket Queue
│   └── memory/                  # SHARED KNOWLEDGE BASE
│       ├── MEMORY_CONVENTIONS.md     # How to use memory system
│       ├── HANDOFF_TEMPLATE.md       # Session handoff format
│       ├── project-state.md          # Current project status
│       ├── glossary.md               # Shared terminology
│       └── architecture-decisions/   # ADRs
├── agents/                      # ENDER MEMORY (per-role)
│   ├── ceo/
│   │   ├── role.md              # Identity (from playbook/roles/)
│   │   └── memory/
│   │       ├── learnings.md      # Lessons learned
│   │       ├── decisions.md      # Key decisions by this Ender
│   │       └── handoff.md        # Last session (overwritten each time)
│   ├── cto/
│   │   ├── role.md
│   │   └── memory/ ...
│   ├── engineer/
│   │   ├── role.md
│   │   └── memory/ ...
│   └── ... (one per role)
├── REQUIREMENTS.md              # Full project spec
├── RESEARCH.md                  # Claude Code CLI research
├── README.md                    # Setup + deployment guide
└── .git/                        # Version history
```

---

## 📚 Memory System (New!)

### What is it?
A persistent memory system so Enders don't lose context between sessions.

### Structure
- **Ender Memory:** `agents/{role}/memory/` — learnings, decisions, handoff
- **Shared Knowledge:** `playbook/memory/` — project state, decisions, architecture
- **Read on Start:** 5 minutes to get oriented
- **Write on End:** 10 minutes to handoff to next session

### Key Files
- **Start your session:** Read `playbook/memory/MEMORY_CONVENTIONS.md`
- **Session workflow:** Read `playbook/memory/HANDOFF_TEMPLATE.md`
- **Last session:** Check `agents/{role}/memory/handoff.md`
- **Project status:** Check `playbook/memory/project-state.md`
- **All decisions:** Check `playbook/DECISION_LOG.md`

### How to Participate
1. **Start session:** Read your handoff.md + check your tickets in the UI (5 min)
2. **Need something from another Ender?** Create a ticket via the UI Ticket Queue (http://localhost:3000/tickets) or API (`POST /tickets/`)
3. **End session:** Write your handoff.md (10 min)
4. **Make a decision:** Add to playbook/DECISION_LOG.md
5. **Learn something:** Add to agents/{role}/memory/learnings.md
6. **Commit:** `git add -A && git commit -m "Session handoff: [role] [date]"`

### Ticket System (Inter-Ender Communication)
- **Source of truth:** Database — accessed via UI (http://localhost:3000/tickets) or API
- **Create a ticket:** UI "New Ticket" button or `POST /tickets/`
- **Check your tickets:** UI filter by role or `GET /tickets/?to_role={your_role}`
- **Respond to a ticket:** Add comment via UI or `POST /tickets/{id}/comments`
- **Reference docs:** `playbook/coordination/TICKET_WORKFLOW.md` (types, priorities, SLAs)
- **SLAs:** CRITICAL (4h), HIGH (8-12h), MEDIUM (24h), LOW (48h)
- **⚠️ Do NOT use** `TICKET_LOG.md`, `open-tickets.md`, or `inbox.md` — these are archived

---

## 🤝 Ender Coordination

### Roles (See `playbook/ROLES.md` for full details)

| Role | Ender | Responsibilities |
|------|-------|------------------|
| **CEO** | Anubis | Vision, strategy, priorities, final decisions |
| **CTO** | Ardjet | Architecture, tech stack, code quality |
| **PM** | Nephtis | Features, specs, user stories, prioritization |
| **Engineer** | Inhert | Code implementation, bug fixes, features |
| **QA** | Dolores | Testing, QA, finding bugs, reliability |
| **Designer** | Hathor | UI/UX, design, user flows, branding |
| **Growth** | Zakat | Marketing, user acquisition, content |
| **Sales** | Tyrant | Sales, leads, demos, customer outreach |
| **Ops/Finance** | Isis | Budget, compliance, operations, finance |
| **Critic** | Neith | Code review, challenging assumptions |
| **Researcher** | Pharsti | Market research, competitor analysis, trends |
| **Orchestrator** | Aumaan | Coordination, tracking progress, resolving conflicts |

### How Decisions Flow
1. **Problem arises** → Log in `playbook/DECISION_LOG.md` as [PROPOSED]
2. **Stakeholders weigh in** → Add comments to decision entry
3. **Final decision made** → Update to [APPROVED] with reasoning
4. **Execute** → Engineer implements, QA tests
5. **Review** → Critic challenges, learnings noted

### How to Request Another Ender
Use the dispatch syntax in your response:
```
[DISPATCH:cto] Please review the WebSocket architecture and identify any scalability concerns. [/DISPATCH]
```

---

## ⚠️ Known Issues & Gotchas

### Frontend
- Real-time updates currently use polling (5s interval) — WebSocket implementation coming Phase 2
- Chat UI doesn't show "typing" indicator yet
- Mobile responsiveness needs work

### Backend
- No error logging yet — add to Phase 2
- Ender process output isn't captured (just status)
- No persistence of Ender conversation history across restarts

### Database
- SQLite may struggle with high concurrency (but OK for single-user MVP)
- No indexes on message queries yet — add when scaling

### Integration
- Claude Code CLI integration is not fully documented — see RESEARCH.md
- Context passing to Claude Code Enders not yet implemented

**See `playbook/KNOWN_GAPS.md` for full list.**

---

## 🧪 Testing

### Run Backend Tests
```bash
cd backend
pytest -v
# or specific test:
pytest app/tests/test_agents.py -v
```

### Run Frontend Tests
```bash
cd frontend
npm test
```

### Manual Testing Checklist
- [ ] Spawn Ender from UI
- [ ] Chat with Ender appears in UI
- [ ] Messages persist after refresh
- [ ] 10-day archive job works
- [ ] Archived conversations retrieve correctly
- [ ] Error cases handled gracefully

---

## 🔐 Permissions & Guardrails

Claude Code should have permission for:
- `Bash(git:*)` — Version control
- `Bash(npm:*)` — Frontend dependencies
- `Bash(pip:*)` — Backend dependencies
- `Bash(pytest:*)` — Running tests
- `Bash(uvicorn:*)` — Running backend
- `Read/Edit` — Project files
- `Write` — New files (tests, migrations, etc.)

See `.claude/settings.local.json` for full permission config.

---

## 📖 Important Reading

1. **Start here:** `playbook/DECISION_LOG.md` — understand why we chose this stack
2. **Then read:** `REQUIREMENTS.md` — full project spec and acceptance criteria
3. **For memory:** `playbook/memory/MEMORY_CONVENTIONS.md` and `HANDOFF_TEMPLATE.md`
4. **For architecture:** `playbook/memory/architecture-decisions/`
5. **For status:** `playbook/memory/project-state.md`

---

## 💬 Communication

### Daily Standup (Async)
- CEO updates `playbook/memory/project-state.md` each morning
- Check for blockers/risks
- Update your role's handoff

### Decision Making
- Propose decision in `playbook/DECISION_LOG.md` as [PROPOSED]
- Stakeholders comment (within 24h)
- CEO or relevant role makes final decision, mark [APPROVED]
- Link to implementation work

### Issues / Escalations
- Document in `playbook/KNOWN_GAPS.md`
- Add to `playbook/DECISION_LOG.md` if needs decision
- Flag in `playbook/memory/project-state.md` if blocking
- Ping Orchestrator if urgent

---

## 🎓 Developer Workflow

1. **Start session:** `CTRL+K`, ask me what to work on
2. **Understand context:** Read relevant docs above
3. **Check memory:** Read `agents/{role}/memory/handoff.md`
4. **Implement:** Make code changes, write tests
5. **Commit:** Small, atomic commits with clear messages
6. **End session:** Write handoff to `agents/{role}/memory/handoff.md`
7. **Commit handoff:** `git add agents/{role}/memory/handoff.md && git commit -m "Session handoff: [role] [date]"`

---

## 🚨 Emergency / Stuck?

If you're **blocked or confused:**
1. Check `playbook/DECISION_LOG.md` — maybe this was already decided
2. Check `playbook/KNOWN_GAPS.md` — maybe this is a known issue
3. Check `playbook/memory/project-state.md` — maybe there's a blocker
4. Ask the relevant role (use dispatch syntax above)
5. Document the question in `playbook/DECISION_LOG.md` as [PROPOSED]

---

## ✨ Next Session Quick Checklist

- [ ] Read this file (CLAUDE.md) — 5 min
- [ ] Read `agents/{role}/memory/handoff.md` — 2 min
- [ ] Skim `playbook/memory/project-state.md` — 2 min
- [ ] Skim recent entries in `playbook/DECISION_LOG.md` — 2 min
- [ ] Check for new ADRs in `playbook/memory/architecture-decisions/` — 1 min
- [ ] Total: ~15 minutes to context-switch in

Then start coding!

---

**Owner:** Dispatcher (Jehuty)
**Last Updated:** 2026-02-25
**Next Review:** 2026-03-01
