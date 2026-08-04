import logging
import os
import sys

# ---------------------------------------------------------
# Create Logs Folder
# ---------------------------------------------------------
os.makedirs("logs", exist_ok=True)

# ---------------------------------------------------------
# Custom Formatter
# ---------------------------------------------------------
formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)

# ---------------------------------------------------------
# File Logger (Everything)
# ---------------------------------------------------------
file_handler = logging.FileHandler(
    "logs/jarvis.log",
    encoding="utf-8"
)

file_handler.setLevel(logging.INFO)
file_handler.setFormatter(formatter)

# ---------------------------------------------------------
# Console Logger (Cleaner)
# ---------------------------------------------------------
console_handler = logging.StreamHandler(sys.stdout)

console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)

# ---------------------------------------------------------
# Main Logger
# ---------------------------------------------------------
logger = logging.getLogger("Jarvis")

logger.setLevel(logging.INFO)

# Prevent duplicate logs
logger.propagate = False

# Remove previous handlers if script reloads
logger.handlers.clear()

logger.addHandler(file_handler)
logger.addHandler(console_handler)

# ---------------------------------------------------------
# Silence Noisy Libraries
# ---------------------------------------------------------

# Whisper / HuggingFace
logging.getLogger("faster_whisper").setLevel(logging.WARNING)
logging.getLogger("huggingface_hub").setLevel(logging.WARNING)

# HTTP
logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("httpx").setLevel(logging.WARNING)

# Google Gemini SDK
logging.getLogger("google").setLevel(logging.WARNING)
logging.getLogger("google_genai").setLevel(logging.WARNING)

# Windows Speech Engine
logging.getLogger("comtypes").setLevel(logging.WARNING)

# ONNX
logging.getLogger("onnxruntime").setLevel(logging.WARNING)