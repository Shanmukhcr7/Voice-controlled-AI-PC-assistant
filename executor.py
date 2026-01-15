import json
import re
from tools import *
from vision import find_text_coordinates


def extract_json(text):
    match = re.search(r"\[.*\]", text, re.DOTALL)
    if not match:
        raise ValueError("No JSON found")
    return json.loads(match.group())


def execute(plan_text):
    try:
        actions = extract_json(plan_text)
    except Exception:
        print("❌ Invalid AI output:\n", plan_text)
        return

    for action in actions:
        act = action.get("action")

        try:
            if act == "win_search":
                win_search(action["text"])

            elif act == "type_text":
                type_text(action["text"])

            elif act == "press_enter":
                press_enter()

            elif act == "wait":
                wait(action["seconds"])

            elif act == "vision_click":
                screenshot = action.get("screenshot")
                target = action.get("text")

                if not screenshot:
                    print("⚠️ No screenshot provided for vision_click")
                    continue

                print(f"👁️ Looking for text: {target}")
                coords = find_text_coordinates(screenshot, target)

                if not coords:
                    print(f"❌ Could not find '{target}' on screen")
                    continue

                x, y = coords
                safe_click(x, y)

        except Exception as e:
            print("⚠️ Action failed:", e)
