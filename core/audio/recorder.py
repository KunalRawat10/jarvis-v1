from core.logger import logger
import sounddevice as sd
import scipy.io.wavfile as wav

from config.settings import (
    SAMPLE_RATE,
    CHANNELS,
    AUDIO_DTYPE,
    RECORD_DURATION,
    INPUT_AUDIO,
)


def record_audio(filename=INPUT_AUDIO, duration=RECORD_DURATION):
    """
    Record audio from the microphone and save it.
    """

    print("\n🎤 Listening...")
    logger.info("Listening...")

    recording = sd.rec(
        int(duration * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype=AUDIO_DTYPE,
    )

    sd.wait()

    wav.write(filename, SAMPLE_RATE, recording)

    print("✅ Recording complete.")
    logger.info("Recording complete.")

    return filename


if __name__ == "__main__":
    record_audio()