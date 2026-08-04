import asyncio
import edge_tts

from config.settings import TTS_VOICE, SPEECH_FILE
from core.logger import logger


async def _generate(text: str):
    """
    Generate speech using Microsoft Edge TTS.
    """

    communicate = edge_tts.Communicate(
        text=text,
        voice=TTS_VOICE,
    )

    await communicate.save(SPEECH_FILE)


def generate_speech(text: str):
    """
    Generate an MP3 file from text.
    """

    logger.info("Generating speech...")

    asyncio.run(_generate(text))

    logger.info("Speech generated.")