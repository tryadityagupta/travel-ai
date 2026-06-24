import pyttsx3
import re

engine = pyttsx3.init()


def clean_text(text: str):
    text = re.sub(r"[#*`]", "", text)

    text = text.replace("-", "")

    text = re.sub(r"\n+", "\n", text)

    return text


def speak(text):
    text = clean_text(text)
    engine.say(text)
    engine.runAndWait()
