import sounddevice as sd
import scipy.io.wavfile as wav

SAMPLE_RATE = 16000
SECONDS = 5

device = int(input("Enter device number: "))

print("Recording...")
audio = sd.rec(
    int(SAMPLE_RATE * SECONDS),
    samplerate=SAMPLE_RATE,
    channels=1,
    dtype="int16",
    device=device,
)

sd.wait()

filename = f"mic_{device}.wav"

wav.write(
    filename,
    SAMPLE_RATE,
    audio,
)

print(f"Saved {filename}")