from core.ai import ask_ai
from core.speech import speak
from core.recorder import record_audio
from core.transcriber import transcribe
from core.router import handle_request
from core.logger import logger

# -----------------------------
# Startup
# -----------------------------
print("=" * 50)
print("🤖 Jarvis AI Assistant Started")
print("Say 'exit' or 'quit' to close Jarvis.")
print("=" * 50)

logger.info("=" * 50)
logger.info("Jarvis AI Assistant Started")
logger.info("Say 'exit' or 'quit' to close Jarvis.")
logger.info("=" * 50)

# -----------------------------
# Main Loop
# -----------------------------
while True:

    try:
        # Record user's voice
        audio_file = record_audio()

        # Convert speech to text
        prompt = transcribe(audio_file)

        if not prompt:
            logger.warning("No speech detected.")
            continue

        print(f"\nYou: {prompt}")
        logger.info(f"User: {prompt}")

        # Exit Commands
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

        # Check Router
        handled, response = handle_request(prompt)

        if handled:
            logger.info("Request handled by Router.")
            speak(response)
            continue

        # Otherwise ask Gemini
        logger.info("Sending request to Gemini.")

        reply = ask_ai(prompt)

        logger.info("Gemini response received.")

        speak(reply)

    except KeyboardInterrupt:
        print("\nShutting down Jarvis...")
        logger.info("KeyboardInterrupt received.")

        speak("Goodbye!")

        break

    except Exception as e:
        logger.exception(f"Unexpected error: {e}")

        print(f"\nError: {e}")

        speak("Sorry, something went wrong.")