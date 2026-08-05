from core.ai.context import context
from core.ai.service import ai_service
from core.logger import logger
from core.memory.manager import memory_manager


def ask_ai(user_prompt: str) -> str:
    """
    Send a prompt to the configured AI provider
    and return the response.
    """

    # ---------------------------------------------
    # Add user message to conversation history
    # ---------------------------------------------
    context.add_user(user_prompt)

    # ---------------------------------------------
    # Retrieve relevant long-term memories
    # ---------------------------------------------
    memory_context = memory_manager.retrieve_context(
        user_prompt
    )

    # ---------------------------------------------
    # Build conversation prompt
    # ---------------------------------------------
    conversation_prompt = context.build_prompt()

    # ---------------------------------------------
    # Final prompt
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

    logger.info("Sending request to AI Service...")

    try:

        reply = ai_service.chat(full_prompt)

        logger.info("AI response received successfully.")

        # ---------------------------------------------
        # Save assistant response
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

    except Exception as e:

        error = str(e)

        if (
            "429" in error
            or "RESOURCE_EXHAUSTED" in error
            or "quota" in error.lower()
        ):

            logger.warning(
                "AI provider quota exceeded."
            )

            return (
                "I've reached my AI provider quota. "
                "Please try again later or switch "
                "to the mock provider."
            )

        logger.exception(
            f"AI Service Error: {e}"
        )

        return (
            "Sorry, I couldn't contact the AI "
            "provider right now."
        )


# ---------------------------------------------------------
# Test Module
# ---------------------------------------------------------

if __name__ == "__main__":

    while True:

        prompt = input("\nYou: ")

        if prompt.lower() in [
            "exit",
            "quit",
        ]:
            break

        print(
            "\nJarvis:",
            ask_ai(prompt),
        )