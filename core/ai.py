from google import genai

from config.settings import (
    API_KEY,
    MODEL_NAME,
)

from config.prompts import SYSTEM_PROMPT

from core.logger import logger

# Create Gemini client once
client = genai.Client(api_key=API_KEY)


def ask_ai(user_prompt):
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

        logger.info("Gemini response received.")

        if response.text:
            return response.text.strip()

        return "I'm sorry, I couldn't generate a response."

    except Exception as e:

        logger.exception(f"Gemini Error: {e}")

        return "Sorry, I'm having trouble connecting to Gemini right now."


# -----------------------------------
# Test this module directly
# -----------------------------------
if __name__ == "__main__":

    while True:

        prompt = input("You: ")

        if prompt.lower() == "exit":
            break

        print("\nJarvis:", ask_ai(prompt))