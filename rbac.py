"""KRICHVORA — Role-Based Access Control (Phase 2 Section 12, FR-17).

Enforces least-privilege authorization across business and individual workspaces.
Roles do not imply unrestricted access by default.
"""

from __future__ import annotations

ROLE_LABELS: dict[str, str] = {
    "owner": "Organization Owner",
    "admin": "Administrator",
    "manager": "Manager",
    "member": "Member",
    "reviewer": "Reviewer / Approver",
}

PERMISSIONS_MATRIX: dict[str, set[str]] = {
    "owner": {
        "manage_workspace",
        "manage_members",
        "manage_integrations",
        "manage_knowledge",
        "create_agent",
        "share_agent",
        "delete_agent",
        "run_mission",
        "approve_mission",
        "view_audit",
        "view_analytics",
        "export_deliverable",
        "manage_model_policy",
    },
    "admin": {
        "manage_members",
        "manage_integrations",
        "manage_knowledge",
        "create_agent",
        "share_agent",
        "delete_agent",
        "run_mission",
        "approve_mission",
        "view_audit",
        "view_analytics",
        "export_deliverable",
        "manage_model_policy",
    },
    "manager": {
        "manage_knowledge",
        "create_agent",
        "share_agent",
        "run_mission",
        "approve_mission",
        "view_audit",
        "view_analytics",
        "export_deliverable",
    },
    "member": {
        "create_agent",
        "run_mission",
        "export_deliverable",
    },
    "reviewer": {
        "approve_mission",
        "view_audit",
        "export_deliverable",
    },
}


def has_permission(role: str | None, permission: str) -> bool:
    if not role:
        return False
    return permission in PERMISSIONS_MATRIX.get(role.lower().strip(), set())


def list_permissions(role: str | None) -> list[str]:
    if not role:
        return []
    return sorted(PERMISSIONS_MATRIX.get(role.lower().strip(), set()))


def is_valid_role(role: str) -> bool:
    return role.lower().strip() in ROLE_LABELS
