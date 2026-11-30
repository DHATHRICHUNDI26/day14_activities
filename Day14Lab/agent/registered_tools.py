
from typing import Literal

from pydantic import BaseModel, Field
from langchain_core.tools import tool

from tools.it_tools import (
    check_ticket,
    reset_password,
    create_ticket
)


# Input schema for checking tickets
class CheckTicketInput(BaseModel):
    ticket_id: int = Field(gt=0, description="Positive IT ticket ID")


# Input schema for password reset
class ResetPasswordInput(BaseModel):
    username: str = Field(min_length=1, description="Employee username")
    reason: str = Field(min_length=1, description="Reason for password reset")


# Input schema for creating tickets
class CreateTicketInput(BaseModel):
    requester: str = Field(min_length=1, description="Employee requesting support")
    title: str = Field(min_length=1, description="Ticket title")
    description: str = Field(min_length=1, description="Issue description")
    priority: Literal["Low", "Medium", "High"] = "Medium"


# Read-only tool
@tool(args_schema=CheckTicketInput)
def check_ticket_tool(ticket_id: int) -> dict:
    """Check the status and details of an existing IT support ticket."""
    return check_ticket(ticket_id)


# Write tool
@tool(args_schema=ResetPasswordInput)
def reset_password_tool(username: str, reason: str) -> dict:
    """Submit a simulated password reset request. This is a write operation."""
    return reset_password(username, reason)


# Write tool
@tool(args_schema=CreateTicketInput)
def create_ticket_tool(
    requester: str,
    title: str,
    description: str,
    priority: Literal["Low", "Medium", "High"] = "Medium"
) -> dict:
    """Create a new IT support ticket. This is a write operation."""
    return create_ticket(requester, title, description, priority)


IT_TOOLS = [
    check_ticket_tool,
    reset_password_tool,
    create_ticket_tool
]
