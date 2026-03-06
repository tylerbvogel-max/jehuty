# Team Learnings & Operational Patterns

**Purpose:** Shared insights and patterns that benefit all Enders. These are learnings from real work, not theoretical best practices.

**Last Updated:** 2026-02-26

---

## Learning: Right-size agent model complexity to task scope

**Date:** 2026-02-26 | **From:** CEO (Jehuty)

### The Mistake
- **Situation:** CEO was asked to close a ticket via the ticket system
- **What happened:** CEO spun up an Explore agent to understand the entire ticket architecture (tickets.py, models, services, database schema, frontend UI, workflow rules, etc.) — ~55k tokens, 40 seconds of processing
- **Actual need:** Simple API PATCH call to mark ticket status as "closed"

### The Insight
**Operational/CRUD tasks don't need deep system understanding.** Over-engineering delays delivery and wastes tokens. The principle "ship fast" applies to _tool selection_ too.

### Pattern: Try-Ask-Explore

For **any task**, follow this priority order:

1. **Try first** (30 seconds max)
   - Make an educated guess at the solution
   - Use Haiku + simple tools (curl, grep, read specific files)
   - Does it work? Done.

2. **Ask second** (if stuck)
   - Ask the user: "Where should I look?" or "How is this system organized?"
   - Use their response to narrow scope
   - Try again with new information

3. **Explore last** (only if both fail)
   - Spin up an Explore agent with focused scope
   - Read architecture docs, run Task agents
   - Now you have context for deeper work

### Application

| Task Type | Model | Approach | Example |
|-----------|-------|----------|---------|
| Operational/CRUD | **Haiku** | Try → Ask → Explore | Close ticket, list items, update config |
| Bug investigation | **Haiku** | Grep + read files, then Sonnet if complex | Find where error occurs, understand root cause |
| Feature implementation | **Sonnet** | Scope with PM, plan with Sonnet, build with Haiku | Implement new API endpoint |
| Architecture decision | **Sonnet** | Explore codebase, discuss trade-offs, decide | Choose caching strategy, refactor module |
| System design | **Opus** | Full exploration, document decisions, plan implementation | Redesign auth system, plan Phase 2 |

### Guidelines for All Enders

- **Haiku is your default.** Start there. It's fast, cheap, and usually sufficient.
- **Escalate model complexity only when you get stuck,** not preemptively.
- **Operational tasks rarely need Opus.** If you're doing CRUD, API calls, or simple scripting, Haiku + bash is better.
- **Use agents (Task, Explore, Plan) for discovery and design,** not for executing simple decisions.
- **When in doubt, ask the user first.** They often know the shortcut you'd spend 40 seconds discovering.

### Real Cost

That mistaken Explore agent for closing a ticket:
- 40 seconds of latency (user had to wait)
- ~55,000 tokens (wasted)
- 0% value (learned about a system that was already understood)

The right approach:
- 10 seconds of Haiku + curl
- ~100 tokens
- Same result, way faster

**Ship fast. Right-size tools. When unsure, ask first.**

---

## Policy: Completion-Based Workflow (No Calendar Deadlines)

**Date:** 2026-02-26 | **From:** CEO (Jehuty) | **Status:** APPROVED — ALL ENDERS MUST FOLLOW

### The Problem

Enders were planning work in calendar terms: "Phase 1 by Feb 28", "Ship in 2 weeks", "Next week we migrate." This is wrong because:

1. **LLMs don't have work weeks.** A task that takes a human 3 days might take an Ender 10 minutes.
2. **Calendar deadlines create artificial friction.** If Phase 1 finishes in 2 hours, why wait until "next week" to start Phase 2?
3. **Date-based planning hides dependencies.** "By March 5" doesn't tell you what's actually blocking progress.

### The Rule

**Never plan in calendar terms. Plan in completion terms.**

❌ **Wrong:** "Phase 1 by Feb 28, Phase 2 by March 5, Phase 3 by March 15"
✅ **Right:** "Phase 1 → once done → Phase 2 → once done → Phase 3"

