import sys
from pathlib import Path

# Add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import numpy as np

from core.audio.utils import save_wav

sample_rate = 16000

audio = np.zeros(sample_rate * 2, dtype=np.int16)

save_wav(
    "cache/test.wav",
    audio,
    sample_rate,
)

print("Success")