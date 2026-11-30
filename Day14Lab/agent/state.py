
from typing import TypedDict, Annotated
from langgraph.graph.message import add_messages
import operator


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    tool_steps: int
    max_tool_steps: int
    approved: bool
    trajectory: Annotated[list, operator.add]
