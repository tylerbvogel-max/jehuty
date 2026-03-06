# ⚠️ ARCHIVED — Open Tickets Dashboard

> **This file is archived as of 2026-02-28.** The ticket dashboard has moved to the UI.
> **View tickets via:** UI Ticket Queue (http://localhost:3000/tickets) or API (`GET /tickets/`).
> **Do NOT update this file.**

**Historical Purpose:** At-a-glance view of all active tickets, blockers, and SLA status.
**Status:** ARCHIVED — retained for historical reference only.

---

## Summary

| Metric | Count |
|--------|-------|
| **Total Open** | 4 |
| **Critical** | 0 |
| **High** | 3 |
| **Medium** | 1 |
| **Low** | 0 |
| **SLA Violations** | 0 |
| **Escalated** | 0 |

---

## Active Tickets

### Critical & High Priority

| ID | Type | From → To | Title | Priority | Waiting | SLA Deadline | Status |
|----|------|-----------|-------|----------|---------|--------------|--------|
| TKT-003 | REQUEST | Ardjet → Testament | Design dynamic model scaling strategy | HIGH | 0h | 2026-02-26 08:35 AM | OPEN |
| TKT-004 | REQUEST | Zakat → Inhert | Implement SAM.gov Opportunity Radar | HIGH | 0h | 2026-03-01 | OPEN |
| TKT-001 | DECISION | Jehuty → Anubis | Approve ticket system adoption | HIGH | 0h | 2026-02-26 12:40 AM | OPEN |

### Medium & Low Priority

| ID | Type | From → To | Title | Priority | Waiting | SLA Deadline | Status |
|----|------|-----------|-------|----------|---------|--------------|--------|
| TKT-002 | REVIEW | Jehuty → Neith | Review ticket system for gaps | MEDIUM | 0h | 2026-02-26 12:45 PM | OPEN |

---

### Engineer (Inhert)
| ID | Type | From | Priority | Waiting | SLA |
|----|------|------|----------|---------|-----|
| TKT-004 | REQUEST | Zakat | HIGH | 0h | 12h |

## Blocking Graph

```
TKT-004 (SAM.gov Opportunity Radar) blocks: BD pipeline automation
  └─ Growth (Zakat) awaiting: working API integration + daily digest
  └─ No external dependencies — SAM.gov API is free, httpx already installed

TKT-003 (Ender Resources planning) blocks: Engineer & QA
  └─ CTO awaiting: Architecture for dynamic model scaling
  └─ Engineer (Inhert) will implement once plan approved
  └─ QA (Dolores) will test once implementation ready

TKT-001 (CEO approval) blocks: org-wide ticket system adoption
  └─ TKT-002 (Critic review) is independent but related
```

---

## Tickets by Ender (Who Owes What)

### Ender Resources (Testament)
| ID | Type | From | Priority | Waiting | SLA |
|----|------|------|----------|---------|-----|
| TKT-003 | REQUEST | Ardjet | HIGH | 0h | 12h |

### CEO (Anubis)
| ID | Type | From | Priority | Waiting | SLA |
|----|------|------|----------|---------|-----|
| TKT-001 | DECISION | Jehuty | HIGH | 0h | 12h |

### Critic (Neith)
| ID | Type | From | Priority | Waiting | SLA |
|----|------|------|----------|---------|-----|
| TKT-002 | REVIEW | Jehuty | MEDIUM | 0h | 24h |

---

## SLA Violations

| ID | From → To | Priority | SLA Deadline | Overdue By | Status |
|----|-----------|----------|--------------|------------|--------|
| _(none)_ | | | | | |

---

## Recently Closed (Last 7 Days)

| ID | Type | From → To | Title | Closed | Outcome |
|----|------|-----------|-------|--------|---------|
| _(none yet)_ | | | | | |

---

## Notes for Orchestrator

- **Daily check:** Scan TICKET_LOG.md for new tickets, update this dashboard
- **SLA check:** Any tickets past deadline? Escalate if SLA + 4h grace exceeded
- **Inbox sync:** Update `agents/{role}/memory/inbox.md` for Enders with new tickets
- **Blocking graph:** Update when dependencies change

---

**Source of Truth:** `playbook/coordination/TICKET_LOG.md`
**Workflow Reference:** `playbook/coordination/TICKET_WORKFLOW.md`
