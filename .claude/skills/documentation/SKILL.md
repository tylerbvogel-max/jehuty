---
name: documentation
description: ADRs, API docs, code comments, README updates
---

# Documentation Skill

## When to Use This Skill
Apply this knowledge when the task involves:
- Writing or updating Architecture Decision Records (ADRs)
- Documenting API endpoints
- Adding meaningful code comments
- Updating README or CLAUDE.md
- Creating handoff notes between sessions
- Writing technical specs or proposals

## Key Capabilities
- **ADRs**: Architecture Decision Records in Jehuty format
- **API Documentation**: Endpoint docs, request/response schemas
- **Code Comments**: When and how to comment effectively
- **Session Handoffs**: Writing context for the next session
- **Decision Logging**: Recording decisions with reasoning in DECISION_LOG.md

## Jehuty Documentation Structure
- `CLAUDE.md` — Project context for Claude Code (start here)
- `REQUIREMENTS.md` — Full project spec + acceptance criteria
- `playbook/DECISION_LOG.md` — All major decisions with reasoning
- `playbook/memory/project-state.md` — Current status and blockers
- `playbook/memory/architecture-decisions/` — ADR files
- `agents/{role}/memory/handoff.md` — Session handoff per role

## ADR Format
```markdown
# ADR-NNN: Title

**Status:** [PROPOSED | APPROVED | DEPRECATED]
**Date:** YYYY-MM-DD
**Decision Maker:** [role]

## Context
What problem are we solving? What constraints exist?

## Decision
What did we decide? Be specific.

## Consequences
What are the trade-offs? What do we gain/lose?

## Alternatives Considered
What else did we consider and why did we reject it?
```

## Decision Log Entry Format
```markdown
### [YYYY-MM-DD] Decision Title
**Status:** [PROPOSED] | [APPROVED] | [REJECTED]
**Decided by:** [role]
**Context:** Why this came up
**Decision:** What we decided
**Trade-offs:** What we're sacrificing and gaining
```

## Best Practices
- Document *why*, not just *what* — code shows what, docs explain why
- Keep docs close to the code they describe
- Update docs when changing the code they reference
- Don't document the obvious — focus on non-intuitive decisions
- Use consistent formatting across all documentation
- Date all entries for historical context
- Link related decisions to each other
