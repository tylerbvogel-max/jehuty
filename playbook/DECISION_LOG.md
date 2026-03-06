# DECISION_LOG.md — Shared Decision & Communication Hub

**Purpose:** Single source of truth for all Ender decisions, pending requests, blockers, and reasoning.

**How it works:**
- All Enders read this at the start of each 60-minute cycle
- Enders post input/requests as they discover decisions needed
- Decision owners (CEO, CTO, PM) review and decide during cycle
- Owners update log with decisions + reasoning
- Next cycle, Enders read updated log and adjust their work

---

## Active Decisions (Current Cycle)

_Add pending decisions here. Format:_

```
### [PENDING] Decision Title
- **Owner:** (Which role decides - CEO, CTO, PM, Designer, Growth, etc.)
- **Context:** What decision needs to be made and why?
- **Requested:** [timestamp]
- **Input Needed From:** [roles] (e.g., PM: user research, Engineer: feasibility)
- **Deadline:** [timestamp]
- **Status:** Awaiting input / Ready to decide / Decided
- **Current Input:** (Compile all posted input here)
```

---

## Approved Decisions (This Cycle & Recent)

_Format:_

```
### [APPROVED] Decision Title
- **Owner:** [Role]
- **Decision:** What was decided (be specific)
- **Reasoning:** Why this decision (reference constraints, data, trade-offs)
- **Input From:**
  - [Role]: "[quote from their input]"
  - [Role]: "[quote from their input]"
- **Decided:** [timestamp]
- **Dissenters:** None (or: [Role] preferred Option B, but data supports Option A)
- **Next Steps:**
  - [Role]: [specific action]
  - [Role]: [specific action]
```

---

## Escalations & Conflicts

_When Enders disagree or a decision exceeds a role's authority:_

```
### [ESCALATED] Decision Title
- **Escalated By:** [Role]
- **Reason:** Why this exceeds my authority or needs CEO input
- **Context:** Background on the conflict/dilemma
- **Options:**
  - **Option A:** [description, pros/cons]
  - **Option B:** [description, pros/cons]
  - **Option C:** [description, pros/cons]
- **My Recommendation:** [what I think is best & why]
- **Needs Decision From:** CEO (or CTO, or PM)
- **Timeline:** Needs decision by [date] to stay on schedule
- **Status:** Awaiting CEO decision

### [CONFLICT] Feature Scope: MVP vs. Full Feature
- **CTO Position:** "Ship MVP (3 weeks), then v1.1"
  - Reasoning: Simpler codebase, faster to market, less tech debt
  - Risk: Users feel incomplete features
- **PM Position:** "Ship full feature (5 weeks)"
  - Reasoning: Competitors have it, users expect complete product
  - Risk: Misses timeline, slows shipping velocity
- **Growth Position:** "Ship MVP ASAP, iterate with real users"
  - Reasoning: Get users in door, real feedback > guesses
  - Risk: Feature feels unfinished in market
- **Decision Owner:** CEO
- **CEO Decision:** [decision + reasoning]
```

---

## Blocked Items

_Work or decisions that can't proceed:_

```
### [BLOCKED] Item Name
- **Depends On:** [pending decision or external input]
- **Blocker:** Why can't this proceed?
- **Impact:** What work is waiting on this?
- **ETA to Unblock:** [estimate or date]
- **Owner:** [who is working to unblock this?]
```

---

## Input Requests (Enders Posting Info for Decision-Makers)

_Format: Enders post info here during their work phase (min 10-40 of cycle)_

```
### [INPUT] PM: Feature Prioritization Data
- **From:** PM
- **For:** CEO decision on Feature A vs. B vs. C
- **Data:**
  - Feature A: 80% user impact, 2-week build, drives retention
  - Feature B: 20% user impact, 1-week build, drives new user acquisition
  - Feature C: Nice-to-have, 3-week build, low user demand
- **Recommendation:** Feature A (highest impact + retention)
- **Caveat:** Growth disagrees, wants acquisition focus (Feature B)
```

---

## Resolved Decisions (Last 7 Days)

_Keep 1 week of history for context. Archive older decisions._

### [APPROVED] Inter-Ender Ticket System
- **Owner:** Dispatcher (Jehuty)
- **Context:** Enders need structured communication: requests, approvals, blockers, and visibility into who's waiting on whom. Without this, requests get lost in handoff notes and no one knows who's blocked.
- **Decided:** 2026-02-25
- **Decision:** Implement a full ticket system with:
  - Central ticket log (`playbook/coordination/TICKET_LOG.md`) — append-only
  - Per-Ender inboxes (`agents/{role}/memory/inbox.md`) — Orchestrator-maintained
  - Ticket lifecycle (OPEN → IN_REVIEW → RESOLVED → CLOSED)
  - Priority levels (CRITICAL/HIGH/MEDIUM/LOW) with role-specific SLA deadlines
  - Orchestrator-managed escalation for SLA breaches (SLA + 4h grace → CEO)
  - Dashboard (`playbook/coordination/open-tickets.md`) for blocking graph
  - Integration with existing memory system (handoffs, decision log)
- **Reasoning:**
  - Option 1 (no system) rejected: no visibility, requests lost
  - Option 2 (lightweight "requests" in handoffs) rejected: no tracking, no SLAs
  - Option 3 (full ticket system) chosen: structured, trackable, enforceable
  - Overhead is minimal (~2 min inbox check at session start)
  - Visibility gain is significant (Orchestrator sees all blocking chains)
- **Input From:**
  - CEO: Pending approval (TKT-001)
  - Critic: Pending review (TKT-002)
