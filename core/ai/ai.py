from google import genai

from config.settings import (
    API_KEY,
    MODEL_NAME,
)

from core.ai.context import context
from core.logger import logger
from core.memory.manager import memory_manager

# ---------------------------------------------------------
# Create Gemini client once when the application starts
# ---------------------------------------------------------
client = genai.Client(api_key=API_KEY)


def ask_ai(user_prompt: str) -> str:
    """
    Send a prompt to Gemini and return the response.
    """

    # ---------------------------------------------
    # Add the user's message to conversation history
    # ---------------------------------------------
    context.add_user(user_prompt)

    # ---------------------------------------------
    # Retrieve relevant long-term memories
    # ---------------------------------------------
    memory_context = memory_manager.retrieve_context(user_prompt)

    # ---------------------------------------------
    # Build conversation prompt
    # ---------------------------------------------
    conversation_prompt = context.build_prompt()

    # ---------------------------------------------
    # Final prompt sent to Gemini
    # ---------------------------------------------
    if memory_context:

        full_prompt = f"""
Relevant Long-Term Memory:

{memory_context}

----------------------------------------

Current Conversation:

{conversation_prompt}
"""

    else:

        full_prompt = conversation_prompt

    logger.info("Sending request to Gemini...")

    try:

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=full_prompt,
        )

        if response.text:

            logger.info("Gemini response received successfully.")

            reply = response.text.strip()

            # ---------------------------------------------
            # Save assistant reply in short-term context
            # ---------------------------------------------
            context.add_assistant(reply)

            # ---------------------------------------------
            # Update long-term memory
            # ---------------------------------------------
            memory_manager.process_conversation(
                user_prompt,
                reply,
            )

            return reply

        logger.warning("Gemini returned an empty response.")

        return (
            "I'm sorry, I couldn't generate a response."
        )

    except Exception as e:

        error = str(e)

        # ---------------------------------------------
        # API quota exceeded
        # ---------------------------------------------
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

        return (
            "Sorry, I couldn't contact Gemini right now."
        )


# ---------------------------------------------------------
# Test Module
# ---------------------------------------------------------
if __name__ == "__main__":

    while True:

        prompt = input("\nYou: ")

        if prompt.lower() in ["exit", "quit"]:
            break

        print("\nJarvis:", ask_ai(prompt))