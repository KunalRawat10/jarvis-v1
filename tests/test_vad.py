import numpy as np

from core.audio.vad import vad

noise = np.random.randint(
    -5000,
    5000,
    1024,
    dtype=np.int16,
)

silence = np.zeros(
    1024,
    dtype=np.int16,
)

print("Noise:", vad.is_speech(noise))
print("Silence:", vad.is_speech(silence))
print("Silent chunks:", vad.max_silent_chunks())