# Jehuty Glossary

**Purpose:** Shared terminology and definitions to prevent miscommunication and ensure everyone uses the same vocabulary.

**Owner:** PM (Nephtis)
**Last Updated:** 2026-02-25

---

## Project Terms

| Term | Definition | Owner | Notes |
|------|-----------|-------|-------|
| **Jehuty** | The local web UI for spawning and managing Claude Code Enders without API costs | CEO | Codename inspired by Zone of the Enders |
| **Ender** | A single instance of Claude Code running a task (identified by UUID, name, status) | Engineer | Can be running, idle, blocked, completed, or error state |
| **Task** | The initial problem/prompt given to an Ender | PM | e.g., "Implement WebSocket event bus for real-time updates" |
| **Conversation** | A chat history between user and a single Ender (identified by UUID) | Engineer | Persisted in database, auto-archived after 10 days |
| **Message** | A single exchange (user input or Ender response) within a conversation | Engineer | Immutable once created; includes timestamp and sender |
| **Archive** | A condensed markdown summary of a conversation (10+ days old) | Engineer | Generated automatically; original messages are deleted |
| **Project Context** | Local files passed to Ender (CLAUDE.md, playbook, etc.) | Engineer | Provides Ender with project background and structure |
| **Spawn** | The act of creating and starting a new Ender instance | Engineer | CLI command: `claude [--session-id] [--prompt] [--context]` |
| **Status** | Ender state at a point in time (running, idle, blocked, completed, error) | Engineer | Updated periodically; drives UI display |
| **Real-Time Updates** | Live push of status changes from backend to frontend | Engineer | Implemented via WebSocket (Phase 2) |

---

## Role Terms

| Term | Definition | Owner | Notes |
|------|-----------|-------|-------|
| **CEO** (Anubis) | Chief Executive Officer — sets vision, strategy, priorities | CEO | Final decision authority on product direction |
| **CTO** (Ardjet) | Chief Technology Officer — architecture, tech stack, code quality | CTO | Authority on technical decisions |
| **PM** (Nephtis) | Product Manager — features, specs, prioritization | PM | Writes user stories and acceptance criteria |
| **Engineer** (Inhert) | Software Engineer — implements features, fixes bugs | Engineer | Owns code quality and implementation |
| **QA** (Dolores) | Quality Assurance — testing, finding bugs, reliability | QA | Owns test infrastructure and coverage |
| **Designer** (Hathor) | UI/UX Designer — design, user flows, branding | Designer | Owns visual design and user experience |
| **Growth** (Zakat) | Growth / Marketing — user acquisition, content | Growth | Owns user onboarding and marketing |
| **Sales** (Tyrant) | Sales — leads, demos, customer outreach | Sales | Owns customer relationships |
| **Ops/Finance** (Isis) | Operations & Finance — budget, compliance, operations | Ops/Finance | Owns infrastructure and financial tracking |
| **Critic** (Neith) | Critic / Code Reviewer — code review, challenging assumptions | Critic | Owns code quality reviews and feedback |
| **Researcher** (Pharsti) | Researcher — market research, competitor analysis, trends | Researcher | Owns knowledge of competitive landscape |
| **Orchestrator** (Aumaan) | Orchestrator / PMO — coordination, progress tracking, conflict resolution | Orchestrator | Owns project coordination and status |
| **Dispatcher** (Jehuty) | Dispatcher — routes tasks to appropriate Enders | System | Coordinates between Enders |

---

## Development Terms

| Term | Definition | Owner | Notes |
|------|-----------|-------|-------|
| **Handoff** | Session summary documenting what was done and what's next | All | Stored in `agents/{role}/memory/handoff.md` |
| **Learnings** | Self-reflection notes and lessons learned from work | All | Stored in `agents/{role}/memory/learnings.md` |
| **Decision Log** | Org-wide log of all major decisions and their rationale | Orchestrator | Stored in `playbook/DECISION_LOG.md` |
| **ADR** | Architecture Decision Record — formal documentation of tech decisions | CTO | Stored in `playbook/memory/architecture-decisions/` |
| **Project State** | Current status, blockers, priorities (single source of truth) | Orchestrator | Stored in `playbook/memory/project-state.md` |
| **Memory System** | Persistent knowledge across Ender sessions (handoff, learnings, decisions) | All | Prevents context loss between sessions |
| **Dispatcher** | Routing mechanism for assigning tasks to Enders | System | Uses `[DISPATCH:role]` syntax |
| **Session** | One continuous work period by a single Ender | All | Ends with handoff; starts with reading prior handoff |
| **Sprint** | Time-boxed work period (usually 1-2 weeks) | PM | Contains multiple Ender sessions and tasks |
| **Phase** | Major release cycle (MVP, Phase 2, Phase 3, etc.) | CEO | Each phase has clear acceptance criteria |

---

## Architecture Terms

| Term | Definition | Owner | Notes |
|------|-----------|-------|-------|
| **FastAPI** | Python web framework for building async APIs | Engineer | Backend tech stack choice |
| **SQLAlchemy** | Python ORM for database access | Engineer | Database abstraction layer |
| **SQLite** | Embedded relational database | Engineer | Phase 1/2; PostgreSQL planned for Phase 3 |
| **Alembic** | Database schema versioning tool | Engineer | Manages migrations |
| **WebSocket** | Protocol for real-time bidirectional communication | Engineer | Used for live status updates (Phase 2) |
| **Event Bus** | Pattern for decoupling event producers and consumers | Engineer | Used for Ender status change notifications |
| **API Endpoint** | HTTP route (GET, POST, etc.) that returns data | Engineer | e.g., `POST /agents/spawn` |
| **Router** | FastAPI handler for a group of related endpoints | Engineer | e.g., `app/routers/agents.py` |
| **Service** | Business logic layer (database queries, transformations, etc.) | Engineer | e.g., `app/services/agent_service.py` |
| **Model** | SQLAlchemy ORM definition of a database table | Engineer | e.g., `Agent`, `Message`, `Conversation` |
| **Schema** | Pydantic DTO for request/response validation | Engineer | e.g., `CreateAgentRequest`, `AgentResponse` |

