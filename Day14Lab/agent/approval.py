from langgraph.types import interrupt


def request_approval(tool_name: str, tool_args: dict) -> bool:
    decision = interrupt({
        "type": "approval_required",
        "tool": tool_name,
        "arguments": tool_args,
        "message": f"Do you approve execution of {tool_name}?"
    })

    return decision.get("approved", False)