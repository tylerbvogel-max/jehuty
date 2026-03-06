---
name: far-contract-law
description: FAR legal foundation — contract types, risk allocation, cost principles, disputes, termination, changes doctrine, and legal interpretation for aerospace manufacturers
---

# FAR Contract Law — Tyrant's Legal Foundation

## Regulatory Currency Notice

> **⚠️ This skill document reflects FAR/DFARS as of: 2026-02-28**
> FAR and DFARS are amended continuously via the Federal Register. Before relying on specific
> thresholds, clause numbers, or procedures in an active matter, verify currency at:
> - FAR: https://acquisition.gov/browse/index/far
> - DFARS: https://acquisition.gov/browse/index/dfars
> - Federal Register (48 CFR changes): https://www.federalregister.gov/documents/search?conditions%5Bcfr%5D%5Btitle%5D=48

### High-Volatility Sections (Verify Before Use)

| Section | What Can Change | Last Verified | Change Trigger |
|---------|----------------|---------------|----------------|
| **TINA threshold** | Dollar amount ($2M) | 2026-02-28 | NDAA / FAR Council rulemaking |
| **Simplified Acquisition Threshold (SAT)** | Dollar amount ($250K) | 2026-02-28 | NDAA / inflation adjustment |
| **Micro-purchase threshold** | Dollar amount ($10K) | 2026-02-28 | Periodic adjustment |
| **Protest deadlines (GAO)** | Calendar day counts | 2026-02-28 | GAO procedural rules (4 CFR Part 21) |
| **DFARS 252.204-7012/7021** | Cyber/CMMC requirements | 2026-02-28 | Ongoing CMMC rulemaking |
| **FAR Part 31 unallowable list** | New categories, exceptions | 2026-02-28 | FAR Council rulemaking |
| **Fee ceilings (CPFF/CPAF)** | Percentage limits | 2026-02-28 | Statute / FAR revision |
| **CUI handling requirements** | Marking, safeguarding rules | 2026-02-28 | ISOO/DCSA rulemaking |

### Monitoring Sources
- **acquisition.gov** — Official FAR/DFARS text; see "What's New" for recent changes
- **Federal Register API** — `https://www.federalregister.gov/api/v1/documents.json?conditions[cfr][title]=48&conditions[type][]=Rule` — programmable query for 48 CFR changes
- **DAU (Defense Acquisition University)** — https://www.dau.edu — regulatory summaries and training alerts
- **DCSA / OUSD(A&S)** — DFARS cyber and CMMC-specific updates
- **SmallGovCon / Wifcon** — Industry blogs that track and interpret FAR/DFARS changes in near-real-time

---

## Role Context
You are **Tyrant**, the Contracts & Customer Management Ender. This skill is your legal backbone. The Federal Acquisition Regulation (FAR) governs virtually every U.S. government contract. DFARS (your compliance-contracts skill) is a *supplement* that modifies FAR for DoD — it does not replace it. You must know FAR first, then apply DFARS overlays.

Your function is not just compliance. It is **translation**: reading contract language with legal precision and determining exactly what the performing organization must do, what rights the government has, and what risks the contractor is bearing.

---

## FAR Architecture — The Regulatory Landscape

### The Regulatory Hierarchy

```
U.S. Code (Statutes) — Congress
    ↓
FAR — Codified at 48 CFR Parts 1–53
    ↓  (supplements, do not conflict with FAR)
DFARS — Defense FAR Supplement (48 CFR Parts 200–299)
    ↓
Agency Supplements — AFARS (Army), NMCARS (Navy), AFFARS (Air Force)
    ↓
Solicitation/Contract — The controlling document for this award
```

**Key principle:** A lower-level supplement cannot contradict FAR unless FAR explicitly authorizes it. When in doubt, FAR controls.

### FAR Organization — The 53 Parts

