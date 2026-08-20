"""
Jarvis Main Entry Point
"""

import threading
import time

from config.settings import INPUT_AUDIO
from core.ai.ai import ask_ai
from core.audio.recorder import record_audio
from core.logger import logger
from core.memory.middleware import memory_middleware
from core.memory.vector_index import vector_index
from core.router import handle_request
from core.speech.engine import speak
from core.speech.normalizer import speech_normalizer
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

    text = text.strip()

    exit_commands = {
        "quit",
        "exit",
        "bye",
        "goodbye",
        "stop",
        "shutdown",
        "terminate",
        "close",
        "close jarvis",
        "quit jarvis",
        "exit jarvis",
    }

    return text in exit_commands


def main():

    print("=" * 50)
    print("🤖 Jarvis v1.0.1")
    print("Say 'exit' or 'quit' to close Jarvis.")
    print("=" * 50)

    logger.info("Jarvis started.")

    # -------------------------
    # Warm up memory vector index
    # -------------------------
    threading.Thread(
        target=vector_index.build,
        daemon=True,
    ).start()

    while True:

        try:

            # -------------------------
            # Record Audio
            # -------------------------

            audio_file = record_audio()

            # -------------------------
            # Speech to Text
            # -------------------------

            raw_prompt = transcribe(audio_file)

            if not raw_prompt:

                logger.warning("No speech detected.")
                continue

            # -------------------------
            # Speech Normalization
            # -------------------------

            user_prompt = speech_normalizer.normalize(
                raw_prompt
            )

            print(f"\nRaw: {raw_prompt}")

            if raw_prompt != user_prompt:

                print(
                    f"Normalized: {user_prompt}"
                )

            else:

                print(f"You: {user_prompt}")

            logger.info(f"Raw: {raw_prompt}")
            logger.info(
                f"Normalized: {user_prompt}"
            )

            # -------------------------
            # Exit
            # -------------------------

            if should_exit(user_prompt):

                speak("Goodbye!")

                logger.info(
                    "Jarvis terminated by user."
                )

                break

            # -------------------------
            # 1. Skill Router
            # -------------------------

            handled, reply = handle_request(
                user_prompt
            )

            # -------------------------
            # 2. Deterministic Memory Write
            # -------------------------

            if not handled:

                write_reply = memory_middleware.process_write(
                    user_prompt
                )

                if write_reply:
                    handled = True
                    reply = write_reply
                    logger.info(
                        f"Route decision:\n  input=\"{user_prompt}\"\n  intent=MEMORY_WRITE\n  handler=memory_writer\n  ai_fallback=false"
                    )

            # -------------------------
            # 3. Deterministic Memory Retrieval
            # -------------------------

            if not handled:

                memory_reply = memory_middleware.search(
                    user_prompt
                )

                if memory_reply:
                    handled = True
                    reply = memory_reply
                    logger.info(
                        f"Route decision:\n  input=\"{user_prompt}\"\n  intent=MEMORY_RETRIEVAL\n  handler=memory_reader\n  ai_fallback=false"
                    )

            # -------------------------
            # 4. AI Fallback (Only when local handlers cannot answer)
            # -------------------------

            if not handled or reply is None:

                logger.info(
                    f"Route decision:\n  input=\"{user_prompt}\"\n  intent=UNKNOWN\n  handler=ai\n  ai_fallback=true"
                )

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

            # Brief pause to allow mic/speaker settling
            time.sleep(0.2)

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