"""
Speech Transcriber

Uses faster-whisper to convert speech to text.
"""

from core.logger import logger

from config.settings import (
    WHISPER_MODEL,
    WHISPER_DEVICE,
    WHISPER_COMPUTE_TYPE,
)

# ---------------------------------------------
# Lazy load Whisper model
# ---------------------------------------------

_model = None


def get_model():
    global _model
    if _model is None:
        logger.info("Loading Whisper model...")
        from faster_whisper import WhisperModel

        _model = WhisperModel(
            WHISPER_MODEL,
            device=WHISPER_DEVICE,
            compute_type=WHISPER_COMPUTE_TYPE,
        )
        logger.info("Whisper model loaded.")
    return _model


# ---------------------------------------------
# Jarvis-specific vocabulary
# ---------------------------------------------

HOTWORDS = (
    "Jarvis, note, notes, write, create, read, delete, "
    "rename, folder, file, desktop, downloads, documents, "
    "pictures, browser, google, youtube, github, chrome, "
    "notepad, calculator, calc, shopping, calculate, plus, "
    "minus, times, explain, binary, search, tree"
)

INITIAL_PROMPT = (
    "This is clear spoken English for a local voice assistant named Jarvis."
)


def transcribe(audio_file):
    """
    Convert an audio file into text.
    """

    logger.info("Starting transcription...")

    model = get_model()

    segments, info = model.transcribe(
        audio_file,
        language="en",
        initial_prompt=INITIAL_PROMPT,
        hotwords=HOTWORDS,
        beam_size=5,
        condition_on_previous_text=False,
        vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 800},
        no_speech_threshold=0.6,
        repetition_penalty=1.2,
        compression_ratio_threshold=2.4,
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

    # Guard: if Whisper output is simply the prompt itself (silent/echo audio), reject it
    if text and text.strip().rstrip(".").lower() == INITIAL_PROMPT.strip().rstrip(".").lower():
        logger.warning("Transcription returned initial prompt hallucination on silent audio. Ignoring.")
        return ""

    logger.info("Transcription complete.")

    return text


# ---------------------------------------------
# Test the module directly
# ---------------------------------------------

if __name__ == "__main__":

    from config.settings import INPUT_AUDIO

    result = transcribe(INPUT_AUDIO)

    print(result)