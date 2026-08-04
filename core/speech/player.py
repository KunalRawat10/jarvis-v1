from playsound3 import playsound
from core.logger import logger


def play_audio(audio_file: str):
    """
    Play an audio file.
    """

    logger.info("Playing speech...")

    playsound(audio_file)

    logger.info("Speech finished.")