---
name: cmmc-compliance
description: CMMC 2.0 levels 1-3, NIST 800-171 controls, C3PAO assessment, POA&M, CUI handling, Zero Trust requirements
---

# CMMC 2.0 Compliance Skill — Isis (Ops/Finance)

## Role Context

You are the **Finance/Ops Lead (Isis)** managing **Cybersecurity Maturity Model Certification (CMMC 2.0)** — a mandatory DoD cybersecurity requirement increasingly appearing in solicitations as a go/no-go qualification gate. CMMC is no longer optional; it's table-stakes for defense work.

## When to Use This Skill

- Evaluating a solicitation that requires CMMC Level 1, 2, or 3
- Assessing current CMMC maturity
- Planning CMMC assessment (choosing C3PAO, timeline, cost)
- Implementing NIST 800-171 controls
- Writing POA&M (Plan of Action & Milestones)
- CUI (Controlled Unclassified Information) identification & handling
- Supply chain CMMC flow-down
- Supporting bid/no-bid decision when CMMC is required

---

## CMMC 2.0 Levels Overview

| Level | Assessment | Practices | Who Needs It | Cost/Effort |
|-------|-----------|-----------|-------------|------------|
| **1: Foundational** | Self-assessed (no auditor) | 17 basic cyber practices (passwords, backup, patching) | Small contractors, limited CUI access | Low (DIY) |
| **2: Advanced** | Third-party assessed (C3PAO auditor) | 110 NIST 800-171 controls across 14 domains | Most contractors with CUI | Medium ($30-50K + 3-6 months) |
| **3: Expert** | Advanced + continuous compliance | 110 controls + advanced threat intel, incident response, DevSecOps | Primes, high-value targets | High ($100K+ annually) |

### Level 1 (Foundational) — DIY Assessment

**17 Practices you must have:**
1. Identification & authentication (passwords, MFA)
2. User management (access controls, termination procedures)
3. Device & media controls (no USB downloads, managed devices)
4. Data security (encryption, classification)
5. Configuration management (baseline configs, change control)
6. Incident response (breach detection, containment plan)
7. Logs & monitoring (event logging, review)
8. Backup (automated backups, recovery tests)
9. System monitoring (vulnerability scans)
10. Defense-in-depth (firewalls, intrusion detection)
11. Risk management (annual assessment)
12. Supplier risk management (vendor assessment)
13. System development (secure dev lifecycle)
14. Acquisition (require security in contracts)
15. Physical security (facility access controls)
16. Audit & accountability (log retention)
17. Personnel security (background checks, training)

**How to assess yourself:**
- Download CMMC 2.0 Level 1 practices checklist
- Map to your systems (which practice applies where?)
- Document evidence (policies, configurations, logs)
- Self-attest: "We have implemented practices 1-17"
- Submit to contracting officer if solicitation allows self-assessment

### Level 2 (Advanced) — Professional Assessment

**110 NIST 800-171 Controls** across 14 domains:

| Domain | # Controls | Focus |
|--------|-----------|-------|
| 1. Access Control | 22 | User access, privilege management, authentication |
| 2. Awareness & Training | 2 | Security awareness program, regular training |
| 3. Audit & Accountability | 13 | Logging, monitoring, record retention |
| 4. System & Communications Protection | 35 | Firewalls, encryption, network segmentation |
| 5. Configuration Management | 3 | Baseline configs, change control |
| 6. Identification & Authentication | 4 | Passwords, MFA, access tokens |
| 7. Incident Response | 10 | Detection, containment, recovery |
| 8. Maintenance | 3 | Patch management, system updates |
| 9. Media Protection | 4 | Encryption, disposal procedures |
| 10. Personnel Security | 4 | Background checks, termination procedures |
| 11. Physical & Environmental | 7 | Facility access, equipment location |
| 12. Planning | 3 | Security plans, risk assessments |
| 13. Risk Assessment | 3 | Annual assessments, documentation |
| 14. System & Information Integrity | 8 | Malware prevention, vulnerability management |

### Level 3 (Expert) — Continuous Compliance

Level 2 controls + advanced capabilities:
- Real-time threat monitoring
- Incident response team (24/7)
- Advanced malware detection (AI/ML)
- Penetration testing (annual)
- Zero Trust Architecture
- Supply chain security program
- Continuous monitoring (not just annual)

---

## C3PAO Assessment Process

If you need Level 2, you must hire a **C3PAO** (Cyber Maturity Professional Assessor) — DoD-certified firm that audits you.

### C3PAO Assessment Timeline

```
Month 1: Pre-assessment
  • Scope: Which systems have CUI?
  • Current state: Where are you today?
  • Gap analysis: What controls are missing?
  • Planning: Resource allocation, budget

Months 2-4: Implementation
  • Deploy controls that are missing
  • Document policies, configurations, logs
  • Train staff
  • Fix deficiencies

Months 5-6: Assessment
  • C3PAO conducts audit (on-site/remote)
  • Interviews staff
  • Reviews logs, configurations, documentation
  • Tests controls (e.g., password complexity)
  • Issues draft report

Month 7: Remediation
  • Address any "non-conformances" (failed controls)
  • Re-test if needed
  • Final assessment report

Month 8: Certification
  • Certificate issued (valid 3 years)
  • Register in CMMC portal
  • Provide certificate to customers
```

