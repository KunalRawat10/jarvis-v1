"""
Speech Transcriber

Uses faster-whisper to convert speech to text.
"""

from faster_whisper import WhisperModel

from core.logger import logger

from config.settings import (
    WHISPER_MODEL,
    WHISPER_DEVICE,
    WHISPER_COMPUTE_TYPE,
)

# ---------------------------------------------
# Load Whisper model once
# ---------------------------------------------

model = WhisperModel(
    WHISPER_MODEL,
    device=WHISPER_DEVICE,
    compute_type=WHISPER_COMPUTE_TYPE,
)

# ---------------------------------------------
# Jarvis-specific vocabulary
# ---------------------------------------------

HOTWORDS = (
    "Jarvis, note, notes, write, create, read, delete, "
    "rename, folder, file, desktop, downloads, documents, "
    "pictures, browser, google, youtube, github, shopping, "
    "calculate, plus, minus, times, explain, binary, search, tree"
)

INITIAL_PROMPT = (
    "This is clear spoken English for a voice assistant named Jarvis. "
    "Utterances may be commands or general questions. "
    "Examples include: calculate 10 plus 5, explain what a binary search "
    "tree is, create note shopping, create folder test folder on desktop."
)


def transcribe(audio_file):
    """
    Convert an audio file into text.
    """

    logger.info("Starting transcription...")

    segments, info = model.transcribe(
        audio_file,
        language="en",
        initial_prompt=INITIAL_PROMPT,
        hotwords=HOTWORDS,
        beam_size=5,
        condition_on_previous_text=False,
        vad_filter=True,
        temperature=0.0,
    )

    logger.info(
        f"Detected language: {info.language}"
    )

    text = " ".join(
        segment.text.strip()
        for segment in segments
        if segment.text.strip()
    ).strip()

    logger.info("Transcription complete.")

    return text


# ---------------------------------------------
# Test the module directly
# ---------------------------------------------

if __name__ == "__main__":

    from config.settings import INPUT_AUDIO

    result = transcribe(INPUT_AUDIO)

    print(result)