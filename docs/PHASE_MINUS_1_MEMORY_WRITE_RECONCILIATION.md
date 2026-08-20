# Phase -1: Step 4 & 5 — Memory Write-Path Reconciliation & Deduplication

## 1. Problem Statement
The memory inventory (Step 3) identified a critical write-path duplication in [`core/memory/manager.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/manager.py):
When `MemoryManager.process_conversation(user_message, assistant_message)` was invoked, it sequentially executed two separate pattern-matching engines:
1. `extractor.extract(user_message)` $\to$ writes to `storage.save_memory(...)`
2. `decision_engine.decide(user_message)` $\to$ writes to `storage.save_memory(...)`

This dual invocation caused:
- **Duplicate writes**: A single user fact (e.g. `"My favorite editor is VS Code."`) was written twice during a single conversational turn.
- **Filename fragmentation**: `extractor` targeted canonical bucket files (`preferences/preferences.json`/`.md`), whereas `decision_engine` targeted custom/fragmented filenames (`preferences/editor_preferences.json`/`.md` or `preferences/programming_preferences.json`/`.md` or dynamic preference files like `preferences/dark_mode.json`/`.md`).
- **Index pollution**: Dual on-disk files resulted in multiple entries parsed by `fact_parser` and indexed by `vector_index` with divergent source prefixes.

---

## 2. Behavioral Comparison: `extractor.py` vs `decision.py`

| Behavior / Feature | `extractor.py` (`MemoryExtractor`) | `decision.py` (`MemoryDecisionEngine`) | Assessment | Evidence |
| :--- | :--- | :--- | :--- | :--- |
| **Fact Categories Recognized** | **8 categories**: `name`, `birthday`, `favorite_editor`, `favorite_programming_language`, `likes`, `dislikes`, `projects`, `learning` | **5 categories**: `name`, `favorite_programming_language`, `favorite_editor`, `projects`, `likes` | `extractor` recognizes full canonical domain | `extractor.py:14-129`, `decision.py:20-170` |
| **Prefix Support (`remember ...`)** | Supported across all patterns (`(?:remember\s+)?`) | Not supported (strict exact matches only) | `extractor` handles conversational natural language | Regex patterns |
| **Learning & Dislikes Support** | Supported (`knowledge/learning`, `preferences/dislikes`) | Not supported (`IGNORE`) | `decision` fails to capture knowledge/learning | `test_write_path.py` experiment |
| **Return Schema** | List of dicts `[{"category", "filename", "field", "value"}]` | Single action dict `{"action", "category", "filename", "content"}` | `extractor` supports multi-fact extraction per turn | `extractor.py:148-156`, `decision.py:37-44` |
| **Filename Determinism** | Predictable canonical filenames (`user`, `preferences`, `project`, `learning`) | Fragmented / dynamic filenames (`programming_preferences`, `editor_preferences`, `<preference_name>`) | `extractor` enforces clean category-level organization | Controlled experiment |
| **Value Normalization** | Strips punctuation and trims | Calls `.title()` on languages/names/projects | `extractor` provides clean consistent storage | Function implementations |
| **Test Coverage** | `test_extractor.py`, `test_regression_fixtures.py` (Fixture 4) | `test_decision.py` | `extractor` directly verified by regression baseline | Pytest suite |
| **Maintenance Recency** | Updated Aug 5 (`0c69090`) to expand semantic memory | Created Aug 5 (`c5763ab`), unmaintained since | `extractor` is newer and supersedes `decision` | Git history |
| **Production Call Sites** | 1 (`manager.py:27`) | 1 (`manager.py:38`) | Tied | Codebase grep |

---

## 3. Controlled Experiment Results

| Input Statement | `extractor.py` Output | `decision.py` Output | `MemoryManager` Output (Before Fix) |
| :--- | :--- | :--- | :--- |
| `"My favorite editor is VS Code."` | `preferences/preferences.json`, `.md` | `preferences/editor_preferences.json`, `.md` | **Both sets written (4 files)** |
| `"My favorite programming language is Rust."` | `preferences/preferences.json`, `.md` | `preferences/programming_preferences.json`, `.md` | **Both sets written (4 files)** |
| `"I like dark mode."` | `preferences/preferences.json`, `.md` | `preferences/dark_mode.json`, `.md` | **Both sets written (4 files)** |
| `"I am learning Quantum Computing."` | `knowledge/learning.json`, `.md` | `{"action": "IGNORE"}` | `knowledge/learning.json`, `.md` |
| `"I am working on a Jarvis project."` | `projects/project.json`, `.md` | `{"action": "IGNORE"}` | `projects/project.json`, `.md` |
| `"My name is Kunal."` | `profile/user.json`, `.md` | `profile/user.json`, `.md` | Overwrote same file twice in single turn |

---

## 4. Canonical Selection-Rule Evaluation

| Criterion | `extractor.py` | `decision.py` | Winner | Evidence |
| :--- | :--- | :--- | :--- | :--- |
| **1. Test Coverage** | Direct unit test (`test_extractor.py`) + Regression Fixture 4 (`test_regression_fixtures.py`) | Direct unit test (`test_decision.py`) | **`extractor.py`** | Fixture 4 asserts canonical `preferences/preferences.json` |
| **2. Maintenance Recency** | Extended in `0c69090` (Aug 5 22:26) for semantic retrieval | Created in `c5763ab` (Aug 5 16:33), superseded | **`extractor.py`** | Commit history |
| **3. External Call Sites** | 1 (`core/memory/manager.py`) | 1 (`core/memory/manager.py`) | **Tied** | 1 call site each |
| **4. Implementation Clarity** | Declarative pattern list (162 lines), multi-fact list return | Imperative matching (180 lines), single dict return | **`extractor.py`** | Modular and extensible |

### Selection Conclusion:
**`extractor.py` is the decisive canonical winner.**
`decision.py` was an obsolete pre-semantic write helper that was left active alongside `extractor.py`.

---

## 5. Canonical Memory Write Contract
A canonical memory write operation in Jarvis-v1 MUST guarantee:
1. **Single Canonical Write**: A single user fact MUST create exactly one structured memory entry in its canonical category file.
2. **Deterministic File Placement**:
   - User Profile $\to$ `memory/profile/user.json` & `.md`
   - Preferences $\to$ `memory/preferences/preferences.json` & `.md`
   - Projects $\to$ `memory/projects/project.json` & `.md`
   - Knowledge / Learning $\to$ `memory/knowledge/learning.json` & `.md`
3. **Dual Persistence Synchronization**: Writing a memory updates the corresponding `.json` store and immediately exports the human-readable `.md` store.

---

## 6. Implementation Changes & Verification
1. **Updated [`core/memory/manager.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/manager.py)**:
   - Reconciled `MemoryManager.process_conversation` to solely route through `extractor.extract(...)`.
   - Removed the duplicate second pass and removed the `decision_engine` import.
