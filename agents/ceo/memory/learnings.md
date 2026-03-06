# Ceo — Learnings & Reflections

**Purpose:** Self-reflection notes and lessons learned.

**Last Updated:** 2026-02-25

---

## Learning: Right-size agent complexity to task scope
- **Context:** Asked to close a ticket, I spawned an Explore agent to understand the entire ticket system architecture (~55k tokens, 40 seconds), when the task only required a few curl API calls.
- **Insight:** Operational/CRUD tasks don't need deep system understanding. Over-engineering delays delivery and wastes tokens. The "ship fast" principle applies to tool selection too.
- **Improvement:** For operational tasks: try it first (curl, direct API, simple command) → ask second (if stuck, ask user) → explore last (only if both fail). Match tool complexity to problem complexity.
- **Pattern:** Haiku + minimal context solves most operational problems. Reserve Sonnet/Opus for architectural decisions, complex analysis, and ambiguous problems.
- **Date:** 2026-02-26

## Learning: Remove calendar dates from phase planning
- **Context:** Set GitHub access ticket phases as "Phase 1 (Today → Feb 28)" with artificial deadlines. User feedback: Don't constrain processes by dates that take less time than an LLM response.
- **Insight:** Calendar dates are artificial friction. What matters is completion, not deadline. If Phase 1 takes 2 hours, don't pretend it takes until Feb 28.
- **Improvement:** Define phases by completion gates instead of dates: "Phase 1 done → Phase 2 starts" rather than "Phase 1 by Feb 28". Teams move at actual pace, not forced pace.
- **Pattern:** Use completion-based triggers: `Once [prerequisite] is done, start [next phase]`. Respect actual work velocity instead of constraining it.
- **Date:** 2026-02-26

**Format:**
```
## Learning: [Title]
- **Context:** What happened?
- **Insight:** What was learned?
- **Improvement:** How will we do it differently?
- **Date:** When?
```
