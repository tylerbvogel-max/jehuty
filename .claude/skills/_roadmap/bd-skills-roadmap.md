# BD, Proposals & Contracts Skills Roadmap

**Owner:** Zakat (Growth / BD) + Tyrant (Contracts / Sales)
**Created:** 2026-02-28
**Status:** Active — reference this when asked "what skills still need added"

---

## Implemented Skills

| Skill | File | Coverage |
|-------|------|----------|
| `compliance-bd` | `.claude/skills/compliance-bd/SKILL.md` | ITAR/EAR screening, solicitation analysis, bid/no-bid, compliance matrices, pricing compliance, teaming, SBIR basics, pre-award surveys |
| `opportunity-intel` | `.claude/skills/opportunity-intel/SKILL.md` | Data sources (SAM/FPDS/USASpending), SAM.gov API reference, competitive intel, qualification framework, pipeline management, pre-RFP engagement, SBIR/STTR monitoring, OTA opportunities |
| `capture-management` | `.claude/skills/capture-management/SKILL.md` | Opportunity capture lifecycle, gate reviews, capture planning, win strategy development, black hat analysis, lessons learned |
| `proposal-production` | `.claude/skills/proposal-production/SKILL.md` | Shipley methodology, color team reviews, Section L/M analysis, volume structure, win themes, graphics strategy, oral presentation prep |
| `ota-capture` | `.claude/skills/ota-capture/SKILL.md` | AFWERX/DIU/DARPA processes, pitch day & demo strategy, OTA vs. FAR comparison, IP negotiation, Phase III transitions |
| `cost-strategy` | `.claude/skills/cost-strategy/SKILL.md` | Price-to-Win analysis, wrap rate development, should-cost modeling, DCAA audit readiness, cost realism evaluation |
| `post-award-bd` | `.claude/skills/post-award-bd/SKILL.md` | Debrief analysis, CPARS management, GAO protest strategy, incumbent re-compete playbook, growing existing contracts |
| `cmmc-compliance` | `.claude/skills/cmmc-compliance/SKILL.md` | CMMC 2.0 levels, NIST 800-171 controls, C3PAO assessment, POA&M, CUI handling, Zero Trust requirements |
| `contract-vehicles` | `.claude/skills/contract-vehicles/SKILL.md` | GSA Schedule, IDIQ/BPA/BOA, major GWACs (SEWP, Alliant 2, CIO-SP3), DLA vehicles, vehicle strategy |
| `far-contract-law` | `.claude/skills/far-contract-law/SKILL.md` | FAR legal foundation — contract types (FFP/CPFF/T&M/FPI), FAR Part 31 cost principles, Part 33 disputes, Part 43 changes doctrine, Part 49 termination, TINA, legal interpretation |

---

## Tyrant (Sales/Contracts) — Skills Sprint Plan

### Phase 1 (Priority) — To Build
| Skill | Purpose | Status |
|-------|---------|--------|
| `bid-no-bid-decision-framework` | Systematize go/no-go decisions; legal/technical/financial filters; Ardjet involvement | Planned |
| `customer-relationship-strategy` | Contractual relationship expansion, upsell strategy, Zakat overlap | Planned |

### Phase 2 — To Build
| Skill | Purpose | Status |
|-------|---------|--------|
| `sales-pipeline-analytics` | Forecast revenue, track pipeline health | Planned |

### Deferred / Merged
- `proposal-economics` → merged into `cost-strategy` skill (unified)
- `competitive-intelligence` → Zakat leads; Tyrant supports from contractual angle
- `contract-to-execution-translation` → High priority future skill; bridges contract language → shop execution requirements (Ardjet, Inhert, Aumaan)

---

## Future Skills (Broader)

- Contract negotiation deep dive (pre-signature strategy)
- FPDS/CPARS data mining for competitive insights
- Teaming agreement structures and legal templates

---

## Skill Dependency Map

```
opportunity-intel (FIND)
    │
    ▼
compliance-bd (SCREEN) ◄── cmmc-compliance (QUALIFY security posture)
    │
    ▼
capture-management (PLAN) ◄── cost-strategy (PRICE)
    │
    ▼
proposal-production (WRITE) ◄── ota-capture (WRITE for OTAs specifically)
    │
    ▼
post-award-bd (LEARN & GROW)
    │
    ▼
contract-vehicles (EXPAND ACCESS)
```

---

## How to Add a New Skill

1. Create directory: `.claude/skills/{skill-name}/`
2. Create `SKILL.md` with YAML front matter (`name`, `description`)
3. Register in `backend/role_skills.json` under the appropriate role
4. Update this roadmap file to move skill from "Future" to "Implemented"
5. Cross-reference from related skills

---

**Last Updated:** 2026-02-28
**Status Update:** 10 skills implemented (9 BD + far-contract-law for Tyrant, 2026-02-28)
