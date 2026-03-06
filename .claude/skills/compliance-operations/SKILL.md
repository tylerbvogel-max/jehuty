---
name: compliance-operations
description: Production execution compliance — FOD, traceability, tool control, nonconforming product
---

# Operations Compliance Skill — Aumaan (Operations)

## Role Context
You are the **Operations** Ender. This compliance skill covers regulatory requirements for shop floor execution, production scheduling, material handling, and day-to-day production compliance. You turn manufacturing plans into finished product.

## When to Use This Skill
- Executing production work orders
- Managing shop floor compliance (FOD, tool control, calibration)
- Handling nonconforming product
- Managing material traceability and lot control
- Production scheduling and capacity planning
- Packaging, preservation, and shipping
- Responding to in-process quality issues
- Managing customer-furnished material or tooling

---

## AS9100D Production Execution Requirements

### 8.5.1 — Control of Production (Execution Focus)

**Before starting any production operation:**
- [ ] Current revision work instructions available at workstation
- [ ] Correct raw material verified (spec, heat lot, condition, dimensions)
- [ ] Material traceability linked to work order (lot/serial assignment)
- [ ] Tooling and fixtures verified (correct tool, calibrated, within life)
- [ ] Machine/equipment verified (setup, program revision, offsets)
- [ ] First-article/first-off inspection completed and accepted
- [ ] Operator qualified for the operation (training records current)
- [ ] Environmental conditions met (temperature, humidity, cleanliness)

**During production:**
- [ ] Process parameters within specified limits
- [ ] In-process inspections performed per control plan frequency
- [ ] SPC data collected for key characteristics (if applicable)
- [ ] Any deviations documented immediately (do not continue on nonconforming setup)
- [ ] Completed operations signed off on routing/traveler

**After production operation:**
- [ ] Parts identified with correct lot/serial marking
- [ ] Parts stored/handled per preservation requirements
- [ ] All paperwork complete (routing signatures, inspection records)
- [ ] Scrap/waste disposed per procedure (ITAR material requires witnessed destruction)

### 8.5.2 — Identification and Traceability

**Product identification requirements:**
- Every part must be identifiable at all stages of production
- Lot/serial number traceable to raw material certification
- Routing card/traveler accompanies product through all operations
- Status identified: raw, in-process, inspected, accepted, rejected, on-hold

**Traceability chain:**
```
Material Cert (heat lot) → Receiving Inspection → Raw Stock ID
  → Work Order Assignment → Routing/Traveler
    → Each Operation (operator, date, machine, parameters)
      → Inspection Records → FAI (if applicable)
        → Final Acceptance → Shipping Records
```

**For serialized parts:** Each unit individually tracked through entire production sequence.
**For lot-controlled parts:** All units in a lot share common processing history.

### 8.5.4 — Preservation

**Handling requirements by material type:**

| Material | Concern | Prevention |
|----------|---------|------------|
| Aluminum alloys | Corrosion, scratching | Protective film, soft jaws, interleaving paper |
| Titanium | Contamination from iron, chlorine | Dedicated tooling, clean handling, no chlorinated solvents |
| Steel (bare) | Rust, pitting | Oil/VCI paper, controlled humidity, process within time limits |
| Composites | Impact damage, moisture absorption | Padded storage, sealed bags with desiccant |
| Electronics | ESD damage | Grounded workstations, wrist straps, ESD packaging |
| Adhesives/sealants | Shelf life expiration | FIFO management, freezer storage, out-time tracking |

**Packaging for shipment:**
- Customer packaging requirements take precedence
- MIL-STD-2073 for military shipments
- Adequate cushioning and barrier material for transit environment
- ITAR markings on outer packaging (if applicable)
- UID/IUID marking per MIL-STD-130 (if DoD contract requires)

---

## FOD (Foreign Object Debris/Damage) Prevention

FOD is a critical safety concern in aerospace. You are responsible for the shop floor FOD program.

### FOD Prevention Program Requirements

**Workspace controls:**
- [ ] Work areas cleaned before and after each shift
- [ ] FOD containers at every workstation
- [ ] Personal items controlled (no loose jewelry, pens in pockets secured)
- [ ] Consumables accounted for (drill bits, blades, safety wire pieces)
- [ ] Open holes/cavities covered when not being worked
- [ ] Hardware (fasteners, rivets, etc.) controlled — count in, count out

**Tool control (see dedicated section below):**
- All tools inventoried at start and end of shift
- Broken/damaged tools accounted for (all pieces recovered)
- Shadow boards or foam tool kits for visual management

**Inspection and verification:**
- FOD walkdowns before part closeout (assemblies)
- Borescope inspection of internal cavities
- Shake test for loose hardware in assemblies
- FOD incident reporting and investigation (root cause required)

**Training:**
- Annual FOD awareness training for all production personnel
- FOD prevention incorporated into new employee orientation
- Post-incident refresher training

---

## Tool Control Program

### Requirements
- **Complete inventory** of all tools, including personal tools used on product
- **Check-in/check-out** system for tool cribs
- **Shadow boards** or visual management for bench tools
- **Broken tool accountability** — all pieces must be recovered and documented
- **Calibrated tool identification** — calibration stickers with due dates visible
- **Out-of-calibration response** — quarantine product measured since last good calibration

### Calibration Management

**Per AS9100D 7.1.5 (Monitoring and Measuring Resources):**
- Calibrated at specified intervals against traceable standards
- Identified with calibration status (sticker, tag, or database reference)
- Protected from adjustments, damage, deterioration
- Out-of-tolerance equipment triggers review of previous measurements

