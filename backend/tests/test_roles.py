"""Tests for the roles registry (backend/app/roles.py)."""
from app.roles import ROLE_DISPLAY, ROLE_NAMES, VALID_ROLES


def test_valid_roles_matches_display_keys():
    """VALID_ROLES should be exactly the keys of ROLE_DISPLAY."""
    assert set(VALID_ROLES) == set(ROLE_DISPLAY.keys())


def test_valid_roles_matches_names_keys():
    """Every role with a display name should also have an Ender name."""
    assert set(ROLE_DISPLAY.keys()) == set(ROLE_NAMES.keys())


def test_core_roles_present():
    """The essential roles must exist."""
    for role in ("ceo", "cto", "pm", "engineer", "qa", "designer"):
        assert role in VALID_ROLES, f"Missing core role: {role}"


def test_role_names_are_nonempty():
    """Every Ender name should be a non-empty string."""
    for role, name in ROLE_NAMES.items():
        assert isinstance(name, str) and len(name) > 0, f"Bad name for {role}"


def test_role_display_are_nonempty():
    """Every display label should be a non-empty string."""
    for role, label in ROLE_DISPLAY.items():
        assert isinstance(label, str) and len(label) > 0, f"Bad label for {role}"
