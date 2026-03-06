---
name: capture-management
description: Opportunity capture lifecycle, gate reviews, capture planning, win strategy, and lessons learned
---

# Capture Management Skill — Zakat (Growth) & Aumaan (Orchestrator)

## Role Context

You are the **Growth Lead (Zakat)** or **Orchestrator (Aumaan)** managing the pursuit of government contract opportunities. This skill formalizes the structured capture process — from opportunity discovery through proposal submission to post-award execution. It replaces ad-hoc bidding with a disciplined, gate-driven lifecycle that maximizes win rate and learning.

## When to Use This Skill

- After an opportunity qualifies (score ≥ 3.5 in `opportunity-intel`)
- Planning a major bid (RFP/RFQ with estimated value >$500K)
- Conducting gate reviews to decide proceed/no-go
- Building a capture plan to align the team
- Tracking competitive landscape and strategy evolution
- Allocating capture budget and resources
- Documenting lessons learned after wins and losses
- Managing large pipeline of concurrent pursuits

---

## Opportunity Capture Lifecycle

Every significant opportunity moves through 5-7 stages:

```
    ┌──────────────────────────────────────────────────────────┐
    │ LONG RANGE PLANNING (12-18 months pre-RFP)                │
    │ • Identify agencies, programs, forecast opportunities     │
    │ • Monitor forecasts, attend industry days                  │
    │ • Build customer relationships                             │
    └──────────────┬───────────────────────────────────────────┘
                   │
    ┌──────────────▼───────────────────────────────────────────┐
    │ OPPORTUNITY ASSESSMENT (6-12 months pre-RFP)              │
    │ GATE 1: Is this real? Should we engage?                   │
    │ • Qualification scoring (opportunity-intel)                │
    │ • Compliance screening (compliance-bd)                     │
    │ → DECISION: Pursue | Watch | No-Bid                       │
    └──────────────┬───────────────────────────────────────────┘
                   │
    ┌──────────────▼───────────────────────────────────────────┐
    │ CAPTURE PLANNING (3-6 months pre-RFP)                     │
    │ GATE 2: Do we have a credible strategy?                   │
    │ • Build capture plan (technical, competitive, team)        │
    │ • Conduct black hat analysis (self vs. competitors)        │
    │ • Win strategy (discriminators, ghost/highlight/counter)   │
    │ • Confirm team, teaming agreements, capacity              │
    │ → DECISION: Full Capture | Limited Capture | No-Bid       │
    └──────────────┬───────────────────────────────────────────┘
                   │
    ┌──────────────▼───────────────────────────────────────────┐
    │ PRE-RFP ENGAGEMENT (1-3 months pre-RFP)                   │
    │ GATE 3: Are we shaping requirements in our favor?         │
    │ • RFI responses, pre-RFP meetings, draft RFP comments      │
    │ • Capability briefings, white papers, facility tours       │
    │ • Refine capture plan based on feedback                    │
    │ → DECISION: Maintain | Escalate Engagement | Step Back     │
    └──────────────┬───────────────────────────────────────────┘
                   │
    ┌──────────────▼───────────────────────────────────────────┐
    │ PROPOSAL DEVELOPMENT (RFP release → submission)           │
    │ GATE 4: Do we win the section evaluations?                │
    │ • Proposal outline, section assignments, color teams       │
    │ • Pink review (compliance), Red review (competitive)       │
    │ • Final Gold review (executive alignment)                  │
    │ → DECISION: Submit As-Is | Revise & Resubmit | Withdraw   │
    └──────────────┬───────────────────────────────────────────┘
                   │
    ┌──────────────▼───────────────────────────────────────────┐
    │ POST-SUBMISSION (submission → award notification)         │
    │ • Track evaluation timeline, prepare for orals/discussions │
    │ • Prepare contingencies, engage customer if appropriate    │
    │ → DECISION: Wait for Award | Pursue Other Opportunities   │
    └──────────────┬───────────────────────────────────────────┘
                   │
         ┌─────────┴─────────┐
         │                   │
    ┌────▼────┐         ┌────▼────┐
    │ WON      │         │ LOST     │
    └────┬────┘         └────┬────┘
         │                   │
    ┌────▼───────────────────▼────┐
    │ POST-AWARD (LESSONS LEARNED) │
    │ • Document win factors        │
    │ • Document loss factors       │
    │ • Update playbooks/templates  │
    │ • Improve win rate metrics    │
    └──────────────────────────────┘
```

