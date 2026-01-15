from voice import listen
from brain import think
from executor import execute
from tools import take_screenshot
import pyttsx3
import time
import json
import re

engine = pyttsx3.init()
engine.setProperty("rate", 180)

def speak(text):
    print("ASSISTANT:", text)
    engine.say(text)
    engine.runAndWait()


def is_ui_action(plan_text):
    """
    Checks if the plan includes vision-based actions
    """
    return "vision_click" in plan_text


def parse_actions(plan_text):
    """
    Extract JSON safely
    """
    match = re.search(r"\[.*\]", plan_text, re.DOTALL)
    if not match:
        return []
    return json.loads(match.group())


# ---- START ASSISTANT ----
speak("Hello. I am ready.")

while True:
    # 1️⃣ LISTEN
    command = listen()

    if not command.strip():
        continue

    print("USER:", command)
    speak(f"I heard: {command}")

    # 2️⃣ THINK
    speak("Thinking...")
    time.sleep(0.4)

    plan_text = think(command)
    print("AI PLAN:", plan_text)

    actions = parse_actions(plan_text)

    if not actions:
        speak("I could not understand that. Please try again.")
        continue

    # 3️⃣ EXECUTE STEP BY STEP
    step_count = len(actions)
    speak(f"I will perform {step_count} step{'s' if step_count > 1 else ''}.")

    for i, action in enumerate(actions, start=1):
        act_type = action.get("action")

        speak(f"Step {i}.")

        # If vision is needed, capture screen before executing
        if act_type == "vision_click":
            speak("I am looking at the screen.")
            screenshot_path = take_screenshot()
            action["screenshot"] = screenshot_path

        execute(json.dumps([action]))
        time.sleep(0.8)

    # 4️⃣ DONE
    speak("Done. What would you like to do next?")
