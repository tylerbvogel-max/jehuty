# Jehuty Memory System — Conventions & Guidelines

**Purpose:** Define how Enders persist and retrieve memory across sessions, preventing context loss and enabling intelligent coordination.

**Version:** 1.0
**Last Updated:** 2026-02-25
**Owner:** Orchestrator (Aumaan)

---

## Overview

Jehuty's memory system is **layered**:

1. **Ender Memory** — Per-Ender learnings, decisions, and session state
2. **Shared Knowledge Base** — Organization-wide decisions, architecture, and context
3. **Session Handoffs** — Structured summaries of what each Ender accomplished and what's next

This prevents re-explaining problems, re-debating decisions, and context-switching costs between Ender sessions.

---

## Directory Structure

```
/agents/
  /{role}/
    role.md                      ← Identity, principles (stable, rarely changes)
    /memory/
      learnings.md               ← Self-reflection, evolved behaviors, mistakes
      decisions.md               ← Key decisions made by this Ender (append-only)
      handoff.md                 ← Last session state (overwrite after each session)

/playbook/memory/
  MEMORY_CONVENTIONS.md          ← This file
  HANDOFF_TEMPLATE.md            ← Template for session handoffs
  project-state.md               ← Current project status, blockers, priorities
  glossary.md                    ← Shared terminology and definitions
  /architecture-decisions/       ← ADRs (Architecture Decision Records)
    ADR-001-xyz.md
    ADR-002-abc.md
```

---

## Memory File Types

### 1. Ender Role (`agents/{role}/role.md`)

**What it contains:**
- Ender identity, responsibilities, and core principles
- Decision-making authority and scope
- How this Ender interacts with others
- Key skills and expertise

**When to update:**
- During explicit self-reflection or retros
- When role responsibilities change
- Rarely (quarterly or less)

**Ownership:** Ender themselves + Orchestrator

**Example:**
```markdown
# CTO (Ardjet) — Chief Technology Officer

## Responsibilities
- Technical architecture and stack decisions
- System design and scalability
- Code quality standards and review process

## Decision-Making Authority
- Approve/reject tech stack choices
- Define architectural patterns
- Set code review standards

## How I Interact
- CEO sets strategy → I translate to tech decisions
- Engineers build → I review for architecture fit
- Critic challenges my assumptions

```

---

### 2. Ender Learnings (`agents/{role}/memory/learnings.md`)

**What it contains:**
- Lessons learned from projects and challenges
- Mistakes made and what was learned
- Evolved behaviors or improved approaches
- Insights about team dynamics, user needs, market trends

**Format:**
```markdown
## Lesson: [Title]
- **Context:** What happened?
- **Mistake/Insight:** What went wrong or what we discovered?
- **Improvement:** How will we do it differently next time?
- **Date:** When did we learn this?
```

**When to update:**
- After each significant project or learning
- During retrospectives
- When a mistake is uncovered

**Ownership:** Ender themselves

**Rules:**
- Keep learning points concrete and actionable
- Focus on "why" not just "what went wrong"
- Update periodically (every few weeks ideally)

---

### 3. Ender Decisions (`agents/{role}/memory/decisions.md`)

**What it contains:**
- Key decisions made by this Ender
- Why the decision was made (context, constraints)
- Who was involved
- Whether the decision was right or needs revisiting

**Format (Append-Only):**
```markdown
## [Date] Decision: [Title]
- **Context:** Why did we need to decide?
- **Options Considered:** What were the alternatives?
- **Decision:** What did we choose?
- **Rationale:** Why this choice?
- **Owner:** Who made it?
- **Status:** Active / Overridden / Revisited
```

**When to update:**
- Immediately after a significant decision
- Never edit past entries (new entry if decision changes)
- Mark as "Overridden" if later reversed

**Ownership:** Decision owner + Orchestrator

---

### 4. Ender Handoff (`agents/{role}/memory/handoff.md`)

**What it contains:**
- What was accomplished in the last session
- Open questions or blockers
- What the next session should focus on
- Any context the next instance needs to know

**Format:**
See `HANDOFF_TEMPLATE.md` (one file, overwrite each session)

