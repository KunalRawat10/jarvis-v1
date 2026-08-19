# AGENTS — Instructions for AI Coding Agents

This document tells an AI coding agent how to safely and productively work on this repository.

**High-level rules**
- Never modify source code without following the "Explain Before Edit" rule below and receiving human approval. See the section **Rules for explaining changes before editing**.
- Preserve observable behavior and existing tests unless a change is explicitly intended to alter behavior and is approved by a human reviewer.
- Keep all changes small and incremental. Implement one focused change per commit/PR.

**Coding standards**
- Follow existing repository style (PEP 8 for Python). Keep function and variable names descriptive and consistent with surrounding code.
- Prefer readability over cleverness. Avoid deep one-line expressions when a few lines improve clarity.
- Add minimal, focused unit tests for any behavior change. Tests go in the `tests/` directory.
- Update `ARCHITECTURE.md` when you change architecture or execution flow.

**Architecture rules**
- Respect module boundaries: audio, speech, AI, skills, memory and utils are separate concerns under `core/`.
- Don’t introduce global mutable state outside existing patterns (`core/ai/context.py`, `core/logger.py`).
- Heavy assets and models must be loaded lazily (only when first used) and cached on module objects.
- Exported public functions and classes should keep their current signatures unless a coordinated, documented refactor is approved.

**Performance goals**
- Target minimal increases to resident memory (RSS) and CPU usage for small datasets (100–1,000 facts). Changes that reduce memory use are preferred.
- Maintain low-latency interactive behavior: audio capture → STT → response should remain responsive on commodity laptops.
- Avoid regressions that increase cold-start time of the assistant (e.g., loading a significantly larger model at startup).

**Memory optimization goals**
- Reduce per-fact memory overhead in the memory index (prefer contiguous arrays over many small objects).
- Store large numeric arrays in compact dtypes where acceptable (e.g., `float16` for stored embeddings) — only after validation that recall remains acceptable.
- Use streaming/iterative build steps when processing many files to avoid high transient peaks.
- Keep model objects and large arrays referenced from a single module-level container to avoid accidental duplication.

**CPU optimization goals**
- Vectorize operations with NumPy whenever possible; avoid Python-level loops over facts for math-heavy operations.
- Use efficient similarity calculations (matrix operations) and batch encoding when calling the embedding model.
- Guard expensive operations (index rebuilds, encoding of large sets) behind explicit APIs so they run only when needed.

**Testing procedure**
- Run the full test suite before and after changes:

```bash
python -m pytest -q
```

- For interactive features (audio, STT, TTS) add unit tests that mock external dependencies (models, audio I/O) rather than requiring hardware.
- When changing memory/search behavior, include deterministic unit tests that:
  - Build a small index from controlled `.md` files under `memory/` (use temporary dirs).
  - Assert that `core/memory/vector_index.vector_index.search(...)` returns expected top results for known queries.
- Measure memory/CPU impact for significant changes using a simple script to capture RSS before/after a targeted operation. Include the script or commands in the PR.

**Git workflow**
- Branching: create a short-lived feature branch for every change: `feat/<short-description>` or `fix/<short-description>`.
- Commit style: small, focused commits with imperative messages (e.g., `Improve vector index memory layout`).
- Pull Requests: open a PR with a clear description, link to related issue (if any), list of files changed, and the performance measurements (if applicable).
- Reviews: request at least one human reviewer and include test results in the PR description.

**Files and locations to avoid modifying (by default)**
- Do not edit runtime user data or generated artifacts:
  - `memory/` (persisted user memories)
  - `logs/` (runtime logs)
- Do not modify packaging or dependency files without human approval:
  - `requirements.txt` [requirements.txt](requirements.txt)
  - `pyproject.toml` (if present)
- Avoid changing the main entry point or high-level orchestration without approval:
  - `main.py` [main.py](main.py)
- Architecture and agent guidance files must be preserved:
  - `ARCHITECTURE.md` [ARCHITECTURE.md](ARCHITECTURE.md)
  - `AGENTS.md` (this file)

**Rules for preserving behavior**
- All changes must preserve public behavior unless explicitly stated. Use unit tests and regression tests to verify:
  - Intent classification still maps the same sample inputs to the same intents.
  - Memory reads/writes (JSON + exported `.md`) remain compatible with existing parser logic.
  - AI fallback remains functional and produces text responses in the existing call path.
- If behavior change is necessary, document the rationale, the expected differences, and include migration steps.

**Rules for explaining changes before editing**
Before making any source edit, the agent must produce a concise proposal that includes:
1. Summary: one-paragraph description of the planned change.
2. Motivation: why the change is needed (bugfix, performance, clarity).
3. Files to be edited: list file paths.
4. Impact: runtime behavior, tests to be updated, and risks.
5. Rollback plan: how to revert if tests fail or regressions appear.
6. Measured baseline: brief snapshot of relevant metrics (memory RSS, index size, test count) and the test commands used to measure them.

Wait for human approval before proceeding. If human approves, create a single commit per optimization and run the test suite.

**Commit and PR requirements**
- Each PR must include:
  - The explanation described above.
  - A link to the baseline measurements and post-change measurements.
  - A test plan describing how the reviewer can validate correctness and performance.

**Operational safety rules**
- Never ship secrets or API keys in the codebase. If a change needs credentials, instruct the human to provide them via environment variables or `.env` and document required variables in `ARCHITECTURE.md` or the PR.
- Do not run or include unverified third-party binaries or host-signed artifacts without explicit approval.

**When to escalate to a human**
- If a change requires modifying user data formats in `memory/` or external dependencies.
- If a change increases model memory requirements or changes which model is used in `core/memory/embeddings.py` or `core/transcriber.py`.
- Any change that causes test failures on the main branch or adds >50% resident memory cost for standard workloads.

**Appendix: Useful entry points and references**
- `main.py` — main loop and orchestration [main.py](main.py)
- `core/router.py` — routing and skill dispatch [core/router.py](core/router.py)
- `core/memory/vector_index.py` — memory index and search [core/memory/vector_index.py](core/memory/vector_index.py)
- `core/memory/embeddings.py` — embedding model loader [core/memory/embeddings.py](core/memory/embeddings.py)
- `core/ai/ai.py` — AI fallback glue code [core/ai/ai.py](core/ai/ai.py)
- `ARCHITECTURE.md` — architecture summary [ARCHITECTURE.md](ARCHITECTURE.md)

If you are an automated agent: always produce the pre-edit proposal described above and wait for explicit human approval before creating or modifying files.