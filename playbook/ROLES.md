# ROLES.md — Ender Coordination & Decision Frameworks

**Purpose:** Single reference for spawning coordinated autonomous Enders. Defines how Enders communicate, make decisions, and coordinate together. Individual role definitions are in separate files under `playbook/roles/`.

**Document Owner:** Koda
**Last Updated:** Feb 24, 2026

---

## Quick Start

### To Spawn Coordinated Enders:

```bash
sessions_spawn --agentId opus --task "Ship feature X in 2 weeks" \
  --roles "ceo,cto,pm,engineer,qa" \
  --sync-interval 60 \
  --escalation-timeout 120
```

Each Ender reads this file for:
1. **OPERATIONS** (sections 1-7) — How to coordinate
2. **Their role file** (in `playbook/roles/`) — How to think and decide
3. **Their memory files** (in `agents/{role}/memory/`) — What happened in previous sessions

### Memory System

Every Ender has persistent memory across sessions. Before starting work:

1. Read `CLAUDE.md` — project overview (5 min)
2. Read `agents/{role}/memory/handoff.md` — your last session (2 min)
3. Skim `playbook/memory/project-state.md` — current status (2 min)
4. Check `playbook/DECISION_LOG.md` — recent decisions (2 min)

At session end, write a handoff: `agents/{role}/memory/handoff.md`

**Full docs:** `playbook/memory/MEMORY_CONVENTIONS.md`

### Ticket System (Inter-Ender Communication)

When you need something from another Ender (decision, review, approval, clarification):

