"""
Phase -1 Regression Fixtures (8 Canonical Test Fixtures)

These tests establish an independent, deterministic definition of "working"
across all critical functional boundaries before any refactoring or cleanup.

Fixtures:
1. WAKE-WORD: Mocked/deterministic VAD and speech activation test.
2. FACTUAL QUERY: General query routing to AI service without skill/memory interception.
3. KNOWN SKILL COMMAND: Skill selection and execution (Calculator/Harmless skill).
4. MEMORY WRITE: Canonical fact extraction and storage in isolated temporary storage.
5. MEMORY RECALL: Canonical memory retrieval and conversational formatting.
6. NOISY / AMBIGUOUS SPEECH: STT prompting vocabulary and speech normalization.
7. UNKNOWN COMMAND: Graceful routing fallback with no unintended skill execution.
8. WAKE / ECHO EDGE CASE: VAD silence suppression and Whisper initial-prompt hallucination guard.
"""

import json
from pathlib import Path
from unittest.mock import MagicMock, patch
import numpy as np
import pytest

from core.ai.ai import ask_ai
from core.ai.context import context
from core.audio.vad import VoiceActivityDetector, vad
from core.memory.fact_formatter import fact_formatter
from core.memory.manager import MemoryManager
from core.memory.middleware import memory_middleware
from core.memory.storage import MemoryStorage
from core.router import handle_request
from core.skills.classifier import classifier
from core.skills.intents import Intent
from core.speech.normalizer import speech_normalizer
from core.transcriber import INITIAL_PROMPT, HOTWORDS, transcribe


# =============================================================================
# FIXTURE 1: WAKE-WORD / VOICE ACTIVITY ACTIVATION
# =============================================================================

def test_fixture_1_wake_word_vad_activation():
    """
    Fixture 1: Verify speech triggers VAD activation while silence does not.
    Deterministic: Uses synthetic audio chunks against VoiceActivityDetector.
    """
    detector = VoiceActivityDetector(silence_threshold=300, chunk_size=1024)

    silence_chunk = np.zeros(1024, dtype=np.int16)
    noise_below_threshold = np.full(1024, 100, dtype=np.int16)
    active_speech_chunk = np.random.randint(1000, 5000, size=1024, dtype=np.int16)

    assert detector.is_speech(silence_chunk) is False
    assert detector.is_speech(noise_below_threshold) is False
    assert detector.is_speech(active_speech_chunk) is True


# =============================================================================
# FIXTURE 2: FACTUAL QUERY (AI GENERAL RESPONSE PATH)
# =============================================================================

def test_fixture_2_factual_query_ai_routing():
    """
    Fixture 2: Verify a factual/general AI prompt routes to AI service and returns reply.
    Deterministic: Mocks ai_service.chat to isolate from external networks/APIs.
    """
    prompt = "Explain why the sky appears blue in clear daylight."

    # 1. Verify router does not hijack with a skill
    handled, reply = handle_request(prompt)
    assert handled is False
    assert reply is None

    # 2. Verify memory middleware does not misclassify as personal memory
    memory_middleware.pending_followup = None
    mem_reply = memory_middleware.search(prompt)
    assert mem_reply is None

    # 3. Verify AI service fallback returns correct response
    canned_ai_response = (
        "The sky appears blue due to Rayleigh scattering, where shorter blue "
        "wavelengths of sunlight are scattered more than other wavelengths."
    )
    with patch("core.ai.ai.ai_service.chat", return_value=canned_ai_response) as mock_chat:
        response = ask_ai(prompt)
        assert response == canned_ai_response
        assert mock_chat.called


# =============================================================================
# FIXTURE 3: KNOWN SKILL COMMAND (ROUTING & INVOCATION)
# =============================================================================

def test_fixture_3_known_skill_routing_and_invocation():
    """
    Fixture 3: Verify known skill prompt is routed and executed correctly.
    Deterministic: Tests calculator skill via handle_request without external side-effects.
    """
    prompt = "Calculate 15 * 4"

    handled, reply = handle_request(prompt)

    assert handled is True
    assert reply is not None
    assert "60" in reply


# =============================================================================
# FIXTURE 4: MEMORY WRITE (CANONICAL STORAGE PIPELINE)
# =============================================================================

