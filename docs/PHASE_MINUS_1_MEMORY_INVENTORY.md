# Phase -1: Step 3 — Memory Inventory & Trace Specification

## 1. Scope and Objective
This document provides an exhaustive, evidence-based inventory and execution trace of every memory-related component, path, and file in Jarvis-v1. It establishes the concrete foundation needed to evaluate components under the canonical memory-selection rule before any refactoring (Step 4).

---

## 2. Canonical Memory-Selection Rule (from Step 1)
1. **Stronger existing test coverage wins.**
2. **If tied, more recent meaningful maintenance wins.**
3. **If tied, fewer external call sites wins.**
4. **If still tied, choose the smaller/clearer implementation and document why.**

---

## 3. Memory Files Discovered

### A. Active Production Code (`core/memory/` & `core/ai/`)
1. [`core/memory/storage.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/storage.py) (`MemoryStorage`): Disk persistence (JSON + exported Markdown).
2. [`core/memory/extractor.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/extractor.py) (`MemoryExtractor`): Regex-based pattern fact extractor.
3. [`core/memory/decision.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/decision.py) (`MemoryDecisionEngine`): Rule-based memory update decision engine.
4. [`core/memory/manager.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/manager.py) (`MemoryManager`): Memory write coordinator and memory file scanner.
5. [`core/memory/fact_parser.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/fact_parser.py) (`FactParser`): Markdown memory parser extracting individual structured facts.
6. [`core/memory/fact_formatter.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/fact_formatter.py) (`FactFormatter`): Conversational natural-language response formatter.
7. [`core/memory/embeddings.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/embeddings.py) (`EmbeddingEngine`): Lazy-loaded, thread-safe `SentenceTransformer` (`all-MiniLM-L6-v2`).
8. [`core/memory/vector_index.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/vector_index.py) (`VectorIndex`): In-memory semantic vector index and cosine similarity search engine.
9. [`core/memory/fact_retriever.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/fact_retriever.py) (`FactRetriever`): Single top-fact retrieval wrapper with confidence threshold (0.25).
10. [`core/memory/context_retriever.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/context_retriever.py) (`ContextRetriever`): Multi-fact context builder for AI conversation prompt injection.
11. [`core/memory/middleware.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/memory/middleware.py) (`MemoryMiddleware`): Primary pre-AI intent routing and memory recall interceptor.
12. [`core/ai/context.py`](file:///c:/Users/kunal/OneDrive/Desktop/jarvis-v1/core/ai/context.py) (`ConversationContext`): In-memory short-term conversation context (working memory).

### B. On-Disk Persistence Data (`memory/`)
- `memory/profile/`: `user.json`, `user.md`, `user_test.json`, `user_test.md`
- `memory/preferences/`: `preferences.json`, `preferences.md`, `editor_preferences.json`, `editor_preferences.md`, `dark_mode.json`, `dark_mode.md`, `programming_preferences.md`
- `memory/projects/`: `jarvis.md`
- `memory/knowledge/`: `learning.md`
- `memory/daily/`, `memory/archive/`: Category directories

### C. Test Files (`tests/`)
- `tests/test_storage.py`, `tests/test_extractor.py`, `tests/test_decision.py`, `tests/test_manager.py`
- `tests/test_fact_parser.py`, `tests/test_fact_formatter.py`, `tests/test_embeddings.py`, `tests/test_vector_index.py`
- `tests/test_fact_retriever.py`, `tests/test_memory_pipeline.py`, `tests/test_memory_routing.py`
- `tests/test_memory_followup.py`, `tests/test_conversation_v2.py`
- `tests/test_regression_fixtures.py` (Fixtures 4 & 5)

### D. Stray / Dead Artifacts
- `kills.manager`: Corrupted root-level stray file containing obsolete `MemoryManager` referencing deleted `core.memory.retriever`.

---

## 4. Candidate Implementation & Component Table

| Component / Path | Location | Purpose | Persistence | Read Path | Write Path | Retrieval Method | Production Call Sites | Test Coverage | Maintenance Evidence | Classification |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`MemoryStorage`** | `core/memory/storage.py` | JSON/MD file persistence | Dual (`.json` + `.md`) under `memory/` | `read()` | `save_memory()` | Direct file read | 1 (`manager.py`) | High (`test_storage.py`, Fixture 4) | Stable since Aug 5 | Storage Layer |
| **`MemoryExtractor`** | `core/memory/extractor.py` | Fact extraction from prompt | None (in-memory) | N/A | `extract()` | Regex patterns | 1 (`manager.py`) | Medium (`test_extractor.py`) | Stable since Aug 5 | Write Helper |
| **`MemoryDecisionEngine`** | `core/memory/decision.py` | Rule-based update decision | None (in-memory) | N/A | `decide()` | Regex patterns | 1 (`manager.py`) | Medium (`test_decision.py`) | Stable since Aug 5 | Write Helper (Duplicate rules) |
| **`MemoryManager`** | `core/memory/manager.py` | Write orchestrator | Disk files | `get_all_memory()` | `process_conversation()` | Scans `memory/*.md` | 1 (`core/ai/ai.py:71`) | High (`test_manager.py`, `test_memory_pipeline.py`, Fixture 4) | Stable since Aug 5 (`6ebb000`) | Write Coordinator |
| **`FactParser`** | `core/memory/fact_parser.py` | Markdown to Fact dicts | None (parses `.md`) | `parse_memory()` | N/A | Markdown heading parsing (`##`) | 2 (`vector_index.py`, `middleware.py`) | High (`test_fact_parser.py`) | Updated Aug 20 (`3e94d60`) | Parser Helper |
| **`EmbeddingEngine`** | `core/memory/embeddings.py` | Embeddings generation | None (lazy model) | `encode()` | N/A | `all-MiniLM-L6-v2` | 2 (`vector_index.py`, `planner.py`) | High (`test_embeddings.py`) | Updated Aug 19 (`8159c1d`) | Embedding Provider |
| **`VectorIndex`** | `core/memory/vector_index.py` | Semantic vector search | In-memory `entries` list | `search()` | `build()` | Cosine similarity (dot product) | 3 (`main.py:66`, `fact_retriever.py`, `context_retriever.py`) | High (`test_vector_index.py`, `test_memory_routing.py`) | Updated Aug 20 (`3e94d60`) | Core Vector Index |
| **`FactRetriever`** | `core/memory/fact_retriever.py` | Single top fact retrieval | None | `retrieve()` | N/A | Calls `vector_index.search(top_k=1, thresh=0.25)` | 1 (`middleware.py:195`) | High (`test_fact_retriever.py`, `test_conversation_v2.py`) | Stable since Aug 5 | Retrieval Helper |
| **`ContextRetriever`** | `core/memory/context_retriever.py` | Multi-fact AI prompt context | None | `retrieve()` | N/A | Keyword filter + `vector_index.search(top_k=5)` | 1 (`core/ai/ai.py:23`) | Covered via AI integration | Stable since Aug 5 (`1ee0c1b`) | Retrieval Helper |
| **`FactFormatter`** | `core/memory/fact_formatter.py` | Natural phrasing formatter | None | `format()`, `format_summary()` | N/A | Rule-based mapping | 1 (`middleware.py`) | High (`test_fact_formatter.py`, `test_memory_routing.py`, `test_memory_followup.py`, Fixture 5) | Actively updated Aug 20 (`4fed2f5`, `823971f`) | Formatter Helper |
| **`MemoryMiddleware`** | `core/memory/middleware.py` | Pre-AI intent & recall controller | None (`pending_followup` state) | `search()` | N/A | Triggers + Overview (`fact_parser`) + Direct (`fact_retriever`) | 1 (`main.py:144`) | Very High (`test_memory_routing.py`, `test_memory_followup.py`, `test_conversation_v2.py`) | Actively updated Aug 20 (`353ff42`, `4fed2f5`) | Core Recall Controller |
| **`ConversationContext`** | `core/ai/context.py` | Short-term conversation history | In-memory `messages` list | `build_prompt()`, `get_history()` | `add_user()`, `add_assistant()` | Sequential list trimming + summarization | 2 (`main.py`, `core/ai/ai.py`) | High (`test_context.py`, `test_conversation_v2.py`) | Actively maintained | Short-Term Context (Not Long-Term) |

---

## 5. Write-Path Trace

```
User Prompt (e.g. "My favorite programming language is Rust.")
  │
  ▼
main.py
  │ (handle_request -> False; memory_middleware.search -> None)
  ▼
core/ai/ai.py: ask_ai(user_prompt)
  │
  ├─► context.add_user(user_prompt)
  ├─► ai_service.chat(full_prompt) -> reply
  ├─► context.add_assistant(reply)
  │
  └─► memory_manager.process_conversation(user_prompt, reply)
        │
        ├─► extractor.extract(user_prompt)
        │     └─► regex match: category="preferences", filename="preferences", field="favorite_programming_language", value="rust"
        │     └─► storage.save_memory("preferences", "preferences", "favorite_programming_language", "rust")
        │           ├─► writes memory/preferences/preferences.json
        │           └─► exports memory/preferences/preferences.md
        │
        └─► decision_engine.decide(user_prompt)
              └─► regex match: action="UPDATE", category="preferences", filename="programming_preferences", content={"favorite_programming_language": "Rust"}
              └─► storage.save_memory("preferences", "programming_preferences", "favorite_programming_language", "Rust")
                    ├─► writes memory/preferences/programming_preferences.json
                    └─► exports memory/preferences/programming_preferences.md
```

### Key Write-Path Characteristics:
- **Synchronous**: Writes occur inline at the end of `ask_ai`.
- **Double Ingestion / Divergent Filenames**: Both `extractor` and `decision_engine` extract facts from the same input, creating two separate files (`preferences.json`/`.md` vs `programming_preferences.json`/`.md`).
- **Dual Persistence**: Saves raw JSON and exports human-readable Markdown.
- **Index Latency**: `vector_index` is not automatically re-indexed upon write.

---

## 6. Read / Recall-Path Trace

### Path A: Pre-AI Conversational Memory Direct Answer
```
User Prompt (e.g. "What is my favorite programming language?" or "What do you know about me?")
  │
  ▼
main.py: handle_request(user_prompt) -> False
  │
  ▼
main.py: memory_middleware.search(user_prompt)
  │
  ├─► 1. is_affirmative_followup(prompt)
  │     └─► if affirmative ("yes", "sure", etc.) and pending_followup:
  │           └─► fact_formatter.format_remaining(facts, offset=3) -> returns reply directly
  │
  ├─► 2. is_ai_correction(prompt) -> if correction, returns None (falls through to AI)
  │
  ├─► 3. Trigger check (regex boundary check across self.triggers)
  │     └─► if no trigger matches -> returns None (falls through to AI)
  │
  ├─► 4. Overview Question Match ("what do you know about me", "tell me about me", etc.)
  │     ├─► fact_parser.parse_memory() (scans all memory/**/*.md)
  │     ├─► fact_formatter.format_summary(facts)
  │     └─► returns conversational summary string (sets pending_followup if >3 facts)
  │
  └─► 5. Specific Fact Question
        ├─► fact_retriever.retrieve(prompt)
        │     └─► vector_index.search(prompt, top_k=1, threshold=0.20)
        │           └─► embedding_engine.encode(prompt) -> dot product with fact vectors
        │     └─► score check: if score < 0.25 -> None
        │
        └─► if fact found:
              └─► fact_formatter.format(fact) -> "Your favorite programming language is Rust."
