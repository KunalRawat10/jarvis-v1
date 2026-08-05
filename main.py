"""
Jarvis Main Entry Point
"""

from config.settings import INPUT_AUDIO
from core.ai.ai import ask_ai
from core.audio.recorder import record_audio
from core.logger import logger
from core.memory.middleware import memory_middleware
from core.memory.vector_index import vector_index
from core.router import handle_request
from core.speech.engine import speak
from core.transcriber import transcribe


def should_exit(text: str) -> bool:
    """
    Returns True if the user wants to exit.
    """

    if not text:
        return False

    text = text.lower().strip()

    # Remove punctuation
    for ch in ".!,?;:":
        text = text.replace(ch, "")

    exit_commands = [
        "quit",
        "exit",
        "bye",
        "goodbye",
        "stop",
        "shutdown",
        "terminate",
        "close",
        "close jarvis",
    ]

    return any(cmd in text for cmd in exit_commands)


def main():

    print("=" * 50)
    print("🤖 Jarvis v1.0.1")
    print("Say 'exit' or 'quit' to close Jarvis.")
    print("=" * 50)

    # ----------------------------------------
    # Build Semantic Memory Index
    # ----------------------------------------

    print("Building semantic memory index...")

    vector_index.build()

    print("Semantic memory ready.")

    logger.info("Jarvis started.")

    while True:

        try:

            # -------------------------
            # Record Audio
            # -------------------------

            audio_file = record_audio()

            # -------------------------
            # Speech to Text
            # -------------------------

            user_prompt = transcribe(audio_file)

            if not user_prompt:

                logger.warning("No speech detected.")
                continue

            print(f"\nYou: {user_prompt}")

            logger.info(f"User: {user_prompt}")

            # -------------------------
            # Exit
            # -------------------------

            if should_exit(user_prompt):

                speak("Goodbye!")

                logger.info("Jarvis terminated by user.")

                break

            # -------------------------
            # Skill Router
            # -------------------------

            handled, reply = handle_request(
                user_prompt
            )

            # -------------------------
            # Memory Middleware
            # -------------------------

            if not handled:

                reply = memory_middleware.search(
                    user_prompt
                )

            # -------------------------
            # AI Fallback
            # -------------------------

            if reply is None:

                logger.info(
                    "Using AI response."
                )

                reply = ask_ai(
                    user_prompt
                )

            # -------------------------
            # Speak Response
            # -------------------------

            speak(reply)

        except KeyboardInterrupt:

            print("\nStopping Jarvis...")

            logger.info(
                "KeyboardInterrupt received."
            )

            break

        except Exception as e:

            logger.exception(e)

            print(
                "\nUnexpected error:",
                e,
            )


if __name__ == "__main__":

    main()