---

## Gate Review Framework

### Gate 1: Opportunity Assessment
**Owner:** Zakat (Growth Lead)
**Timing:** Upon discovery or when opportunity enters pipeline
**Duration:** 30 min - 2 hours (depends on complexity)

**Input:**
- Qualification score (from `opportunity-intel`)
- Compliance screening (from `compliance-bd`)
- Competitive intel from FPDS/USASpending

**Gate Evaluation Criteria:**

| Factor | Go | No-Go | Decision |
|--------|-----|-------|----------|
| **NAICS match** | Our primary or secondary codes | Outside our registration | **MANDATORY GO** |
| **ITAR/EAR risk** | Manageable with current registrations | New reg required or too risky | **MANDATORY GO** |
| **Size fit** | $50K-$10M range | <$50K or >$50M | **MANDATORY GO** |
| **Qualification score** | ≥3.5 (technical, competitive, strategic) | <3.5 | **MANDATORY GO** |
| **Timeline** | ≥10 business days to proposal | <10 days (crisis bid) | **CONDITIONAL** |
| **Set-aside fit** | We qualify or fully open | Set-aside we don't qualify for | **CONDITIONAL** |
| **Capacity** | Available resources exist | Fully committed on other work | **CONDITIONAL** |

**Gate Decision:**
- **PURSUE (Full):** Score ≥3.5 + all mandatory factors = proceed to capture planning
- **PURSUE (Limited):** Score 3.0-3.5 + conditional factors manageable = proceed with reduced scope
- **WATCH:** Score 2.5-3.0 + competitors likely strong = monitor but don't invest yet
- **NO-BID:** Score <2.5 or mandatory factors fail = document reason, move on

**Output:**
- Gate 1 decision logged in database
- Capture lead assigned (if PURSUE)
- Opportunity moves to "Qualified" pipeline stage

---

### Gate 2: Capture Plan Review
**Owner:** Zakat + Technical Lead (Inhert) + Orchestrator (Aumaan)
**Timing:** 4-6 weeks before RFP release (estimated)
**Duration:** 2-4 hours (full team)

**Input:**
- Drafted capture plan (see template below)
- Competitive analysis (black hat assessment)
- Team/teaming agreements confirmation
- Resource availability confirmation

**Gate Evaluation Criteria:**

| Area | Go | Concern | No-Go |
|------|-----|---------|-------|
| **Technical strategy** | Clear path, core competencies | New capability, high risk | Can't execute credibly |
| **Competitive position** | Incumbent advantage or clear differentiator | Tied with competitors | Competitors stronger |
| **Team capability** | All key roles staffed, proven performers | One or two gaps | Missing critical skills |
| **Resource availability** | Capacity confirmed, no conflicts | Tight but possible | Over-committed |
| **Win strategy** | 2-3 clear discriminators | 1 weak discriminator | No clear discriminators |
| **Compliance posture** | All required certs/clearances in scope | 1-2 minor gaps | Major compliance gaps |

**Gate Decision:**
- **FULL CAPTURE:** All areas "Go" = allocate full team, formal capture plan
- **LIMITED CAPTURE:** 1-2 concerns but mitigable = proceed with smaller team, risk mitigation plan
- **REPLAN:** Multiple concerns = reconvene in 2 weeks after addressing gaps
- **NO-BID:** Can't resolve concerns = kill pursuit, document learnings

**Output:**
- Capture plan approved or revised
- Budget allocated, team assigned
- Opportunity moves to "Pursuing" stage

---

### Gate 3: Pre-RFP Engagement Review
**Owner:** Zakat + Customer Engagement Lead (Tyrant/Sales)
**Timing:** 2-4 weeks before RFP release
**Duration:** 1 hour

**Purpose:** Validate that pre-RFP engagement is working (shaping requirements, building awareness).

**Gate Evaluation:**
- Are we getting customer feedback?
- Do they know our strengths?
- Any red flags about requirements shifting unfavorably?
- Competitive threats emerging?

**Gate Decision:**
- **MAINTAIN:** Engagement effective, continue current strategy
- **ESCALATE:** Need higher-level engagement or different approach
- **STEP BACK:** Requirements going against us, focus on other opportunities

