# tests/test_agent.py
# Author: River Sookralli

import sys
from pathlib import Path


class StudioToolsAdapter:
    def __init__(self, db_file):
        self.db_file = db_file

    # Delegate methods to tools.* functions as needed


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import chatbot  # type: ignore[import-not-found]
import database
from fake_model import FakeModel
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from tools import NorthlineTools


class SilentModel:
    """A model that never has an answer. It stands in for Ollama being switched off."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return chatbot.SupportChatbot(
        "Northline", "Be friendly.", NorthlineTools(db_file), model
    )


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_lookup_classes_on_day(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("classes_on", {"day": "Monday"}),
            {"text": "Spin is on Monday at 6:00 pm with 4 spots left."},
        ]
    )
    bot = make_bot(tmp_path, model)

    reply = bot.ask("Which classes are on Monday?")
    assert "Spin" in reply


def test_lookup_booking_status(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_booking", {"booking_id": "K501"}),
            {"text": "Booking K501 is booked."},
        ]
    )
    bot = make_bot(tmp_path, model)

    reply = bot.ask("Am I booked? My booking is K501.")
    assert "K501" in reply


def test_request_booking_move_files_waiting_request(tmp_path):
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    model = FakeModel(
        [
            ask_for_tool(
                "request_booking_move",
                {"booking_id": "K501", "new_class_id": "C10"},
            ),
            {"text": "I have submitted your request to move K501 to C10."},
        ]
    )
    bot = chatbot.SupportChatbot(
        "Northline", "Be friendly.", NorthlineTools(db_file), model
    )

    reply = bot.ask("Can you move booking K501 to class C10?")
    assert "C10" in reply

    waiting = database.waiting_requests(db_file)
    assert len(waiting) == 1
    assert waiting[0]["booking_id"] == "K501"
    assert waiting[0]["new_class_id"] == "C10"
    assert waiting[0]["status"] == "waiting"


def test_handoff_runs_before_model(tmp_path):
    model = FakeModel([{"text": "This should never be reached."}])
    bot = make_bot(tmp_path, model)

    reply = bot.ask(
        "My knee is in a lot of pain after yesterday's workout—should I still come?"
    )
    assert "staff" in reply.lower()


def test_fallback_uses_keyword_model_when_silent(tmp_path):
    model = FallbackModel(SilentModel(), KeywordModel())
    bot = make_bot(tmp_path, model)

    reply = bot.ask("Am I booked? My booking is K501.")
    assert "K501" in reply


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_booking", {"booking_id": "K501"}),
            {"text": "Your booking K501 is confirmed."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Am I booked? My booking is K501.")
    assert (
        bot.history[1]["content"]
        == "Booking K501 (Jordan Lee) for class C11 is booked."
    )


def test_made_up_class_id_never_reaches_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_booking_move",
                {"booking_id": "K501", "new_class_id": "C10"},
            ),
            {"text": "Which class would you like to move to?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please move my booking K501 to another class")
    assert database.waiting_requests(bot.tools.db_file) == []
