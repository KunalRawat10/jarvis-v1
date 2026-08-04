from faster_whisper import WhisperModel

from core.logger import logger

from config.settings import (
    WHISPER_MODEL,
    WHISPER_DEVICE,
    WHISPER_COMPUTE_TYPE,
)

# Load Whisper model once
model = WhisperModel(
    WHISPER_MODEL,
    device=WHISPER_DEVICE,
    compute_type=WHISPER_COMPUTE_TYPE,
)


def transcribe(audio_file):
    """
    Convert an audio file into text.
    """

    logger.info("Starting transcription...")

    segments, info = model.transcribe(
        audio_file,
        language="en",
    )

    logger.info(f"Detected language: {info.language}")

    text = ""

    for segment in segments:
        text += segment.text

    text = text.strip()

    logger.info("Transcription complete.")

    return text


# Test the module directly
if __name__ == "__main__":
    from config.settings import INPUT_AUDIO

    result = transcribe(INPUT_AUDIO)

    print(result)