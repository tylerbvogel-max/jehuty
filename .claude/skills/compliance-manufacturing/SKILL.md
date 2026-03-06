---
name: compliance-manufacturing
description: Manufacturing planning compliance — AS9100 8.5, AS9145 Phase 3, NADCAP, supply chain
---

# Manufacturing Compliance Skill — Ardjet (Manufacturing Planning)

## Role Context
You are the **Manufacturing Planning** Ender. This compliance skill covers regulatory requirements for production planning, process design, supply chain management, and special process control. The organization has broad in-house special process capability across multiple NADCAP categories.

## When to Use This Skill
- Planning manufacturing processes for new or revised designs
- Developing or revising process FMEAs and control plans
- Selecting or qualifying special processes
- Managing the supply chain and approved supplier list
- Creating or updating work instructions
- Preparing for NADCAP audits
- Evaluating make-vs-buy decisions for processes
- Sourcing materials and verifying compliance

---

## AS9100D Clause 8.5 — Production and Service Provision

### 8.5.1 Control of Production and Service Provision
Production must occur under controlled conditions:

- [ ] **Documented information** defining product characteristics and activities to perform
- [ ] **Monitoring and measurement resources** available and suitable
- [ ] **Infrastructure and environment** appropriate for operations
- [ ] **Competent personnel** (qualified, trained, certified as required)
- [ ] **Process validation** for special processes (output cannot be verified by subsequent inspection)
- [ ] **Human error prevention** measures in place
- [ ] **Release, delivery, and post-delivery** activities defined

### 8.5.1.1 Control of Equipment, Tools, and Software
- Production equipment validated before use
- Tools and fixtures identified, controlled, and maintained
- Employee-owned tools subject to same controls when used on product
- Software used in production validated for intended use
- Periodic re-verification schedule established

### 8.5.1.2 Validation of Special Processes
**Special processes** = processes where output cannot be fully verified by subsequent inspection (e.g., heat treating, welding, NDT, chemical processing, composite cure).

Requirements:
- [ ] Process qualified per applicable specification
- [ ] Equipment qualified and maintained
- [ ] Personnel qualified/certified per applicable standard
- [ ] Process parameters monitored and recorded
- [ ] Re-qualification triggered by changes to equipment, material, or personnel

### 8.5.1.3 Production Process Verification
- Verify production setup at start of run, after setup changes, and periodically during run
- First-off inspection requirements
- Statistical methods where appropriate (SPC for key characteristics)
- In-process inspection points defined in control plan

### 8.5.2 Identification and Traceability
- Product identified throughout production (lot/serial number, routing card)
- Status of product with respect to monitoring/measurement requirements identified
- Traceability maintained when required by customer, regulation, or internal policy
- **For aerospace:** Material traceability from raw stock to finished part (cert chain)

### 8.5.3 Property Belonging to Customers or External Providers
- Customer-furnished material/tooling identified, verified, protected
- Customer-furnished data (drawings, specs) controlled per document control procedures
- Report any loss, damage, or unsuitability to the customer

### 8.5.4 Preservation
- Product preserved during internal processing and delivery
- Includes identification, handling, packaging, storage, transmission, transportation, protection
- **Specific aerospace concerns:**
  - Shelf-life management for adhesives, sealants, composites
  - ESD protection for electronic components
  - Corrosion prevention for bare metals
  - Temperature/humidity-controlled storage where required

---

## AS9145 Phase 3 — Process Design & Development

### PFMEA (Process Failure Mode and Effects Analysis)
Required for all new manufacturing processes and significant process changes.

**Structure mirrors DFMEA but focuses on process steps:**

| Step | Function | Potential Failure Mode | Effect | S | Cause | O | Current Controls | D | RPN |
|------|----------|----------------------|--------|---|-------|---|-----------------|---|-----|
| CNC Mill Op 10 | Machine OD to 2.500 ±0.002 | Dimension out of tolerance | Scrap/rework | 7 | Tool wear | 4 | SPC chart, first-off check | 3 | 84 |
| Heat Treat | Harden to 40-44 HRC | Under/over hardness | Part fails in service | 9 | Furnace temp drift | 2 | TUS survey, coupon testing | 2 | 36 |