```

### Path B: Semantic Memory Injection for General AI Queries
```
User Prompt (e.g. "Can you write a poem about my project?")
  │
  ▼
core/ai/ai.py: ask_ai(user_prompt)
  │
  ├─► context_retriever.retrieve(user_prompt)
  │     ├─► Keyword check: any memory_keywords in user_prompt?
  │     ├─► If keyword present: vector_index.search(user_prompt, top_k=5, threshold=0.20)
  │     └─► formats as list: "- field: value"
  │
  ├─► context.build_prompt() (combines system prompt, summary, and recent messages)
  │
  ├─► full_prompt = "Relevant Long-Term Memory:\n{memory_context}\n...\n{conversation_prompt}"
  │
  └─► ai_service.chat(full_prompt)
```

---

## 7. Production Call-Site Counts

| Component | Production Call Sites | Calling Locations |
| :--- | :--- | :--- |
| `memory_middleware` | **1** | `main.py:144` |
| `vector_index` | **3** | `main.py:66` (background warmup), `fact_retriever.py:18`, `context_retriever.py:52` |
| `context_retriever` | **1** | `core/ai/ai.py:23` |
| `memory_manager` | **1** | `core/ai/ai.py:71` |
| `embedding_engine` | **2** | `vector_index.py:61,99`, `core/skills/planner.py:30,48` |
| `fact_parser` | **2** | `vector_index.py:26`, `middleware.py:167` |
| `fact_formatter` | **1** | `middleware.py:8,126,173,199` |
| `storage` | **1** | `core/memory/manager.py:31,63,94` |
| `extractor` | **1** | `core/memory/manager.py:27` |
| `decision_engine` | **1** | `core/memory/manager.py:38` |
| `fact_retriever` | **1** | `middleware.py:195` |

---

## 8. Test Coverage Analysis

| Component | Test Files | Tested Behaviors | Depth |
| :--- | :--- | :--- | :--- |
| `MemoryStorage` | `test_storage.py`, `test_regression_fixtures.py` (Fixture 4) | Save JSON, export Markdown, read markdown, directory creation | Strong unit & integration |
| `MemoryExtractor` | `test_extractor.py` | Pattern extraction from prompt | Basic unit |
| `MemoryDecisionEngine` | `test_decision.py` | Action `UPDATE` / `IGNORE` rules | Basic unit |
| `MemoryManager` | `test_manager.py`, `test_memory_pipeline.py`, `test_regression_fixtures.py` (Fixture 4) | End-to-end conversation write, `get_all_memory` | Strong integration |
| `FactParser` | `test_fact_parser.py` | File parsing, markdown heading parsing | Strong unit |
| `FactFormatter` | `test_fact_formatter.py`, `test_memory_routing.py`, `test_memory_followup.py`, `test_regression_fixtures.py` (Fixture 5) | Single fact formatting, summary grouping, pagination, conversational styling | Very strong behavioral coverage |
| `EmbeddingEngine` | `test_embeddings.py` | Lazy load, encoding vector output | Strong unit |
| `VectorIndex` | `test_vector_index.py`, `test_memory_routing.py` | Build index, search ranking, deduplication | Strong integration |
| `FactRetriever` | `test_fact_retriever.py`, `test_conversation_v2.py` | Top-1 fact retrieval, threshold cutoff | Strong unit & mock integration |
| `ContextRetriever` | `test_conversation_v2.py` | Prompt context generation | Covered via AI tests |
| `MemoryMiddleware` | `test_memory_routing.py`, `test_memory_followup.py`, `test_conversation_v2.py` | Trigger classification, overview formatting, pagination, AI bypass, AI correction | Comprehensive behavioral coverage |

---

## 9. Git Maintenance & Recency Evidence

| Component | Last Modified Commit | Date | Commit Message / Purpose |
| :--- | :--- | :--- | :--- |
| `middleware.py` | `353ff42` | 2026-08-20 02:30:51 | `feat(ai): AI Provider Failover, Diagnostics, and Recovery v1` (AI correction bypass) |
| `fact_parser.py` | `3e94d60` | 2026-08-20 00:45:09 | `fix(memory): include source context in semantic fact indexing` |
| `vector_index.py` | `3e94d60` | 2026-08-20 00:45:09 | `fix(memory): include source context in semantic fact indexing` |
| `fact_formatter.py` | `4fed2f5` | 2026-08-20 00:00:38 | `feat(memory): add conversational follow-up context for short affirmative responses` |
| `embeddings.py` | `8159c1d` | 2026-08-19 22:32:36 | `optimize semantic memory warmup` |
| `context_retriever.py` | `1ee0c1b` | 2026-08-05 23:28:12 | `Lazy-load embedding model and semantic memory index` |
| `manager.py` | `6ebb000` | 2026-08-05 23:11:13 | `Remove legacy memory retrieval from MemoryManager` |
| `storage.py` | `5f9c48d` | 2026-08-05 17:32:08 | `Implement VAD, structured memory, and AI service improvements` |
| `extractor.py` | `5f9c48d` | 2026-08-05 17:32:08 | `Implement VAD, structured memory, and AI service improvements` |
| `decision.py` | `c5763ab` | 2026-08-05 16:33:15 | `Add AI service abstraction layer` |

---

## 10. Duplication & Overlap Analysis

1. **Extraction Duplication (`extractor.py` vs `decision.py`)**:
   - `extractor.py` and `decision.py` implement overlapping regex rules (e.g. `"my favorite programming language is ..."`).
   - In `manager.py`, both are invoked on every user message, causing double writes with divergent filenames:
     - `extractor` writes to `memory/preferences/preferences.json` / `.md`.
     - `decision_engine` writes to `memory/preferences/programming_preferences.json` / `.md`.
2. **Dual-Format Persistence (`.json` + `.md`)**:
   - `storage.py` writes `.json` and then converts/exports `.md`.
   - `fact_parser.py` and `vector_index.py` only ever read and index `.md` files; `.json` files are never parsed by retrieval.
3. **Retrieval Dual Entrypoints (`fact_retriever.py` vs `context_retriever.py`)**:
   - `fact_retriever` is specialized for direct conversational recall (top-1 fact formatted into spoken output).
   - `context_retriever` is specialized for AI prompt injection (top-5 facts formatted into bullet points).
   - Both delegate to the single shared `vector_index`.
4. **Stray File (`kills.manager`)**:
   - Corrupted file in root directory leftover from an earlier edit, importing deleted `retriever.py`.

---

## 11. Current Runtime Path Summary

- **Memory Write**: User input $\to$ `ask_ai` $\to$ `memory_manager.process_conversation` $\to$ `extractor` & `decision_engine` $\to$ `storage.save_memory` $\to$ `memory/<category>/<filename>.md` & `.json`.
- **Memory Recall (Direct)**: User input $\to$ `handle_request` (False) $\to$ `memory_middleware.search` $\to$ `fact_parser` (overview) OR `fact_retriever` $\to$ `vector_index.search` $\to$ `fact_formatter.format` $\to$ Spoken response.
- **Normal AI Query**: User input $\to$ `handle_request` (False) $\to$ `memory_middleware.search` (None) $\to$ `ask_ai` $\to$ `context_retriever.retrieve` $\to$ `vector_index.search` $\to$ prompt injection $\to$ `ai_service.chat`.
- **Conversation Follow-Up**: User input $\to$ `memory_middleware.search` $\to$ `is_affirmative_followup` $\to$ `fact_formatter.format_remaining`.

---

## 12. Candidate Evaluation under Canonical Rule

### Evaluation Matrix:
- **Test Coverage**: `MemoryMiddleware`, `FactFormatter`, `VectorIndex`, `MemoryManager`, and `Storage` all have extensive unit, integration, and regression fixture coverage (150 passing tests).
- **Maintenance Recency**: Actively maintained through commits `353ff42`, `3e94d60`, `4fed2f5`, `823971f` (Aug 19–20, 2026).
- **Production Call Sites**: Unified into a single coordinated pipeline anchored by `main.py` and `core/ai/ai.py`.

### Provisional Canonical Candidate:
**Fact-Based Semantic Memory Architecture** (`core/memory/` pipeline):
- Storage: `core/memory/storage.py`
- Write Pipeline: `core/memory/manager.py` (with unified extraction)
- Vector Indexing & Embeddings: `core/memory/vector_index.py`, `core/memory/embeddings.py`, `core/memory/fact_parser.py`
- Direct Conversational Recall: `core/memory/middleware.py`, `core/memory/fact_retriever.py`, `core/memory/fact_formatter.py`
- AI Context Injection: `core/memory/context_retriever.py`

### Competing / Legacy Candidates:
- There is no competing parallel vector database (older legacy `retriever.py` and `formatter.py` were already purged in earlier commits).
- `decision.py` is a redundant parallel write-path helper that duplicates `extractor.py` and causes filename fragmentation.
- `kills.manager` is an unreferenced, corrupted dead file.

---

## 13. Recommended Next Investigation for Step 4
1. Clean up duplicate write-path logic between `extractor.py` and `decision.py` in `manager.py`.
2. Standardize on unified filename/key conventions in `storage.py`.
3. Eliminate stray artifact `kills.manager`.
4. Ensure `vector_index` supports dynamic re-indexing when new memories are saved.