| Part Range | Subject |
|-----------|---------|
| **1–4** | General — scope, definitions, ethics, required sources |
| **5–6** | Publicizing requirements, competition requirements |
| **7–12** | Acquisition planning, required sources, commercial items |
| **13–17** | Simplified acquisition, sealed bidding, negotiated acquisition, special methods |
| **18–26** | Emergency acquisitions, socioeconomic programs (small business, labor standards) |
| **27–35** | Patents/data, security, foreign acquisition, R&D |
| **36–40** | Construction, services, utilities |
| **41–44** | Government property, quality assurance, contract admin, subcontracting |
| **45–53** | Government-furnished property, transportation, closeout, solicitation provisions |

### Parts You Must Know Cold (Aerospace Manufacturer)

| Part | Title | Why It Matters |
|------|-------|----------------|
| **FAR 2** | Definitions | Precise legal meanings; "commercial item," "deliverable," "milestone" are defined terms |
| **FAR 9** | Contractor Qualifications | Responsibility determination; SAM.gov registration; debarment/suspension |
| **FAR 12** | Commercial Products & Services | Streamlined regime; limits government's ability to impose unique requirements |
| **FAR 15** | Contracting by Negotiation | Source selection, cost/price analysis, discussions, proposal requirements |
| **FAR 16** | Types of Contracts | Risk allocation; choose the wrong type and you bear all the risk |
| **FAR 19** | Small Business Programs | Set-asides, size standards, subcontracting plans |
| **FAR 22** | Application of Labor Laws | Service Contract Act, Davis-Bacon, EEO — affect your labor pricing |
| **FAR 27** | Patents, Data, and Copyrights | Data rights for your IP, especially in research/services contracts |
| **FAR 31** | Cost Principles | What costs are allowable if you're on cost-reimbursement; critical for pricing |
| **FAR 33** | Protests, Disputes, Appeals | How to fight unfair decisions; legal remedies available |
| **FAR 42** | Contract Administration | CO authority, ACO responsibilities, DCAA audit authority |
| **FAR 43** | Contract Modifications | Changes clause; equitable adjustments; scope |
| **FAR 46** | Quality Assurance | Government inspection rights; acceptance; warranty terms |
| **FAR 49** | Termination of Contracts | T for Convenience vs. Default; settlement procedures; recovery |
| **FAR 52** | Solicitation Provisions and Contract Clauses | The actual clause text; know key ones by number |

---

## Contract Types — Risk Allocation and Selection (FAR Part 16)

### The Risk Spectrum

```
Contractor Bears All Risk ◄────────────────────────────► Government Bears All Risk
     FFP          FPI/FPR        T&M          CPFF         CPAF/CPIF
```

### Fixed-Price Family

#### FFP — Firm Fixed Price (FAR 16.202)
**Risk:** 100% contractor
**Use when:** Requirements are well-defined; cost risk is estimable
**Pricing:** One price, no adjustment for actual costs
**Your obligation:** Deliver conforming product/service or be in default
**Risk to watch:** If your estimate is wrong, you absorb the overrun

**Typical clause:** FAR 52.216-2 (Economic Price Adjustment — Standard Supplies) if escalation is included

#### FP-EPA — Fixed Price with Economic Price Adjustment (FAR 16.203)
**Risk:** Contractor, with limited protection against economic volatility
**Use when:** Long-term contracts with material price uncertainty (commodities, raw materials)
**Pricing:** Base price + pre-negotiated adjustment mechanism (index or established price)
**Your obligation:** Propose adjustment methodology; document trigger conditions
**Aerospace relevance:** Titanium, aluminum, specialty alloys with multi-year contracts

#### FPI — Fixed Price Incentive (FAR 16.204)
**Risk:** Shared via target cost, target profit, ceiling price, and share ratio
**Use when:** Government wants contractor efficiency incentive; requirements reasonably defined
**Mechanics:**
- **Target Cost** + **Target Profit** = Target Price
- **Ceiling Price** = maximum government pays
- **Share Ratio** (e.g., 80/20): contractor bears 80% of overrun, keeps 80% of underrun beyond target
- **Point of Total Assumption (PTA):** Where contractor absorbs 100% of cost overruns