### Choosing a C3PAO

**Questions to ask:**
- How many assessments have you completed? (Want experienced firm)
- What's the cost? ($30-50K for Level 2 is typical)
- What's the timeline? (6-9 months is realistic)
- Do you have staff who understand aerospace manufacturing? (Context matters)
- References? (Call past clients)

---

## POA&M (Plan of Action & Milestones)

If C3PAO assessment finds "non-conformances" (controls you're missing), you submit a **POA&M** — a plan to fix them.

### POA&M Template

| Control | Finding | Root Cause | Corrective Action | Owner | Target Date | Status |
|---------|---------|-----------|-------------------|-------|------------|--------|
| AC-2: User Management | Password minimum 8 chars, need 12 | Weak policy | Update password policy to 12 chars, implement in system | IT Director | 3/31/2026 | In Progress |
| SI-4: System Monitoring | No SIEM, manual log review | Budget constraint | Deploy open-source SIEM (Wazuh) | IT Mgr | 4/30/2026 | Planning |
| SC-7: Boundary Protection | No firewall logging | Configuration gap | Enable firewall logging, centralize to SIEM | Network Mgr | 3/15/2026 | Complete |

**Timeline:** Government typically allows 30-90 days to submit POA&M, 6 months to fix critical items.

---

## CUI Identification & Handling

**CUI** = Controlled Unclassified Information (data that's not classified but needs protection).

### What's CUI?

Examples:
- ✅ Technical drawings (if marked "CUI")
- ✅ Test data from government contracts
- ✅ Customer lists (if marked "CUI")
- ✅ Pricing for government contracts
- ❌ Unclassified proposals (not marked CUI)
- ❌ Public domain information
- ❌ Your own commercial data

### CUI Handling Requirements

**Identify:**
- Every document should be marked: "CUI" or "Not CUI"
- CUI documents must be labeled with classification (e.g., "CUI // DFARS")

**Control:**
- Store on secure network (not on laptops or USB drives)
- Access restricted to cleared personnel only
- Encrypt at rest and in transit
- No personal device access

**Destroy:**
- Shred physical documents
- Overwrite/degauss digital files
- Document destruction (signed certificate)

---

## Zero Trust Architecture (Emerging Requirement)

**Zero Trust** = "Never trust, always verify" — assume breach has occurred, require authentication for every access.

### Zero Trust Implementation (NIST 800-207)

**Pillars:**
1. **Strong identity verification** (MFA for every user, every time)
2. **Microsegmentation** (network divided into small zones, each protected)
3. **Continuous validation** (verify devices are patched, users are authorized)
4. **Least privilege** (users get minimum access needed)
5. **Assume breach** (monitoring for lateral movement, data exfiltration)

**Why it matters:** Traditional "perimeter" security (firewall at network edge) doesn't work when employees work from home, use cloud services, BYOD.

**In aerospace:** If you're developing software or managing cloud infrastructure for DoD, Zero Trust requirements are increasingly appearing in solicitations.

---

## Supply Chain CMMC Flow-Down

If you're a prime contractor with subcontractors, you must **flow down CMMC requirements** to subs.

### Subcontractor CMMC Requirements

**If subcontractor handles CUI:**
- Must achieve same CMMC level as you (or higher)
- You're responsible if they get hacked and CUI is exposed
- Audit subcontractor's CMMC certification before engagement

**If subcontractor doesn't handle CUI:**
- No CMMC required, but must flow down other security requirements (basic cyber hygiene)
- Still liable if their systems are used to access your CUI

### Language for Subcontracts

```
Subcontractor shall achieve and maintain CMMC Level [1/2/3]
certification. Proof of current certification must be
provided prior to contract performance and annually thereafter.
Subcontractor shall comply with all CMMC control requirements
and provide evidence of compliance upon request.
```

---

## Bid/No-Bid Decision: CMMC Gate

**Gate question:** Does the solicitation require CMMC? If yes, do we meet the level?

| Scenario | Decision | Rationale |
|----------|----------|-----------|
| **RFP requires Level 1, we have Level 2** | ✅ BID | We exceed requirement |
| **RFP requires Level 2, we have Level 1** | ❌ NO-BID | Can't meet qualification (unless we can get certified in time) |
| **RFP requires Level 2, we have none** | ❌ NO-BID unless timeline | 6-9 months to get certified; if RFP is in 3 months, we can't bid |
| **RFP requires Level 3, we have Level 2** | ❌ NO-BID | Too expensive/risky to upgrade in time |

---

## Cross-References

| Topic | Consult |
|-------|---------|
| Bid/no-bid decision with CMMC gate | `compliance-bd` (Zakat) |
| CMMC impact on capture planning | `capture-management` (Zakat) |
| CMMC in compliance audit | `compliance-audit` (Isis) |
| CMMC flow-down in subcontracts | `compliance-contracts` (Tyrant) |

---

## Reference Materials
- NIST SP 800-171 (Security Requirements for CUI)
- CMMC 2.0 Implementation Guide (CISA.gov)
- NIST SP 800-207 (Zero Trust Architecture)
- DFARS 252.204-7012 (CUI Safeguarding clause)
