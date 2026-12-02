import pytest
import numpy as np
from core.audio.vad import vad

def test_audio_vad():
    noise = np.random.randint(-5000, 5000, 1024, dtype=np.int16)
    silence = np.zeros(1024, dtype=np.int16)
    
    assert isinstance(vad.is_speech(noise), bool)
    assert vad.is_speech(silence) is False