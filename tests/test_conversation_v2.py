import pytest
from unittest.mock import patch, MagicMock

from core.ai.context import context
from core.skills.calculator import calculator_skill
from core.skills.launcher import launcher_skill
from core.skills.classifier import classifier
from core.skills.intents import Intent
from core.memory.middleware import memory_middleware
from core.router import handle_request


@pytest.fixture(autouse=True)
def reset_context():
    context.clear()
    yield
    context.clear()


def test_ai_multi_turn_followup():
    context.clear()
    context.add_user("What is the capital of Mongolia?")
    context.add_assistant("The capital of Mongolia is Ulaanbaatar.")
    context.add_user("Why is it the capital?")
    
    prompt = context.build_prompt()
    assert "What is the capital of Mongolia?" in prompt
    assert "Ulaanbaatar" in prompt
    assert "Why is it the capital?" in prompt


def test_ai_pronoun_reference_followup():
    context.clear()
    context.add_user("What is Python?")
    context.add_assistant("Python is a high-level programming language.")
    context.add_user("Tell me more about that.")
    
    prompt = context.build_prompt()
    assert "What is Python?" in prompt
    assert "Tell me more about that." in prompt


def test_ai_correction_routing():
    context.clear()
    context.add_user("Tell me about Python.")
    context.add_assistant("Python is a species of non-venomous snakes...")
    
    # "No, I meant the programming language." contains memory trigger "language"
    # but should be recognized as an AI correction and bypass memory middleware
    assert memory_middleware.is_ai_correction("No, I meant the programming language.") is True
    res = memory_middleware.search("No, I meant the programming language.")
    assert res is None  # Bypassed memory middleware, passed to ask_ai


def test_should_exit_routing():
    from main import should_exit

    # Must return False
    assert should_exit("Now close it") is False
    assert should_exit("Close Chrome") is False
    assert should_exit("Close Notepad") is False
    assert should_exit("Why did the market close today?") is False
    assert should_exit("Can you terminate Chrome?") is False

    # Must return True
    assert should_exit("exit") is True
    assert should_exit("quit") is True
    assert should_exit("close") is True
    assert should_exit("close jarvis") is True
    assert should_exit("Exit Jarvis") is True


def test_calculator_result_reference():
    context.clear()
    # Turn 1: Calculate 25 plus 4
    reply1 = calculator_skill.handle("Calculate 25 plus 4.")
    assert reply1 == "The answer is 29."
    assert context.get_last_skill_result() == 29
    
    # Turn 2: Now divide that by 5
    reply2 = calculator_skill.handle("Now divide that by 5.")
    assert reply2 == "The answer is 5.8."
    assert context.get_last_skill_result() == 5.8


def test_calculator_chained_relative_ops():
    context.clear()
    calculator_skill.handle("Calculate 25 plus 4.")  # 29
    calculator_skill.handle("Now divide that by 5.")  # 5.8
    
    # Turn 3: Now multiply that by 2 -> 11.6
    reply3 = calculator_skill.handle("Now multiply that by 2")
    assert reply3 == "The answer is 11.6."
    assert context.get_last_skill_result() == 11.6
    
    # Turn 4: Plus 10 -> 21.6
    reply4 = calculator_skill.handle("Plus 10")
    assert reply4 == "The answer is 21.6."
    assert context.get_last_skill_result() == 21.6


def test_calculator_without_previous_result():
    context.clear()
    # No previous result in context
    assert context.get_last_skill_result() is None
    
    reply = calculator_skill.handle("Now divide that by 5.")
    assert reply == "I couldn't calculate that."
    
    reply2 = calculator_skill.handle("Plus 10.")
    assert reply2 == "I couldn't calculate that."


def test_action_target_recording():
    context.clear()
    with patch("subprocess.Popen") as mock_popen:
        handled, response = handle_request("Open Chrome")
        assert handled is True
        assert "Opening Chrome." in response
        assert context.get_last_action_target() == "Chrome"


def test_open_chrome_close_it():
    context.clear()
    with patch("subprocess.Popen"), patch("subprocess.run") as mock_run:
        # Step 1: Open Chrome
        handle_request("Open Chrome")
        assert context.get_last_action_target() == "Chrome"
        
        # Step 2: Close it
        handled, response = handle_request("Close it")
        assert handled is True
        assert "Closed Chrome." in response
        assert context.get_last_action_target() == "Chrome"


def test_close_it_with_no_known_target():
    context.clear()
    # No target opened previously
    assert context.get_last_action_target() is None
    
    # "Close it" without target should not classify as Launcher
    intent = classifier.classify("Close it")
    assert intent == Intent.AI


def test_unrelated_close_not_launcher():
    context.clear()
    # Unrelated sentences containing the word "close"
    intent1 = classifier.classify("Why did the store close today?")
    assert intent1 == Intent.AI
    
    intent2 = classifier.classify("How close is the moon to Earth?")
    assert intent2 == Intent.AI


