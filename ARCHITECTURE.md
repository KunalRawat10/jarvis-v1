# Jarvis v1 — Architecture Overview

This document explains the project so a new developer or an automation agent can understand it in under 10 minutes. It covers: high-level purpose, folder structure, execution flow, main entry point, module responsibilities, data flow, and pipelines (AI, audio, memory). Keep this as the single-source architecture summary.

**Project Overview**
- **Purpose**: Local voice assistant ("Jarvis") that listens for user speech, transcribes it, routes to skill handlers, consults long-term memory, falls back to an AI provider, and speaks responses.
- **Scope**: Offline-first components (audio capture, VAD, local Whisper model for STT), connectors to online AI providers, and a simple long-term memory layer stored as JSON + Markdown.

**Folder Structure** (top-level)
- **config/**: configuration and constants (e.g., settings, prompts). See [config/settings.py](config/settings.py#L1).
- **core/**: core application code (routing, AI glue, speech, audio, memory, logging). It's the heart of the runtime.
  - **core/ai/**: AI orchestration and provider adapters ([core/ai/ai.py](core/ai/ai.py#L1)).
  - **core/audio/**: recorder, VAD, and audio utils ([core/audio/recorder.py](core/audio/recorder.py#L1)).
  - **core/speech/**: normalizer, TTS pipeline, playback ([core/speech/engine.py](core/speech/engine.py#L1)).
  - **core/skills/**: intent classifier, skill registry, individual skills.
  - **core/memory/**: longer-term memory manager, embeddings, vector index, storage ([core/memory](core/memory#L1)).
  - **core/browser/, core/filesystem/, core/notes/**: feature-specific skills and helpers.
- **memory/**: runtime memory files persisted as JSON and exported Markdown (profile, preferences, knowledge, projects, etc.).
- **tests/**: unit tests targeting modules.
- **docs/**: supporting documents and developer notes.
- **assets/, data/, logs/**: resources, data, and runtime logs.

**Main Entry Point**
- File: [main.py](main.py)
- Behavior: Runs `main()` which enters a continuous loop: record audio → transcribe → normalize → classify/route → memory fallback → AI fallback → speak reply → repeat. `main.py` also handles graceful KeyboardInterrupt and user exit phrases.

**Execution Flow (high level)**
1. Startup initializes logging and prints banner.
2. Loop: `record_audio()` captures user speech using VAD.
3. `transcribe()` (faster-whisper) converts audio file → raw text.
4. `speech_normalizer.normalize()` fixes common STT mistakes.
5. Check `should_exit()`; if matched, `speak()` and exit.
6. `handle_request()` (router) classifies intent and dispatches to registered skills.
7. If no skill handled it, `memory_middleware.search()` looks for relevant long-term memory.
8. If still no reply, `ask_ai()` composes conversation + memory context and calls AI provider.
9. `speak()` sends text through TTS pipeline and plays audio.
10. Memory updates: `memory_manager.process_conversation()` extracts and persists learned facts as JSON/Markdown.

**Module Responsibilities**
- `main.py`: application loop and orchestration.
- `core/logger.py`: centralized logger (file + console) and log-level tuning for noisy libraries.
- `core/audio/recorder.py`: VAD-driven recorder that writes `INPUT_AUDIO` WAV.
- `core/transcriber.py`: loads Whisper model once and provides `transcribe(audio_file)`.
- `core/speech/normalizer.py`: lightweight mapping-based normalization for often-mistaken words.
- `core/speech/engine.py`: text → clean → generate TTS → play.
- `core/router.py`: intent classification and skill dispatch.
- `core/skills/classifier.py`: keyword-weighted intent classifier; classifies explicit web queries to `Intent.WEB_SEARCH` and returns `Intent.AI` by default for unknown text.
- `core/skills/registry.py`: register and execute skills (Skill abstraction).
- `core/skills/web_search.py`: `WebSearchSkill` handles `Intent.WEB_SEARCH`, extracts normalized queries (stripping voice STT variations like "search now web for"), executes web search, distinguishes provider failures from genuine zero-result searches, wraps results with prompt injection defenses (`<UNTRUSTED_WEB_RESULTS>`), and synthesizes answers via `ai_service`.
- `core/search/`: isolated search module (`WebSearchProvider`, `DuckDuckGoProvider`, `WebSearchService`, `SearchResponse`). Implements bounded retries for transient HTTP 202/429/5xx/timeout status codes, multi-provider fallback ordering, and explicit failure vs zero-result semantics.
- `core/ai/ai.py`: `ask_ai()` builds the conversation prompt, retrieves semantic memory context, calls `ai_service`, and updates memory/context.
- `core/memory/storage.py`: persist structured memories as JSON and export Markdown for human-readable facts.
- `core/memory/fact_parser.py`: parse exported Markdown into atomic facts.
- `core/memory/embeddings.py`: lazy-loaded `SentenceTransformer` encoder used by vector index.
- `core/memory/vector_index.py`: in-memory vector index used for semantic search and fact retrieval.
- `core/memory/context_retriever.py`: gatekeeper that only invokes semantic search for likely memory queries.
- `core/memory/manager.py`: top-level manager that extracts facts and persists them; exposes `get_all_memory()` for full-dump.

**Data Flow**
- Inputs: microphone audio → WAV file (`config.INPUT_AUDIO`).
- STT output: raw text and segmented `segments` from Whisper.
- Normalized user text: short string fed to router or memory pipeline.
- Memory writes: structured JSON saved under `memory/<category>/<filename>.json` and exported to `memory/<category>/<filename>.md`.
- Embeddings: constructed from facts ("Field: Value" strings) and kept in-memory for similarity search (vector index).
- AI responses: text returned from `ai_service.chat()` and appended to conversation context and memory manager for potential memory extraction.

**AI Pipeline & Failover Architecture**
- Conversation Context: `core/ai/context.py` holds recent conversation messages (user + assistant).
- Memory Context: `core/memory/context_retriever.py` uses `vector_index.search()` to produce bullet-list memory context when query appears memory-related.
- Prompt Construction: `ask_ai()` builds a `full_prompt` containing any relevant long-term memory followed by the conversation prompt.
- Provider Orchestration: `core/ai/service.py` delegates to `core/ai/manager.py` (`AIProviderManager`).
- Safe Startup Diagnostics: `AIProviderManager.run_startup_diagnostics()` inspects provider readiness without consuming API quota or running model generation.
- AI Failover Pipeline: Priority-ordered fallback (`gemini` → `groq` → `openrouter` → `ollama`). Handles error classification, retries, and cooldown periods. On provider quota/rate limits, the manager seamlessly passes the exact same `full_prompt` to the next eligible provider while placing the exhausted provider on cooldown.
- Post-Processing: assistant reply is added to context, and `memory_manager.process_conversation()` is invoked to extract and persist new memories.

**Audio Pipeline**
1. `core/audio/recorder.record_audio()` opens an `sd.InputStream()` and reads audio frames sized by `vad.chunk_size`.
2. VAD (`core/audio/vad.py`) determines speech presence; recording stops after configured silence.
3. WAV is written (`scipy.io.wavfile.write`) to `config.INPUT_AUDIO`.
4. `core/transcriber.transcribe()` loads the Whisper model and returns text. `INITIAL_PROMPT` and `HOTWORDS` improve recognition for assistant-specific commands.
5. Normalization: `core/speech/normalizer.normalize()` applies small token-level replacements.
6. Response audio: `core/speech/engine.speak()` cleans text, generates TTS via `core/speech/edge.generate_speech`, and plays via `core/speech/player.play_audio`.

**Memory Pipeline**
- Write path (learning): `memory_manager.process_conversation()` → `extractor.extract()` finds candidate facts from user message → writes via `storage.save_memory()` (JSON + exported Markdown) → `fact_parser` can read exported Markdown back into atomic facts.
- Read path (retrieval): `context_retriever.retrieve()` checks for memory-related keywords then calls `vector_index.search()` → `vector_index` encodes facts using `embedding_engine.encode()` and computes dot-product similarities → the best matches are included in AI prompts or returned by `fact_retriever`.
- Persistence: memory files are stored under `memory/<category>/*.json` and mirrored to `*.md` for human inspection.

**Dependencies** (from `requirements.txt`)
- google-genai
- python-dotenv
- faster-whisper
- ctranslate2
- onnxruntime
- numpy
- scipy
- sounddevice
- edge-tts
- playsound3
- requests

Note: The repo also imports `sentence_transformers` at runtime for embeddings (see `core/memory/embeddings.py`), so ensure `sentence-transformers` is available in the environment if using semantic search.

**Design Principles**
- **Small, focused modules**: Each subsystem (audio, speech, AI, memory, skills) is defined in its own package.
- **Graceful degradation**: When a skill or memory lookup doesn't provide an answer, fall back to the AI provider; when AI provider fails, return a friendly error message.
- **Lazy-loading heavy assets**: Large models (Whisper, embeddings) are loaded once and reused.
- **Human-readable persistence**: Memories are stored as JSON for program use and exported to Markdown for human inspection.
- **Deterministic logging**: Central `core/logger.py` ensures consistent log formatting and keeps noisy libraries quiet.
- **Explicit boundaries**: Use a small, deterministic intent classifier (keyword-weighted) for routing; keep AI as a fallback.

**Quick Onboarding Checklist**
- Install Python dependencies (use `requirements.txt`).
- Verify audio device access (required by `sounddevice`).
- Run the assistant: `python main.py`.
- To explore memory: inspect `memory/` folder and `core/memory/vector_index.py` for indexing behavior.

If you want, I can also produce:
- a compact Mermaid diagram of the execution flow, or
- a one-page `README.md` with run and troubleshooting steps.

---
Generated from a repository scan. If you'd like more detail in any section (e.g., sequence diagrams, class responsibilities, or memory-index internals), tell me which area to expand.