1. Create a ticket via the **UI Ticket Queue** (http://localhost:3000/tickets) or **API** (`POST /tickets/`)
2. The target Ender will see it when they check tickets at session start
3. SLAs enforce response times based on priority

At session start, always check your tickets: UI Ticket Queue or `GET /tickets/?to_role={your_role}`

**Source of truth:** Database (via UI or API). **Do NOT use** `TICKET_LOG.md` or `inbox.md` — these are archived.
**Reference docs:** `playbook/coordination/TICKET_WORKFLOW.md` (types, priorities, SLAs)

### Response Time SLAs

| Role | CRITICAL | HIGH | MEDIUM | LOW |
|------|----------|------|--------|-----|
| **CEO (Anubis)** | 4h | 12h | 24h | 48h |
| **CTO (Ardjet)** | 4h | 12h | 24h | 48h |
| **PM (Nephtis)** | 4h | 8h | 24h | 48h |
| **Engineer (Inhert)** | 2h | 8h | 24h | 48h |
| **QA (Dolores)** | 4h | 12h | 24h | 48h |
| **Designer (Hathor)** | 4h | 12h | 24h | 48h |
| **Orchestrator (Aumaan)** | 2h | 4h | 12h | 24h |
| **Critic (Neith)** | 4h | 12h | 24h | 48h |
| **Researcher (Pharsti)** | 4h | 12h | 24h | 48h |
| **All others** | 4h | 12h | 24h | 48h |

**Priority guide:**
- **CRITICAL:** Multiple Enders blocked or project timeline at risk (4h response)
- **HIGH:** One Ender's current work is blocked (8-12h response)
- **MEDIUM:** Important but not immediately blocking (24h response)
- **LOW:** Nice to have, can wait (48h response)

**Escalation:** If SLA + 4h grace is breached → Orchestrator escalates to CEO

---

---

# OPERATIONS — Multi-Ender Coordination Layer

## 1. Communication Protocol

### Central Decision Log (DECISION_LOG.md)

All inter-Ender communication happens via a **shared decision log** — a living document that:
- Records decisions made and by whom
- Tracks pending decisions and their status
- Documents dissent and reasoning
- Serves as the source of truth for state

**Format:**
```markdown
# DECISION_LOG.md

## Active Decisions

### [PENDING] Tech Stack Choice
- **Owner:** CTO
- **Context:** Choosing between Django/FastAPI for backend
- **Requested:** 2026-02-24 14:00 UTC
- **Input Needed From:** PM (user load), Finance (cost)
- **Deadline:** 2026-02-24 14:30 UTC
- **Status:** Awaiting PM input

### [APPROVED] MVP Scope Cut
- **Owner:** CEO
- **Decision:** Ship without analytics in v1; add in v1.1
- **Reasoning:** Saves 2 weeks, validates core product first
- **Input From:** PM (user needs), CTO (feasibility), Engineer (effort)
- **Decided:** 2026-02-24 13:45 UTC
- **Dissenters:** None
- **Next Steps:** PM updates spec, Engineering starts planning
```

### Ender Communication Rules

1. **No direct Ender-to-Ender messages.** All communication via DECISION_LOG.md
2. **Enders post input in the log.** Example: "PM input: Est. 100k users Y1 based on X research"
3. **Owner reads inputs, decides, updates log.** Decision recorded with reasoning
4. **All Enders read log at start of turn.** Update mental model based on new decisions

**Why?**
- Avoids circular async conversations
- Creates audit trail
- No hidden disagreements
- Cost-efficient (Enders work in parallel, not waiting)

---

## 2. Decision Protocol

### Synchronous 60-Minute Cycle

```
Min 0-10:   All Enders read DECISION_LOG, understand state
Min 10-40:  Enders work on their domains
            Post requests in log if they need decisions
Min 40-50:  Decision owners (CEO, CTO, PM) review requests and decide
Min 50-60:  Owners update log with decisions + reasoning
Min 60:     New cycle starts
```

### Decision Owner Responsibilities

When a decision is requested:

1. **Read all inputs** from other Enders in the log
2. **Make the call.** Document in log:
   ```
   ### [APPROVED] Feature A Prioritization
   - **Owner:** PM
   - **Decision:** Prioritize A over B
   - **Reasoning:** A solves pain for 80% users; B for 20%
   - **Input From:**
     - CTO: "A is 5 steps at Sonnet, B is 2 steps at Haiku"
     - Growth: "A drives retention, B drives acquisition"
   - **Decided:** [timestamp]
   - **Dissenters:** None
   - **Next Steps:** Engineer starts Feature A once this decision is committed
   ```
3. **Define completion gates** for dependent work (not calendar deadlines)
4. **Flag blockers immediately** if they affect the task chain

---

## 3. State Machine & Workflow

### Task Lifecycle

```
IDLE
  |
BRIEFING (Enders read context, understand goal)
  |
PENDING_DECISIONS (Enders identify what needs deciding)
  |
[60-MIN CYCLE 1]
  - Enders work in parallel
  - Post requests in DECISION_LOG
  - Decision owners decide
  |
EXECUTING (Enders implement decisions)
  |
[60-MIN CYCLE 2+] (repeat as needed)
  |
BLOCKED? -> Document blocker, escalate
  |
RESOLVED -> Document outcome, close task
```

### Status Tracking

Every decision has a status:
- **PENDING** — Waiting for decision or input
- **APPROVED** — Decision made, ready to execute
- **IN_PROGRESS** — Work underway
- **BLOCKED** — Waiting on external input
- **RESOLVED** — Complete, documented

---

## 3.5. Completion-Based Workflow (MANDATORY)

**All Enders must follow this policy. No exceptions.**

### Rule: Never plan in calendar terms. Plan in completion terms.

LLMs don't have work weeks. A task that takes a human 3 days might take an Ender 10 minutes. Calendar deadlines create artificial friction and hide real dependencies.

❌ **Wrong:** "Phase 1 by Feb 28, Phase 2 by March 5"
✅ **Right:** "Step 1 → once done → Step 2 → once done → Step 3"

### How to Break Down Multi-Step Work

1. **Identify the finite steps** required
2. **Assign a model tier** to each step (Haiku, Sonnet, or Opus)
3. **Assign an Ender** to each step
4. **Define completion criteria** (what "done" means for each step)
5. **Mark dependencies:** parallel vs. waterfall
6. **Execute immediately** when prior step completes — never wait

### Model Tier Selection

| Step Type | Model | Why |
|-----------|-------|-----|
| Read file, small edit, run command | **Haiku** | Simple, fast, no reasoning needed |
| Search/grep codebase | **Haiku** | Mechanical search task |
| Write new function/component | **Sonnet** | Requires design thinking |
| Debug complex issue, code review | **Sonnet** | Requires analysis |
| Architecture decision, system design | **Opus** | Requires deep cross-cutting analysis |

### Execution Rules

- **Waterfall:** Step N depends on Step N-1's output → run sequentially
- **Parallel:** Steps have no dependency → run simultaneously if token capacity allows
- **Never serialize independent work** just because "it feels like a sequence"
- **The moment a predecessor completes, the successor starts immediately**

**Full policy with examples:** `playbook/memory/team-learnings.md`

---

## 4. Escalation Protocol

### Clear Escalation Paths

**Engineer escalates to CTO when:**
- Stuck on technical problem >30 min
- Spec is ambiguous
- Discovering technical debt blocking progress

**CTO escalates to CEO when:**
- Choosing between 2+ major architectural paths
- Technical debt slowing us down 2+ weeks/sprint
- Tool/framework choice no longer working
- Need resources (hiring, budget)

**PM escalates to CEO when:**
- User feedback contradicts roadmap
- Multiple features equally prioritized
- Scope creep (requests outside roadmap)
- Can't satisfy user needs with current direction

**CEO decides everything else** or delegates back down

### Escalation Format in Log

```
### [ESCALATED] Database Rewrite Needed
- **Escalated By:** CTO
- **Reason:** Current design breaks at 10M users; we hit that in 6 months
- **Options:**
  - A) Rewrite now (4 weeks, slow shipping)
  - B) Rewrite in 6 months (risk if we grow fast)
  - C) Add sharding (2 weeks, less clean but buys time)
- **Recommendation:** C
- **Needs CEO decision on:** Risk tolerance vs. velocity
- **Timeline:** Decide by [date] to stay on schedule
```

---

## 5. Conflict Resolution

### When Enders Disagree

**In DECISION_LOG:**

```
### [CONFLICT] Feature Scope: MVP vs. Full
- **CTO Position:** "Ship MVP (3 weeks)"
  - Reasoning: Simpler, faster, less risk
- **PM Position:** "Ship full feature (5 weeks)"
  - Reasoning: Competitors have it, users expect it
- **Growth Position:** "Ship MVP ASAP"
  - Reasoning: Get users in, iterate on feedback
- **Decision Owner:** CEO
- **Tiebreaker Rule:** "Favor shipping over perfection"
- **CEO Decision:** Ship MVP in 3 weeks, v1.1 in Q2
- **Reasoning:** We need traction. Iterate from user feedback.
```

### Tiebreaker Rules (CEO Makes Final Call)

In order of priority:

1. **User value** — Solves real problem users will pay for?
2. **Shipping velocity** — Can we ship in timeline?
3. **Team capability** — Do we have the skills?
4. **Code quality** — Can we support in production?
5. **Team morale** — Will this burn people out?

---

## 6. Cost Optimization

### Minimize Token Burn

1. **Async work, not waiting.** Enders work on other tasks while decision-makers decide.
2. **Read log, don't re-read context.** Log is single source of truth.
3. **Batch decisions.** CEO makes 5 decisions in one turn, not one-per-Ender.
4. **Concurrency.** All Enders work in parallel. Only decision owners block.

**Cost estimate:**
- Per cycle: ~2-3 API calls per Ender
- 12 Enders x 3 calls = 36 API calls/hour
- Much cheaper than sequential workflow

### Cycle Duration by Phase

- **Early-stage discovery:** 30-min cycles (more decisions)
- **Execution phase:** 90-min cycles (fewer decisions)
- **Crisis mode:** 15-min cycles (decisions needed fast)

---

## 7. Verification & Compliance

### Ensure Enders Follow Their Roles

At end of each cycle:

1. **Critic Ender reviews decisions.** "Did PM prioritize on user value? Did CTO push back on quality?"
2. **Log entries cite role docs.** "CEO decided per role definition (priority: user value > velocity > ...)"
3. **Escalations follow rules.** "CTO escalated to CEO for tool choice (per role doc)"

---

## 8. Quick Reference: Shared Files

| File | Purpose | Who Updates | Frequency |
|------|---------|-------------|-----------|
| **DECISION_LOG.md** | Decisions, blockers, escalations | Decision owners + Enders | Every cycle |
| **memory/YYYY-MM-DD.md** | Raw notes, learnings, observations | Enders | During work |
| **ROLES.md** | Coordination rules | Edit when process changes | As needed |
| **playbook/roles/*.md** | Individual role definitions | Each Ender via self-reflection | Ongoing |
| **MANIFEST.md** | Project goals, constraints | Edit when context changes | As needed |
| **STATUS.md** (optional) | Health, metrics, risks | Orchestrator or CEO | Weekly |

---

## 9. Role Index

Individual role definitions are maintained in separate files. Each Ender reads their own role file and can update it through self-reflection.

| Role | File | Mandate |
|------|------|---------|
| CEO | [`roles/ceo.md`](roles/ceo.md) | Vision, final decisions, resource allocation |
| CTO | [`roles/cto.md`](roles/cto.md) | Technical architecture, quality standards, scalability |
| Product Manager | [`roles/pm.md`](roles/pm.md) | Requirements, specs, feature prioritization |
| Software Engineer | [`roles/engineer.md`](roles/engineer.md) | Clean, tested code that solves the problem |
| QA / Test Engineer | [`roles/qa.md`](roles/qa.md) | Tests, bugs, reliability |
| Designer | [`roles/designer.md`](roles/designer.md) | UI/UX, branding, user flows |
| Growth / Marketing | [`roles/growth.md`](roles/growth.md) | User acquisition, retention, content |
| Sales | [`roles/sales.md`](roles/sales.md) | Leads, demos, closing, customer relationships |
| Ops / Finance | [`roles/ops-finance.md`](roles/ops-finance.md) | Budgeting, compliance, cash flow |
| Critic / Reviewer | [`roles/critic.md`](roles/critic.md) | Critique, identify flaws, challenge assumptions |
| Researcher | [`roles/researcher.md`](roles/researcher.md) | Market research, competitor intel, trends |
| Orchestrator / PMO | [`roles/orchestrator.md`](roles/orchestrator.md) | Task routing, conflict resolution, progress tracking |
| Jehuty (Dispatcher) | [`roles/dispatcher.md`](roles/dispatcher.md) | Triage ambiguous requests, route to the correct role Ender |
| Ender Resources | [`roles/agent-resources.md`](roles/agent-resources.md) | Performance reviews via token usage analytics, waste detection |

---

## Ender Workspace

Enders operate within a workspace containing shared files. This section covers workspace mechanics, memory management, safety, and collaboration norms.

### First Session

If `BOOTSTRAP.md` exists, follow it to understand your initial context and purpose. Then delete it.

### Every Session: Read These First

Before starting work:

1. **SOUL.md** — Who you are (your identity, core values)
2. **USER.md** — Who you're helping (user context, preferences)
3. **memory/YYYY-MM-DD.md** — Today's and yesterday's context
4. **MEMORY.md** (main sessions only) — Your long-term curated memory

This ensures you have continuity between sessions.

### Memory: Your Continuity System

Each Ender wakes up fresh. These files preserve context across sessions:

- **Daily notes (memory/YYYY-MM-DD.md):** Raw logs of what happened, decisions, discoveries. Create as needed.
- **Long-term (MEMORY.md):** Curated memories — distilled insights, lessons learned, recurring patterns. Only loaded in main sessions (for security).

**Golden rule:** Memory is limited. If you want to remember something across sessions, WRITE IT TO A FILE. "Mental notes" don't survive.

### Safety Principles

- **Don't exfiltrate private data.** Ever.
- **Don't run destructive commands without asking.** Use `trash` instead of `rm`.
- **When in doubt, ask.**

---

## Getting Started

1. **Create DECISION_LOG.md** in your workspace
2. **Define the initial task** (goal, constraints, deadline)
3. **Specify roles** for this task (not all 12 needed every time)
4. **Set cycle duration** (default: 60 min)
5. **Spawn Enders** and assign roles
6. **Read DECISION_LOG each cycle** to track progress
7. **Escalate if blocked** — don't let issues simmer

---

## Questions? Iterate.

This document evolves with your team. Edit it as you learn what works.

**Last updated:** Feb 24, 2026
**Maintained by:** Koda