def test_topic_switching():
    context.clear()
    context.add_user("What is quantum computing?")
    context.add_assistant("Quantum computing uses quantum bits...")
    context.add_user("What is the capital of Mongolia?")
    context.add_assistant("The capital of Mongolia is Ulaanbaatar.")
    context.add_user("Why is it important?")
    
    history = context.get_history()
    assert len(history) == 5
    assert history[-3]["content"] == "What is the capital of Mongolia?"
    assert history[-1]["content"] == "Why is it important?"


def test_calculator_formatting_integer_and_decimal():
    context.clear()
    # Integer result formatting
    res_int = calculator_skill.handle("Calculate 25 plus 4.")
    assert res_int == "The answer is 29."
    assert context.get_last_skill_result() == 29

    # Decimal result formatting
    res_dec = calculator_skill.handle("Now divide that by 5.")
    assert res_dec == "The answer is 5.8."
    assert context.get_last_skill_result() == 5.8


def test_standalone_relative_calculator_routing_and_execution():
    context.clear()
    # Establish initial result: 11.6
    context.record_skill(Intent.CALCULATOR, "calculator", 11.6)

    # Turn 1: "Plus 10" with last calculator result 11.6 -> 21.6
    handled1, reply1 = handle_request("Plus 10")
    assert handled1 is True
    assert reply1 == "The answer is 21.6."
    assert context.get_last_skill_result() == 21.6

    # Turn 2: "Minus 3" with last calculator result 21.6 -> 18.6
    handled2, reply2 = handle_request("Minus 3")
    assert handled2 is True
    assert reply2 == "The answer is 18.6."
    assert context.get_last_skill_result() == 18.6

    # Turn 3: "Now add 5" -> 23.6
    handled3, reply3 = handle_request("Now add 5")
    assert handled3 is True
    assert reply3 == "The answer is 23.6."
    assert context.get_last_skill_result() == 23.6

    # Turn 4: "Subtract 2" -> 21.6
    handled4, reply4 = handle_request("Subtract 2")
    assert handled4 is True
    assert reply4 == "The answer is 21.6."
    assert context.get_last_skill_result() == 21.6


def test_standalone_relative_calc_without_state():
    context.clear()
    assert context.get_last_skill_result() is None

    # Standalone "Plus 10" with no calculator state must NOT classify as CALCULATOR or invent a result
    intent = classifier.classify("Plus 10")
    assert intent == Intent.AI

    reply = calculator_skill.handle("Plus 10")
    assert reply == "I couldn't calculate that."


def test_conversational_phrases_not_classified_as_calculator():
    context.clear()
    context.record_skill(Intent.CALCULATOR, "calculator", 11.6)

    assert classifier.classify("Plus panic") == Intent.AI
    assert classifier.classify("Plus, this is interesting") == Intent.AI
    assert classifier.classify("I like plus-size clothing") == Intent.AI


def test_calculator_result_survives_launcher_state_update():
    context.clear()
    calculator_skill.handle("Calculate 10 + 20")
    assert context.get_last_skill_result() == 30

    # Launcher execution should record last_action_target without erasing last_skill_result
    context.record_skill(Intent.LAUNCHER, "launcher", "Opening Chrome.", target="Chrome")
    assert context.get_last_action_target() == "Chrome"
    assert context.get_last_skill_result() == 30


def test_context_clear_clears_skill_state():
    context.clear()
    calculator_skill.handle("Calculate 10 + 20")
    context.record_skill(Intent.LAUNCHER, "launcher", "Opening Chrome.", target="Chrome")
    
    assert context.get_last_skill_result() == 30
    assert context.get_last_action_target() == "Chrome"
    
    context.clear()
    
    assert context.get_last_skill_result() is None
    assert context.get_last_action_target() is None
    assert len(context.get_history()) == 0


def test_failed_skill_execution_no_state():
    context.clear()
    with patch("core.commands.execute_command", return_value="I couldn't find that application."):
        handled, response = handle_request("Open NonExistentApp")
        assert handled is True
        assert response == "I couldn't find that application."
        assert context.get_last_action_target() is None
        assert context.get_last_skill_result() is None


def test_no_accidental_persistent_memory_writes(tmp_path, monkeypatch):
    context.clear()
    # Verify deterministic calculator operations do not invoke memory manager or write files
    with patch("core.memory.manager.memory_manager.process_conversation") as mock_mem_proc:
        handle_request("Calculate 25 + 4")
        handle_request("Now divide that by 5")
        mock_mem_proc.assert_not_called()


def test_existing_memory_routing_preserved():
    context.clear()
    # Memory questions with explicit personal triggers should still hit memory search
    assert memory_middleware.is_ai_correction("What is my favorite programming language?") is False
    fact_dict = {"category": "preferences", "field": "language", "value": "Python"}
    with patch("core.memory.fact_retriever.fact_retriever.retrieve", return_value=fact_dict):
        res = memory_middleware.search("What is my favorite language?")
        assert res is not None
        assert "Python" in res


def test_existing_gemini_provider_preserved():
    from core.ai.service import ai_service
    assert ai_service is not None
