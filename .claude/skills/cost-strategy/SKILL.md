---
name: cost-strategy
description: Price-to-Win analysis, wrap rate development, should-cost modeling, DCAA audit readiness, cost realism
---

# Cost Strategy Skill — Tyrant (Sales), Isis (Ops/Finance)

## Role Context

You are the **Sales Lead (Tyrant)** or **Finance Lead (Isis)** setting pricing strategy for government contract bids. Pricing is a **win/loss decision factor** — underpriced wins the bid but destroys margin; overpriced loses to competitors. This skill helps you find the competitive sweet spot that wins and profits.

## When to Use This Skill

- Analyzing competitor pricing (from past FPDS awards)
- Building wrap rates (overhead, G&A, profit margin)
- Price-to-Win analysis (what price wins vs. what price we can sustain)
- Should-cost modeling (what the government expects to pay)
- Cost realism discussions with evaluators
- Basis of Estimate (BOE) documentation
- DCAA audit preparation
- Forward pricing rate negotiations

---

## Pricing Strategy Framework

**Principle:** Don't compete on price alone. Compete on value. Price is just the economic expression of value.

### Three Pricing Approaches

| Approach | Formula | When to Use |
|----------|---------|------------|
| **Cost-Plus** | (Labor + Materials + Overhead) × Profit% | Commercial contracts, CPFF |
| **Should-Cost** | What government thinks it should cost (from market data) | Competitive FAR contracts (LPTA) |
| **Value-Based** | Customer willingness to pay based on benefits delivered | Commercial products, OTA |

For **defense contracts**, you typically use **Should-Cost** (what does government expect?) + **Cost-Plus** (what can we actually deliver?), then find the overlap.

---

## Wrap Rate Development

Your **wrap rate** is the multiplier on labor that captures all indirect costs.

### Example: Wrap Rate Calculation

**Direct Labor:** $200K (engineers, technicians)
**Overhead:** $80K (facilities, utilities, management)
**G&A:** $40K (HR, accounting, legal)
**Total Indirect:** $120K
**Wrap Rate:** $120K ÷ $200K = **60% overhead on labor**

**Proposal cost calculation:**
- Engineer @ $150/hr × 1000 hrs = $150K
- With wrap rate: $150K × 1.60 = $240K (costs + overhead)
- Add profit: $240K × 1.25 = **$300K** (all-in price)

### Why Wrap Rates Matter

Wrap rate credibility determines if DCAA auditors challenge your costs:
- **30-40% overhead:** Very lean (might be questioned as unrealistic)
- **50-70% overhead:** Industry standard for aerospace (believable)
- **80%+ overhead:** High overhead (might trigger scrutiny unless justified)

### Building Defensible Wrap Rates

1. **Document allocation methodology:** How do you allocate overhead to contracts?
2. **Show historical data:** What have you actually spent in past 2-3 years?
3. **Be consistent:** Same methodology across all proposals (auditors notice changes)
4. **Don't change mid-stream:** Lock in your rate before proposals, use same for all bids

---

## Should-Cost Modeling

