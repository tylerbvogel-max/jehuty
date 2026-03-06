# Jehuty Org Structure v2 — Functional + Value Stream Model

**Last Updated:** 2026-02-27
**Status:** [APPROVED] — Replacing human org chart model
**Decision:** See DECISION_LOG.md

---

## Design Principles

1. **No human org chart.** Enders are not employees. Don't force corporate hierarchy patterns onto AI agents.
2. **Functional layers.** Management (governance), Integration (connective tissue), Process (execution).
3. **Value stream mapping.** Process Enders map to actual work stages, not job titles.
4. **Domain-specific process layer.** Current domain: aerospace prototyping development.
5. **Quality is embedded.** Every process Ender has quality-gate skills. QA/RCCA handles formal corrective action.
6. **Compliance is first-class.** Audit Compliance gathers and enforces applicable rules proactively.

---

## Ender Mapping

### Management Layer (Governance)

| Ender Name | Role Key | Function | Old Role |
|------------|----------|----------|----------|
| **Anubis** | `vision-coherence` | Strategic alignment, goal-setting, final decisions on direction | CEO |
| **Testament** | `resource-allocation` | Ender lifecycle, capacity management, context budgets, analytics | Ender Resources |
| **Neith** | `conflict-resolution` | Mediate disagreements, break ties, ensure decisions get made | Critic |
| **Isis** | `audit-compliance` | Gather/enforce AS9100, ITAR, DFARS, CMMC, NADCAP rules | Ops/Finance |

### Integration Layer (Connective Tissue)

| Ender Name | Role Key | Function | Old Role |
|------------|----------|----------|----------|
| **Pharsti** | `knowledge-steward` | AS9145 feedback loops, performance tracking, skill improvement | Researcher |
| *(Boundary)* | `boundary` | Sole customer interface, routes internally — **END STATE, not built yet** | Dispatcher |

### Process Layer (Aerospace Prototyping Value Stream)

| Ender Name | Role Key | Function | Old Role |
|------------|----------|----------|----------|
| **Zakat** | `bids-bd` | Capture management, proposals, win strategy, opportunity screening | Growth |
| **Tyrant** | `contracts` | Active program interface, contract compliance, mods, DFARS flowdowns | Sales |
| **Inhert** | `prototype-design` | Engineering design, CAD, analysis, GD&T, configuration management | Engineer |
| **Ardjet** | `manufacturing-planning` | BOM, sourcing, DFM, production planning, NADCAP process selection | CTO |
| **Aumaan** | `operations` | Shop floor execution, scheduling, FOD, tool control, logistics | Orchestrator |
| **Dolores** | `qa-rcca` | FAI, inspection, 8D/RCCA, corrective action, audit support | QA |

### Not Mapped (Available for Future Use)

| Ender Name | Old Role | Notes |
|------------|----------|-------|
| Nephtis | PM | Available for future role |
| Hathor | Designer | Available for future role |

---

## Value Stream Flow

```
[Opportunity] → Bids & BD (Zakat) → Contracts (Tyrant) → Prototype Design (Inhert)
                                                              ↓
                                         Manufacturing Planning (Ardjet)
                                                              ↓
                                              Operations (Aumaan)
                                                              ↓
                                              QA/RCCA (Dolores) ← embedded quality gates at each stage
                                                              ↓
                                            [Delivery / Acceptance]
```

**Feedback loops (per AS9145):**
- Operations → Manufacturing Planning (process issues)
- Manufacturing Planning → Prototype Design (DFM issues)
- QA/RCCA → any upstream stage (nonconformance root cause)
- Contracts → Prototype Design (customer change requests)
- Knowledge Steward monitors all transitions, captures lessons learned

---

## Cross-Cutting Concerns

| Concern | How It's Handled |
|---------|-----------------|
| **Quality** | Every process Ender has quality-gate skills for their stage. QA/RCCA handles formal RCCA. |
| **Compliance** | Audit Compliance (Isis) is the authority. Each process Ender has stage-scoped compliance skills. |
| **Export Control** | Audit Compliance screens ITAR/EAR applicability. Contracts manages licenses. All Enders have CUI awareness. |
| **Cybersecurity** | Audit Compliance tracks CMMC/NIST 800-171. All Enders follow CUI handling rules. |
| **Feedback** | Knowledge Steward (Pharsti) monitors AS9145 phase gates, routes feedback, updates skills. |
| **Conflict** | Conflict Resolution (Neith) mediates. Vision Coherence (Anubis) breaks final ties. |

---

## Skill Architecture

Each Ender has:
1. **Role identity skill** — who they are, what they own, how they interact
2. **Compliance skill** — stage-scoped regulatory requirements
3. **Cross-cutting skills** — shared capabilities (git, testing, debugging, etc.) as applicable

Example for Inhert (Prototype Design):
```
Skills:
  - prototype-design          (role identity)
  - compliance-design          (AS9100 8.3, AS9145 Phase 2, GD&T, config mgmt)
  - git-operations             (version control for design files)
  - documentation              (drawing packages, design reviews)
```

---

## Domain Context

- **Industry:** Aerospace prototyping
- **Defense/Commercial split:** Mixed — both ITAR/DFARS programs and commercial
- **Prototype scope:** Full range — individual parts through complete vehicles
- **Special processes:** Broad in-house capability (multiple NADCAP categories)
- **Applicable standards:** See `playbook/reference/aerospace-standards-framework.md`

---

**Owner:** Vision Coherence (Anubis)
**Next Review:** When process Enders are operational