2. **Added Regression Tests**:
   - Added tests in [`tests/test_manager.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/tests/test_manager.py) asserting that processing a conversation produces exactly one set of canonical files without duplicate/divergent file creation.

---

## 7. Step 5 Final Deduplication & Removal
1. **Confirmation of Obsoleteness**:
   - Repository-wide search confirmed that after `manager.py` reconciliation, no production code imported or called `core.memory.decision` or `MemoryDecisionEngine`.
   - `decision.py` was deleted from `core/memory/`.
2. **Test Suite Reconciliation**:
   - `tests/test_decision.py` only contained a 5-line smoke test (`test_decision_engine`) asserting `isinstance(res, dict)`.
   - Expanded [`tests/test_extractor.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/tests/test_extractor.py) to thoroughly cover all canonical extraction patterns and edge cases across all 8 domains.
   - Removed obsolete `tests/test_decision.py`.
3. **Final Canonical Write Path**:
   ```
   main.py / ask_ai
         │
         ▼
   MemoryManager.process_conversation
         │
         ▼
   MemoryExtractor.extract
         │
         ▼
   MemoryStorage.save_memory
         │
         ▼
   Canonical JSON + Markdown Persistence (memory/<category>/<filename>)
   ```
4. **Deduplication Regression Test Added**:
   - Added `test_no_legacy_decision_engine_invoked` in [`tests/test_manager.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/tests/test_manager.py) to verify that `MemoryManager` has no dependency on `decision_engine` and strictly routes through `MemoryExtractor`.
