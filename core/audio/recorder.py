from core.logger import logger

import sounddevice as sd
import scipy.io.wavfile as wav
import numpy as np

from config.settings import (
    SAMPLE_RATE,
    CHANNELS,
    AUDIO_DTYPE,
    INPUT_AUDIO,
)

from core.audio.vad import vad


def record_audio(filename=INPUT_AUDIO):
    """
    Record until the user stops speaking.
    """

    print("\n🎤 Listening...")
    logger.info("Listening...")

    chunk_size = vad.chunk_size

    recording = []

    silent_chunks = 0

    speech_started = False

    max_silent = vad.max_silent_chunks()

    stream = sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype=AUDIO_DTYPE,
        blocksize=chunk_size,
    )

    stream.start()

    try:

        while True:

            chunk, overflowed = stream.read(chunk_size)

            chunk = chunk.flatten()

            recording.append(chunk)

            if vad.is_speech(chunk):

                speech_started = True
                silent_chunks = 0

            elif speech_started:

                silent_chunks += 1

            # Stop after enough silence
            if (
                speech_started
                and silent_chunks >= max_silent
            ):
                break

    finally:

        stream.stop()
        stream.close()

    audio = np.concatenate(recording)

    wav.write(
        filename,
        SAMPLE_RATE,
        audio,
    )

    print("✅ Recording complete.")
    logger.info("Recording complete.")

    return filename


if __name__ == "__main__":

    record_audio()