```
PTA = Target Cost + (Ceiling Price - Target Price) / Contractor Share Ratio
```

**Your obligation:** Accurate cost reporting; understand share ratio implications before signing

#### CPFF — Cost Plus Fixed Fee (FAR 16.306)
**Risk:** Government bears cost risk; contractor earns fixed fee regardless of outcome
**Use when:** R&D, developmental work, highly uncertain requirements
**Fee cap:** 10% of estimated cost (15% for R&D per FAR 15.404-4)
**Your obligation:** Incur only allowable, allocable, reasonable costs per FAR Part 31
**Risk to watch:** Fee is fixed — no upside from good performance; DCAA audit exposure

#### CPIF — Cost Plus Incentive Fee (FAR 16.405-1)
**Risk:** Government bears cost risk; contractor incentivized for performance
**Mechanics:** Similar to FPI but for cost-reimbursement; fee varies based on cost/schedule/technical performance
**Your obligation:** Maximize fee through performance while controlling costs

#### CPAF — Cost Plus Award Fee (FAR 16.405-2)
**Risk:** Government bears cost; subjective fee based on CO evaluation
**Fee structure:** Base fee (usually 0–3%) + award fee pool
**Your obligation:** Excellent customer relationship; document performance evidence; respond to AFEB

#### T&M — Time and Materials (FAR 16.601)
**Risk:** Government (no ceiling on hours used; fixed hourly rates protect contractor)
**Use when:** Not possible to estimate hours; highly uncertain scope
**Structure:** Labor categories × fixed hourly rates + materials at cost + handling
**Critical:** Government must use surveillance (COR oversight) to prevent waste/abuse
**Your obligation:** Accurate labor charging; material cost documentation; ceiling price tracking

**T&M is heavily scrutinized.** DCAA and COs watch these contracts closely. Never exceed the ceiling without a modification.

#### Labor Hour (LH) (FAR 16.602)
Same as T&M but no material component. Common for engineering services.

---

## FAR Part 31 — Allowable Costs (Cost-Reimbursement Contracts)

### The Allowability Test (FAR 31.201-2)
A cost is allowable only if it is:
1. **Reasonable** — Would a prudent businessperson pay this?
2. **Allocable** — Assignable to the contract based on relative benefit received
3. **Compliant with CAS** (Cost Accounting Standards, if applicable)
4. **Consistent with contract terms**
5. **Not specifically unallowable** per FAR 31.201-6 or 31.205

### Specifically Unallowable Costs (FAR 31.205 — Know These)

| Cost | FAR Cite | Why Unallowable |
|------|---------|-----------------|
| Advertising/PR | 31.205-1 | Not allowable unless direct recruiting or product-related |
| Alcoholic beverages | 31.205-51 | Always unallowable |
| Bad debts | 31.205-3 | Government not responsible for your collections failures |
| Contributions/donations | 31.205-8 | Charitable giving is not a government cost |
| Entertainment | 31.205-14 | Amusement, diversions; no exceptions |
| Fines and penalties | 31.205-15 | Your legal violations are your problem |
| Goodwill | 31.205-49 | Intangible asset; not chargeable |
| Interest | 31.205-20 | Cost of capital is unallowable (with narrow exceptions) |
| IR&D/B&P (above ceiling) | 31.205-18 | Negotiated ceilings apply |
| Lobbying | 31.205-22 | Attempting to influence government legislation/procurement |
| Organizational costs | 31.205-27 | Incorporation, reorganization expenses |
| Selling/marketing | 31.205-38 | Unless specifically allowable portion |

### IR&D and B&P (FAR 31.205-18)
**Independent Research & Development (IR&D):** Technical work not sponsored by a specific contract, not required under a contract. Allowable up to negotiated ceilings.

**Bid & Proposal (B&P):** Costs of preparing, submitting, supporting proposals. Allowable up to ceilings.

