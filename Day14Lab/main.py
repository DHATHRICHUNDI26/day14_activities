from langchain_core.messages import HumanMessage
from langgraph.types import Command
import asyncio
from agent.graph import app
import warnings

warnings.filterwarnings(
    "ignore",
    message="Model .* uses fixed sampling defaults.*",
    category=UserWarning
)


async def run_agent():
    user_request = input("\nEnter your IT request: ")

    config = {
        "configurable": {
            "thread_id": "it-agent-session-1"
        }
    }

    initial_state = {
        "messages": [HumanMessage(content=user_request)],
        "tool_steps": 0,
        "max_tool_steps": 5,
        "approved": False,
        "trajectory": []
    }

    try:
        result = await asyncio.wait_for(
            app.ainvoke(initial_state, config=config),
            timeout=30
        )

        # Handle approval interruptions
        while "__interrupt__" in result:
            for interruption in result["__interrupt__"]:
                print("\nAPPROVAL REQUIRED")
                print(interruption.value)

            decision = input("\nApprove this operation? (yes/no): ")
            approved = decision.strip().lower() == "yes"

            result = await asyncio.wait_for(
                app.ainvoke(
                    Command(resume={"approved": approved}),
                    config=config
                ),
                timeout=30
            )

    except asyncio.TimeoutError:
        print("\nAgent execution timed out (30 seconds).")
        return

    # Display final response
    last_message = result["messages"][-1]
    content = last_message.content

    if isinstance(content, list):
        content = "\n".join(
            item.get("text", "")
            for item in content
            if isinstance(item, dict) and item.get("type") == "text"
        )

    print("\nAgent:", content)

    # Display trajectory
    print("\nAGENT TRAJECTORY")

    for event in result["trajectory"]:
        print(event)


if __name__ == "__main__":
    asyncio.run(run_agent())



