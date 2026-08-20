# Phase -1: Step 6 — Memory Retrieval Reconciliation & Inventory

## 1. Executive Summary & Scope
This document provides an exhaustive inventory, call-graph trace, lifecycle audit, and evaluation of all memory retrieval paths in Jarvis-v1.

Unlike the write path (which contained duplicate extraction engines resolved in Steps 4 & 5), the memory retrieval subsystem is organized around a single shared vector index with two specialized, non-competing access adapters:
1. **Direct Conversational Recall**: [`core/memory/middleware.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/middleware.py) + [`core/memory/fact_retriever.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/fact_retriever.py) + [`core/memory/fact_formatter.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/fact_formatter.py)
2. **AI Prompt Context Enrichment**: [`core/memory/context_retriever.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/context_retriever.py)

Both adapters delegate directly to the underlying [`core/memory/vector_index.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/vector_index.py).

---

## 2. All Retrieval & Indexing Components Discovered

| Component | File Location | Class / Function | Purpose | Input | Output | Storage Source | Uses Vectors? | Format | Status / Active? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`MemoryMiddleware`** | `core/memory/middleware.py` | `MemoryMiddleware.search()` | Pre-AI conversational recall interceptor | `prompt: str` | `str \| None` | Memory files via `fact_parser` / `fact_retriever` | Yes (for fact questions) | Spoken natural language | **Active** (Primary entrypoint from `main.py`) |
| **`FactRetriever`** | `core/memory/fact_retriever.py` | `FactRetriever.retrieve()` | High-confidence top-1 fact retrieval | `question: str` | `dict \| None` | In-memory `vector_index` | Yes (`top_k=1`, threshold `0.25`) | Structured Fact dict | **Active** (Called by `middleware.py`) |
| **`ContextRetriever`** | `core/memory/context_retriever.py` | `ContextRetriever.retrieve()` | Multi-fact prompt context injection | `query: str` | `str` (bullet list) | In-memory `vector_index` | Yes (`top_k=5`, threshold `0.20`) | Markdown bullet list | **Active** (Called by `core/ai/ai.py`) |
| **`VectorIndex`** | `core/memory/vector_index.py` | `VectorIndex.build()`, `search()` | In-memory semantic vector index | `query: str` | `[(score, fact), ...]` | Parsed `memory/**/*.md` | Yes (Cosine similarity dot-product) | Scored list of dicts | **Active** (Core semantic search engine) |
| **`EmbeddingEngine`** | `core/memory/embeddings.py` | `EmbeddingEngine.encode()` | Dense vector embedding generator | `text: str` | `np.ndarray` (384-dim) | `SentenceTransformer` (`all-MiniLM-L6-v2`) | Yes (model loader) | Normalized float vectors | **Active** (Shared embedding engine) |
| **`FactParser`** | `core/memory/fact_parser.py` | `FactParser.parse_memory()` | Markdown file parser | Directory path | `[{"category", "source", "field", "value"}]` | `memory/**/*.md` files | No (Text parsing) | Fact dictionaries | **Active** (Used by `vector_index` & `middleware`) |
| **`FactFormatter`** | `core/memory/fact_formatter.py` | `FactFormatter.format()`, `format_summary()` | Conversational response synthesizer | Fact dict / list | `str` (clean English sentences) | In-memory fact dicts | No (Template formatting) | Spoken sentences | **Active** (Used by `middleware.py`) |
| **`MemoryManager`** | `core/memory/manager.py` | `MemoryManager.get_all_memory()` | Raw memory dump | None | `str` (all raw markdown concatenated) | `memory/**/*.md` files | No (Raw file read) | Raw Markdown text | **Diagnostic / Test only** |

---

## 3. Production Call Graph

```
===================================================================================
                             USER SPEECH / PROMPT
===================================================================================
                                      │
                                      ▼
                                   main.py
                                      │
                   ┌──────────────────┴──────────────────┐
                   │                                     │
           [1. Skill Match?]                     [2. Not Handled]
                   │                                     │
                   ▼                                     ▼
           core/router.py                    core/memory/middleware.py
           (Returns skill reply)                         │
                                      ┌──────────────────┴──────────────────┐
                                      │                                     │
                             [Overview Query?]                     [Fact Query?]
                                      │                                     │
                                      ▼                                     ▼
                            fact_parser.parse_memory()         fact_retriever.retrieve()
                                      │                                     │
                                      ▼                                     ▼
                         fact_formatter.format_summary()       vector_index.search(top_k=1)
                                      │                                     │
                                      ▼                                     ▼
                           (Direct Spoken Answer)              fact_formatter.format()
                                                                            │
                                                                            ▼
                                                                  (Direct Spoken Answer)
                                                                            │
                                      ┌─────────────────────────────────────┘
                                      │ [No Match / None returned]
                                      ▼
                               core/ai/ai.py: ask_ai()
                                      │
                                      ├─► context_retriever.retrieve(user_prompt)
                                      │     ├─► Keyword gate check (memory_keywords)
                                      │     ├─► vector_index.search(user_prompt, top_k=5)
                                      │     └─► formats bullet list: "- field: value"
                                      │
                                      ├─► context.build_prompt() (history + summary)
                                      │
                                      ├─► full_prompt = memory_context + conversation_prompt
                                      │
                                      └─► ai_service.chat(full_prompt) -> AI Response
```

---

## 4. Vector Index Lifecycle & Staleness Analysis

### Lifecycle:
1. **Startup Warmup**:
   - `main.py` lines 65-68 spawns a daemon thread executing `vector_index.build()`.
   - Loads `SentenceTransformer("all-MiniLM-L6-v2")` into memory.
   - Parses all `.md` files in `memory/`, generates normalized 384-dimensional dense vectors, deduplicates identical facts via `(category, field, value)` tuples, and populates `vector_index.entries`.
2. **Lazy Initialization Fallback**:
   - `vector_index.search()` checks `if not self.entries: self.build()`.
   - Guarantees search never executes against an empty uninitialized state even if called before the background warmup completes.

### Staleness Behavior (Critical Audit Finding):
- When a new memory fact is written via `MemoryManager.process_conversation` $\to$ `MemoryStorage.save_memory`:
  - Files on disk under `memory/` are updated immediately.
  - **However, `vector_index.entries` is NOT refreshed or invalidated.**
  - The in-memory vector index retains the snapshot built at application startup.
  - As a result, facts written during the active session are not searchable by `FactRetriever` or `ContextRetriever` until the application restarts or `vector_index.build()` is manually called.
- *Status*: Documented here; fix deferred to future implementation step.

---

## 5. Candidate Evaluation under Canonical Selection Rule

| Evaluation Criterion | `FactRetriever` (Direct Recall) | `ContextRetriever` (AI Context) | `VectorIndex` (Core Engine) |
| :--- | :--- | :--- | :--- |
| **1. Test Coverage** | Direct unit test in `test_fact_retriever.py`, mock integration in `test_conversation_v2.py` | Integration tested via `test_conversation_v2.py` and AI service pipeline | Unit tests in `test_vector_index.py`, routing in `test_memory_routing.py`, Fixtures |
| **2. Maintenance Recency** | Stable since Aug 5 | Stable since Aug 5 | Actively maintained; updated Aug 20 (`3e94d60`) for source context prefixing |
| **3. Production Call Sites** | 1 (`middleware.py:195`) | 1 (`core/ai/ai.py:23`) | 3 (`main.py:66`, `fact_retriever.py:18`, `context_retriever.py:52`) |
| **4. Implementation Clarity** | 35 lines; pure single-fact adapter with confidence threshold | 72 lines; keyword gatekeeper + multi-fact bullet generator | 150 lines; clean thread-safe vector similarity index |
| **Redundancy Assessment** | **Not redundant**: Serves direct user Q&A | **Not redundant**: Serves LLM prompt enrichment | **Core Foundation**: Single shared vector engine |

### Evaluation Verdict:
- There are **no competing/conflicting retrieval implementations** in `core/memory/`.
- `FactRetriever` and `ContextRetriever` are specialized adapters with distinct outputs (spoken response vs. prompt context) and distinct confidence thresholds ($0.25$ vs $0.20$), both consuming the canonical `VectorIndex`.

---

## 6. Test Coverage Audit & Gaps

### Existing Coverage:
- `tests/test_vector_index.py`: Tests `vector_index.build()` and `vector_index.search()` return scored lists.
- `tests/test_fact_parser.py`: Tests markdown parsing and field extraction.
- `tests/test_embeddings.py`: Tests embedding generation.
- `tests/test_fact_retriever.py`: Tests top-1 fact retrieval.
- `tests/test_fact_formatter.py`: Tests single-fact formatting.
- `tests/test_memory_routing.py`: Tests overview summaries, general prompt bypass, and fact retrieval formatting.
- `tests/test_memory_followup.py`: Tests affirmative follow-ups and pagination.
- `tests/test_regression_fixtures.py` (Fixture 5): Canonical memory recall format validation.

### Coverage Gaps Identified:
1. **Staleness / Dynamic Re-indexing Test**: No existing test currently asserts that a fact written during an active session becomes immediately searchable in `vector_index` without an application restart.
2. **Confidence Cutoff Boundary Test**: No test specifically asserts that facts with similarity $< 0.25$ return `None` in `FactRetriever`.

---

## 7. Deferred Issues & Proposed Implementation Roadmap

### Deferred Items:
1. **Dynamic Index Invalidation / Rebuild**:
   - Add a lightweight notification or refresh hook from `MemoryStorage.save_memory` / `MemoryManager.process_conversation` to `vector_index.build()` (or incremental entry insertion).
2. **Historical File Cleanup in `memory/`**:
   - Cleaning up historical duplicate files (`editor_preferences.md`, `programming_preferences.md`, `dark_mode.md`) remains deferred.
3. **Dead Root Artifact Removal**:
   - Removal of `kills.manager` remains deferred.

### Proposed Next Step:
- Present this retrieval inventory and architecture report for human review before initiating any code edits or cache invalidation logic.
