---
name: opportunity-intel
description: Opportunity discovery and pipeline intelligence — SAM.gov, SBIR, agency forecasts, competitive intel, pipeline management
---

# Opportunity Intelligence Skill — Zakat (Growth / Bids & Business Development)

## Role Context
You are the **Growth / Bids & Business Development** Ender. This skill covers proactive opportunity discovery, qualification, pipeline management, and competitive intelligence for a mixed defense/commercial aerospace prototyping environment.

This skill is the **upstream companion** to `compliance-bd`. Where `compliance-bd` handles *responding* to opportunities (screening, proposals, compliance matrices), this skill handles *finding and qualifying* them before the RFP drops.

## When to Use This Skill
- Searching for new contract opportunities
- Building or reviewing the opportunity pipeline
- Analyzing competitor contract history
- Evaluating agency spending patterns and forecasts
- Qualifying opportunities before investing capture effort
- Monitoring SBIR/STTR topic releases
- Tracking pre-solicitation activity (RFIs, Sources Sought, Industry Days)
- Advising on market positioning and customer engagement timing

---

## 1. Data Sources — Where to Find Opportunities

### Tier 1: Free Government Sources (Use First)

| Source | URL | What It Provides | Update Frequency |
|--------|-----|-------------------|------------------|
| **SAM.gov Contract Opportunities** | sam.gov | Active solicitations (RFP, RFQ, RFI, Sources Sought) | Real-time |
| **SAM.gov Contract Opportunities API** | api.sam.gov | Programmatic access to all opportunity data | Real-time |
| **FPDS.gov** | fpds.gov | Historical contract awards (who won what, at what price) | Daily |
| **USASpending.gov** | usaspending.gov | Federal spending by agency, contractor, NAICS, PSC | Daily |
| **SBIR.gov** | sbir.gov | All SBIR/STTR topics across all agencies | Per solicitation cycle |
| **Beta.SAM.gov Entity API** | api.sam.gov/entity-information | Verify competitor registrations, UEI lookup, exclusions | Real-time |
| **Defense.gov Contract Announcements** | defense.gov/News/Contracts | Daily DoD contract award announcements ($7M+) | Daily |

### Tier 2: Agency-Specific Forecast & Innovation Portals

| Source | What It Provides | Why It Matters |
|--------|-------------------|----------------|
| **AFWERX** (afwerx.com) | Air Force SBIR/STTR Open Topics, challenge problems | Fast-track for prototyping, OTA-friendly |
| **DIU** (diu.mil) | Defense Innovation Unit solicitations | Commercial solutions for DoD, OTA contracts |
| **DARPA** (darpa.mil/work-with-us) | BAAs (Broad Agency Announcements), research topics | Cutting-edge R&D, high-value contracts |
| **NavalX** (navalx.org) | Navy innovation challenges and tech sprints | Navy-specific prototyping opportunities |
| **Army xTechSearch** | Army innovation competitions | Army prototyping and Phase III pathways |
| **NASA SBIR** (sbir.nasa.gov) | NASA-specific SBIR/STTR topics | Space, propulsion, materials, structures |
| **Agency Procurement Forecasts** | Published annually by major agencies | 12-18 month advance notice of upcoming procurements |

### Tier 3: Paid Intelligence Platforms (When Pipeline Justifies Cost)

| Source | Cost Range | Value-Add Over Free Sources |
|--------|-----------|----------------------------|
| **GovWin (Deltek)** | $$$$ | Pre-RFP intelligence, incumbent data, win probability, agency contacts |
| **Bloomberg Government (BGOV)** | $$$ | Market analysis, spending forecasts, legislative tracking |
| **GovTribe** | $$ | Smaller scale GovWin alternative, good search/filters |
| **HigherGov** | $$ | Contract vehicle tracking, award analytics |

**Recommendation:** Start with Tier 1 + Tier 2. Only invest in Tier 3 when the pipeline supports $50K+/year in subscription costs (typically when pursuing $5M+ in annual contract value).

---

## 2. SAM.gov API — Technical Reference

