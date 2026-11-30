from agent.registered_tools import IT_TOOLS
result = IT_TOOLS[2].invoke({
    "requester": "john",
    "title": "Laptop not working",
    "description": "Laptop is not starting.",
    "priority": "High"
})

print(result)