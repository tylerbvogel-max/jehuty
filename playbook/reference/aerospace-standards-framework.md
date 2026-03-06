# Aerospace Standards Framework for Prototyping Organizations

**Last Updated:** 2026-02-27
**Purpose:** Reference material for Audit Compliance and process Enders

---

## Tier 1: Quality Management System (Foundation)

| Standard | Purpose | Applicability |
|----------|---------|---------------|
| **[AS9100D](https://www.nqa.com/en-us/certification/standards/as9100)** | QMS for design, development, production | Required foundation — everything builds on this |
| **[AS9110](https://www.simpleque.com/all-about-as9100-the-aerospace-standard-for-aviation-space-and-defense/)** | QMS for MRO | If you do repair/overhaul work |
| **[AS9120](https://as9100store.com/aerospace-standards-explained/)** | QMS for stockist distributors | If you distribute components |

**Note:** The IAQG is revising AS9100/9110/9120 — [new IA9100 series due 2026](https://cvgstrategy.com/ia9100-series-standards/), with transition extending to 2029.

### AS9100D Key Clause Areas

| Clause | Topic | Relevance |
|--------|-------|-----------|
| 4 | Context of the organization | Scope, interested parties |
| 5 | Leadership | Policy, roles, responsibilities |
| 6 | Planning | Risk, objectives, change management |
| 7 | Support | Resources, competence, documentation |
| 8 | Operation | Product realization, design, production |
| 9 | Performance evaluation | Monitoring, audit, management review |
| 10 | Improvement | Nonconformity, corrective action, continual improvement |

---

## Tier 2: Product Realization Standards

| Standard | Purpose | When It Applies |
|----------|---------|-----------------|
| **[AS9145](https://www.ideagen.com/standards/as9145)** | APQP (Advanced Product Quality Planning) + PPAP | New product development, production planning, validation gates. **This is your feedback loop standard.** |
| **[AS9102](https://iaqg.org/standard/9102-first-article-inspection-requirement/)** | First Article Inspection (FAI) | Every new part, every design change affecting fit/form/function |
| **[AS9103](https://www.sae.org/standards/content/as9103/)** | Variation Management of Key Characteristics | Managing critical dimensions across production runs |

### AS9145 APQP Phases

| Phase | Name | Key Activities |
|-------|------|----------------|
| 1 | Planning | Requirements, feasibility, risk assessment |
| 2 | Product Design & Development | Design FMEA, DVP&R, specifications |
| 3 | Process Design & Development | Process FMEA, control plan, work instructions |
| 4 | Product & Process Validation | PPAP, FAI, measurement system analysis |
| 5 | Feedback, Assessment & Corrective Action | Production monitoring, lessons learned |

### AS9102 FAI Forms

| Form | Purpose |
|------|---------|
| **Form 1** | Part Number Accountability — identifies the part and references |
| **Form 2** | Product Accountability — materials, special processes, functional tests |
| **Form 3** | Characteristic Accountability — all dimensions, tolerances, notes verified |

**Triggers for Re-FAI:**
- Design change affecting fit, form, or function
- Change in manufacturing source or location
- Change in manufacturing process
- Tooling change (new or reworked)
- Natural or man-made events affecting process
- Lapse in production > 2 years

---

## Tier 3: Special Process Accreditation (NADCAP)

[NADCAP (National Aerospace and Defense Contractors Accreditation Program)](https://www.p-r-i.org/nadcap) is required if you perform any special processes in-house. Primes (Boeing, Lockheed, etc.) require NADCAP accreditation before approving suppliers.

| Process Category | Code | Examples |
|------------------|------|----------|
| **Heat Treating** | HT | Hardening, annealing, stress relief, solution heat treat |
| **Non-Destructive Testing** | NDT | Radiography, ultrasonic, dye penetrant, magnetic particle, eddy current |
| **Chemical Processing** | CP | Anodizing, plating, passivation, etch, conversion coating |
| **Welding** | WLD | Fusion, resistance, electron beam, laser |
| **Coatings** | CT | Paint, primer, thermal spray, dry film lubricant |
| **Composites** | COMP | Layup, cure, bonding, repair |
| **Materials Testing Labs** | MTL | Tensile, fatigue, hardness, metallography, chemistry |
| **Measurement & Inspection** | M&I | CMM, optical, calibration |
| **Elastomer Seals** | ES | O-rings, gaskets, seals |
| **Fluid Distribution Systems** | FDS | Hoses, tubes, fittings |

**Prerequisite:** AS9100 certification is required before NADCAP auditing.

---

## Tier 4: Export Control & Trade Compliance

| Regulation | Administering Body | Applicability |
|------------|-------------------|---------------|
| **[ITAR (22 CFR 120-130)](https://www.pmddtc.state.gov/)** | State Dept (DDTC) | Defense articles on the US Munitions List (USML) |
| **[EAR (15 CFR 730-774)](https://www.bis.doc.gov/)** | Commerce Dept (BIS) | Dual-use items with commercial and military applications |
| **[DFARS](https://www.acquisition.gov/dfars)** | DoD | Flowdown clauses for defense contracts |

### ITAR Key Points

- **Registration:** Required with DDTC before engaging in manufacturing, export, or brokering of defense articles
- **Licensing:** Export, re-export, and retransfer require prior authorization
- **USML Categories:** 22 categories covering everything from firearms to spacecraft
- **Technical Data:** Includes drawings, specifications, and manufacturing know-how
- **Foreign Persons:** Deemed export rules apply to non-US persons accessing technical data

### Common DFARS Clauses

| Clause | Topic |
|--------|-------|
| 252.204-7012 | Safeguarding Covered Defense Information (CUI) |
| 252.204-7020 | NIST SP 800-171 DoD Assessment Requirements |
| 252.225-7001 | Buy American - Balance of Payments |
| 252.225-7009 | Restriction on Acquisition of Certain Articles Containing Specialty Metals |
| 252.225-7012 | Preference for Certain Domestic Commodities |
| 252.227-7013 | Rights in Technical Data - Noncommercial Items |
| 252.227-7014 | Rights in Other Than Commercial Computer Software |

---

## Tier 5: Cybersecurity & CUI Protection

| Framework | Requirement | Timeline |
|-----------|-------------|----------|
| **[NIST SP 800-171](https://csrc.nist.gov/publications/detail/sp/800-171/rev-2/final)** | 110 security controls for protecting CUI | Current requirement |
| **[CMMC 2.0](https://www.acq.osd.mil/cmmc/)** | Certification program with 3 levels | Acquisition rule effective Nov 2025 |

### CMMC Levels

| Level | Applies To | Controls | Assessment |
|-------|-----------|----------|------------|
| **Level 1** | FCI only | 17 practices | Self-assessment |
| **Level 2** | CUI | 110 controls (= NIST 800-171) | Self or third-party |
| **Level 3** | High-value CUI | 110 + 24 enhanced (NIST 800-172) | Government-led |

### CMMC Timeline

- **Nov 2025:** [Acquisition rule effective](https://www.alston.com/en/insights/publications/2025/11/cmmc-cybersecurity-compliance-defense)
- **Nov 2026:** [Third-party assessments required for Level 2](https://www.dwt.com/blogs/privacy--security-law-blog/2025/09/defense-department-cybersecurity-cmmc-final-rule)
- **Nov 2028:** Full implementation

### NIST 800-171 Control Families

| Family | Controls | Focus |
|--------|----------|-------|
| Access Control (AC) | 22 | Limit system access |
| Awareness & Training (AT) | 3 | Security training |
| Audit & Accountability (AU) | 9 | Logging, monitoring |
| Configuration Management (CM) | 9 | Baseline configurations |
| Identification & Authentication (IA) | 11 | User identity verification |
| Incident Response (IR) | 3 | Handle security incidents |
| Maintenance (MA) | 6 | System maintenance |
| Media Protection (MP) | 9 | Protect storage media |
| Personnel Security (PS) | 2 | Screen personnel |
| Physical Protection (PE) | 6 | Facility security |
| Risk Assessment (RA) | 3 | Identify vulnerabilities |
| Security Assessment (CA) | 4 | Evaluate controls |
| System & Comm Protection (SC) | 16 | Protect communications |
| System & Info Integrity (SI) | 7 | Detect flaws, malware |

---

## Tier 6: FAA Certification (If Flight Articles)

| Regulation | Purpose |
|------------|---------|
| **[14 CFR Part 21](https://www.ecfr.gov/current/title-14/chapter-I/subchapter-C/part-21)** | Certification procedures for products and articles |
| **[14 CFR 21.191-21.195](https://www.ecfr.gov/current/title-14/chapter-I/subchapter-C/part-21/subpart-H)** | Experimental airworthiness certificates |
| **14 CFR Part 23** | Airworthiness standards for normal/utility/acrobatic aircraft |
| **14 CFR Part 25** | Transport category aircraft |
| **14 CFR Part 27** | Normal category rotorcraft |
| **14 CFR Part 29** | Transport category rotorcraft |
| **14 CFR Part 33** | Aircraft engines |
| **14 CFR Part 35** | Propellers |

### Experimental Certificate Categories (21.191)

| Category | Purpose |
|----------|---------|
| Research & Development | Testing new design concepts |
| Showing Compliance | Type certification flight testing |
| Crew Training | Flight crew proficiency |
| Exhibition | Air shows, museums |
| Air Racing | Competition |
| Market Survey | Demonstrate to potential customers |
| Operating Amateur-Built | Kit or plans-built aircraft |
| Operating Light-Sport | LSA that don't meet standards |

---

## Tier 7: Material & Process Specifications

### AMS (Aerospace Material Specifications)

| Spec Type | Examples | Purpose |
|-----------|----------|---------|
| **AMS 4xxx** | AMS 4911 (Ti-6Al-4V sheet), AMS 4928 (Ti-6Al-4V bar) | Titanium alloys |
| **AMS 5xxx** | AMS 5643 (17-4 PH), AMS 5659 (15-5 PH) | Steel & stainless |
| **AMS 6xxx** | AMS 6414 (4340 steel) | Alloy steels |
| **AMS 7xxx** | AMS 7901 (brazing filler) | Brazing alloys |
| **AMS-H** | AMS-H-6875 (heat treat of steel) | Heat treatment |
| **AMS-C** | AMS-C-27725 (chromate conversion) | Chemical processing |
| **AMS-QQ** | AMS-QQ-A-250 (aluminum sheet) | Federal spec replacements |

### NAS (National Aerospace Standards)

| Spec | Purpose |
|------|---------|
| NAS 1352 | Bolts, externally threaded |
| NAS 1351 | Screws, socket head cap |
| NAS 620 | Washers, flat |
| NAS 1149 | Washers, flat, for bolts and screws |
| NAS 1291 | Rivets, solid |
| NAS 9300 | Characteristics of metric fasteners |

### MIL-STD (Military Standards)

| Standard | Purpose |
|----------|---------|
| MIL-STD-129 | Marking for shipment and storage |
| MIL-STD-130 | Identification marking (UID) |
| MIL-STD-810 | Environmental engineering considerations |
| MIL-STD-1530 | Aircraft structural integrity |
| MIL-STD-882 | System safety |
| MIL-STD-461 | EMI/EMC requirements |
| MIL-STD-1472 | Human engineering |

---

## Minimum Stack for Aero Prototyping

| Category | Standard | Why |
|----------|----------|-----|
| **QMS** | AS9100D | Foundation — can't do business without it |
| **Product Development** | AS9145 | APQP/PPAP gates, feedback loops |
| **Inspection** | AS9102 | First article documentation |
| **Export Control** | ITAR registration + DDTC | Any defense-related work |
| **Cybersecurity** | NIST 800-171 → CMMC Level 2 | CUI handling for DoD contracts |
| **Special Processes** | NADCAP (as applicable) | Required by primes for in-house special processes |

---

## Sources

- [AS9100 Store — Aerospace Standards Explained](https://as9100store.com/aerospace-standards-explained/)
- [simpleQuE — History and Overview of AS9100](https://www.simpleque.com/all-about-as9100-the-aerospace-standard-for-aviation-space-and-defense/)
- [IAQG — 9102 First Article Inspection Requirement](https://iaqg.org/standard/9102-first-article-inspection-requirement/)
- [SAE International — AS9145 APQP/PPAP](https://www.sae.org/standards/content/as9145/)
- [CVG Strategy — IA9100 Series Standards Due 2026](https://cvgstrategy.com/ia9100-series-standards/)
- [Ideagen — AS9145 Compliance](https://www.ideagen.com/standards/as9145)
- [NQA — AS9100 Certification](https://www.nqa.com/en-us/certification/standards/as9100)
- [Alston & Bird — CMMC Cybersecurity Compliance](https://www.alston.com/en/insights/publications/2025/11/cmmc-cybersecurity-compliance-defense)
- [Davis Wright Tremaine — CMMC Final Rule](https://www.dwt.com/blogs/privacy--security-law-blog/2025/09/defense-department-cybersecurity-cmmc-final-rule)
- [Infor — CMMC 2.0 Compliance Requirements](https://www.infor.com/industries/aerospace-defense/cmmc-2-0-compliance-requirements)
- [GiaSpace — NIST 800-171 Assessment Requirements](https://www.giaspace.com/nist-800-171-dod-assessment-requirements/)
- [PRI — NADCAP](https://www.p-r-i.org/nadcap)
- [ECFR — 14 CFR Part 21](https://www.ecfr.gov/current/title-14/chapter-I/subchapter-C/part-21)

---

**Owner:** Audit Compliance Ender
**Last Updated:** 2026-02-27
**Next Review:** When IA9100 series is released (2026)