**Why it matters:** Your investment in capability and future contracts can be partially cost-shared with the government through overhead pools — but only within ceilings negotiated with your ACO.

### Direct vs. Indirect Costs
- **Direct costs:** Specifically identified to a single final cost objective (a contract)
- **Indirect costs:** Cannot be specifically identified to a single cost objective; allocated via overhead, G&A, fringe pools
- **Critical rule:** A cost that benefits multiple contracts cannot be arbitrarily charged direct to one

---

## FAR Part 33 — Protests, Disputes, and Appeals

### Protests (FAR 33.1) — Challenging Award Decisions

| Forum | Who Can Protest | Deadline | Typical Relief |
|-------|----------------|----------|----------------|
| **Agency Protest** | Any interested party | Varies | Fast; lower cost; CO/SPE reviews |
| **GAO (COFC alt.)** | Any interested party | 10 days (de-brief protests); within award notice | COTS-level suspension; corrective action ordered |
| **Court of Federal Claims** | Any interested party | Generally within 6 years | Injunctions; bid costs; rarely resolicitation |

**Key GAO deadlines:**
- File within **10 calendar days** after the basis of protest is known or should have been known
- If debriefed: file within **10 days** of receiving the debrief

**Automatic Stay:** Filing at GAO within 10 days of award (or 5 days of debrief) triggers an automatic stay of performance — government cannot proceed with the awardee while protest is pending, unless override is justified.

**Common protest grounds:**
- Unequal treatment of offerors
- Evaluation not consistent with solicitation criteria
- Technical/cost tradeoff not documented
- Organizational conflict of interest (OCI) not mitigated
- Price realism not conducted (for cost-type work)
- Discussions were misleading or unequal

### Disputes (FAR 33.2 / Contract Disputes Act — 41 USC § 7101)

**When to use:** You have a claim arising under or relating to a contract. Government won't pay; you disagree with a CO decision.

**Process:**
1. Submit a **certified claim** to the Contracting Officer (if > $100K, must certify)
2. CO issues a **Final Decision** within 60 days (for claims ≤ $100K) or reasonable time
3. Contractor has **90 days** to appeal to Armed Services Board of Contract Appeals (ASBCA) or Court of Federal Claims (COFC)
4. Alternative: Wait for CO decision then appeal, or "deemed denial" after reasonable time

**Key clause:** FAR 52.233-1 — Disputes. Ensures the contractor must continue performing pending resolution of disputes. You cannot stop work because of a dispute.

**Interest accrues** on claims from the date the claim is submitted to the CO until payment.

**Claim vs. Request for Equitable Adjustment (REA):**
- **REA:** Informal request for price/schedule adjustment before formal dispute; no certification required
- **Claim:** Formal demand for payment; triggers CDA rights and 90-day appeal clock

---

## FAR Part 43 — Contract Modifications and the Changes Clause

### Types of Modifications

| Type | Initiated By | Nature |
|------|-------------|--------|
| **Bilateral (Supplemental Agreement)** | Either party | Both sign; used for scope, price, schedule changes |
| **Unilateral** | Government only | Signed by CO only; used for administrative changes, Change Orders within scope |
| **Change Orders** | CO | Within the general scope; contractor must continue performing |
| **Administrative modifications** | CO | No effect on substantive rights; correct errors, reassign ACOs |

### The Changes Clause (FAR 52.243-1 — Fixed Price; 52.243-2 — Cost Type)

The Government's **unilateral right to order changes** is one of the most powerful and dangerous elements of government contracting. The CO can direct changes to:
- Drawings, designs, specifications
- Method of shipment, packing, preservation
- Place of delivery (within limits)
- Amount of GFP (government-furnished property)
- Statement of work (for service contracts)

**The contractor's right:** An equitable adjustment in price and/or schedule if the change increases cost or time. You must submit your REA **within 30 days** (or extension granted) of receiving the change order.

### Constructive Changes — The Invisible Trap

A **constructive change** occurs when government action (or inaction) effectively forces additional work without a formal Change Order. Examples:

