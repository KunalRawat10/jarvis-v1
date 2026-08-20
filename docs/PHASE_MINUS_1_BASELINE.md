# Phase -1 Baseline and Pre-Commit Rules

## 1. Baseline Metadata
- **Date / Time**: 2026-08-20T15:09:30+05:30
- **Starting Branch**: `semantic-memory`
- **New Phase -1 Branch**: `feat/phase-minus-1-cleanup`
- **Starting HEAD Commit Hash**: `353ff426edc15570305d03706309c3864872896b`
- **Working Tree State at Start**: Dirty (pre-existing uncommitted changes preserved)
- **Pre-existing Modified Files**:
  - `.env.example`
  - `ARCHITECTURE.md`
  - `config/settings.py`
  - `core/skills/__init__.py`
  - `core/skills/classifier.py`
  - `core/skills/intents.py`
  - `powershell.cmd`
  - `tests/test_classifier.py`
- **Pre-existing Untracked Files / Directories**:
  - `core/search/`
  - `core/skills/web_search.py`
  - `tests/test_web_search.py`
- **Preservation Statement**: No pre-existing changes or uncommitted work were discarded, stashed, reset, reverted, or overwritten. All working-tree modifications and untracked files were carried safely into `feat/phase-minus-1-cleanup`.

---

## 2. Canonical Memory-Selection Rule

1. Stronger existing test coverage wins.
2. If tied, more recent meaningful maintenance wins.
3. If tied, fewer external call sites wins.
4. If still tied, choose the smaller/clearer implementation and document why.

---

## 3. Regression Baseline Test Results

- **Command**: `python -m pytest -q`
- **Exit Code**: `0`
- **Test Output Summary**:
  ```text
  ....................................ss.................................. [ 48%]
  ...............................ss.............s....s.................... [ 97%]
  ....                                                                     [100%]
  ============================== warnings summary ===============================
  ..\..\..\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\google\genai\types.py:42
    C:\Users\kunal\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\google\genai\types.py:42: DeprecationWarning: '_UnionGenericAlias' is deprecated and slated for removal in Python 3.17
      VersionedUnionType = Union[builtin_types.UnionType, _UnionGenericAlias]

  -- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
  142 passed, 6 skipped, 1 warning in 80.74s (0:01:20)
  ```
- **Pre-existing Failures**: None (all 142 tests passing, 6 skipped).
