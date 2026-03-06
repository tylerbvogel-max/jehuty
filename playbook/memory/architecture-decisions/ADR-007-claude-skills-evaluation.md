# ADR: Claude Skills Integration Evaluation

**Status:** Researched — Ready for Phase 4
**Date:** 2026-02-26
**Owner:** CEO (Jehuty) + CTO (Anubis)
**Ticket:** c0d1a2c9-0258-4038-b2a8-f096eefa134f

## Research Summary

### What Are Claude Skills?

Skills are SKILL.md files that extend Claude Code's capabilities. They follow the [AgentSkills.io](https://agentskills.io) open standard. A skill is a directory containing:

```
my-skill/
├── SKILL.md           # Main instructions (required)
├── template.md        # Templates for Claude to fill in
├── examples/          # Example outputs
└── scripts/           # Scripts Claude can execute
```

Skills are configured via YAML frontmatter:
- `name` — Display name / slash command
- `description` — When to use it (Claude reads this to auto-invoke)
- `disable-model-invocation` — Manual-only (`/skill-name`)
- `context: fork` — Run in isolated subagent
- `allowed-tools` — Restrict available tools
- `model` — Override model for this skill
- `agent` — Subagent type (`Explore`, `Plan`, `general-purpose`)

### Cost Structure

**Skills themselves are FREE.** They are local markdown files with no API cost beyond normal Claude usage. No licensing, no subscription, no per-invocation fee.

Cost is only from the underlying Claude API usage:
- Haiku: cheapest (ideal for most skills)
- Sonnet: mid-tier
- Opus: most expensive (only for complex reasoning)

Skills can specify which model to use via the `model` frontmatter field, so we can control cost per-skill.

### How They're Stored

| Scope | Path | Visibility |
|-------|------|------------|
| Personal | `~/.claude/skills/<name>/SKILL.md` | All your projects |
| Project | `.claude/skills/<name>/SKILL.md` | This project only |
| Enterprise | Managed settings | All org users |
| Plugin | `<plugin>/skills/<name>/SKILL.md` | Where plugin enabled |

### Key Capabilities

1. **Auto-invocation** — Claude reads skill descriptions and loads relevant skills automatically based on conversation context
2. **Manual invocation** — Users type `/skill-name` to trigger directly
3. **Subagent execution** — `context: fork` runs skills in isolated agents
4. **Dynamic context** — `!`command`` syntax runs shell commands and injects output
5. **Tool restriction** — `allowed-tools` limits what Claude can do per-skill
6. **Supporting files** — Templates, examples, scripts bundled with skill
7. **Argument passing** — `$ARGUMENTS`, `$0`, `$1` for parameterized skills

### Alternatives Analysis

Since Skills are free markdown files following an open standard, there's no cost to avoid. However, alternatives exist:

1. **System prompts** (current approach) — We already do this with `agents/cto/system-prompt.md` and role files. Skills would be a more structured version.
2. **Custom slash commands** — Predecessor to Skills, still works, less capable.
3. **MCP tools** — More powerful but heavier; for external API integrations rather than knowledge/guidance.
4. **CLAUDE.md context** — Already in use. Skills complement this by being modular and auto-discoverable.

## Recommendation for Jehuty

### Phase 4 Implementation Plan

**Convert Ender role knowledge into Claude Skills:**

Each Ender role (CEO, CTO, PM, Engineer, etc.) becomes a skill:

```
.claude/skills/
├── cto-review/
│   ├── SKILL.md              # Architecture review checklist + frameworks
│   ├── tech-standards.md      # Jehuty-specific standards
│   └── decision-frameworks.md # Evaluation matrices
├── pm-spec/
│   ├── SKILL.md              # Feature spec generation
│   └── templates/
│       └── action-spec.md    # Action spec template
├── engineer-implement/
│   ├── SKILL.md              # Implementation guidelines
│   └── patterns.md           # Code patterns for this codebase
├── qa-test/
│   ├── SKILL.md              # Testing checklist
│   └── test-templates.md     # Test file templates
└── critic-review/
    ├── SKILL.md              # Code review framework
    └── anti-patterns.md      # Common mistakes to flag
```

**Benefits:**
- Skills auto-load when relevant (CTO skill activates during architecture discussions)
- No extra API cost (just better context management)
- Modular — update one skill without touching others
- Follows open standard (AgentSkills.io) — portable
- Supporting files keep main SKILL.md focused

**Migration path:**
1. Extract role knowledge from `playbook/roles/*.md` and `agents/*/system-prompt.md`
2. Restructure as SKILL.md files with frontmatter
3. Add supporting files (templates, checklists, examples)
4. Test auto-invocation accuracy
5. Tune descriptions to improve Claude's skill selection

### What We Don't Need

- **No external API** — Skills are local files
- **No new dependencies** — Native Claude Code feature
- **No cost increase** — Just better context organization
- **No alternatives needed** — Skills are free, so no cost to avoid

## Decision

**Park for Phase 4.** The current system (role files + system prompts + CLAUDE.md) works. Skills would be a natural evolution that adds:
- Auto-discovery (Claude picks the right expertise automatically)
- Modularity (update one role's knowledge without touching others)
- Subagent execution (run reviews in isolation)

No urgency. Implement when Phase 3 features are stable.

## Sources

- [Claude Code Skills Documentation](https://code.claude.com/docs/en/skills)
- [AgentSkills.io Open Standard](https://agentskills.io)
- [Awesome Claude Code](https://github.com/hesreallyhim/awesome-claude-code)
- [Skills vs Slash Commands Guide](https://rewire.it/blog/claude-code-agents-skills-slash-commands/)

---

**Last reviewed:** 2026-02-26
