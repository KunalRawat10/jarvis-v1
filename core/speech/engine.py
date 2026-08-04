from core.logger import logger

from .cleaner import clean_text
from .edge import generate_speech
from .player import play_audio

from config.settings import SPEECH_FILE


class SpeechEngine:
    """
    Main speech engine.

    Pipeline:
    Text
        ↓
    Cleaner
        ↓
    Edge TTS
        ↓
    Audio Player
    """

    def speak(self, text: str):

        if not text:
            return

        logger.info("Preparing speech...")

        text = clean_text(text)

        generate_speech(text)

        play_audio(SPEECH_FILE)


speech_engine = SpeechEngine()


def speak(text: str):
    """
    Public function used by the rest of Jarvis.
    """

    speech_engine.speak(text)