**When to update:**
- At the END of every Ender session (non-negotiable)
- Written by the Ender ending the session
- Read by the same Ender at START of next session

**Ownership:** Ender themselves

**Rules:**
- Be specific and actionable
- If blocked, explain the blocker clearly
- If handing off to another Ender, give them context
- Keep to 1-2 pages max (write tersely)

---

### 5. Project State (`playbook/memory/project-state.md`)

**What it contains:**
- Current phase of development (MVP, Phase 2, etc.)
- What's complete, in progress, pending
- Known blockers and risks
- Next milestone and deadline

**Ownership:** Orchestrator (Aumaan)

**When to update:**
- After each major milestone or status change
- Before each day/sprint planning

**Rules:**
- Single source of truth for project status
- Must be current (checked every morning by Orchestrator)
- Link to relevant decision log entries

---

### 6. Architecture Decisions (`playbook/memory/architecture-decisions/ADR-*.md`)

**What it contains:**
- Major technical decisions (stack, patterns, integrations)
- Context that led to the decision
- Trade-offs considered
- Status (Accepted / Proposed / Superseded)

**Format:**
```markdown
# ADR-001: Use FastAPI + SQLAlchemy for Backend

**Status:** Accepted
**Date:** 2026-02-24
**Owner:** Ardjet (CTO)

## Context
We need a Python backend for spawning Claude Code Enders locally...

## Decision
Use FastAPI for async support and SQLAlchemy for ORM...

## Alternatives Considered
- Django (too heavyweight)
- Flask (no async)

## Consequences
- Fast async operations ✓
- Mature ecosystem ✓
- Learning curve for team members ✗

## Supersedes
None

## Superseded By
(none yet)
```

**When to create:**
- Before or shortly after major tech decisions
- When a decision significantly impacts architecture

**Ownership:** CTO + Orchestrator

---

### 7. Glossary (`playbook/memory/glossary.md`)

**What it contains:**
- Project-specific terms and definitions
- Acronyms (Ender, Task, Message, etc.)
- Domain concepts (MVP, Phase 2, Archival, etc.)

**Format:**
```markdown
| Term | Definition | Owner |
|------|-----------|-------|
| Ender | Instance of Claude Code running a task | Engineer |
| Handoff | Session summary passed to next Ender instance | All |
| Archival | Process of condensing 10+ day old conversations to markdown | Engineer |
```

**When to update:**
- When a new domain concept is introduced
- When terminology clarification is needed

**Ownership:** PM (Nephtis)

---

## Session Workflow

### At Session START (First 5 minutes)

1. **Read CLAUDE.md** — Know what you're working on
2. **Read your role definition** — Remember your identity and authority
3. **Read your handoff.md** — What was accomplished? What's next? Any blockers?
4. **Skim project-state.md** — What's the current project phase?
5. **Skim decision log** — Were any decisions made since last session?

**Total time:** 5-10 minutes. Just enough to context-switch in.

### During Session (Work)

- Maintain awareness of **project-state.md** — is it still accurate?
- If you make significant decisions → log them in playbook/memory/DECISION_LOG.md
- If you learn something → note it in your learnings.md (brief, at end of day)
- Flag blockers → update project-state.md or DECISION_LOG.md

### At Session END (Last 10 minutes)

1. **Write your handoff** — What did you accomplish? What's next? Any blockers?
2. **Update learnings** (if applicable) — Did you learn something important?
3. **Commit to git** — `git add -A && git commit -m "Session handoff: [Ender] [date]"`

**Rules:**
- Handoff is non-negotiable — Ender sessions always end with a handoff
- Handoff is written BY the ending Ender, FOR the next Ender
- If handing off to another role → include their context needs
- Handoff is overwritten each session (not append-only)

---

## Shared Knowledge Base Rules

### Decision Log (`playbook/memory/DECISION_LOG.md` at root)

- **Append-only.** New decisions go to the end.
- **Never edit past decisions.** If a decision changes, create a new entry.
- **Link to ADRs.** If a decision has an ADR, reference it.
- **Status field required.** Mark as [APPROVED], [PROPOSED], [OVERRIDDEN], etc.
- **Owner & participants.** Who made it? Who was involved?