---

## Process Terms

| Term | Definition | Owner | Notes |
|------|-----------|-------|-------|
| **Standup** | Daily/weekly status meeting (async in this case) | Orchestrator | Usually done via handoff updates |
| **Retrospective** | Reflection on what went well and what to improve | All | Done at end of phase or sprint |
| **Blocker** | Something preventing progress (decision needed, external wait, etc.) | All | Should be escalated immediately |
| **Risk** | Something that could go wrong (identified but not yet blocking) | All | Should be tracked and mitigated |
| **Tech Debt** | Code/architecture that works but isn't ideal (deferred improvements) | Engineer | Tracked and prioritized |
| **Acceptance Criteria** | Definition of done for a user story | PM | Must be met before marking task complete |
| **Priority** | Urgency/importance of a task (High, Medium, Low) | PM | Determines which tasks to do first |
| **Estimate** | Predicted time/effort to complete a task | Engineer | Used for planning and scheduling |

---

## Status Terms

| Term | Definition | Usage |
|------|-----------|-------|
| **Running** | Ender is actively processing a task | Ender actively working |
| **Idle** | Ender is waiting for user input or next task | Ender is available/ready |
| **Blocked** | Ender cannot proceed due to external dependency | Waiting on decision, resource, etc. |
| **Completed** | Ender finished its task successfully | Work done and verified |
| **Error** | Ender encountered an error and cannot continue | Needs investigation |
| **On Track** | Task/phase is meeting timeline expectations | Status indicator 🟢 |
| **At Risk** | Task/phase may miss timeline or have issues | Status indicator 🟡 |
| **Blocked** | Task/phase cannot proceed | Status indicator 🔴 |

---

## Phase Terms

| Term | Definition | Timeline |
|------|-----------|----------|
| **Phase 1: MVP** | Minimum viable product with core features | 2026-02-01 to 2026-02-15 ✅ Complete |
| **Phase 2: Hardening** | Real-time updates, testing, error handling | 2026-02-25 to 2026-03-15 🔄 In Progress |
| **Phase 3: Advanced** | Multi-LLM, collaboration, scaling | 2026-03-15+ 🔮 Planned |

---

## Feature Terms

| Term | Definition | Status |
|------|-----------|--------|
| **Ender Spawning** | User can create new Ender instances from UI | ✅ Phase 1 Complete |
| **Chat Interface** | User can message Enders and see responses | ✅ Phase 1 Complete |
| **Real-Time Updates** | Live status push from backend to frontend | 🔄 Phase 2 In Progress |
| **Conversation Archival** | Auto-condense chats to markdown after 10 days | ✅ Phase 1 Complete |
| **Project Context Passing** | Provide Enders with local project files (CLAUDE.md) | 📋 Phase 2 Planned |
| **Error Display** | User-friendly error messages for failures | 📋 Phase 2 Planned |
| **Ender Output Logging** | Stream live Ender output to UI | 📋 Phase 2 Planned |
| **Multi-Ender Support** | Run 10+ Enders concurrently | 🔮 Phase 3 Planned |
| **Multi-LLM Support** | Support Claude Code, Claude API, local models | 🔮 Phase 3 Planned |

---

## Common Abbreviations

| Abbr | Stands For | Usage |
|------|-----------|-------|
| **MVP** | Minimum Viable Product | Phase 1 deliverable |
| **UUID** | Universally Unique Identifier | Used for all entity IDs |
| **ORM** | Object-Relational Mapping | SQLAlchemy is an ORM |
| **DTO** | Data Transfer Object | Pydantic schemas are DTOs |
| **CLI** | Command-Line Interface | Claude Code CLI |
| **UI** | User Interface | Frontend React app |
| **UX** | User Experience | How users interact with the product |
| **ETA** | Estimated Time of Arrival | e.g., "feature ready by Friday" |
| **TTL** | Time To Live | e.g., "10-day conversation TTL before archive" |
| **ADR** | Architecture Decision Record | Technical decision documentation |

---

## FAQ: What does this term mean?

**Q: "Dispatch" a task?**
A: Route it to the appropriate Ender using the dispatch syntax: `[DISPATCH:cto] Please review...`

**Q: "Handoff" in progress?**
A: Pass work to the next Ender/session with context; write to `agents/{role}/memory/handoff.md`

**Q: "Mark a decision approved"?**
A: Change status in DECISION_LOG.md from [PROPOSED] to [APPROVED] once consensus is reached

**Q: "Tech debt" vs "blocker"?**
A: **Blocker** = blocks current work (urgent). **Tech debt** = known issue that can wait (deferred).

**Q: "Velocity"?**
A: Speed of completing work, measured in tasks/week or story points per sprint

**Q: "Capacity"?**
A: How much work an Ender can take on (usually in hours/week or % allocation)

---

## When to Add Terms

Add a term to glossary when:
- ✅ Introducing a new project concept
- ✅ Using domain-specific jargon that might confuse others
- ✅ Clarifying ambiguous terminology
- ❌ NOT for obvious terms everyone knows (e.g., "button", "database")

**How to add:**
1. Edit this file
2. Add entry in relevant section
3. Commit: `git add glossary.md && git commit -m "Add glossary term: [term]"`

---

**Maintained By:** Nephtis (PM)
**Last Updated:** 2026-02-25
**Next Review:** 2026-03-15 (end of Phase 2)