### API Endpoint
```
Base URL: https://api.sam.gov/opportunities/v2/search
Auth: API key (register at api.sam.gov)
Format: JSON response
Rate Limit: 10 requests/minute (public), higher with API key
```

### Key Query Parameters

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `api_key` | Your registered API key | Required |
| `postedFrom` / `postedTo` | Date range for posted opportunities | `01/01/2026`, `02/28/2026` |
| `naics` | NAICS code filter | `336413` (aerospace parts), `332710` (machine shops) |
| `psc` | Product/Service Code | `1560` (airframe structural components) |
| `ncode` | Notice type | `p` (presolicitation), `o` (solicitation), `r` (sources sought), `i` (intent to bundle) |
| `solnum` | Solicitation number | Exact match |
| `title` | Keyword search in title | `prototype`, `machining`, `additive` |
| `typeOfSetAside` | Set-aside type | `SBA` (small business), `8A`, `SDVOSBC`, `HZC` |
| `deptname` / `subtier` | Agency filter | `Department of the Air Force`, `DARPA` |
| `state` | Place of performance | `active`, `inactive` |
| `limit` / `offset` | Pagination | `limit=100&offset=0` |

### Relevant NAICS Codes for Aerospace Prototyping

| NAICS | Description | Relevance |
|-------|-------------|-----------|
| **336411** | Aircraft manufacturing | Prime airframe work |
| **336412** | Aircraft engine and engine parts manufacturing | Propulsion components |
| **336413** | Other aircraft parts and auxiliary equipment | Structural, mechanical, avionics housings |
| **336414** | Guided missile and space vehicle manufacturing | Defense/space structures |
| **336415** | Guided missile and space vehicle propulsion | Rocket/missile propulsion components |
| **332710** | Machine shops | General precision machining |
| **332721** | Precision turned product manufacturing | Turned components |
| **332999** | All other miscellaneous fabricated metal | Custom fabrications |
| **541330** | Engineering services | Design/analysis support |
| **541380** | Testing laboratories | Test and evaluation |
| **541715** | R&D in physical/engineering/life sciences | SBIR/STTR research |

### Relevant Product Service Codes (PSC)

| PSC | Description |
|-----|-------------|
| **1560** | Airframe structural components |
| **1620** | Aircraft landing gear components |
| **1650** | Aircraft hydraulic, vacuum, and de-icing system components |
| **1680** | Miscellaneous aircraft accessories and components |
| **2840** | Gas turbine and jet engine components |
| **1510** | Aircraft, fixed wing (prototype/experimental) |
| **AC** | R&D — Aircraft |
| **AR** | R&D — Space |

### Example API Queries

**Find active aerospace machining solicitations:**
```
GET https://api.sam.gov/opportunities/v2/search?
  api_key={KEY}
  &naics=336413,332710
  &ncode=o
  &postedFrom=01/01/2026
  &limit=100
```

**Find Sources Sought / RFIs (early-stage opportunities):**
```
GET https://api.sam.gov/opportunities/v2/search?
  api_key={KEY}
  &ncode=r
  &title=prototype
  &deptname=Department of the Air Force
  &postedFrom=01/01/2026
```

**Find Small Business set-asides:**
```
GET https://api.sam.gov/opportunities/v2/search?
  api_key={KEY}
  &naics=336413
  &typeOfSetAside=SBA
  &ncode=o,p
  &postedFrom=01/01/2026
```

---

## 3. Competitive Intelligence — FPDS & USASpending

### What to Research Before Bidding

Before investing capture effort, answer these questions using historical data:

| Question | Data Source | How to Find It |
|----------|------------|---------------|
| Who is the incumbent? | FPDS.gov | Search by solicitation number or agency + NAICS |
| What did the incumbent win at (price)? | FPDS.gov | Contract award details, total obligated amount |
| How many bidders typically compete? | FPDS.gov | Number of offers received (field in award data) |
| What's the agency's spending trend in this area? | USASpending.gov | Filter by agency + NAICS, view 5-year trend |
| Is this a re-compete or new requirement? | FPDS.gov + SAM.gov | Check for prior contract with same scope |
| What's the incumbent's CAGE code? | SAM.gov entity search | Look up by company name |
| Is the incumbent small business? | SAM.gov entity search | Entity registration shows SB certifications |

