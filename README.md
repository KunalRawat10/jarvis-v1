# 🤖 Jarvis v1
A modular AI-powered voice assistant built in Python with speech recognition, text-to-speech, long-term memory, and an extensible skill system.
> **Status:** 🚧 Active Development
---
## ✨ Features
### 🎤 Voice Interaction
- Voice Activity Detection (VAD)
- Faster Whisper speech recognition
- Edge TTS voice synthesis
- Natural voice conversations
### 🧠 AI
- Gemini AI integration
- Mock AI provider for offline development
- Conversation context management
- Token management
- Conversation summarization
### 💾 Memory
- Long-term memory
- Structured information extraction
- Profile memory
- Preferences memory
- Project memory
- Knowledge memory
- Markdown + JSON storage
- Memory retrieval
### 🛠 Skills
- Modular skill framework
- Launcher skill
- Command router
- Easily extensible architecture
### ⚡ Architecture
- Modular project structure
- Configurable AI providers
- Pluggable skills
- Logging system
- Test suite
---
# 📂 Project Structure
```
jarvis-v1/
│
├── config/
│
├── core/
│   ├── ai/
│   ├── audio/
│   ├── browser/
│   ├── memory/
│   ├── skills/
│   └── speech/
│
├── memory/
│
├── tests/
│
├── main.py
├── requirements.txt
└── README.md
```
---
# 🚀 Installation
Clone the repository
```bash
git clone https://github.com/KunalRawat10/jarvis-v1.git
cd jarvis-v1
```
Create a virtual environment
```bash
python -m venv .venv
```
Activate it
### Windows
```bash
.venv\Scripts\activate
```
### Linux / macOS
```bash
source .venv/bin/activate
```
Install dependencies
```bash
pip install -r requirements.txt
```
---
# 🔑 Environment Variables
Create a `.env` file in the project root.
```env
GEMINI_API_KEY=YOUR_API_KEY
```
---
# ▶️ Run Jarvis
```bash
python main.py
```
---
# 🧪 Run Tests
```bash
python -m tests.test_ai_service
python -m tests.test_extractor
python -m tests.test_retriever
python -m tests.test_launcher_skill
```
---
# 🛣 Roadmap
## ✅ Completed
- Voice recording
- Voice Activity Detection
- Whisper transcription
- Edge TTS
- Long-term memory
- Memory retrieval
- AI abstraction layer
- Mock AI provider
- Launcher skill
- Skill framework
- Structured memory extraction
## 🚧 In Progress
- Intent classifier
- Browser skills
- Better memory ranking
## 🔮 Planned
- Wake word detection
- Semantic memory (embeddings)
- Streaming speech
- Calculator skill
- File system skill
- Reminder system
- Plugin support
- Web dashboard
---
# 🛠 Technologies
- Python
- Google Gemini
- Faster Whisper
- Edge TTS
- SoundDevice
- NumPy
- SciPy
---
# 📸 Demo
Demo videos and screenshots will be added soon.
---
# 🤝 Contributing
Contributions, suggestions, and issue reports are welcome.
Feel free to fork the project and submit a pull request.
---
# 📄 License
This project is licensed under the MIT License.
---
# 👨‍💻 Author
**Kunal Rawat**
GitHub:
https://github.com/KunalRawat10
---
⭐ If you like this project, consider giving it a star!    suggest any changes
