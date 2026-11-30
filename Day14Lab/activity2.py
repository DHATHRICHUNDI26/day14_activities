
import os
from typing import TypedDict, Annotated

from dotenv import load_dotenv
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

load_dotenv()

@tool
def calculator(a: float, b: float) -> float:
    """Add two numbers."""
    return a + b

tools = [calculator]

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=os.getenv("GEMINI_API_KEY")
).bind_tools(tools)

class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

def chatbot(state: AgentState):
    response = llm.invoke(state["messages"])
    print("\nLLM:", response.content)
    return {"messages": [response]}

def route_tools(state: AgentState):
    last_message = state["messages"][-1]
    if last_message.tool_calls:
        print("Action:", last_message.tool_calls)
        return "tools"
    print("Final Answer:", last_message.content)
    return END

builder = StateGraph(AgentState)

builder.add_node("chatbot", chatbot)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "chatbot")
builder.add_conditional_edges(
    "chatbot",
    route_tools,
    {"tools": "tools", END: END}
)
builder.add_edge("tools", "chatbot")

graph = builder.compile()

result = graph.invoke(
    {"messages": [
        HumanMessage(
            content="Use the calculator tool to calculate 25 + 35."
        )
    ]},
    config={"recursion_limit": 12}
)
