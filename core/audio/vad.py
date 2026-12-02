"""
Voice Activity Detection (VAD)

Detects when the user has stopped speaking.
"""

import numpy as np


class VoiceActivityDetector:

    def __init__(
        self,
        silence_threshold=300,
        silence_duration=1.2,
        sample_rate=16000,
        chunk_size=1024,
    ):

        self.threshold = silence_threshold
        self.silence_duration = silence_duration
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size

    def is_speech(self, audio_chunk):

        volume = np.abs(audio_chunk).mean()

        return bool(volume > self.threshold)

    def max_silent_chunks(self):

        seconds_per_chunk = (
            self.chunk_size / self.sample_rate
        )

        return int(
            self.silence_duration /
            seconds_per_chunk
        )


vad = VoiceActivityDetector()