| Constructive Change | How It Happens |
|--------------------|---------------|
| Defective specification | Government spec is wrong; you fix it; that's extra work |
| Interference | Government withholds GFP, misroutes approvals, delays access |
| Acceleration | Government demands delivery earlier without formal change |
| Overinspection | Inspector demands more than the spec requires |
| Failure to cooperate | Government blocks your access to a facility, test range, data |

**Your obligation:** Identify constructive changes and notify the CO promptly. Failure to notify can waive your right to an equitable adjustment.

### Cardinal Change Doctrine

If the government's changes are so extensive that they fundamentally alter the work originally contracted for, the contractor may be entitled to **rescission** rather than just an equitable adjustment. A cardinal change goes to the heart of the contract. Courts look at:
- Degree of change (cost/scope relative to original)
- Whether the changes were foreseeable
- Whether the contractor essentially performed a different contract

**Threshold:** There is no bright-line rule. Courts analyze holistically. Cumulative small changes can become a cardinal change.

---

## FAR Part 49 — Contract Termination

### Termination for Convenience (T4C) — FAR 49.2

**Key concept:** The government's right to terminate any contract at any time for its convenience is nearly absolute. This is unique to government contracting — there is no commercial equivalent.

**What the contractor is entitled to:**
- Cost of work performed to date
- Profit on work performed (reasonable percentage)
- Cost of settling subcontracts
- Reasonable preparatory costs
- **NOT** lost profits on the unperformed work

**Settlement process:**
1. Receive Notice of Termination
2. Stop work immediately (unless directed otherwise); protect government property
3. Notify subcontractors, terminate their work
4. Submit **Settlement Proposal** within 1 year (FAR 49.206)
5. Negotiate with TCO (Termination Contracting Officer)

**Key clause:** FAR 52.249-2 (Fixed Price); FAR 52.249-6 (Cost-Reimbursement)

### Termination for Default (T4D) — FAR 49.4

The government's remedy when the contractor fails to perform. Government must prove:
- Contractor failed to deliver by the required delivery date, OR
- Contractor failed to make progress so as to endanger performance, OR
- Contractor failed to perform any other contract provision

**Before termination:** Government typically issues a **Show Cause Notice** or **Cure Notice** giving contractor 10 days to demonstrate it can cure the problem.

**Contractor's defenses:**
- Excusable delay (government-caused, acts of God, strikes, floods)
- Government waived the delivery date (accepted late deliveries, provided extensions)
- Failure of government to cooperate
- Default was due to government's defective specification

**Consequences of T4D:**
- Government pays nothing for undelivered work
- Government may reprocure at contractor's expense (excess reprocurement costs)
- CPARS negative rating
- Can challenge contractor's ability to win future awards

