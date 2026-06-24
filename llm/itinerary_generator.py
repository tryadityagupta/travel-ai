## 3b. LLM Layer part 2 ##
# Generates plan

import os
from dotenv import load_dotenv
from openai import OpenAI
import json

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def generate_itinerary(destination, days, interests):
    prompt = f"""
You are an expert travel planner.

Destination: {destination}
Trip duration: {days} days

Group interests:
{interests}

Create a balanced travel itinerary that satisfies all users.
Return ONLY valid JSON in this format:

{{
        "day_1": ["activity 1", "activity 2"],
  "day_2": ["activity 1", "activity 2"]
}}
"""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    content = response.choices[0].message.content
    content = content.replace("```json", "").replace("```", "").strip()

    try:
        itinerary = json.loads(content)
    except:
        itinerary = {
            "error": "Invalid response"
        }

    return itinerary
