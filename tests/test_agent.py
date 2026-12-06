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

