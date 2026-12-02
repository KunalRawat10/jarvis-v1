import pytest
import numpy as np
from core.audio.utils import save_wav

def test_audio_utils(tmp_path):
    sample_rate = 16000
    audio = np.zeros(sample_rate, dtype=np.int16)
    out_file = tmp_path / "test.wav"
    save_wav(str(out_file), audio, sample_rate)
    assert out_file.exists()