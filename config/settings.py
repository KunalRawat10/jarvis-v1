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
# AI SETTINGS & FAILOVER CONFIGURATION
# ==========================================================

# Active primary provider / default
AI_PROVIDER = "gemini"

API_KEY = os.getenv("GEMINI_API_KEY")

MODEL_NAME = "gemini-3.6-flash"

# Failover Configuration
AI_FAILOVER_ENABLED = os.getenv("AI_FAILOVER_ENABLED", "True").lower() == "true"
AI_PROVIDER_PRIORITY = os.getenv(
    "AI_PROVIDER_PRIORITY", "gemini,groq,openrouter,ollama"
).split(",")

AI_PROVIDER_COOLDOWN_SECONDS = int(os.getenv("AI_PROVIDER_COOLDOWN_SECONDS", "300"))
AI_PROVIDER_RETRY_COUNT = int(os.getenv("AI_PROVIDER_RETRY_COUNT", "1"))

# Provider Credentials & Models
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL_NAME = os.getenv("GEMINI_MODEL_NAME", "gemini-3.6-flash")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL_NAME = os.getenv("GROQ_MODEL_NAME", "llama-3.1-8b-instant")

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MODEL_NAME = os.getenv("OPENROUTER_MODEL_NAME", "google/gemini-2.5-flash")
OPENROUTER_MAX_TOKENS = int(os.getenv("OPENROUTER_MAX_TOKENS", "8192"))

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL_NAME = os.getenv("OLLAMA_MODEL_NAME", "llama3.2")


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

NOTES_DIR = os.getenv("NOTES_DIR")


# ==========================================================
# TEXT TO SPEECH
# ==========================================================

TTS_VOICE = "en-US-AriaNeural"


# ==========================================================
# WEB SEARCH SETTINGS
# ==========================================================

WEB_SEARCH_TIMEOUT = float(os.getenv("WEB_SEARCH_TIMEOUT", "5.0"))
WEB_SEARCH_MAX_RESULTS = int(os.getenv("WEB_SEARCH_MAX_RESULTS", "5"))
WEB_SEARCH_RETRIES = int(os.getenv("WEB_SEARCH_RETRIES", "2"))
WEB_SEARCH_RETRY_BACKOFF = float(os.getenv("WEB_SEARCH_RETRY_BACKOFF", "0.5"))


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