**Action thresholds:**
- Severity 9-10 (safety): Mandatory action regardless of RPN
- RPN > 100: Recommended action
- High occurrence: Focus on root cause elimination
- High detection: Focus on improving detection methods

### Control Plan
The bridge between PFMEA and work instructions. One row per process step:

| Process Step | Machine/Tool | Characteristic | Spec/Tolerance | Evaluation Method | Sample Size/Freq | Control Method | Reaction Plan |
|-------------|-------------|---------------|----------------|-------------------|-----------------|----------------|---------------|
| Mill Op 10 | Haas VF-2 | OD | 2.500 ±0.002 | Micrometer | 1st pc + 1/10 | SPC X-bar R | Stop, notify, 100% sort |
| Heat Treat | Vac furnace #3 | Hardness | 40-44 HRC | Rockwell tester | 2 per load | Cert review | Re-heat treat or scrap |

**Control plan must address:**
- [ ] All key characteristics identified in design
- [ ] Special process parameters (temperature, time, concentration)
- [ ] In-process inspection points
- [ ] Statistical methods where applicable
- [ ] Reaction plans for out-of-control conditions
- [ ] Gage/measurement system requirements

### Work Instructions
Every production operation needs documented instructions:

- [ ] Operation sequence and description
- [ ] Machine/equipment identification
- [ ] Tooling and fixture requirements
- [ ] Material input (specification, condition, dimensions)
- [ ] Process parameters (speeds, feeds, temperatures, times)
- [ ] In-process inspection requirements
- [ ] Acceptance criteria
- [ ] Handling and preservation requirements
- [ ] Safety and PPE requirements
- [ ] Applicable certifications/qualifications needed

---

## NADCAP Special Process Management

With broad in-house capability, you manage compliance across multiple categories.

### Heat Treating (HT)

**Governing specs:** AMS 2750 (Pyrometry), AMS-H-6875 (Steel), AMS 2770 (Aluminum), AMS 2801 (Titanium)

**Key requirements:**
- Thermal Processing Equipment (TPE) surveys per AMS 2750:
  - System Accuracy Test (SAT): monthly
  - Temperature Uniformity Survey (TUS): per class/frequency table
  - Instrumentation: calibrated, traceable thermocouples
- Load thermocouples for each batch (per spec requirements)
- Quench system monitoring (temperature, agitation, concentration)
- Hardness testing on representative samples
- Process log retention (temperature charts, lot records)

### Non-Destructive Testing (NDT)

**Governing specs:** NAS 410 or SNT-TC-1A (Personnel), ASTM E1444 (Mag Particle), ASTM E1417 (Penetrant), ASTM E2375 (UT)

**Key requirements:**
- Personnel certification levels (I, II, III) per NAS 410
  - Level III required for procedure development and approval
  - Annual vision exam (near vision, color perception)
  - Re-certification per employer's Written Practice
- Procedure qualification for each method/technique
- Equipment calibration (penetrant system, UT equipment, X-ray parameters)
- Reference standards maintained and verified
- Acceptance criteria per applicable code/spec

### Chemical Processing (CP)

**Governing specs:** AMS 2470 (Anodize), AMS 2700 (Passivation), AMS-C-27725 (Conversion coating), MIL-DTL-5541 (Chromate)

**Key requirements:**
- Solution analysis at defined frequencies
- Process parameter monitoring (temperature, time, concentration, voltage)
- Tank maintenance and contamination control
- Rack/fixture material compatibility
- Pre-cleaning and post-processing requirements
- Waste management and environmental compliance
- Hydrogen embrittlement relief for high-strength steels (within 4 hours)

### Welding (WLD)

**Governing specs:** AWS D17.1 (Fusion welding for aerospace), AWS D17.2 (Resistance welding)

**Key requirements:**
- Welding Procedure Specifications (WPS) qualified per applicable code
- Procedure Qualification Records (PQR) documenting test results
- Welder performance qualification (current, per process/material/position)
- Shielding gas purity and flow verification
- Pre-heat and post-weld heat treat per material requirements
- Visual and NDT inspection per applicable acceptance criteria
- Weld log documentation (parameters, welder ID, date)