- **Dissenters:** None (system is new, pending team adoption)
- **Next Steps:**
  - CEO approves adoption (TKT-001)
  - Critic reviews for gaps (TKT-002)
  - All Enders begin checking inbox at session start
  - Orchestrator maintains dashboard and inboxes daily
- **Files Created:**
  - `playbook/coordination/TICKET_WORKFLOW.md` — Full workflow reference
  - `playbook/coordination/TICKET_LOG.md` — Central ticket log
  - `playbook/coordination/open-tickets.md` — Active tickets dashboard
  - `agents/{role}/memory/inbox.md` — Per-Ender inboxes (14 Enders)
  - Updated all 14 role files with inbox check in Session Protocol
  - Updated ROLES.md with SLA table
  - Updated CLAUDE.md with coordination system references
- **⚠️ UPDATE (2026-02-28):** Ticket system migrated to **database** as single source of truth. `TICKET_LOG.md`, `open-tickets.md`, and `inbox.md` files are now **archived**. All ticket operations go through the UI Ticket Queue (http://localhost:3000/tickets) or API (`/tickets/` endpoints). See TICKET_WORKFLOW.md v2.0 for updated workflow.

### [APPROVED] Layered Memory System
- **Owner:** Dispatcher (Jehuty)
- **Context:** Enders lose context between sessions without persistent memory.
- **Decided:** 2026-02-25
- **Decision:** Implement layered memory: Ender memory (handoff, learnings, decisions), shared knowledge (project-state, decision log, ADRs, glossary), and CLAUDE.md boot loader.
- **Reasoning:** 15 min onboarding prevents 30+ min re-explanation per session. ROI positive.
- **Files Created:** 90+ files across agents/ and playbook/memory/
- **Next Steps:** All Enders adopt memory system; Orchestrator maintains project-state daily.

### [APPROVED] Initial Tech Stack
- **Decided:** 2026-02-24 09:00 UTC
- **Decision:** FastAPI backend, React frontend, PostgreSQL
- **Owner:** CTO
- **Reasoning:** Fast to iterate, good ecosystem, proven at scale

### [APPROVED] Completion-based workflow — no calendar deadlines
- **Decided:** 2026-02-26
- **Decision:** All Enders must plan work in completion terms, never calendar terms. Multi-step tasks are broken into finite steps with model tier (Haiku/Sonnet/Opus), assigned Ender, and completion criteria. Steps waterfall or parallelize based on dependencies, not artificial timelines. Next step starts immediately when predecessor completes.
- **Owner:** CEO (Jehuty)
- **Reasoning:** LLMs don't have work weeks. A task that takes a human 3 days takes an Ender 10 minutes. Calendar deadlines ("by March 5") create artificial friction and hide real dependencies. Completion gates ("once Step 1 done → start Step 2") respect actual work velocity.
- **Policy:** See `playbook/memory/team-learnings.md` for full policy, step breakdown template, and examples. See `playbook/ROLES.md` section 3.5 for mandatory workflow rules.
- **Applies to:** All 14 Enders, all role files updated.

### [APPROVED] Right-size agent model selection to task scope
- **Decided:** 2026-02-26
- **Decision:** All Enders must follow Try-Ask-Explore priority: (1) Haiku + simple tools first, (2) Ask user if stuck, (3) Explore agent only if both fail. Operational/CRUD tasks should never spawn Explore agents.
- **Owner:** CEO (Jehuty)
- **Reasoning:** CEO wasted 40 seconds and 55k tokens exploring entire ticket system architecture to close one ticket. Haiku + curl would have taken 10 seconds. Right-sizing tool complexity to problem complexity improves velocity and reduces waste.
- **Pattern:** See `playbook/memory/team-learnings.md` for full guidance on when to use Haiku vs. Sonnet vs. Opus.
- **Next Steps:** All Enders reference this guideline. Critic role reviews decisions for over-engineering.

### [LOGGED] Phase 4 Roadmap: Claude Skills Integration Research
- **Logged:** 2026-02-26
- **Context:** User requested investigation into Claude Skills (newly released). Phase 4 item, not blocking current Phase 2/3 work.
- **Ticket Created:** `c0d1a2c9-0258-4038-b2a8-f096eefa134f` — "Evaluate Claude Skills integration for Phase 4"
- **Research Scope:** (1) What are the capabilities? (2) What is the cost structure? (3) Are there open-source or alternative solutions if cost is prohibitive? (4) Technical feasibility of integration with Jehuty.
- **Assigned To:** Researcher (Pharsti) — when bandwidth allows (Phase 4 planning)
- **Priority:** LOW (backlog, not active development)
- **Next Step:** Researcher picks up during Phase 4 planning cycle.

---

## Notes on Using This Log

**Cycle Timing:**
- **T+0:00** — All Enders read this log
- **T+0:10-40** — Enders work, post input as needed
- **T+0:40-50** — Decision owners review, decide, update log
- **T+0:50-60** — Enders read decisions, adjust plans
- **T+1:00** — Next cycle begins

**Guidelines:**
- Be specific. "Good idea" is not input; "80% of users want X based on survey Y" is.
- Document dissent. Disagreements are data.
- Set deadlines. If a decision is needed by 2pm, say so.
- Post input when you discover it, don't wait for the decision owner to ask.

- If blocked, escalate immediately. Don't let it simmer.

**For Decision Owners:**
- Read all posted input before deciding
- Document your reasoning (helps Enders trust the decision)
- Call out trade-offs explicitly
- Acknowledge dissenters respectfully
- Set clear next steps

---

Generated from ROLES.md template. See ROLES.md for full coordination protocol.
