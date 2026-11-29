import database
from tools import BaysideTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return BaysideTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_made_up_order_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_order", {"order_id": "A101"}, customer("Where is A100?"))
    assert "has not given that order ID" in reply