def test_fixture_4_memory_write_canonical_storage(tmp_path):
    """
    Fixture 4: Verify personal statement extracts and stores facts into isolated storage.
    Deterministic: Points storage root to temporary directory (tmp_path).
    """
    test_storage = MemoryStorage()
    test_storage.root = tmp_path
    test_storage._create_directories()

    mgr = MemoryManager()

    with patch("core.memory.manager.storage", test_storage):
        mgr.process_conversation(
            user_message="My favorite programming language is Rust.",
            assistant_message="I'll remember that you like Rust.",
        )

    pref_json = tmp_path / "preferences" / "preferences.json"
    pref_md = tmp_path / "preferences" / "preferences.md"

    assert pref_json.exists()
    assert pref_md.exists()

    data = json.loads(pref_json.read_text(encoding="utf-8"))
    assert "rust" in str(data.values()).lower()


# =============================================================================
# FIXTURE 5: MEMORY RECALL (CANONICAL RETRIEVAL PATH)
# =============================================================================

def test_fixture_5_memory_recall_canonical_path():
    """
    Fixture 5: Verify stored memory fact is formatted into natural conversational output.
    Deterministic: Tests fact_formatter and memory middleware logic directly.
    """
    fact = {
        "category": "preferences",
        "field": "favorite language",
        "value": "Python",
    }

    formatted = fact_formatter.format(fact)
    assert formatted == "Your favorite language is Python."

    # Verify no raw markdown headers leak to the user
    assert "#" not in formatted
    assert "##" not in formatted


# =============================================================================
# FIXTURE 6: NOISY / AMBIGUOUS SPEECH (NORMALIZER & STT VOCABULARY)
# =============================================================================

def test_fixture_6_noisy_ambiguous_speech_normalization():
    """
    Fixture 6: Verify speech normalizer resolves common acoustic ambiguities
    and transcriber includes essential domain vocabulary.
    Deterministic: Direct string normalization test and hotword assertion.
    """
    # 1. Normalizer corrections
    assert speech_normalizer.normalize("write a node titled grocery") == "write a note titled grocery"
    assert speech_normalizer.normalize("open dockuments folder") == "open documents folder"
    assert speech_normalizer.normalize("re-name file report .txt") == "rename file report.txt"

    # 2. STT vocabulary assertions
    assert "note" in HOTWORDS.lower()
    assert "notes" in HOTWORDS.lower()
    assert "rename" in HOTWORDS.lower()
    assert "documents" in HOTWORDS.lower()
    assert "calculate" in HOTWORDS.lower()


# =============================================================================
# FIXTURE 7: UNKNOWN COMMAND (ROUTING FALLBACK)
# =============================================================================

def test_fixture_7_unknown_command_graceful_fallback():
    """
    Fixture 7: Verify unrecognized commands do not trigger arbitrary skill execution.
    Deterministic: Feeds nonsensical prompt to handle_request and verifies non-handling.
    """
    unknown_prompt = "xyzzy plugh foobar random gibberish 9999"

    handled, reply = handle_request(unknown_prompt)

    # Must NOT execute any skill
    assert handled is False
    assert reply is None


# =============================================================================
# FIXTURE 8: WAKE / ECHO EDGE CASE (SILENCE AND HALLUCINATION GUARDS)
# =============================================================================

def test_fixture_8_wake_echo_and_hallucination_guard():
    """
    Fixture 8: Verify silence / prompt-echo hallucinations are safely discarded.
    Deterministic: Tests transcriber hallucination guard and VAD silence detection.
    """
    # 1. VAD silence rejection
    silence = np.zeros(2048, dtype=np.int16)
    assert vad.is_speech(silence) is False

    # 2. Transcriber hallucination guard on initial prompt echo
    mock_segment = MagicMock()
    mock_segment.text = f"  {INITIAL_PROMPT}  "
    mock_info = MagicMock()
    mock_info.language = "en"

    mock_model = MagicMock()
    mock_model.transcribe.return_value = ([mock_segment], mock_info)

    with patch("core.transcriber.get_model", return_value=mock_model):
        result = transcribe("fake_silence.wav")
        # Should detect hallucinated prompt and reject it
        assert result == ""