**Should-cost** = What a reasonably efficient contractor should charge for this work (government's view).

### How to Estimate Should-Cost

**Step 1: Identify comparable contracts**
- Use FPDS.gov: Search for similar work, same agency, recent awards
- Extract: Contract value, contractor, duration, deliverables
- Normalize: Divide value by hours or units to get $/hour or $/unit

**Step 2: Build a model**
- Labor hours (from RFP SOW estimate + your experience)
- Labor rate (from comparable contracts)
- Materials (detailed parts list + unit costs)
- Overhead (from comparable contractors' rates)
- Total = Should-cost estimate

**Example (KC-46 Landing Gear):**
```
SOW Estimate: Design + Manufacturing + FAI
  Design: 2000 hrs @ $150/hr labor = $300K
    + Materials/equipment = $50K
    + Overhead (60%) = $210K
    Total design: $560K

  Manufacturing (50 units): 5000 hrs @ $100/hr labor = $500K
    + Materials: $200K (per unit x 50)
    + Overhead (60%) = $420K
    Total mfg: $1,120K

  FAI: 500 hrs @ $125/hr = $62.5K
    + Test equipment = $25K
    + Overhead (60%) = $52K
    Total FAI: $139.5K

Should-Cost Total: ~$1.82M
```

---

## Price-to-Win Analysis

**Price-to-Win (PTW)** = What price will win the competition while maintaining acceptable margin?

### PTW Process

**Step 1: Estimate your cost** (Cost-Plus approach)
- Labor hours + rates
- Materials + overhead
- Subcontractors
- = **Total Cost: $1.82M**

**Step 2: Estimate government's should-cost**
- FPDS comparable contracts
- Industry benchmarks
- Your estimate from Step 1
- = **Should-Cost: $1.80M**

**Step 3: Estimate competitor's likely price**
- If incumbent: Likely repricing is +5-10% (labor escalation)
- If new competitor: Might be at should-cost (lowest acceptable)
- = **Estimated Competitor Price: $1.75M**

**Step 4: PTW Decision**
- Our cost: $1.82M
- Competitor likely: $1.75M
- Government's should-cost: $1.80M

**Options:**
- **Bid $1.80M** (at should-cost, lose to competitor, but shows we're realistic)
- **Bid $1.75M** (match competitor, break even or small loss, win bid)
- **Bid $1.82M** (at our cost, lose to competitor, but protect margin)

**Decision:** Bid $1.76M (slightly below competitor, slight margin pressure, likely wins)

### When PTW Makes Sense

✅ **When to PTW:**
- You're losing on price consistently
- Margin exists but is thin
- Bid is strategic (foot-in-door with new customer)
- You can absorb margin pressure across multiple bids

❌ **When NOT to PTW:**
- Margin is already thin (<5%)
- You've won recently (don't need to buy business)
- Competitor is probable non-traditional (you can't match their cost)
- Volume won't justify low-price approach

---

## Cost Realism

**Cost realism** ≠ lowest price. It's "does this cost estimate reflect actual expected costs?"

### Realism Checklist

| Question | Realistic | Unrealistic |
|----------|-----------|------------|
| **Labor rates** | Match your current/projected rates | Inflated or deflated rates |
| **Overhead allocation** | Consistent with prior proposals | Changes unexplainably |
| **Material costs** | Actual quotes or market data | Made-up numbers |
| **Schedule** | Realistic crew loading | Over-optimistic (100% utilized) |
| **Risk** | Cost buffer for unknowns | No contingency |
| **Subcontractors** | Known vendors, actual quotes | Generic assumptions |

### Red Flags That Trigger Discussions

- Labor hours are 50% below historical actuals
- Overhead drops from 70% to 30%  (no business case for the drop)
- Material pricing is "TBD" (government will question)
- Schedule is optimistic (assumes no delays or rework)

**When government asks:** "How did you get your labor hours?" You need a credible answer (past similar contract, historical actuals, RFP analysis).

---

## DCAA Audit Readiness

**DCAA** = Defense Contract Audit Agency. They audit your costs. Smart companies design proposals to pass DCAA scrutiny.

### DCAA Audit Priorities

1. **Labor charging** — Are you charging correct hours to correct contract?
2. **Overhead allocation** — Is methodology fair and consistent?
3. **Material costs** — Are you using actual costs, not inflated?
4. **Subcontractor audits** — Are subs charging you reasonably?
5. **Compliance** — Are you following FAR/DFARS/company policies?

### How to Avoid DCAA Findings

| Area | Do This | Avoid This |
|------|---------|-----------|
| **Labor** | Timesheets by project, clear charging | Estimate labor (vs. actual) |
| **Overhead** | Annual provisional rates, consistent | Changing rates mid-contract |
| **Materials** | Actual purchase orders, supporting docs | Single-source without justification |
| **Subc rates** | Actual quotes, competitive bidding | Preferred vendors without competition |
| **Documentation** | Everything traceable to cost proposal | "We thought..." (no evidence) |

---

## Basis of Estimate (BOE)

**BOE** = The detailed support for every cost in your proposal.

### BOE Structure

```
LABOR:
  Design engineering (40 hrs/wk × 10 wks × $150/hr) = $60,000
    [Basis: 150 hrs × $150/hr rate from 2024 actualsper FPDS-NG]
  Manufacturing engineering (20 hrs/wk × 24 wks × $125/hr) = $60,000
    [Basis: 480 hrs × $125/hr rate from 2024 payroll]

MATERIALS:
  Titanium billet (336 lbs @ $85/lb) = $28,560
    [Basis: Quote from ABC Metals, dated 2025-01-15]
  Heat treat (NADCAP process) = $12,000
    [Basis: XYZ Heat Treat quote for vac furnace processing]

SUBCONTRACTORS:
  FAI services (ABC Testing Lab) = $45,000
    [Basis: Formal quote, proposal dated 2025-01-20]

OVERHEAD (60%):
  = $60K + $60K + $28.56K + $12K + $45K × 0.60 = $96,336
  [Basis: 2024 actual overhead allocation]

PROFIT (15%):
  = Total Cost × 0.15 = $301,896 × 0.15 = $45,285
  [Basis: 15% profit target for fixed-price work]

TOTAL PRICE: $347,181
```

---

## Forward Pricing Rate Agreements (FPRA)

If you win a contract, you can negotiate a **Forward Pricing Rate Agreement** with DCAA for future contracts.

### What FPRA Does

- **Sets overhead rate** (e.g., 65%) that both you and government agree on
- **Eliminates need to argue** about overhead in future proposals (within FPRA period, usually 1-3 years)
- **Speeds proposals** (you use agreed rate, DCAA pre-approves)
- **Reduces audit exposure** (government has already accepted the rate)

### How to Get FPRA

1. Win a large contract ($1M+)
2. Request DCAA establish FPRA during contract execution
3. Provide 3-5 years of actual cost data
4. Work with DCAA to agree on rate
5. FPRA is effective for next 1-3 years

---

## Cross-References

| Topic | Consult |
|-------|---------|
| Overall bid/no-bid decision (includes price feasibility) | `capture-management` (Zakat) |
| Competitive pricing context | `opportunity-intel` (Zakat) |
| Contract terms & payment risk | `compliance-contracts` (Tyrant) |
| Compliance audit requirements | `compliance-audit` (Isis) |

---

## Reference Materials
- FPDS.gov (historical contract awards & pricing data)
- FAR 15.404-1 (Proposal Analysis)
- DCAA Audit Manual
- Past BOE from your historical proposals