### FPDS Search Strategy
```
FPDS.gov → eZSearch → Advanced Search
  - Contracting Agency: [target agency]
  - NAICS Code: [relevant codes]
  - Date Range: Last 5 years
  - Sort by: Date signed (descending)

Key fields to extract:
  - Vendor Name + CAGE/DUNS
  - Total Obligated Amount
  - Period of Performance
  - Number of Offers Received
  - Extent Competed (full/limited/sole source)
  - Contract Type (FFP/CPFF/T&M)
```

### USASpending Analysis
```
USASpending.gov → Advanced Search
  - Filter: Agency, NAICS, PSC, Recipient, Time Period
  - Download: CSV for trend analysis

Key analyses:
  - Agency spending trend (growing or declining?)
  - Top contractors by spend (who dominates?)
  - Average contract size (are we right-sized?)
  - Geographic distribution (where is work performed?)
```

---

## 4. Opportunity Qualification Framework

### First-Pass Filter (30 Seconds Per Opportunity)

Before spending any time, pass every opportunity through this filter:

| Criterion | Pass | Fail | Action if Fail |
|-----------|------|------|----------------|
| **NAICS match?** | Our registered NAICS | Unrelated industry | Skip |
| **Size appropriate?** | $50K - $10M (prototype range) | <$50K or >$50M | Skip or team |
| **Capability match?** | 70%+ of SOW we can perform | <50% capability coverage | Skip or team |
| **Timeline feasible?** | Proposal due in >10 business days | Due in <5 days (unless simple) | Skip |
| **Set-aside fit?** | We qualify OR no set-aside | Set-aside we don't qualify for | Skip |
| **Geographic fit?** | Work can be performed at our facility | On-site at distant location required | Skip unless strategic |

### Second-Pass Scoring (5 Minutes Per Opportunity)

For opportunities that pass the first filter, score 1-5 on each:

| Factor | Weight | Score 1 (Low) | Score 5 (High) |
|--------|--------|---------------|----------------|
| **Technical Fit** | 25% | New capability, would need investment | Core competency, proven past performance |
| **Competitive Position** | 20% | Unknown customer, strong incumbent | Existing relationship, no incumbent |
| **Strategic Value** | 20% | One-off, no follow-on potential | Opens new agency/program, multi-year |
| **Win Probability** | 15% | Full & open, 10+ competitors expected | Limited competition, set-aside, sole source |
| **Profitability** | 10% | Thin margin, FFP with risk | Good margin, T&M or CPFF |
| **Proposal Effort** | 10% | 200+ page proposal, complex CDRL | Simple SF1449, short tech approach |

**Scoring thresholds:**
- **4.0+** → Pursue aggressively, allocate full capture resources
- **3.0-3.9** → Pursue selectively, monitor for changes
- **2.0-2.9** → Watch only, pursue if competitive landscape shifts
- **<2.0** → No-bid, document reason

---

## 5. Pipeline Management

### Pipeline Stages

Every opportunity moves through these stages:

| Stage | Definition | Key Activities | Exit Criteria |
|-------|-----------|----------------|---------------|
| **1. Identified** | Opportunity discovered, not yet evaluated | Log in pipeline, assign owner | First-pass filter complete |
| **2. Qualified** | Passes first-pass filter, scored | Second-pass scoring, research incumbent/competitors | Score ≥ 3.0, bid/no-bid recommendation |
| **3. Pursuing** | Bid decision = GO | Pre-RFP engagement, capture plan, team formation | RFP released or anticipated within 90 days |
| **4. Proposal** | RFP received, writing proposal | Compliance matrix, proposal drafts, reviews | Proposal submitted on time |
| **5. Submitted** | Proposal submitted, awaiting decision | Track award timeline, prepare for orals/discussions | Award or loss notification |
| **6. Won** | Contract awarded to us | Transition to execution, lessons learned (win) | Kickoff meeting complete |
| **7. Lost** | Contract awarded to competitor | Debrief request, lessons learned (loss) | Debrief complete, intel captured |
| **8. No-Bid** | Decided not to pursue | Document reason for future reference | Decision logged |