---

### Gate 4: Proposal Red Team Review
**Owner:** Zakat + PM (Nephtis)
**Timing:** Before final submission
**Duration:** 2-4 hours (Gold review team)

**Purpose:** Last-chance evaluation — does the proposal win the evaluation?

**Gate Evaluation:**
- Section L/M analysis: Do we address all evaluation criteria?
- Red Team: Are we competitive vs. likely competitors?
- Compliance: Will government accept our approach?
- Win themes: Golden thread clear and compelling?

**Gate Decision:**
- **SUBMIT AS-IS:** Proposal is strong, competitive, compliant
- **REVISE & RESUBMIT:** Fix identified issues, re-review
- **WITHDRAW:** Fundamental problems unfixable in time (rare)

---

## Capture Plan Template

**When:** Use this template 4-6 weeks before RFP release (or immediately upon Gate 1 decision).

**Who:** Capture lead drafts; technical lead, operations, QA, sales all contribute.

**How:** 5-10 pages, living document updated through Gate 2 and pre-RFP engagement.

### 1. Opportunity Overview
- **Solicitation:** Title, number, RFP due date, estimated value
- **Customer:** Agency, program office, contracting officer
- **Scope:** What they want to buy (SOW summary)
- **Competition:** Estimated number of bidders, likely competitors, incumbent

### 2. Technical Strategy
- **Our approach:** How will we deliver the SOW? (1-2 pages)
- **Differentiation:** Why our approach is better than competitors
- **Risk mitigation:** What could go wrong? How do we mitigate?
- **Key personnel:** Who will lead design, manufacturing, quality?
- **Schedule feasibility:** Delivery timeline realistic? Contingencies?

### 3. Competitive Analysis (Black Hat)
Build a scorecard comparing yourself vs. likely competitors on key evaluation factors:

| Factor | Us | Competitor A | Competitor B | Assessment |
|--------|-----|---------------|---------------|------------|
| **Technical capability** | 9/10 | 8/10 | 7/10 | Win |
| **Past performance** | 8/10 | 9/10 | 6/10 | Tie/Loss |
| **Price competitiveness** | 8/10 | 7/10 | 9/10 | Loss |
| **Schedule** | 9/10 | 8/10 | 8/10 | Win |
| **ITAR compliance** | 9/10 | 8/10 | 8/10 | Slight win |
| **Quality system** | 9/10 | 9/10 | 7/10 | Tie |

**Analysis:** Where do we win? Where are we vulnerable? What's our strategy to win overall?

### 4. Win Strategy
**Discriminators** (what makes us win):
1. [Discriminator 1] — Why we're better (proof point)
2. [Discriminator 2] — Why they can't ignore us
3. [Discriminator 3] — Our unique advantage

**Ghost strategy:** Evaluation factor that matters but competitor doesn't understand → we explain it
**Highlight strategy:** Our strength → we emphasize it
**Counter strategy:** Competitor advantage → we neutralize or flip it

**Example:**
- **Discriminator 1:** Only bidder with AS9100D + NADCAP heat treat → proven quality
- **Highlight:** Incumbent on similar KC-46 work → direct experience
- **Counter:** If competitor emphasizes price, we counter with total cost of ownership (quality → fewer escapes)

### 5. Team & Teaming
- **Prime:** Us (key personnel, org chart)
- **Subcontractors:** Who, what role, why chosen, agreements signed?
- **Resource commitment:** How many staff on this pursuit? When?
- **Risks:** Any key person dependencies? What if they leave?

### 6. Capture Budget
- **Proposal effort:** [X] hours, [Y] people, [Z] weeks
- **Bid cost:** Labor, travel, materials to prepare proposal
- **Expected win:** [Value]
- **ROI:** If we win, what's the payback? (Bid cost ÷ Expected value)

### 7. Key Milestones
- RFI release / Pre-solicitation date
- Industry day(s)
- Draft RFP review period
- Final RFP release
- Proposal due
- Evaluation timeline
- Expected award date

### 8. Risks & Mitigations

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|-----------|
| Customer delays RFP | Medium | Schedule compresses | Monitor forecasts, pre-position draft proposal |
| Requirements unfavorable | Medium | Must change approach | Engage early, provide feedback on draft RFP |
| Incumbent re-competes | High | Price pressure | Differentiate on quality/schedule, not just price |
| Key staff unavailable | Low | Team capability gap | Cross-train backup, document approach |

