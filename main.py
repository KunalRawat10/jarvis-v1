from core.ai import ask_ai
from core.speech import speak
from core.audio.recorder import record_audio
from core.transcriber import transcribe
from core.router import handle_request
from core.logger import logger

print("=" * 50)
print("🤖 Jarvis v1.0.1")
print("Say 'exit' or 'quit' to close Jarvis.")
print("=" * 50)

logger.info("Jarvis started.")

while True:

    try:

        audio_file = record_audio()

        prompt = transcribe(audio_file)

        if not prompt:
            logger.warning("No speech detected.")
            continue

        print(f"\nYou: {prompt}")

        logger.info(f"User: {prompt}")

        if prompt.lower() in [
            "exit",
            "quit",
            "bye",
            "goodbye",
            "stop",
        ]:

            speak("Goodbye! Have a great day.")

            logger.info("Jarvis terminated by user.")

            break

        handled, response = handle_request(prompt)

        if handled:

            logger.info("Request handled by Router.")

            speak(response)

            continue

        reply = ask_ai(prompt)

        speak(reply)

    except KeyboardInterrupt:

        print("\nStopping Jarvis...")

        logger.info("KeyboardInterrupt received.")

        speak("Goodbye!")

        break

    except Exception as e:

        logger.exception(e)

        print(f"\nUnexpected Error: {e}")

        speak("Sorry, something went wrong.")