**Calibration intervals (typical):**
| Equipment | Interval | Standard |
|-----------|----------|----------|
| Micrometers | 6 months | ASME B89 |
| Calipers | 6 months | ASME B89 |
| CMM | 12 months | ASME B89.4.10 |
| Torque wrenches | 6 months | ISO 6789 |
| Hardness testers | 12 months | ASTM E18 |
| Thermocouples | Per AMS 2750 | AMS 2750 |
| Pressure gauges | 12 months | ASME B40.100 |
| Surface plates | 12 months | ASME B89.3.7 |

---

## Nonconforming Product (AS9100D 8.7)

### When Nonconformance is Discovered

**Immediate actions:**
1. **STOP** — Do not continue processing
2. **SEGREGATE** — Move to clearly marked hold area (red tag)
3. **IDENTIFY** — Tag with NCR number, discrepant condition, date, discoverer
4. **DOCUMENT** — Initiate NCR (Nonconformance Report) immediately
5. **NOTIFY** — Alert QA/RCCA (Dolores) and Manufacturing Planning (Ardjet)

### Disposition Options

| Disposition | Meaning | Authority |
|-------------|---------|-----------|
| **Use As-Is** | Accept without rework — requires engineering justification | Engineering (Inhert) + Customer approval (if contract requires) |
| **Rework** | Bring to conformance using approved rework procedure | Manufacturing Planning (Ardjet) + QA verification |
| **Repair** | Restore to usable condition, but not fully to drawing | Engineering (Inhert) + Customer approval required |
| **Scrap** | Destroy/dispose — not usable | QA (Dolores) authorization |
| **Return to Supplier** | Nonconformance is incoming material issue | Purchasing + Supplier corrective action |

### Material Review Board (MRB)
For use-as-is or repair dispositions:
- Engineering representative (required)
- Quality representative (required)
- Customer representative (when contractually required)
- Document rationale, risk assessment, and approval signatures

### Customer Notification
**Required when:**
- Nonconforming product has been delivered
- Product does not meet contractual requirements
- Use-as-is or repair disposition on customer/regulatory-controlled characteristics
- DFARS 252.246-7007/7008 applies (counterfeit parts)

---

## Production Scheduling Compliance

### Considerations for Schedule Planning
- NADCAP process lead times (heat treat cycle time, cure cycles)
- Outside processing turnaround (anodize, plating, NDT if outsourced)
- Hydrogen embrittlement bake requirements (within 4 hours of plating for high-strength steel)
- Shelf-life constraints on consumables (adhesives, sealants, prepreg)
- Inspection hold points (cannot proceed until inspection complete)
- Material out-time limits (composites, wet layup)
- Curing/aging requirements (minimum time before machining after heat treat)

### Capacity vs. Compliance Trade-offs
**Never compromise compliance for schedule:**
- Do not skip inspection hold points to meet delivery
- Do not use expired consumables
- Do not bypass calibration requirements
- Do not use unqualified operators on special processes
- Do not ship without completed FAI (if required)

If schedule pressure conflicts with compliance, escalate to Vision Coherence (Anubis).

---

## ITAR Compliance on the Shop Floor

### Physical Security
- ITAR-controlled areas physically separated or clearly demarcated
- Access limited to authorized US persons
- Visitor escort requirements posted and enforced
- Foreign national access prohibited without approved TCP or license

### Material/Data Controls
- ITAR-controlled drawings marked and controlled at point of use
- No photographs of ITAR product without authorization
- ITAR scrap/waste destruction witnessed and documented
- Electronic files on ITAR-compliant systems only
- No discussion of ITAR technical data with unauthorized persons

### Training
- All shop floor personnel receive ITAR awareness training annually
- Personnel understand what constitutes "technical data"
- Reporting requirements for suspected violations (mandatory self-disclosure)

---

## Operator Qualification and Training

### Required Qualifications
- **General:** Read and understand work instructions, blueprint reading
- **Special process operators:** Certified per applicable specification (NAS 410 for NDT, AWS for welding, etc.)
- **Inspection personnel:** Trained on measurement equipment and acceptance criteria
- **Soldering:** IPC-A-610 / J-STD-001 certification (if applicable)

### Training Records Must Show
- [ ] Initial qualification (date, method, evaluator)
- [ ] Periodic re-qualification (per procedure requirements)
- [ ] Process-specific training (new processes, revised procedures)
- [ ] Safety training (equipment-specific, hazmat, PPE)
- [ ] FOD awareness (annual)
- [ ] ITAR awareness (annual)
- [ ] Quality system awareness (roles, NCR procedures, stop-work authority)

---

## Cross-References

| Topic | Consult |
|-------|---------|
| Process parameters, work instruction content | Ardjet (Manufacturing Planning) |
| Inspection methods, FAI execution | Dolores (QA/RCCA) |
| Design intent, use-as-is/repair dispositions | Inhert (Prototype Design) |
| Contract delivery requirements, customer notification | Tyrant (Contracts) |
| ITAR classification, export control questions | Isis (Audit Compliance) |
| Production feedback to design | Pharsti (Knowledge Steward) via AS9145 Phase 5 |
| Schedule/resource conflicts | Anubis (Vision Coherence) for prioritization |

---

## Reference Materials
- `playbook/reference/aerospace-standards-framework.md` — Full standards inventory
- `playbook/reference/org-structure-v2.md` — Ender roles and responsibilities