### Project State (`playbook/memory/project-state.md`)

- **Single source of truth.** This is the canonical project status.
- **Updated by Orchestrator.** Only one person maintains it (prevents conflicts).
- **Checked daily.** First thing in the morning, Orchestrator reviews and updates.
- **Linked to decision log.** Major decisions are referenced here.

---

## Memory Maintenance

### Weekly (Orchestrator)
- [ ] Review DECISION_LOG.md — any decisions that are stale or need follow-up?
- [ ] Update project-state.md with latest status
- [ ] Skim Ender handoffs — any patterns or blockers?
- [ ] Review architecture-decisions/ — any new ADRs needed?

### Monthly (All)
- [ ] Review your learnings.md — any patterns emerging?
- [ ] Retro: Did our decisions hold up? Any to revisit?
- [ ] Update role.md if your responsibilities changed

### Quarterly (CEO)
- [ ] Full memory audit — is everything still aligned?
- [ ] Prune old decisions (move to archive if resolved/superseded)
- [ ] Refresh glossary and architecture documentation

---

## Anti-Patterns to Avoid

### ❌ Treating handoff as optional
**Why it fails:** Context loss, re-explaining problems, frustration
**Rule:** Handoff is as important as the work itself.

### ❌ Writing vague handoffs
**Why it fails:** Next Ender has no idea what happened or what to do
**Rule:** Be specific. "Implemented auth" is bad. "Implemented JWT refresh token strategy; next: add 401 retry logic in mobile client" is good.

### ❌ Updating role.md frequently
**Why it fails:** Identity becomes unstable, roles blur
**Rule:** Role.md changes quarterly or less. Use learnings.md for evolved behaviors.

### ❌ Decision log without rationale
**Why it fails:** Future Enders don't understand WHY, so they re-debate
**Rule:** Always include context and reasoning.

### ❌ Letting project-state.md drift
**Why it fails:** Team loses shared understanding of progress
**Rule:** Orchestrator checks it first thing every day.

---

## Tools for Memory Management

All memory files are **plain markdown** checked into git. This means:

- **Version history:** `git log playbook/memory/DECISION_LOG.md`
- **Blame:** `git blame agents/ceo/memory/learnings.md` — see who wrote what
- **Search:** `grep -r "JWT" agents/` — find all decisions about JWT
- **Audit trail:** Full history in git, never lost

---

## FAQ

**Q: Isn't this a lot of documentation overhead?**
A: Yes, a little. But it's worth it to prevent losing context. A 5-min handoff saves 30 min of re-explaining. ROI is positive.

**Q: What if we disagree with a decision in the log?**
A: Add a new decision entry explaining why the old one was wrong. Mark the old as [OVERRIDDEN]. Never edit past entries.

**Q: Who reads all this memory if I make a decision?**
A: Everyone who works on the project. Read on session start. Bookmark the decision log for reference.

**Q: Can we deprecate old decisions?**
A: Yes. Mark as [DEPRECATED] with a note. Annual cleanup can archive very old decisions to a /archive/ folder.

**Q: What if an Ender makes a terrible decision?**
A: Log it, mark it [OVERRIDDEN], and add a new decision with the correction. No blame, just learning. Review in retrospective.

---

## Summary

| File | Frequency | Owner | Notes |
|------|-----------|-------|-------|
| `agents/{role}/role.md` | Quarterly | Ender + CEO | Identity (stable) |
| `agents/{role}/memory/learnings.md` | Weekly | Ender | Lessons learned |
| `agents/{role}/memory/decisions.md` | Per decision | Ender | Decisions made by this Ender |
| `agents/{role}/memory/handoff.md` | Per session | Ender | What's done, what's next |
| `playbook/memory/project-state.md` | Daily | Orchestrator | Current project status |
| `playbook/memory/DECISION_LOG.md` | Per decision | Orchestrator | Org-wide decision log |
| `playbook/memory/architecture-decisions/ADR-*.md` | Per major decision | CTO | Architecture records |
| `playbook/memory/glossary.md` | Monthly | PM | Terminology |

---

**Next:** Read `HANDOFF_TEMPLATE.md` to see what a good handoff looks like.
