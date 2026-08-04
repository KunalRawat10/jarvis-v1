import wave
import numpy as np

from core.logger import logger


def save_wav(filename: str, audio: np.ndarray, sample_rate: int):
    """
    Save a NumPy audio array as a WAV file.
    """

    logger.info(f"Saving audio -> {filename}")

    audio = np.asarray(audio, dtype=np.int16)

    with wave.open(filename, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)          # int16 = 2 bytes
        wf.setframerate(sample_rate)
        wf.writeframes(audio.tobytes())

    logger.info("Audio saved.")


def normalize_audio(audio: np.ndarray) -> np.ndarray:
    """
    Normalize audio volume.
    """

    if len(audio) == 0:
        return audio

    peak = np.max(np.abs(audio))

    if peak == 0:
        return audio

    audio = audio / peak

    audio = audio * 32767

    return audio.astype(np.int16)