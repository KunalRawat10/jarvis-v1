# Phase -1: Step 2 — Regression Fixtures Specification

## 1. Overview and Purpose
Before performing any code cleanup, deduplication, or memory refactoring in Phase -1, these 8 independent regression fixtures establish a strict, repeatable definition of "working" for all key subsystem boundaries in Jarvis-v1:
- Audio/VAD activation vs silence rejection
- AI general query routing and provider response fallback
- Intent classification and skill execution
- Long-term memory write/storage isolation
- Long-term memory recall and conversational formatting
- Speech normalization and domain STT vocabulary
- Non-skill / unknown command fallback safety
- Hallucination / echo suppression on silent or initial-prompt echoes

---

## 2. The 8 Regression Fixtures Matrix

| Fixture | Test Layer | Input | Expected Behavior | Determinism Strategy | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. WAKE-WORD / VAD** | Audio / VAD (`core.audio.vad`) | Synthetic zero chunk, low noise, and active speech array | Active speech flagged `True`; silence and low noise flagged `False` | Synthetic `np.int16` arrays with explicit amplitude bounds; no hardware microphone | **PASSED** |
| **2. FACTUAL QUERY** | Router & AI Service (`core.router`, `core.ai.ai`) | `"Explain why the sky appears blue in clear daylight."` | Skill router returns `(False, None)`, memory returns `None`, AI service fallback returns canned explanation | `ai_service.chat` mocked at boundary; isolated from external network/API | **PASSED** |
| **3. KNOWN SKILL COMMAND** | Skill Routing & Execution (`core.router`, `core.skills`) | `"Calculate 15 * 4"` | Routed to Calculator skill; returns `"The answer is 60."` without falling through to AI/memory | Deterministic execution of pure arithmetic skill via `handle_request` | **PASSED** |
| **4. MEMORY WRITE** | Memory Pipeline (`core.memory.manager`, `core.memory.storage`) | `"My favorite programming language is Rust."` | Structured memory saved as JSON (`preferences.json`) and clean Markdown (`preferences.md`) | `storage.root` patched to isolated `tmp_path`; zero persistence to user data | **PASSED** |
| **5. MEMORY RECALL** | Memory Formatting & Retrieval (`core.memory.fact_formatter`) | Structured fact dictionary (`{"category": "preferences", "field": "favorite language", "value": "Python"}`) | Formatted conversational string `"Your favorite language is Python."` with no Markdown headers (`#`, `##`) | Pure functional fact formatting assertion against canonical schema | **PASSED** |
| **6. NOISY / AMBIGUOUS SPEECH** | Normalizer & STT Vocab (`core.speech.normalizer`, `core.transcriber`) | Phonetically ambiguous phrases: `"write a node titled grocery"`, `"re-name file report .txt"`, `"open dockuments folder"` | Cleanly normalized to valid command tokens; `HOTWORDS` verified to contain `"note"`, `"rename"`, `"documents"` | String normalization rules and static tuple inspection; deterministic execution | **PASSED** |
| **7. UNKNOWN COMMAND** | Intent Router & Fallback (`core.router`, `core.skills.classifier`) | `"xyzzy plugh foobar random gibberish 9999"` | `handle_request` returns `(False, None)` with no accidental skill execution or destructive operations | Direct call to `handle_request`; verifies graceful non-handling | **PASSED** |
| **8. WAKE / ECHO EDGE CASE** | Audio Hallucination Guard (`core.transcriber`, `core.audio.vad`) | Silence audio array and Whisper transcription matching `INITIAL_PROMPT` | Hallucinated prompt echo is rejected (returns `""`); VAD silence is rejected | Mocked faster-whisper model returning initial prompt text; verified suppression | **PASSED** |

---

## 3. Test Suite & Implementation Details

- **Test File Created**:
  - [`tests/test_regression_fixtures.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/tests/test_regression_fixtures.py)
    - `test_fixture_1_wake_word_vad_activation()`
    - `test_fixture_2_factual_query_ai_routing()`
    - `test_fixture_3_known_skill_routing_and_invocation()`
    - `test_fixture_4_memory_write_canonical_storage(tmp_path)`
    - `test_fixture_5_memory_recall_canonical_path()`
    - `test_fixture_6_noisy_ambiguous_speech_normalization()`
    - `test_fixture_7_unknown_command_graceful_fallback()`
    - `test_fixture_8_wake_echo_and_hallucination_guard()`

- **Mocked Boundaries**:
  - `core.ai.ai.ai_service.chat` in Fixture 2 to guarantee zero network/API dependency.
  - `core.memory.manager.storage` in Fixture 4 to sandbox memory writes into pytest `tmp_path`.
  - `core.transcriber.get_model` in Fixture 8 to test hallucination suppression without live Whisper model weights.

- **Audio Fixtures / Assets**:
  - Uses synthetic in-memory NumPy audio buffers for silence, noise, and speech chunks.
  - No new heavy binary audio files added to the repository.

- **Environment Limitations**:
  - Live microphone recording and real-time STT streaming require active audio hardware and are mocked / tested through synthetic buffers and deterministic unit boundaries in automated test runs.
