from langchain_core.messages import ToolMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import ToolMessage
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt

from agent.permissions import get_permission, requires_approval
from agent.state import AgentState
from agent.registered_tools import IT_TOOLS

from config import MODEL, API_KEY


# Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model=MODEL,
    google_api_key=API_KEY,
    temperature=0
)

llm_with_tools = llm.bind_tools(IT_TOOLS)


# Agent node

def agent_node(state: AgentState):
    response = llm_with_tools.invoke(state["messages"])

    return {
        "messages": [response],
        "trajectory": [{
            "event": "agent_response",
            "tool_calls": [
                {
                    "name": call["name"],
                    "arguments": call["args"]
                }
                for call in response.tool_calls
            ]
        }]
    }



# Route after agent response
def route_after_agent(state: AgentState):
    last_message = state["messages"][-1]

    if last_message.tool_calls:
        return "guardrail"

    return END


# Guardrail node
def guardrail_node(state: AgentState):
    last_message = state["messages"][-1]
    tool_calls = last_message.tool_calls

    # Allow only one tool call at a time
    if len(tool_calls) != 1:
        return {
            "approved": False,
            "messages": [
                ToolMessage(
                    content="Multiple tool calls are not allowed.",
                    tool_call_id=call["id"]
                )
                for call in tool_calls
            ]
        }

    call = tool_calls[0]
    tool_name = call["name"]
    tool_args = call["args"]

    # Check permission
    permission = get_permission(tool_name)

    if permission == "deny":
        return {
            "approved": False,
            "messages": [
                ToolMessage(
                    content="Access denied: unknown tool.",
                    tool_call_id=call["id"]
                )
            ]
        }

    # Check maximum tool execution limit
    if state["tool_steps"] >= state["max_tool_steps"]:
        return {
            "approved": False,
            "messages": [
                ToolMessage(
                    content="Tool execution limit reached.",
                    tool_call_id=call["id"]
                )
            ]
        }

    # Human approval for write operations
    if requires_approval(tool_name):

        approval = interrupt({
            "type": "approval_required",
            "tool": tool_name,
            "arguments": tool_args,
            "message": f"Do you approve execution of {tool_name}?"
        })

        if not approval.get("approved", False):
            return {
                "approved": False,
                "messages": [
                    ToolMessage(
                        content="Operation rejected by human approval.",
                        tool_call_id=call["id"]
                    )
                ]
            }

    # Approve tool execution
    return {
    "approved": True,
    "tool_steps": state["tool_steps"] + 1,
    "trajectory": [{
        "event": "tool_approved",
        "tool": tool_name,
        "arguments": tool_args,
        "step": state["tool_steps"] + 1
    }]
}

def log_tool_results(state: AgentState):
    tool_messages = [
        message
        for message in state["messages"]
        if isinstance(message, ToolMessage)
    ]

    return {
        "trajectory": [
            {
                "event": "tool_result",
                "tool": message.name,
                "result": str(message.content)
            }
            for message in tool_messages[-1:]
        ]
    }


# Route after guardrail
def route_after_guardrail(state: AgentState):
    if state["approved"]:
        return "tools"

    return "agent"


# Build graph

def build_graph():

    builder = StateGraph(AgentState)

    # Register all nodes
    builder.add_node("agent", agent_node)
    builder.add_node("guardrail", guardrail_node)
    builder.add_node("tools", ToolNode(IT_TOOLS))
    builder.add_node("log_tool_results", log_tool_results)

    # Starting point
    builder.add_edge(START, "agent")

    # Route after Gemini response
    builder.add_conditional_edges(
        "agent",
        route_after_agent,
        {
            "guardrail": "guardrail",
            END: END
        }
    )

    # Route after guardrail decision
    builder.add_conditional_edges(
        "guardrail",
        route_after_guardrail,
        {
            "tools": "tools",
            "agent": "agent"
        }
    )

    # Tool execution and logging
    builder.add_edge("tools", "log_tool_results")
    builder.add_edge("log_tool_results", "agent")

    # Enable checkpointing
    checkpointer = MemorySaver()

    return builder.compile(checkpointer=checkpointer)


# Compile graph
app = build_graph()
