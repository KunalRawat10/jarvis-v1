# Phase -1: Step 10 & 11 — Repository-Wide Dead-Code & Duplicate-Module Audit & Cleanup Report

## 1. Measured Baseline
- **Branch**: `feat/phase-minus-1-cleanup`
- **Initial Baseline**: `160 passed, 6 skipped, 1 warning`
- **Final Result**: `161 passed, 6 skipped, 1 warning in 33.84s` (+1 new sandbox isolation test).
- **State**: Clean canonical memory files; all uncommitted Web Search and AI provider failover/recovery work preserved.

---

## 2. Duplicate Implementation Candidates & Selection Analysis

| Area | Candidate A | Candidate B | Canonical Selection Winner | Evidence & Rationale |
| :--- | :--- | :--- | :--- | :--- |
| **Text-to-Speech (TTS)** | `core/speech.py` (`pyttsx3` sync TTS, 50 lines) | `core/speech/engine.py` (Edge TTS async pipeline, active) | **`core/speech/engine.py`** | `core/speech.py` had 0 callers across the repository. `main.py` directly imports `from core.speech.engine import speak`. |
| **Browser Execution** | `core/browser/` (skeleton package with 4 empty files + `utils.py`) | `core/skills/browser.py` (`BrowserSkill`, active) | **`core/skills/browser.py`** | `core/browser/` had 0 callers. `BrowserSkill` is registered in `registry.py` and routed via `router.py`. |
| **AI Mock Provider** | `core/ai/mock_provider.py` (`MockProvider` class) | `core/ai/providers/mock_provider.py` (`MockAIProvider` adapter) | **Both (Complementary)** | `MockAIProvider` imports and delegates to `MockProvider`. Not duplicate; adapter pattern. |
| **Skill Dispatch** | `core/skills/planner.py` (Embedding-based `SkillPlanner`) | `core/skills/classifier.py` + `core/router.py` (Keyword classifier + intent registry) | **`core/skills/classifier.py` + `core/router.py`** | `router.py` solely uses `classifier.classify()`. `SkillPlanner` has 0 production callers (retained as experimental). |

---

## 3. Dead Production Code Cleaned

| Category | File / Module | Size | Action Taken |
| :--- | :--- | :--- | :--- |
| **Obsolete Module** | `core/speech.py` | 50 lines | **Deleted** (superseded by `core/speech/`) |
| **Empty File** | `core/ai/gemini.py` | 0 bytes | **Deleted** (superseded by `core/ai/providers/gemini_provider.py`) |
| **Empty File** | `core/audio/engine.py` | 0 bytes | **Deleted** (abandoned file) |
| **Empty File** | `core/audio/stream.py` | 0 bytes | **Deleted** (abandoned file) |
| **Abandoned Package** | `core/browser/` (`__init__.py`, `browser.py`, `github.py`, `google.py`, `youtube.py`, `utils.py`) | 4 empty files + `utils.py` (31 lines) | **Deleted** (superseded by `core/skills/browser.py`) |
| **Unrouted Module** | `core/skills/planner.py` | 75 lines | **Retained** (experimental semantic planner) |

---

## 4. Test Sandbox & Artifact Cleanup
1. **Sandboxed `tests/test_notes.py`**:
   - Refactored to operate over pytest's `tmp_path` fixture.
   - Added `test_notes_manager_isolation_prevents_repository_pollution` to guarantee test executions never leave files in the live `notes/` workspace.
2. **Cleaned Stray Test Notes**:
   - Deleted 0-byte generated test files: `notes/, Jarvis,.md`, `notes/, shipping,.md`, `notes/, shopping.md`, `notes/shipping, create note shipping, create note shipping,.md`, `notes/Shipping.md`.

---

## 5. Configuration Drift Cleaned
- In `config/settings.py`:
  - Removed unused `SPEECH_RATE = 175` (only referenced by deleted `core/speech.py`).
  - Removed unused `VOICE = "en-US-ChristopherNeural"` (Edge TTS uses `TTS_VOICE = "en-US-AriaNeural"`).

---

## 6. Verification Results (Step 11)
- **Runtime Import Verification**:
  - `python -c "import core.skills; print('core.skills import OK')"`: **PASSED** (all 6 skills registered).
  - `python -c "import core.speech.engine; print('speech engine import OK')"`: **PASSED**.
- **Pytest Full Suite**:
  - `python -m pytest -q`: **161 passed, 6 skipped, 1 warning in 33.84s** (100% pass rate).
- **8 Regression Fixtures**:
  - `python -m pytest tests/test_regression_fixtures.py -v`: **8 passed, 0 failures**.
- **Historical Memory & Unrelated Work Safety**:
  - All canonical memory files (`memory/`) remain clean and synchronized.
  - Uncommitted Web Search and AI provider failover/recovery work remain 100% intact.