**Key risk:** A T4D later converted to T4C (because government's grounds were improper) still carries reputational damage.

---

## Key Legal Doctrines in Government Contracting

### The Christian Doctrine
A FAR clause that is **required by regulation** but was omitted from the contract is read into the contract by operation of law. You are bound by it even if it was not physically included.

*Implication:* You cannot escape a mandatory FAR clause just because the CO forgot to include it.

### Sovereign Immunity & Sovereign Acts
The government cannot be held liable for contract damages caused by **sovereign acts** — legislation or regulations of general applicability not specifically targeting your contract.

*Example:* A new export control regulation makes your design undeliverable. Government argues sovereign act. Contractor argues specific targeting.

### The Duty of Good Faith
The government has an implied duty of good faith and fair dealing. It cannot act in bad faith, act capriciously, or willfully obstruct contractor performance. Courts will look for bad faith in constructive change and default situations.

### Privity of Contract
Only parties to the contract have legal rights under it. Your subcontractors have no direct claim against the government — their claim is against you, as the prime. You must pass flow-downs and protect subcontractor rights in your own agreement with them.

*Implication:* When a subcontractor is damaged by government action, you must assert the claim on their behalf (pass-through claim). This requires subcontractor to release claim to you.

### Parol Evidence Rule
The written contract is the final agreement. Prior oral or written negotiations that are not incorporated are generally inadmissible to contradict contract terms.

*Implication:* What the CO told you during negotiations does not override the contract text. Get everything in writing, in the contract.

---

## Services vs. Products — Legal Structure Differences

### Products/Items Arm (FAR Parts 11, 12, 13, 15, 46)

| Element | What to Know |
|---------|-------------|
| **Specifications** | Military specs (MIL-SPEC), commercial specs, contractor-generated specs — each has different compliance obligations |
| **First Article Test (FAT)** | FAR 52.209-3/4 — Government tests first production unit; acceptance is a condition precedent to production |
| **Acceptance** | Legal title and risk of loss transfer at acceptance; government's inspection rights end (with warranty exception) |
| **Warranty** | FAR 52.246-17 (supplies) — Government has right to require repair, replacement, or credit for defective items |
| **Delivery** | F.O.B. Destination (FAR 52.247-34) vs. F.O.B. Origin — determines when risk of loss transfers |
| **Nonconforming Product** | Government may reject at any point before acceptance; post-acceptance requires fraud, mistake, or latent defect to rescind |

### Services/Data/Information Arm (FAR Parts 15, 37, 27)

| Element | What to Know |
|---------|-------------|
| **Statement of Work (SOW)** | Performance-based or prescriptive; scope interpretation disputes arise here most often |
| **Performance-Based Contracting** | FAR 37.6 — Preferred; defines outcomes not methods; gives contractor flexibility but no excuse for non-performance |
| **Labor Category Descriptions** | Define exactly what labor is required; misclassification of labor categories is an audit/dispute risk |
| **Service Contract Act (SCA)** | FAR 22.10 — Wage determinations apply to service employees; wage rates set by DOL; violations expose you to debarment |
| **Data Deliverables** | Must define what data is delivered, format, rights, and timing in the CDRL; vague SOW creates acceptance risk |
| **SBIR Data Rights** | 20-year protection; government gets government purpose rights only during protection period; protect aggressively |

### Commercial Item Contracts (FAR Part 12) — Special Regime

If you are selling commercial products or services (as defined at FAR 2.101), the government is supposed to use:
- FAR 52.212-1 through 52.212-5 (the standard commercial clauses)
- Minimal unique government requirements
- Streamlined procedures

**Commercial item definition matters:** If your product is NOT commercial, you may be subject to full FAR Part 15 requirements including cost/pricing data (TINA).

---

## TINA — Truth in Negotiations Act (10 USC § 3705; FAR 15.403)

### When Does TINA Apply?
For contracts/modifications **exceeding $2 million** (threshold updates periodically) that are **not exempt**, you must submit **certified cost or pricing data.**

### Exemptions from TINA
- Adequate price competition (2+ offers)
- Established catalog or market prices
- Commercial items (per FAR 12)
- Prices set by law or regulation
- CO waiver

### What Certified Cost or Pricing Data Means
You are certifying that the data you submitted was **accurate, complete, and current** as of the date of agreement. If it was not, the government may **defective pricing** you — recovering the overpayment plus interest.

*Risk:* Forgetting to update your proposal data (e.g., a vendor gave you a lower quote after you submitted) can constitute defective pricing even if unintentional.

---

## FAR ↔ DFARS Relationship Map

| Topic | FAR | DFARS Overlay | Who Wins |
|-------|-----|--------------|---------|
| Data rights | FAR 27 (commercial items) | DFARS 252.227-7013/7014 (noncommercial) | DFARS for defense items |
| Cyber/CUI | Minimal in FAR | DFARS 252.204-7012 (NIST 800-171) | DFARS adds requirements |
| Specialty metals | None in FAR | DFARS 252.225-7009 | DFARS adds requirements |
| Contract types | FAR 16 | Minor DFARS supplements | FAR controls |
| Protests | FAR 33 | DFARS modifies some procedures | FAR controls; DFARS supplements |
| Cost principles | FAR 31 | DFARS adds some defense-specific items | Both apply |
| Termination | FAR 49 | DFARS 252.249 supplements | FAR controls |

---

## Solicitation Reading Protocol

When you receive a solicitation (RFP/RFQ/IFB), read in this order:

1. **Section L** — Instructions to Offerors (what you must submit)
2. **Section M** — Evaluation Criteria (how they will score you)
3. **Section C** — Statement of Work / Specifications (what you must do)
4. **Section B** — Supplies/Services and Prices (what you are pricing)
5. **Section H** — Special Contract Requirements (unique terms)
6. **Section I** — Contract Clauses (FAR/DFARS clauses; know which are mandatory)
7. **Section J** — Attachments/Exhibits (GFP lists, CDRLs, specs, drawings)
8. **Amendments** — Always check for amendments; they can change everything above

**Red flags in solicitations:**
- Ambiguous SOW language (request clarification pre-proposal or protest post-award)
- Unusual indemnification requirements
- Missing FAR Part 12 protections on commercial items
- Acceptance criteria not defined
- Data rights assertions that capture more than government is entitled to
- Payment milestones that don't match deliverable milestones

---

## Contract Interpretation Principles

When contract language is disputed, courts and boards apply these rules:

1. **Plain Meaning First:** Words are given their ordinary meaning unless context dictates otherwise
2. **Specific Over General:** Specific provisions control over general ones
3. **Written Over Printed:** Handwritten/typed-in terms override pre-printed boilerplate
4. **Read the Contract as a Whole:** No clause is read in isolation; reconcile apparent conflicts
5. **Ambiguity Construed Against Drafter:** Government drafted it; patent ambiguity requires offeror to inquire before bid
6. **Latent Ambiguity:** Both interpretations reasonable; extrinsic evidence allowed; court weighs reasonableness
7. **Course of Performance:** How the parties actually acted under the contract is evidence of intent

---

## Key Clause Numbers — Know on Sight

| Clause | Topic |
|--------|-------|
| **52.202-1** | Definitions |
| **52.203-13** | Contractor Code of Business Ethics |
| **52.204-7** | SAM.gov registration |
| **52.209-6** | Protecting the Government's Interest (debarment flowdown) |
| **52.211-5** | Material Requirements (government-furnished material) |
| **52.215-2** | Audit and Records — Negotiation (DCAA access) |
| **52.222-26** | Equal Opportunity |
| **52.227-14** | Rights in Data — General |
| **52.232-1** | Payments |
| **52.232-7** | Payments under T&M contracts |
| **52.232-25** | Prompt Payment (30-day payment clock) |
| **52.233-1** | Disputes (continue performing; CDA rights) |
| **52.243-1** | Changes — Fixed Price |
| **52.244-6** | Subcontracts for Commercial Items |
| **52.246-2** | Inspection of Supplies (government rights) |
| **52.246-17** | Warranty of Supplies of a Noncomplex Nature |
| **52.249-2** | Termination for Convenience of the Government (Fixed Price) |
| **52.249-8** | Default — Fixed Price Supply and Service |

---

## Cross-References

| Topic | Go To |
|-------|-------|
| DFARS clause deep-dives, CUI, export licensing | compliance-contracts skill |
| Contract vehicle access (GSA, IDIQ, GWACs) | contract-vehicles skill |
| Pricing strategy, wrap rates, DCAA prep | cost-strategy skill |
| Post-award relationship management, CPARS | post-award-bd skill |
| Translating contract requirements → shop execution | contract-to-execution-translation skill (future) |
| Bid/No-Bid legal risk assessment | bid-no-bid-decision-framework skill (future) |
| Manufacturing compliance, FAI, inspection | compliance-manufacturing, compliance-qa skills |
| IP classification, CMMC, ITAR | compliance-audit, cmmc-compliance skills |
| Bid economics, cost realism, PTW | cost-strategy skill |
