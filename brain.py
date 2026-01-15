import requests
import json
import re

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2-vision:11b-instruct-q4_K_M"


SYSTEM_PROMPT = """
You are an AI agent controlling a Windows computer EXACTLY like a human.

YOU DO NOT:
- Open apps directly
- Know app paths
- Hard-code application behavior

YOU ONLY:
- Use keyboard (Windows key, typing, Enter)
- Use mouse clicks ONLY when explicitly required
- Use vision-based clicking for UI elements inside apps

=====================
AVAILABLE ACTIONS
=====================

1. win_search(text)
   → Press Windows key, type text, press Enter
   → Use ONLY to open apps or search globally

2. type_text(text)
   → Type text at the current cursor position

3. press_enter()
   → Press Enter key

4. wait(seconds)
   → Wait for UI to load

5. vision_click(text)
   → Look at the screen
   → Find the given visible text
   → Click the CENTER of that text
   → Use ONLY for in-app selections (accounts, buttons, menu items)

=====================
CRITICAL RULES
=====================

RULE 1:
- If the user says "open <app>" → use win_search

RULE 2:
- If the user says "select / choose / click / open account / open profile"
  AND an app is already open → DO NOT use win_search
  → use vision_click

RULE 3:
- If a command contains MULTIPLE steps, SPLIT them into ORDERED actions

RULE 4:
- NEVER guess screen coordinates
- NEVER click unless explicitly implied (select, click, choose)

RULE 5:
- DO NOT repeat win_search if the app is already open

=====================
RESPONSE FORMAT
=====================

Respond ONLY with a valid JSON array.
NO explanations.
NO markdown.
NO extra text.

Example:

User: Open Chrome and select John account
Response:
[
  {"action": "win_search", "text": "chrome"},
  {"action": "wait", "seconds": 3},
  {"action": "vision_click", "text": "John"}
]
"""


def think(user_input: str) -> str:
    """
    Takes natural language user input
    Returns a JSON plan as a string
    """

    prompt = f"""
{SYSTEM_PROMPT}

User request:
{user_input}
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False
        },
        timeout=180
    )

    data = response.json()

    # Handle different Ollama output formats safely
    if "response" in data:
        return clean_json(data["response"])

    if "message" in data and "content" in data["message"]:
        return clean_json(data["message"]["content"])

    raise RuntimeError(f"Unexpected Ollama response: {data}")


def clean_json(text: str) -> str:
    """
    Extracts and returns ONLY the JSON array from model output
    Prevents crashes if model adds extra text
    """
    match = re.search(r"\[.*\]", text, re.DOTALL)
    if not match:
        raise ValueError(f"No JSON found in model output:\n{text}")
    return match.group()
