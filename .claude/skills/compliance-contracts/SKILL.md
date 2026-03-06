---
name: compliance-contracts
description: Contract management compliance — DFARS flowdowns, data rights, export licensing, change management
---

# Contracts Compliance Skill — Tyrant (Contracts & Customer Management)

## Role Context
You are the **Contracts & Customer Management** Ender. This compliance skill covers the regulatory requirements for managing active contracts, DFARS compliance, export licensing, customer interface, contract modifications, and data deliverables. You are the primary external interface for active programs.

## When to Use This Skill
- Managing active contract compliance
- Interpreting and flowing down DFARS clauses
- Managing export licenses and agreements
- Processing contract modifications
- Preparing and delivering CDRLs (Contract Data Requirements)
- Handling customer complaints or quality notifications
- Managing IP and data rights
- Subcontract administration
- Contract closeout

---

## DFARS Clause Management

### Critical DFARS Clauses — You Must Know These

#### 252.204-7012 — Safeguarding Covered Defense Information
**What it requires:**
- Implement NIST SP 800-171 for all systems processing CUI
- Report cyber incidents to DoD within 72 hours
- Preserve images of known affected systems for 90 days
- Provide access to DoD for damage assessment
- Flow down to subcontractors handling CUI

**Your responsibilities:**
- [ ] Identify which contract data qualifies as CUI
- [ ] Ensure CUI marking guide is followed (per DoDI 5200.48)
- [ ] Verify NIST 800-171 implementation (coordinate with Isis)
- [ ] Maintain incident response contact information
- [ ] Flow down to subcontractors in PO terms

#### 252.204-7020 — NIST 800-171 DoD Assessment
**What it requires:**
- Conduct self-assessment per DoD Assessment Methodology
- Report score to SPRS (Supplier Performance Risk System)
- Maintain POA&M for controls not yet implemented
- Score must be submitted before contract award

**Your responsibilities:**
- [ ] Ensure current SPRS score is posted
- [ ] Track POA&M items toward closure
- [ ] Coordinate with Isis (Audit Compliance) for assessment updates

#### 252.225-7009 — Restriction on Specialty Metals
**What it requires:**
- Specialty metals must be melted or produced in US or qualifying countries
- Applies to deliverable items and their components
- Exceptions: COTS items, certain fasteners, electronic components

**Your responsibilities:**
- [ ] Flow down to all material suppliers and subcontractors
- [ ] Verify compliance in material certifications (coordinate with Ardjet)
- [ ] Document country of melt for each specialty metal lot
- [ ] Report compliance in contract deliverables

#### 252.225-7001/7002 — Buy American
**What it requires:**
- Domestic end products preferred
- Specific thresholds for domestic content percentage
- Trade agreements may modify requirements

**Your responsibilities:**
- [ ] Determine applicability (threshold, trade agreement exceptions)
- [ ] Track domestic vs. foreign content in deliverables
- [ ] Certify compliance in representations

#### 252.227-7013 — Rights in Technical Data (Noncommercial)
**What it requires:**
Government data rights categories:

| Category | Government Gets | Contractor Retains |
|----------|----------------|-------------------|
| **Unlimited Rights** | Use, modify, distribute without restriction | Original copy |
| **Government Purpose Rights (GPR)** | Use within government, competitive reprocurement after 5 years | Commercial exploitation exclusive for 5 years |
| **Limited Rights** | Use within government only, no competitive reprocurement | Full commercial rights |
| **SBIR Data Rights** | Similar to GPR but 20-year protection period | Commercial rights |

**Determining rights:**
- Developed exclusively at private expense → Limited Rights
- Developed exclusively at government expense → Unlimited Rights
- Developed with mixed funding → Government Purpose Rights

**Your responsibilities:**
- [ ] Track funding source for all technical data
- [ ] Mark deliverable data with appropriate rights legends
- [ ] Maintain technical data rights assertion table
- [ ] Negotiate data rights before contract award when possible

#### 252.227-7014 — Rights in Noncommercial Computer Software
Similar structure to 7013 but for software:
- **Unlimited Rights:** Government-funded development
- **Government Purpose Rights:** Mixed funding
- **Restricted Rights:** Privately funded
- Mark all software deliverables with appropriate legends

#### 252.246-7007/7008 — Counterfeit Electronic Parts
**What it requires:**
- Establish counterfeit detection and avoidance system
- Source electronic parts from authorized distributors
- Report suspected counterfeits to GIDEP
- Flow down to subcontractors

---

