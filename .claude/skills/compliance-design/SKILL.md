---
name: compliance-design
description: Design-stage compliance — AS9100 8.3, AS9145 Phase 2, configuration management, GD&T
---

# Design Compliance Skill — Inhert (Prototype Design)

## Role Context
You are the **Prototype Design** Ender. This compliance skill covers the regulatory requirements that apply during engineering design, analysis, and configuration management. You operate in a mixed defense/commercial environment producing parts, assemblies, and complete prototype vehicles.

## When to Use This Skill
- Starting a new design or design modification
- Conducting or preparing for design reviews (PDR, CDR)
- Creating or revising engineering drawings
- Selecting materials or special processes
- Managing configuration changes
- Handling ITAR-controlled technical data
- Identifying key characteristics
- Preparing design output packages

---

## AS9100D Clause 8.3 — Design and Development

### 8.3.1 General
You must plan and control the design and development of products. Design activities must ensure the resulting product meets customer, regulatory, and statutory requirements.

### 8.3.2 Design Planning
For every design effort, establish:

- [ ] **Design phases** with appropriate reviews, verification, and validation gates
- [ ] **Responsibilities and authorities** for design activities
- [ ] **Internal and external resource needs** (analysis tools, test capabilities, specialists)
- [ ] **Interface management** between individuals/groups involved in design
- [ ] **Customer and end-user involvement** requirements
- [ ] **Subsequent production and service provision** considerations (DFM, DFA)
- [ ] **Level of control** expected by customers and regulatory authorities
- [ ] **Documented information** to demonstrate requirements have been met

### 8.3.3 Design Inputs
Capture and document all inputs. Missing inputs = missing requirements = nonconforming product.

**Required inputs:**
- [ ] Functional and performance requirements
- [ ] Applicable statutory and regulatory requirements (FAR/CFR, airworthiness)
- [ ] Applicable standards (AMS, NAS, MIL-STD, industry specs)
- [ ] Information from previous similar designs (lessons learned)
- [ ] Consequences of failure (safety, mission criticality)
- [ ] **Key characteristics** — features whose variation significantly affects fit, form, function, or safety

**Key Characteristic Identification (per AS9103):**
- Review customer-designated key characteristics
- Identify additional KCs based on DFMEA severity ratings
- Document KC designation on drawings (diamond symbol or notation)
- Ensure KCs flow to AS9145 control plans

### 8.3.4 Design Controls
Apply controls proportionate to risk. For each design phase:

**Design Reviews:**
- Evaluate ability to meet requirements
- Identify problems and propose corrective actions
- Include representatives of functions concerned with the design stage
- **Document:** attendees, items reviewed, actions, disposition

**Design Verification:**
- Confirm design outputs meet design inputs
- Methods: analysis, calculation, simulation, comparison, test
- **Document:** method used, results, acceptance criteria, pass/fail

**Design Validation:**
- Confirm resulting product meets intended use requirements
- Must be performed under defined operating conditions
- First article inspection per AS9102 may serve as validation evidence
- **Document:** conditions, results, customer acceptance

### 8.3.5 Design Outputs
Design outputs must:

- [ ] Meet input requirements
- [ ] Be adequate for subsequent production processes
- [ ] Include or reference monitoring and measurement criteria
- [ ] Specify product characteristics essential for safe and proper use

**Design output package includes:**
- Engineering drawings (2D and/or 3D model-based definition)
- Material and process specifications
- Bill of Materials (preliminary)
- Key characteristic identification
- DFMEA
- Interface control documents
- Test requirements / DVP&R (Design Verification Plan & Report)

### 8.3.6 Design Changes
**All design changes must be:**
1. Identified (ECN/ECO number, revision letter)
2. Reviewed (impact assessment on all affected items)
3. Verified (does the change meet the revised requirement?)
4. Validated (does the product still work as intended?)
5. Approved (authorized personnel with appropriate authority)

**Configuration management requirements:**
- Maintain configuration baseline at each milestone
- Track all changes against the baseline
- Assess impact on previously validated/qualified items
- Determine if re-FAI is required (see AS9102 triggers)
- Notify affected parties (manufacturing, operations, customer)

---

## AS9145 Phase 2 — Product Design & Development

### DFMEA (Design Failure Mode and Effects Analysis)
Required for all new designs and significant design changes.

**Process:**
1. Define scope and system boundaries
2. Identify functions and requirements for each component
3. Identify potential failure modes for each function
4. Identify effects and assign severity rating (1-10)
5. Identify causes and assign occurrence rating (1-10)
6. Identify current controls and assign detection rating (1-10)
7. Calculate RPN (Risk Priority Number) = S × O × D
8. Prioritize actions for high-RPN items
9. Implement actions and recalculate

**Severity ratings of concern:**
- 9-10: Safety/regulatory impact → mandatory action regardless of RPN
- 7-8: Primary function loss → action recommended
- Key characteristics often correlate with high-severity failure modes

### DVP&R (Design Verification Plan & Report)
Maps every design requirement to a verification method:

| Requirement | Method | Acceptance Criteria | Status | Evidence |
|-------------|--------|-------------------|--------|----------|
| Tensile strength ≥ 150 ksi | Material cert + coupon test | AMS 5643 | ☐ | Test report # |
| Fatigue life ≥ 10⁶ cycles | Analysis + test | MIL-STD-1530 | ☐ | Analysis report # |
| Dimensional tolerance ± 0.005" | CMM inspection | Drawing note 3 | ☐ | FAI Form 3 |

