
import os
import asyncio
from typing import Literal
from dotenv import load_dotenv
from pydantic import BaseModel
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = "gemini-3.5-flash-lite"

class RequestRoute(BaseModel):
    category: Literal["billing", "tech", "other"]

import asyncio
from google.genai.errors import ServerError

async def ask_gemini(prompt, response_schema=None):
    response = await client.aio.models.generate_content(
        model=MODEL,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": response_schema
        } if response_schema else None
    )

    return response.text
    for attempt in range(3):
        try:
            response = await client.aio.models.generate_content(
                model=MODEL,
                contents=prompt
            )
            return response.text

        except ServerError:
            if attempt == 2:
                raise

            await asyncio.sleep(5 * (attempt + 1))
async def classify_request(request):
    prompt = f"""
    Classify this request into billing, tech, or other.
    Return the category only using the required schema.
    Request: {request}
    """
    result = await ask_gemini(prompt, RequestRoute)
    return RequestRoute.model_validate_json(result)

HANDLERS = {
    "billing": "You are a billing support specialist. Focus on payments, invoices and refunds.",
    "tech": "You are a technical support specialist. Focus on software errors and troubleshooting.",
    "other": "You are a general customer support specialist. Handle general customer queries."
}

async def handler(prompt, request, task):
    full_prompt = f"""
    {prompt}
    Customer request: {request}
    Task: {task}
    Provide a clear and helpful response.
    """
    return await ask_gemini(full_prompt)

async def main():
    request = input("Enter customer request: ")

    route = await classify_request(request)
    print("\nPredicted Category:", route.category)

    selected_prompt = HANDLERS[route.category]

    analysis, recommendation = await asyncio.gather(
        handler(selected_prompt, request, "Analyze the customer's issue."),
        handler(selected_prompt, request, "Recommend an appropriate action.")
    )

    print("\nHandler 1 - Analysis:", analysis)
    print("\nHandler 2 - Recommendation:", recommendation)

    output = f"""
    Customer Request: {request}
    Category: {route.category}

    Analysis:
    {analysis}

    Recommendation:
    {recommendation}
    """

    with open("activity3_output.txt", "w", encoding="utf-8") as file:
        file.write(output)

    print("\nActivity output saved to activity3_output.txt")

asyncio.run(main())