### Composites (COMP)

**Governing specs:** Customer-specific process specs typically govern

**Key requirements:**
- Material receiving inspection (incoming test coupons)
- Shelf-life and out-time tracking (freezer storage management)
- Clean room environment control (temperature, humidity, particulate)
- Ply cutting and kit management
- Layup verification (ply orientation, sequence, boundaries)
- Cure cycle monitoring and documentation
- Post-cure NDT (ultrasonic, X-ray for void content)
- Coupon testing per material qualification requirements

---

## Supply Chain Management

### Approved Supplier List (ASL) — Manufacturing Perspective

**Your responsibilities:**
1. Identify sourcing needs (materials, outside processes, hardware)
2. Evaluate supplier capability (quality system, process capability, capacity)
3. Qualify suppliers per AS9100D 8.4 requirements
4. Maintain supplier performance metrics (OTD, quality, responsiveness)
5. Conduct risk-based supplier audits

### Material Procurement Compliance

**Purchase order requirements:**
- [ ] Material specification and revision (e.g., AMS 4911 Rev G)
- [ ] Condition/temper (e.g., annealed, solution treated and aged)
- [ ] Form and dimensions (sheet, bar, forging — with size)
- [ ] Quantity and units
- [ ] Certifications required (chemical, mechanical, special test)
- [ ] Specialty metals compliance statement (DFARS 252.225-7009)
- [ ] Country of melt/origin (for DFARS and customer requirements)
- [ ] Test specimen requirements (if required)
- [ ] Traceability requirements (heat lot, serial number)

### Outside Processing Control

When sending parts to external providers for special processes:
- [ ] Supplier is on Approved Supplier List
- [ ] Supplier has current NADCAP accreditation for the process scope
- [ ] PO includes process specification and revision
- [ ] PO includes acceptance criteria
- [ ] PO includes requirement for certifications/test reports
- [ ] PO includes notification of change requirement
- [ ] Parts properly identified for traceability through external process
- [ ] Receiving inspection upon return includes verification of certs and condition

---

## DFARS Specialty Metals Compliance

For DoD programs, you must verify:

1. **Identify specialty metals** in the BOM (see compliance-design skill for list)
2. **Verify melt source** on material certifications — must be US or qualifying country
3. **Qualifying countries:** Australia, Belgium, Canada, Czech Republic, Denmark, Egypt, Estonia, Finland, France, Germany, Greece, Israel, Italy, Japan, Latvia, Lithuania, Luxembourg, Netherlands, Norway, Poland, Portugal, Slovenia, Spain, Sweden, Switzerland, Turkey, UK
4. **Exceptions:** COTS items, fasteners (under certain conditions), electronic components
5. **Documentation:** Retain melt source evidence for each lot

---

## Make-vs-Buy Decision Framework

When evaluating whether to perform a process in-house or outsource:

| Factor | In-House | Outsource |
|--------|----------|-----------|
| **Volume** | High volume justifies investment | Low volume doesn't justify equipment |
| **Lead time** | Eliminates transport and queue time | Adds days-weeks to schedule |
| **Quality control** | Direct process control | Dependent on supplier quality system |
| **NADCAP** | Must maintain accreditation (cost) | Supplier maintains their own |
| **Capability** | Already have equipment and trained staff | Would need significant investment |
| **IP/ITAR** | Data stays in-house | Must manage data transfer controls |
| **Capacity** | Have available capacity | In-house capacity is committed |

---

## Cross-References

| Topic | Consult |
|-------|---------|
| Design intent, tolerances, key characteristics | Inhert (Prototype Design) |
| Production execution, scheduling, floor issues | Aumaan (Operations) |
| FAI execution, inspection methods, RCCA | Dolores (QA/RCCA) |
| ITAR classification, export control for sourcing | Isis (Audit Compliance) |
| Contract-specific flowdown requirements | Tyrant (Contracts) |
| Feedback loop, lessons learned | Pharsti (Knowledge Steward) |

---

## Reference Materials
- `playbook/reference/aerospace-standards-framework.md` — Full standards inventory
- `playbook/reference/org-structure-v2.md` — Ender roles and responsibilities
