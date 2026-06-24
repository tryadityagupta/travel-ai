## 3a. LLM Layer Part 1 ##
# extracts info

import json
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=api_key)


def extract_preferences(text: str):
    prompt = f"""
You are extracting travel preferences from user input.

Your job:
- Identify user interests
- Group them into meaningful travel categories

Extract:
- interests
- destination (if mentioned)
- duration (number of days if mentioned)

Return JSON:
{{
        "interests": [...],
    "destination": "...",
    "days": number
}}

Examples of categories:
- food
- adventure
- culture
- relaxation
- nature
- nightlife
- wildlife

Rules:
- Assume input is in English only
- Ignore any non-English words or unclear text
- Convert specific activities into broader categories
  Example:
    swimming → water activities
    temples → culture
    bike riding → adventure

- If input is unclear or noisy, return empty list

Return ONLY JSON.

Example:
Input: I like swimming and bike rides
Output: {{"interests": ["water activities", "adventure"]}}

Sentence:
{text}
"""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    content = response.choices[0].message.content

    print("LLM raw output:", content)

    content = content.replace("```json", "").replace("```", "").strip()
    data = json.loads(content)

    return data
