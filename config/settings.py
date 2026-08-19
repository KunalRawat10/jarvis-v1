import os
from dotenv import load_dotenv

load_dotenv()

# ==========================================================
# APPLICATION
# ==========================================================

APP_NAME = "Jarvis"

VERSION = "1.1.0"

DEBUG = True


# ==========================================================
# AI SETTINGS
# ==========================================================

# Available:
#   gemini
#   mock
#
# Future:
#   openai
#   claude
#   ollama
#
AI_PROVIDER = "gemini"

API_KEY = os.getenv("GEMINI_API_KEY")

MODEL_NAME = "gemini-flash-latest"


# ==========================================================
# WHISPER SETTINGS
# ==========================================================

WHISPER_MODEL = "base"

WHISPER_DEVICE = "cpu"

WHISPER_COMPUTE_TYPE = "int8"


# ==========================================================
# AUDIO SETTINGS
# ==========================================================

SAMPLE_RATE = 16000

CHANNELS = 1

RECORD_DURATION = 5

AUDIO_DTYPE = "int16"


# ==========================================================
# TEXT TO SPEECH
# ==========================================================

VOICE = "en-US-ChristopherNeural"

TTS_VOICE = "en-US-AriaNeural"

SPEECH_RATE = 175


# ==========================================================
# CACHE
# ==========================================================

CACHE_FOLDER = "cache"

INPUT_AUDIO = f"{CACHE_FOLDER}/input.wav"

OUTPUT_AUDIO = f"{CACHE_FOLDER}/speech.mp3"

SPEECH_FILE = OUTPUT_AUDIO


# ==========================================================
# LOGGING
# ==========================================================

LOG_FOLDER = "logs"

LOG_FILE = f"{LOG_FOLDER}/jarvis.log"

LOG_LEVEL = "INFO"