# Phase -1: Step 7 & 8 — Dynamic Memory Index Refresh Investigation & Implementation

## 1. Executive Summary & Objective
During Steps 4, 5, and 6, we established the canonical memory write and read paths. A critical operational gap was identified:
When [`core/memory/manager.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/manager.py) writes a new memory fact to disk via `MemoryStorage.save_memory(...)`, the in-memory [`core/memory/vector_index.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/vector_index.py) snapshot was neither refreshed nor invalidated. Consequently, newly stored facts were not visible to same-session retrieval queries (`FactRetriever` or `ContextRetriever`) until application restart or an explicit `build()` call.

In Step 8, we implemented the approved dynamic index refresh strategy: Invalidate Flag + Lazy Rebuild.

---

## 2. Current Write & Index Lifecycles

### A. Write Lifecycle:
1. User prompt $\to$ `main.py` $\to$ `core/ai/ai.py: ask_ai(user_prompt)`.
2. AI generates response $\to$ invokes `memory_manager.process_conversation(user_prompt, reply)`.
3. `extractor.extract(user_prompt)` produces a list of extracted structured facts.
4. For each fact: `storage.save_memory(category, filename, field, value)`:
   - Synchronously writes `memory/<category>/<filename>.json`.
   - Synchronously exports formatted Markdown `memory/<category>/<filename>.md`.
5. **Dynamic Invalidation**: If `extracted` is non-empty, calls `vector_index.invalidate()`.

### B. Index Lifecycle:
1. **Startup Warmup**: `main.py` launches a daemon thread:
   ```python
   threading.Thread(target=vector_index.build, daemon=True).start()
   ```
2. **Dynamic Search Guard**:
   ```python
   if not self.entries or self._dirty:
       self.build()
   ```
3. **Index State**: `self._dirty` is cleared to `False` upon successful completion of `build()`.

---

## 3. Root Cause of Same-Session Retrieval Staleness
- `VectorIndex.entries` was previously populated once and cached indefinitely in memory.
- `search()` previously only checked `if not self.entries: self.build()`. Because `self.entries` was non-empty after startup, subsequent calls never re-read disk files.
- Writes to disk did not mutate or invalidate `self.entries`.

---

## 4. VectorIndex State Model & Concurrency Audit

### Existing State & Locking:
- `self.entries = []`: Holds in-memory list of entry dictionaries `{"category", "field", "value", "vector"}`.
- `self._dirty = False`: Tracks index staleness across memory writes.
- `self._lock = threading.Lock()`: Acquired inside `invalidate()` and `build()`.
- Inside `build()`:
  - `facts = fact_parser.parse_memory()` reads all `.md` files under `memory/`.
  - Facts are deduplicated using `(category.lower(), field.lower(), value.lower())` tuples.
  - Dense 384-dimensional embeddings are generated via `embedding_engine.encode(text)`.
  - `new_entries` list is constructed locally.
  - At the end of the `with self._lock:` block, `self.entries = new_entries` executes an atomic reference swap and sets `self._dirty = False`.
- Inside `search(query, top_k, threshold)`:
  - Iterates over the list reference `self.entries` without mutating it.
  - Atomic reference replacement in `build()` ensures `search()` can safely execute concurrently without encountering partial or corrupted index states.

---

## 5. Multi-Fact Writes, Updates, and Failure Edge Cases

### A. Multi-Fact Writes:
- An utterance such as `"My name is Kunal and I like dark mode"` produces multiple facts (`profile/user` and `preferences/preferences`).
- Calling `vector_index.invalidate()` once at the conclusion of `MemoryManager.process_conversation(...)` ensures a single invalidation event per conversational turn.

### B. Existing-Fact Updates:
- When a fact is updated (e.g. changing `"favorite_editor"` from `"vs code"` to `"neovim"`):
  - `storage.save_memory` overwrites `preferences.json` and regenerates `preferences.md`.
  - Re-parsing `preferences.md` during `build()` produces only the new value (`"neovim"`), ensuring stale vectors are completely eliminated from the index.

### C. Failed Writes:
- If `extractor.extract(user_message)` returns `[]` (no fact detected), no storage writes occur and no index invalidation is triggered.
- If a storage write raises an unhandled exception, the invalidation hook at the end of `process_conversation` is not reached, preventing index corruption.
- If `build()` fails with an exception, `self._dirty` remains `True` and is not prematurely cleared.

---

## 6. Strategy Comparison

| Dimension | Strategy A: Immediate Full Rebuild | Strategy B: Invalidate Flag + Lazy Rebuild (Implemented) | Strategy C: Incremental Vector Patching | Strategy D: Dirty Flag + Background Worker |
| :--- | :--- | :--- | :--- | :--- |
| **Mechanics** | Call `vector_index.build()` directly at end of `process_conversation` | Set `self._dirty = True`; rebuild in `search()` when dirty | Compute vector for new fact and patch `self.entries` list in memory | Set dirty flag; spawn thread to call `build()` |
| **Write Latency** | $\approx 10-30\text{ ms}$ for typical fact base (10–50 facts) | **0 ms** (instant flag assignment) | $\approx 2\text{ ms}$ | **0 ms** |
| **Search Latency** | **0 ms** (index is already hot) | $\approx 10-30\text{ ms}$ only on the first search following a write | **0 ms** | Variable (depends on thread scheduling) |
| **Correctness** | **100%** (always in sync with disk) | **100%** (always in sync with disk) | **High Risk** (cannot easily handle updates, deletes, context prefixes) | **Medium Risk** (race if search occurs before thread finishes) |
| **Implementation Complexity** | Minimal (1 method call) | Minimal (1 flag + check) | High (complex list patching & diff logic) | Moderate (thread management) |
| **Architectural Fit** | Excellent | Excellent | Poor (bypasses markdown source of truth) | Moderate |

---

## 7. Implementation Summary (Step 8)

### Changes Made:
1. **[`core/memory/vector_index.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/vector_index.py)**:
   - Added `self._dirty = False` in `VectorIndex.__init__`.
   - Added `invalidate(self)`: thread-safe method setting `self._dirty = True`.
   - Updated `build(self)`: sets `self._dirty = False` upon successful entry construction.
   - Updated `search(self, ...)`: triggers `self.build()` if `not self.entries or self._dirty`.
2. **[`core/memory/manager.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/manager.py)**:
   - Imported `vector_index`.
   - In `process_conversation`, added `if extracted: vector_index.invalidate()` after all facts are persisted.
3. **[`tests/test_vector_index.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/tests/test_vector_index.py)**:
   - Added `test_dynamic_refresh_new_fact_same_session`: validates immediate recall in same session.
   - Added `test_dynamic_refresh_existing_fact_update`: validates update purging stale values.
   - Added `test_dynamic_refresh_multi_fact_invalidation`: validates multi-fact single invalidation.
   - Added `test_no_invalidation_on_noop_conversation`: validates no-op conversations don't dirty index.
   - Added `test_build_failure_safety`: validates build exception keeps dirty flag `True`.

---

## 8. Verification Results
- **Pytest Suite**: All 159 tests passing (159 passed, 6 skipped, 1 warning in 33.45s).
- **Zero Regressions**: All 8 initial regression fixtures and prior step tests remain 100% passing.
- **Safety**: Real user memory files under `memory/` remain completely untouched.