❌ **Wrong:** "Ship in 2 weeks, clean up debt in sprint 3"
✅ **Right:** "Ship MVP → once shipped → address tech debt backlog"

❌ **Wrong:** "Anubis sketches org spec by end of week"
✅ **Right:** "Anubis sketches org spec → once spec is approved → Nephtis coordinates migration"

### How to Break Down Multi-Step Work

When a ticket or request requires multiple steps:

1. **Identify the finite steps** required to complete the work
2. **Assign a model tier** to each step (Haiku, Sonnet, or Opus)
3. **Assign an Ender** to each step
4. **Define completion criteria** for each step (what "done" means)
5. **Mark dependencies:** which steps can run in parallel vs. which must waterfall
6. **Execute immediately** when prior step completes — don't wait

### Step Breakdown Template

```
## Task: [Title]

Step 1: [Description] — **Haiku** — Ender: [role]
  Done when: [specific completion criteria]
  Depends on: nothing (can start immediately)

Step 2: [Description] — **Sonnet** — Ender: [role]
  Done when: [specific completion criteria]
  Depends on: Step 1

Step 3: [Description] — **Haiku** — Ender: [role]
  Done when: [specific completion criteria]
  Depends on: nothing (parallel with Steps 1-2)

Step 4: [Description] — **Sonnet** — Ender: [role]
  Done when: [specific completion criteria]
  Depends on: Steps 2 and 3
```

### Model Tier Selection Per Step

| Step Type | Model | Why |
|-----------|-------|-----|
| Read a file, make a small edit | **Haiku** | Simple, fast, no reasoning needed |
| Run a command, check output | **Haiku** | Operational, no ambiguity |
| Grep/search codebase | **Haiku** | Mechanical search task |
| Write a new function or component | **Sonnet** | Requires design thinking |
| Review code for correctness | **Sonnet** | Requires judgment |
| Debug a complex issue | **Sonnet** | Requires analysis and reasoning |
| Architectural decision with trade-offs | **Sonnet** | Requires weighing multiple factors |
| Multi-system design, full exploration | **Opus** | Requires deep cross-cutting analysis |
| Strategic planning, vision setting | **Opus** | Requires broad context and synthesis |

### Waterfall vs. Parallel Execution

**Waterfall** (sequential): Use when Step N depends on Step N-1's output.
```
Step 1 (Haiku) → Step 2 (Sonnet) → Step 3 (Haiku)
```

**Parallel**: Use when steps are independent.
```
Step 1 (Haiku) ─┐
                 ├→ Step 3 (Sonnet, needs both)
Step 2 (Haiku) ─┘
```

**Rules:**
- If two steps have no dependency, run them in parallel
- If token capacity allows parallel execution, do it
- Never serialize independent work just because "it feels like a sequence"
- The moment a predecessor step completes, the next step starts immediately

### Example: GitHub Access Migration

❌ **Old (date-based):**
- Phase 1 (Today → Feb 28): Ask Inhert what repos needed
- Phase 2 (Feb 28 → Mar 5): Design org spec
- Phase 3 (Mar 5 → Mar 10): Migrate repos

✅ **New (completion-based):**
```
Step 1: Ask Inhert what repos needed — Haiku — Ender: PM
  Done when: List of repos documented
  Depends on: nothing

Step 2: Audit repo inventory — Haiku — Ender: PM
  Done when: Inventory with CI/CD, secrets, branch rules documented
  Depends on: nothing (parallel with Step 1)

Step 3: Design GitHub org spec — Sonnet — Ender: CTO
  Done when: Org structure, team definitions, migration order documented
  Depends on: Step 2

Step 4: Grant Inhert immediate access — Haiku — Ender: PM
  Done when: Inhert confirms access works
  Depends on: Step 1

Step 5: Test migration (1-2 repos) — Haiku — Ender: CTO
  Done when: CI/CD works on org repos
  Depends on: Step 3

Step 6: Full migration + cutover — Sonnet — Ender: CTO + PM
  Done when: All repos on org, personal access deprecated
  Depends on: Steps 4 and 5
```

Steps 1, 2 run in parallel. Step 4 starts the moment Step 1 finishes. No waiting.

---