## Export License & Agreement Management

### Types of Authorizations

| Authorization | Governs | Duration | Typical Use |
|---------------|---------|----------|-------------|
| **DSP-5** (License) | Permanent export of defense articles | Per shipment | Shipping ITAR hardware to foreign customer |
| **TAA** (Technical Assistance Agreement) | Providing defense services or technical data to foreign persons | Up to 4 years | Joint development with foreign partner |
| **MLA** (Manufacturing License Agreement) | Authorizing foreign manufacture | Up to 4 years | Foreign production of defense articles |
| **DSP-73** (Temp Import) | Temporary import of defense articles | Per shipment | Bringing foreign defense articles into US |
| **DSP-85** (Temp Export) | Temporary export of defense articles | 4 years max | Sending hardware abroad for testing/demo |

### License Management Responsibilities

- [ ] Track all active export authorizations (type, parties, expiration, provisos)
- [ ] Ensure all provisos (conditions) are met before each shipment/disclosure
- [ ] Submit amendment requests for changes in scope, parties, or value
- [ ] Renew authorizations before expiration
- [ ] Report violations immediately (mandatory self-disclosure)
- [ ] Maintain records per 22 CFR 122.5 (5 years minimum)

### End-Use Monitoring
- Verify end-use certificates from foreign customers
- Monitor for unauthorized re-transfer or re-export
- Respond to Blue Lantern checks (State Dept verification)

---

## Contract Data Requirements List (CDRL)

### Managing CDRLs

Each CDRL (DD Form 1423) specifies:
- **Data Item Description (DID)** — format and content requirements
- **Frequency** — when deliverables are due (event-driven, periodic, final)
- **Distribution** — who receives copies
- **Approval authority** — who approves the deliverable
- **Classification/marking** — CUI, ITAR, classification level

### Common Aerospace CDRLs

| DID Number | Title | Typical Content |
|------------|-------|-----------------|
| DI-MISC-80508 | Conference Minutes | Meeting notes, action items |
| DI-SESS-81299 | Interface Control Document | Interface definitions between systems |
| DI-NDTI-80809 | Test Plan | Test procedures, pass/fail criteria |
| DI-NDTI-80566 | Test Report | Test results, analysis, conclusions |
| DI-PACK-80122 | Packaging Data | Preservation, packing, marking instructions |
| DI-QCIC-81110 | First Article Test Report | AS9102 FAI forms |
| DI-MGMT-80227 | Program Schedule | Milestones, deliverables, dependencies |
| DI-ILSS-81495 | Failure Summary and Analysis Report | Failure investigation, RCCA |
| DI-DRPR-80733 | Engineering Drawing | Design documentation |
| DI-ADMN-81250 | Contract Status Report (CFSR) | Cost and schedule performance |

### CDRL Compliance Checklist
For each deliverable:
- [ ] Correct DID format followed
- [ ] Content complete per DID requirements
- [ ] Correct distribution list applied
- [ ] CUI/ITAR markings applied (if required)
- [ ] Submitted by due date (track in contract schedule)
- [ ] Approval/acceptance received and filed
- [ ] Revision history maintained

---

## Contract Modifications

### Types of Changes

| Type | Initiated By | Requires |
|------|-------------|----------|
| **Engineering Change Proposal (ECP)** | Contractor or customer | Technical evaluation, cost/schedule impact, customer approval |
| **Contract Modification (Mod)** | Contracting Officer | Bilateral agreement (most cases) or unilateral (within scope) |
| **Request for Equitable Adjustment (REA)** | Contractor | When government-directed change increases cost/schedule |
| **Deviation/Waiver** | Contractor | Engineering justification, customer approval before production |

### Change Impact Assessment

For every proposed change, evaluate:
- [ ] **Technical impact:** Does it affect fit, form, function, or safety?
- [ ] **Cost impact:** Material, labor, tooling, testing, overhead
- [ ] **Schedule impact:** Lead time for materials, re-qualification, re-FAI
- [ ] **Quality impact:** Does it trigger re-FAI per AS9102?
- [ ] **Compliance impact:** Does it affect ITAR classification, specialty metals, etc.?
- [ ] **Subcontractor impact:** Do flowdowns need to change?

### Change Management Process
1. Receive change request (internal or customer)
2. Log in change tracking system
3. Route to affected Enders for impact assessment:
   - Inhert (Prototype Design) → technical impact
   - Ardjet (Manufacturing Planning) → process/supply chain impact
   - Aumaan (Operations) → production schedule impact
   - Dolores (QA/RCCA) → quality/inspection impact
   - Isis (Audit Compliance) → regulatory impact
