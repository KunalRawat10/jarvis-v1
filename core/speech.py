import re
import pyttsx3

from config.settings import SPEECH_RATE
from core.logger import logger


def clean_text(text):
    """
    Remove Markdown and formatting before speaking.
    """

    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"\*(.*?)\*", r"\1", text)
    text = re.sub(r"`(.*?)`", r"\1", text)

    text = text.replace("#", "")
    text = text.replace("_", " ")

    return text.strip()


def speak(text):
    """
    Speak the given text aloud.
    """

    text = clean_text(text)

    print(f"\nJarvis: {text}")

    logger.info("Speaking response.")

    engine = pyttsx3.init()

    engine.setProperty("rate", SPEECH_RATE)

    engine.say(text)

    engine.runAndWait()

    engine.stop()


# -----------------------------
# Test Module
# -----------------------------
if __name__ == "__main__":

    speak("Hello! I am Jarvis.")