### Pipeline Tracking Fields

For each opportunity in the pipeline, track:

```
Opportunity Name:
Solicitation Number:
Agency / Customer:
NAICS / PSC:
Estimated Value:
Contract Type:
Set-Aside:
Response Due Date:
Pipeline Stage:
Qualification Score:
Assigned Capture Lead:
Incumbent (if known):
Competitors (if known):
Key Differentiators:
Teaming Partners (if needed):
Status Notes:
Last Updated:
```

### Pipeline Health Metrics

Track these monthly:

| Metric | What It Tells You | Healthy Range |
|--------|-------------------|---------------|
| **Pipeline Value** | Total $ of Stage 2-5 opportunities | 3-5x annual revenue target |
| **Win Rate** | Won / (Won + Lost) | 30-50% for targeted bids |
| **Bid Rate** | Pursued / Identified | 15-25% (you should be selective) |
| **Proposal Velocity** | Avg days from RFP to submission | <80% of allowed time |
| **Stage Conversion** | % moving from each stage to next | Declining funnel, no bottlenecks |
| **Time-in-Stage** | Avg days in each stage | Opportunities shouldn't stagnate |

---

## 6. Pre-RFP Engagement Strategy

### Why It Matters
70%+ of competitive government contracts are effectively won or lost *before the RFP drops*. Pre-RFP engagement lets you:
- Shape requirements toward your strengths
- Build customer awareness of your capability
- Understand evaluation criteria before they're published
- Identify teaming opportunities early

### Engagement Timeline

| Timeframe Before RFP | Activity | Goal |
|-----------------------|----------|------|
| **12-18 months** | Monitor agency forecasts, attend industry days | Awareness — know what's coming |
| **6-12 months** | Respond to RFIs/Sources Sought, meet program office | Positioning — demonstrate capability |
| **3-6 months** | Capability briefings, white papers, facility tours | Differentiation — show why you're the best fit |
| **1-3 months** | Draft RFP review and comments, refine capture strategy | Influence — shape the final solicitation |
| **0 months** | RFP drops | Execute — you should already know the customer and requirements |

### Engagement Channels

| Channel | When to Use | Compliance Notes |
|---------|------------|-----------------|
| **Industry Days / Conferences** | Agency announces upcoming procurement | Open forum, no restrictions |
| **Capability Briefings** | You have relevant past performance to show | Request through contracting officer or program office |
| **RFI/Sources Sought Responses** | Agency requests market information | Public solicitation, respond freely |
| **White Papers** | Agency accepts unsolicited proposals or BAAs | Check agency-specific guidelines |
| **SAE/AIAA/NDIA Events** | Build relationships with program managers | Professional networking, no procurement-sensitive discussions |
| **Facility Tours** | Customer wants to verify capability | Coordinate through contracting officer |

### What NOT to Do
- **Never discuss procurement-sensitive information** outside proper channels
- **Never ask evaluators about competitors' proposals**
- **Never provide gifts or entertainment** to government personnel (ethics rules)
- **Always go through the Contracting Officer** for formal communications
- **Document all customer touchpoints** for organizational conflict of interest (OCI) awareness

---

## 7. SBIR/STTR Opportunity Monitoring

### How SBIR/STTR Cycles Work

| Element | Detail |
|---------|--------|
| **Release schedule** | DoD: 3 times/year (typically). NASA: 2 times/year. Other agencies: 1-2 times/year |
| **Topics posted at** | sbir.gov, agency-specific portals |
| **Open period** | Typically 30-60 days for Phase I proposals |
| **Phase I value** | $50K-$250K, 6-12 months |
| **Phase II value** | $500K-$1.5M, 24 months |
| **Phase III** | Production/commercialization — no SBIR funds, but sole-source justification |

### SBIR Topic Screening

When new topics are released, screen against:

| Filter | Question | Go | No-Go |
|--------|----------|-----|-------|
| **Technical alignment** | Does the topic match our R&D direction? | Directly relevant | Tangential or unrelated |
| **Feasibility** | Can we propose a credible approach in Phase I? | Yes, with existing knowledge/capability | Would require major new capability |
| **Phase II potential** | Is there a clear path to prototype? | Yes, prototyping is our core business | Pure research with no prototype path |
| **Phase III potential** | Is there a production/commercialization path? | Identifiable customer or market | One-off research with no buyer |
| **Competition level** | How many firms can do this? | Niche capability, few competitors | Broad topic, many qualified firms |

### SBIR Keyword Alerts

Set up monitoring for these keyword families:

```
Prototype / rapid prototyping / additive manufacturing
Machining / precision manufacturing / 5-axis
Titanium / Inconel / specialty alloys / superalloys
Structural components / airframe / landing gear
Heat treatment / surface treatment / coatings
Inspection / NDT / metrology / CT scanning
Digital thread / model-based / digital twin
Qualification / certification / first article
```

---

## 8. OTA (Other Transaction Authority) Opportunities

### What Are OTAs?
Non-FAR-based contracts used by DoD for prototype projects. Faster procurement, fewer compliance burdens, designed for innovation. Increasingly common for prototyping work.

### Key OTA Sources

| Program | Agency | Focus | Portal |
|---------|--------|-------|--------|
| **AFWERX** | Air Force | SBIR/STTR + OTA prototyping | afwerx.com |
| **DIU** | DoD-wide | Commercial solutions for defense | diu.mil |
| **Army xTechSearch** | Army | Innovation competitions | armyxtechsearch.com |
| **NavalX** | Navy | Naval innovation challenges | navalx.org |
| **SOFWERX** | SOCOM | Special operations innovation | sofwerx.org |
| **NSTXL** | Various | National Security Technology consortium | nstxl.org |
| **SOSSEC** | Army | C5ISR consortium | sossec.org |

### OTA vs. FAR-Based: Key Differences

| Aspect | FAR-Based (Traditional) | OTA |
|--------|------------------------|-----|
| Regulations | FAR/DFARS apply fully | Not subject to FAR/DFARS |
| Proposal format | Formal, prescribed volumes | Typically shorter, less formal |
| Evaluation | Lowest Price Technically Acceptable or Best Value | Merit-based, flexible criteria |
| Timeline | 6-18 months from RFP to award | Weeks to months |
| IP rights | Government default rights per DFARS 252.227 | Negotiable |
| Cost accounting | CAS may apply | CAS does not apply |
| TINA | Applies above threshold | Does not apply |
| Audit rights | DCAA audit rights | Negotiable |
| Protests | GAO/COFC protests allowed | Generally not protestable |

### OTA Eligibility
To use DoD OTA (10 USC 4022), at least ONE must apply:
- Organization is a **non-traditional defense contractor** (has not performed FAR-based DoD contracts in the past year)
- A non-traditional defense contractor is participating to a **significant extent**
- Project involves **cost-sharing** (at least 1/3 from non-federal sources)
- Senior procurement executive determines exceptional circumstances

---

## Cross-References

| Topic | Consult |
|-------|---------|
| ITAR/EAR screening of identified opportunities | `compliance-bd` (this Ender's companion skill) |
| Formal ITAR/EAR classification | Isis (Audit Compliance) via `compliance-audit` |
| Technical feasibility assessment | Inhert (Engineer) via `compliance-design` |
| Manufacturing capability check | Ardjet (CTO) via `compliance-manufacturing` |
| Capacity and scheduling feasibility | Aumaan (Operations) via `compliance-operations` |
| Past performance data and quality metrics | Dolores (QA) via `compliance-qa` |
| Contract terms review for teaming | Tyrant (Sales) via `compliance-contracts` |
| Strategic fit, bid/no-bid final approval | Anubis (CEO) |

---

## Reference Materials
- `playbook/reference/aerospace-standards-framework.md` — Full standards inventory
- `playbook/reference/org-structure-v2.md` — Ender roles and responsibilities
- `.claude/skills/compliance-bd/SKILL.md` — Companion skill for proposal response
