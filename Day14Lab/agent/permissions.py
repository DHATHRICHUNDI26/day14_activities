from typing import Literal

TOOL_PERMISSIONS = {
    "check_ticket_tool": "read",
    "reset_password_tool": "write",
    "create_ticket_tool": "write",
}


def get_permission(tool_name: str) -> Literal["read", "write", "deny"]:
    return TOOL_PERMISSIONS.get(tool_name, "deny")


def requires_approval(tool_name: str) -> bool:
    return get_permission(tool_name) == "write"