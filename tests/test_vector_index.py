import pytest
from unittest.mock import patch, MagicMock
from core.memory.vector_index import VectorIndex, vector_index
from core.memory.manager import MemoryManager
from core.memory.storage import MemoryStorage
from core.memory.fact_parser import fact_parser
from core.memory.fact_retriever import FactRetriever


def test_vector_index_search():
    vector_index.build()
    results = vector_index.search("When is my birthday?")
    assert isinstance(results, list)


def test_dynamic_refresh_new_fact_same_session(tmp_path):
    """
    Test A: Writing a new fact dynamically marks the index dirty and makes the
    new fact searchable on the very next retrieval in the same session.
    """
    test_storage = MemoryStorage()
    test_storage.root = tmp_path
    test_storage._create_directories()

    idx = VectorIndex()

    def mock_parse():
        facts = []
        for file in tmp_path.rglob("*.md"):
            facts.extend(fact_parser.parse_file(file))
        return facts

    with patch("core.memory.vector_index.fact_parser.parse_memory", side_effect=mock_parse), \
         patch("core.memory.manager.storage", test_storage), \
         patch("core.memory.manager.vector_index", idx):

        # 1. Initial build on empty/clean directory
        idx.build()
        assert len(idx.entries) == 0
        assert idx._dirty is False

        # 2. Write a new fact
        mgr = MemoryManager()
        mgr.process_conversation(
            user_message="My favorite programming language is Rust.",
            assistant_message="Got it.",
        )

        # 3. Verify index is marked dirty
        assert idx._dirty is True

        # 4. Perform search immediately in same session
        results = idx.search("What is my favorite programming language?")
        assert len(results) > 0
        score, top_fact = results[0]
        assert "programming language" in top_fact["field"].lower() or "favorite" in top_fact["field"].lower()
        assert top_fact["value"] == "rust"

        # 5. Verify index is no longer dirty after search rebuilt it
        assert idx._dirty is False


def test_dynamic_refresh_existing_fact_update(tmp_path):
    """
    Test B: Updating an existing fact (e.g. VS Code -> Neovim) invalidates the index,
    rebuilds with the new value, and does NOT return the stale old value.
    """
    test_storage = MemoryStorage()
    test_storage.root = tmp_path
    test_storage._create_directories()

    idx = VectorIndex()

    def mock_parse():
        facts = []
        for file in tmp_path.rglob("*.md"):
            facts.extend(fact_parser.parse_file(file))
        return facts

    with patch("core.memory.vector_index.fact_parser.parse_memory", side_effect=mock_parse), \
         patch("core.memory.manager.storage", test_storage), \
         patch("core.memory.manager.vector_index", idx):

        mgr = MemoryManager()

        # 1. Write initial preference
        mgr.process_conversation(
            user_message="My favorite editor is VS Code.",
            assistant_message="Noted.",
        )
        results = idx.search("favorite editor")
        assert len(results) > 0
        assert results[0][1]["value"] == "vs code"

        # 2. Update preference to Neovim
        mgr.process_conversation(
            user_message="My favorite editor is Neovim.",
            assistant_message="Updated.",
        )
        assert idx._dirty is True

        # 3. Search immediately
        updated_results = idx.search("favorite editor")
        assert len(updated_results) > 0
        assert updated_results[0][1]["value"] == "neovim"

        # Ensure no stale entry for VS Code remains in the index entries
        all_values = [e["value"] for e in idx.entries]
        assert "neovim" in all_values
        assert "vs code" not in all_values


def test_dynamic_refresh_multi_fact_invalidation(tmp_path):
    """
    Test C: Processing a multi-fact message triggers invalidation once and
    makes all newly persisted facts available on the next retrieval.
    """
    test_storage = MemoryStorage()
    test_storage.root = tmp_path
    test_storage._create_directories()

    idx = VectorIndex()

    def mock_parse():
        facts = []
        for file in tmp_path.rglob("*.md"):
            facts.extend(fact_parser.parse_file(file))
        return facts

    with patch("core.memory.vector_index.fact_parser.parse_memory", side_effect=mock_parse), \
         patch("core.memory.manager.storage", test_storage), \
         patch("core.memory.manager.vector_index", idx):

        mgr = MemoryManager()
        mgr.process_conversation(
            user_message="My name is Kunal and I am learning Quantum Computing.",
            assistant_message="Got it.",
        )

        assert idx._dirty is True

        results = idx.search("Who am I and what am I learning?")
        assert len(idx.entries) >= 2
        fields = {e["field"].lower() for e in idx.entries}
        assert "name" in fields
        assert "topic" in fields


def test_no_invalidation_on_noop_conversation():
    """
    Test D: Processing a message with no extracted facts does NOT invalidate the index.
    """
    idx = VectorIndex()
    idx._dirty = False
    idx.entries = [{"category": "profile", "field": "name", "value": "test", "vector": [0.1] * 384}]

    mgr = MemoryManager()
    with patch("core.memory.manager.vector_index", idx):
        mgr.process_conversation(
            user_message="Tell me a joke about computers.",
            assistant_message="Why do programmers prefer dark mode? Because light attracts bugs.",
        )

    # Invalidate should NOT have been called
    assert idx._dirty is False
    assert len(idx.entries) == 1


def test_build_failure_safety():
    """
    Test E: If build() fails with an exception, _dirty state is NOT cleared.
    """
    idx = VectorIndex()
    idx._dirty = True

    with patch("core.memory.vector_index.fact_parser.parse_memory", side_effect=RuntimeError("Disk I/O error")):
        with pytest.raises(RuntimeError):
            idx.build()

    # Dirty state remains True because build did not succeed
    assert idx._dirty is True