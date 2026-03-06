"""Role registry — single source of truth for all Ender roles.

Adding a new role? Add it here. Everything else derives from this file:
- schemas.py imports VALID_ROLES for API validation
- agent_service.py imports ROLE_DISPLAY and ROLE_NAMES for UI/prompt building
- Frontend ROLE_LABELS/ROLE_NAMES in api.ts should mirror this (manual sync for now)
"""

# Role key → display title (shown in UI and system prompts)
ROLE_DISPLAY: dict[str, str] = {
    "ceo": "Vision Coherence Officer",
    "cto": "Manufacturing Planning",
    "pm": "Product Manager",
    "engineer": "Prototype Design",
    "qa": "QA / RCCA",
    "designer": "Designer",
    "growth": "Bids & Business Development",
    "sales": "Contracts",
    "ops-finance": "Audit Compliance",
    "critic": "Conflict Resolution",
    "researcher": "Knowledge Steward",
    "orchestrator": "Operations",
    "dispatcher": "Jehuty Dispatcher",
    "agent-resources": "Resource Allocation",
}

# Role key → Ender name (character name used in prompts and UI)
ROLE_NAMES: dict[str, str] = {
    "ceo": "Anubis",
    "cto": "Ardjet",
    "pm": "Nephtis",
    "engineer": "Inhert",
    "qa": "Dolores",
    "designer": "Hathor",
    "growth": "Zakat",
    "sales": "Tyrant",
    "ops-finance": "Isis",
    "critic": "Neith",
    "researcher": "Pharsti",
    "orchestrator": "Aumaan",
    "dispatcher": "Jehuty",
    "agent-resources": "Testament",
}

# Derived: list of valid role keys (used for API validation)
VALID_ROLES: list[str] = list(ROLE_DISPLAY.keys())
