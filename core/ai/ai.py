from google import genai

from config.settings import (
    API_KEY,
    MODEL_NAME,
)

from config.prompts import SYSTEM_PROMPT
from core.logger import logger

# ---------------------------------------------------------
# Create Gemini client once when the application starts
# ---------------------------------------------------------
client = genai.Client(api_key=API_KEY)


def ask_ai(user_prompt: str) -> str:
    """
    Send a prompt to Gemini and return the response.
    """

    full_prompt = f"""
{SYSTEM_PROMPT}

User:
{user_prompt}
"""

    logger.info("Sending request to Gemini...")

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=full_prompt,
        )

        if response.text:
            logger.info("Gemini response received successfully.")
            return response.text.strip()

        logger.warning("Gemini returned an empty response.")
        return "I'm sorry, I couldn't generate a response."

    except Exception as e:

        error = str(e)

        # API quota exceeded
        if (
            "429" in error
            or "RESOURCE_EXHAUSTED" in error
            or "quota" in error.lower()
        ):
            logger.warning("Gemini API quota exceeded.")
            return (
                "I've reached my Gemini API quota. "
                "Please wait a little while before trying again."
            )

        logger.exception(f"Gemini Error: {e}")

        return "Sorry, I couldn't contact Gemini right now."


# ---------------------------------------------------------
# Test Module
# ---------------------------------------------------------
if __name__ == "__main__":

    while True:

        prompt = input("\nYou: ")

        if prompt.lower() in ["exit", "quit"]:
            break

        print("\nJarvis:", ask_ai(prompt))