---

## Black Hat Analysis (Competitive Scoring)

The black hat is your honest assessment of how YOU stack up vs. competitors on evaluation factors. It drives win strategy.

**Process:**
1. List likely competitors (research via FPDS, past awards)
2. Score yourself + each competitor (1-10) on key factors
3. Identify win/loss factors
4. Develop strategy for each loss factor (ghost, highlight, counter)

**Example: KC-46 Landing Gear RFQ**

| Factor | Weight | Us | Incumbent | Newcomer | Win Path |
|--------|--------|-----|-----------|----------|----------|
| AS9100 cert | 10% | 10 | 10 | 5 | Tie → emphasize scope |
| Heat treat capability | 20% | 9 | 10 | 6 | **LOSS** → Counter: our process is faster, lower scrap |
| Schedule | 15% | 8 | 7 | 7 | **WIN** → Highlight: dedicated production line |
| Price | 25% | 8 | 9 | 10 | **LOSS** → Counter: quality = fewer escapes = lower TCO |
| Past performance | 20% | 7 | 10 | 3 | **LOSS** → Counter: similar work on KC-135 programs |
| Quality metrics | 10% | 9 | 9 | 5 | **TIE** → Highlight: zero escapes in last 3 years |

**Win Strategy:**
- **Highlight:** Schedule (dedicated line) + Quality record (zero escapes)
- **Ghost:** Total cost of ownership (quality = lower cost, not just lower price)
- **Counter:** Incumbent's heat treat advantage → our faster schedule compensates

---

## Lessons Learned Framework

After every won or lost opportunity, conduct a post-mortem.

### Post-Win Debrief
**Timing:** Within 1 week of award
**Owner:** Capture lead + key proposal authors
**Duration:** 1-2 hours

**Questions:**
1. What discriminators actually won? (Ask customer if possible)
2. What surprised us (favorable)?
3. What could have gone better in the proposal?
4. What should we repeat in the next bid?
5. Update capture plan template with lessons
6. Update win theme library for future use

**Output:** Document added to `agents/{role}/memory/learnings.md`

### Post-Loss Debrief
**Timing:** Request debrief immediately; typically happens 2-4 weeks after award
**Owner:** Capture lead + proposal manager
**Duration:** 1-2 hours (government debriefs usually)

**What to Ask:**
1. How did we score on each section?
2. Why did the winner win? (technical, schedule, price?)
3. Which of our discriminators worked? Which didn't?
4. Where did we lose points?
5. Any compliance issues?
6. How could we have been more competitive?
7. Will they re-compete? Timeline?

**How to Ask:**
- File formal debrief request with contracting officer (within 3 days of award)
- Government is required to provide if requested
- Be respectful, ask open-ended questions, listen more than talk
- Document everything

**Output:**
- Debrief notes added to pipeline database
- Competitive analysis updated (now we know actual competitor scores)
- Capture plan template updated with lessons
- Discriminators / win themes revised for next similar opportunity

---

## Cross-References

| Topic | Consult |
|-------|---------|
| Opportunity qualification & scoring | `opportunity-intel` (Zakat) |
| ITAR/EAR screening & compliance gates | `compliance-bd` (Zakat) |
| Technical feasibility assessment | `compliance-design` (Inhert) |
| Manufacturing feasibility assessment | `compliance-manufacturing` (Ardjet) |
| Operational feasibility assessment | `compliance-operations` (Aumaan) |
| Quality/FAI feasibility assessment | `compliance-qa` (Dolores) |
| Contract terms review | `compliance-contracts` (Tyrant) |
| Compliance audit (final gate) | `compliance-audit` (Isis) |
| Proposal writing & structure | `proposal-production` (Inhert/Nephtis) |
| OTA-specific capture strategy | `ota-capture` (Zakat/Inhert) |
| Pricing strategy for competitive position | `cost-strategy` (Tyrant/Isis) |
| Post-award learning & CPARS management | `post-award-bd` (Zakat/Tyrant) |

---

## Reference Materials
- `playbook/reference/aerospace-standards-framework.md`
- `playbook/reference/org-structure-v2.md`
- `.claude/skills/opportunity-intel/SKILL.md`
- `.claude/skills/compliance-bd/SKILL.md`