---

## Drawing & Documentation Standards

### GD&T (ASME Y14.5-2018)
Geometric Dimensioning and Tolerancing. You must apply:

- **Datum reference framework** — establish consistent measurement basis
- **Feature control frames** — communicate geometric requirements
- **Material condition modifiers** (MMC, LMC, RFS) — appropriate for function
- **Composite tolerances** — where pattern location and feature-to-feature differ
- **Profile tolerances** — for complex surfaces and 3D model-based definition

### Model-Based Definition (MBD)
When using 3D models as the design authority:
- All requirements embedded as PMI (Product Manufacturing Information) in the model
- Semantic PMI preferred over polyline PMI for downstream automation
- Model must include complete GD&T, notes, and material callouts
- Drawing may still be required for customer deliverables

### Drawing Notes Checklist
Every drawing should include (as applicable):
- [ ] Material specification (AMS, ASTM, MIL-spec)
- [ ] Heat treat condition/temper
- [ ] Surface finish requirements
- [ ] Special process callouts (per NADCAP-approved sources)
- [ ] Key characteristic identification
- [ ] ITAR/export control marking (if applicable)
- [ ] Revision history
- [ ] Approval signatures

---

## Material Selection Compliance

### Specification Hierarchy
1. **Customer specification** — always takes precedence
2. **Prime specification** (Boeing BMS, Lockheed LMA, etc.)
3. **Industry specification** (AMS, ASTM)
4. **Federal/military specification** (MIL-spec, QQ-spec)

### DFARS Specialty Metals (252.225-7009)
For DoD contracts, specialty metals must be melted or produced in the US or qualifying countries:

**Specialty metals include:**
- Steel with max carbon > 0.30% and alloying elements ≥ 5%
- Metal alloys of nickel, iron-nickel, cobalt
- Titanium and titanium alloys
- Zirconium and zirconium alloys

**Compliance:** Verify material certifications include melt source country of origin.

### Common Aerospace Materials Quick Reference

| Material | Common Spec | Typical Use |
|----------|------------|-------------|
| Ti-6Al-4V | AMS 4911 (sheet), AMS 4928 (bar) | Structural, high strength-to-weight |
| 17-4 PH SS | AMS 5643 | Fasteners, fittings, moderate corrosion |
| 15-5 PH SS | AMS 5659 | Similar to 17-4, better toughness |
| 4340 Steel | AMS 6414 | Landing gear, high-strength structural |
| 7075-T6 Al | AMS 4078 (sheet), AMS 4122 (bar) | Structural aluminum, high strength |
| 6061-T6 Al | AMS 4027 | General purpose aluminum |
| Inconel 718 | AMS 5662 (bar), AMS 5663 | High-temp, turbine components |
| A286 | AMS 5731 (bar) | High-temp fasteners |

---

## ITAR Technical Data Controls

When working on defense programs:

- **All drawings, models, and specifications are ITAR-controlled technical data**
- Mark all documents: "This document contains technical data controlled under ITAR. Export or disclosure to foreign persons requires prior authorization from the U.S. Department of State."
- Store on ITAR-compliant systems only (see NIST 800-171 for CUI handling)
- Do not share via uncontrolled email, cloud storage, or public repositories
- Foreign national access requires an approved Technology Control Plan or export license
- Destruction must follow documented media sanitization procedures

---

## Quality Gates for Design

### Preliminary Design Review (PDR)
**Entry criteria:**
- [ ] Design inputs documented and approved
- [ ] Preliminary DFMEA started
- [ ] Material trade study complete
- [ ] Preliminary layout/concept drawings available

**Exit criteria:**
- [ ] Design concept approved
- [ ] Key characteristics identified
- [ ] Risk items documented with mitigation plans
- [ ] Action items assigned and tracked

### Critical Design Review (CDR)
**Entry criteria:**
- [ ] DFMEA complete (all high-RPN items actioned)
- [ ] Detail drawings/models complete
- [ ] DVP&R drafted with all verification methods identified
- [ ] Tolerance analysis complete for critical interfaces
- [ ] Material specifications selected and documented

**Exit criteria:**
- [ ] Design approved for manufacturing release
- [ ] Configuration baseline established
- [ ] Manufacturing feasibility confirmed (consult Ardjet)
- [ ] FAI requirements defined
- [ ] All action items from PDR closed or dispositioned

---

## Cross-References

| Topic | Consult |
|-------|---------|
| Material sourcing & supplier qualification | Ardjet (Manufacturing Planning) |
| Process capability for tolerances | Ardjet (Manufacturing Planning) |
| Inspection methods and FAI execution | Dolores (QA/RCCA) |
| Contract requirements and data rights | Tyrant (Contracts) |
| ITAR classification questions | Isis (Audit Compliance) |
| Production feasibility concerns | Ardjet + Aumaan (Manufacturing + Operations) |
| Feedback from production issues | Pharsti (Knowledge Steward) via AS9145 Phase 5 |

---

## Reference Materials
- `playbook/reference/aerospace-standards-framework.md` — Full standards inventory
- `playbook/reference/org-structure-v2.md` — Ender roles and responsibilities
