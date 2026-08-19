from core.ai.context import context
from core.ai.exceptions import AllProvidersFailedError, QuotaExhaustedError
from core.ai.service import ai_service
from core.logger import logger
from core.memory.context_retriever import context_retriever
from core.memory.manager import memory_manager


def ask_ai(user_prompt: str) -> str:
    """
    Send a prompt to the AI service (which handles failover)
    and return the response.
    """

    # ---------------------------------------------
    # Add user message to conversation history
    # ---------------------------------------------
    context.add_user(user_prompt)

    # ---------------------------------------------
    # Retrieve semantic memory context
    # ---------------------------------------------
    memory_context = context_retriever.retrieve(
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

        logger.info(
            "AI response received successfully."
        )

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

        context.pop_last_user()

        error = str(e)

        if (
            isinstance(e, QuotaExhaustedError)
            or "429" in error
            or "RESOURCE_EXHAUSTED" in error
            or "quota" in error.lower()
        ):

            logger.warning(
                "AI provider quota exceeded on all eligible providers."
            )

            return (
                "I've reached my AI provider quota across available providers. "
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