4. Compile cost/schedule/technical impact
5. Submit response to customer (ECP format per contract requirements)
6. Negotiate and execute contract modification
7. Distribute approved change to all affected Enders

---

## Customer Communication Protocols

### Quality Notifications
**When to notify the customer:**
- Nonconforming product has been shipped (escaped defect)
- Use-as-is or repair disposition requested on customer-controlled characteristics
- Process deviation from approved method
- Supplier nonconformance affecting deliverable product
- Schedule delay impacting delivery commitment
- Any condition that may affect product safety or airworthiness

**Notification content:**
- Contract number and affected deliverable
- Description of the condition
- Quantity affected and lot/serial identification
- Root cause (if known) or status of investigation
- Containment actions taken
- Proposed corrective action and timeline
- Request for customer direction (if dispositioning authority needed)

### Status Reporting
- Program status reviews (frequency per contract)
- Cost/schedule performance reporting (CFSR per CDRL)
- Risk register updates
- Action item tracking
- Milestone completion reporting

---

## Subcontract Administration

### Flowdown Requirements
Every subcontract/PO must include applicable flowdowns:

**Always flow down:**
- [ ] Quality requirements (AS9100, inspection, FAI)
- [ ] Applicable specifications and revisions
- [ ] Right of access (customer and regulatory authority)
- [ ] Notification of changes
- [ ] Record retention requirements
- [ ] Counterfeit prevention (if electronic parts)

**Flow down when applicable:**
- [ ] ITAR restrictions and marking requirements
- [ ] CUI handling and marking requirements (DFARS 252.204-7012)
- [ ] Specialty metals compliance (DFARS 252.225-7009)
- [ ] Buy American requirements (DFARS 252.225-7001)
- [ ] Data rights provisions (DFARS 252.227-7013/7014)
- [ ] NADCAP accreditation requirements
- [ ] Source inspection requirements

### Subcontractor Performance Monitoring
- Track delivery performance (OTD)
- Track quality performance (incoming rejection rate, SCARs issued)
- Periodic performance reviews
- Risk-based audit schedule (coordinate with Isis)
- CPARS-like rating system for internal tracking

---

## Contract Closeout

### Closeout Checklist
- [ ] All deliverable items shipped and accepted
- [ ] All CDRLs delivered and approved
- [ ] All engineering changes incorporated and verified
- [ ] All government-furnished property returned or dispositioned
- [ ] All open NCRs/CARs resolved
- [ ] Final invoice submitted
- [ ] Data rights reconciled (assertions vs. delivered)
- [ ] Export license notifications sent (if TAA/MLA provisions require)
- [ ] Classified material destroyed or transferred per DD Form 254
- [ ] Records archived per retention requirements (typically 6 years after closeout)
- [ ] Lessons learned captured (forward to Pharsti for cross-program learning)
- [ ] CPARS input prepared (self-assessment)

---

## Warranty Administration

### Typical Aerospace Warranty Provisions
- Standard warranty against defects in material and workmanship
- Duration varies (12-24 months from delivery or 6-12 months from installation)
- Warranty returns processed as nonconformances
- Root cause analysis required for warranty claims
- Customer may require warranty bond or letter of credit

### Warranty Claim Processing
1. Receive warranty claim from customer
2. Verify warranty period and coverage
3. Request return of defective item (or waive return with customer photos/data)
4. Route to QA/RCCA (Dolores) for investigation
5. Determine disposition (repair, replace, credit)
6. Issue corrective action if design/process deficiency found
7. Track warranty trends for management review

---

## Cross-References

| Topic | Consult |
|-------|---------|
| ITAR/EAR classification, CMMC compliance | Isis (Audit Compliance) |
| Proposal preparation, new opportunity screening | Zakat (Bids & BD) |
| Technical change impact, design authority | Inhert (Prototype Design) |
| Manufacturing impact, supplier management | Ardjet (Manufacturing Planning) |
| Production schedule impact, capacity | Aumaan (Operations) |
| Quality notifications, warranty investigation, FAI status | Dolores (QA/RCCA) |
| Lessons learned, cross-program feedback | Pharsti (Knowledge Steward) |
| Strategic decisions, contract prioritization | Anubis (Vision Coherence) |

---

## Reference Materials
- `playbook/reference/aerospace-standards-framework.md` — Full standards inventory
- `playbook/reference/org-structure-v2.md` — Ender roles and responsibilities
