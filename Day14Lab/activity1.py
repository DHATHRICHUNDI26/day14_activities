
from google import genai
from google.genai import types
from dotenv import load_dotenv
import os

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def calculator(a: float, b: float) -> float:
    return a + b

tools = [calculator]

config = types.GenerateContentConfig(
    tools=tools
)

chat = client.chats.create(
    model="gemini-3.5-flash",
    config=config
)

def agent_loop(question):
    for step in range(5):
        response = chat.send_message(question)
        print(f"\nStep {step + 1}")

        if response.function_calls:
            for call in response.function_calls:
                print("Thought: Model requested a calculation")
                print("Action:", call.name, call.args)

                result = calculator(**call.args)
                print("Observation:", result)

                response = chat.send_message(
                    types.Part.from_function_response(
                        name=call.name,
                        response={"result": result}
                    )
                )

            if response.text:
                print("Final Answer:", response.text)
                return response.text

            question = "Continue based on the tool result."

        else:
            print("Final Answer:", response.text)
            return response.text

    print("Maximum steps reached.")
    return None

agent_loop(
    "Use the calculator tool to calculate 25 + 35. "
    "Do not calculate it mentally. Return the result."
)
