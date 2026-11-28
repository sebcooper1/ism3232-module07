import database
from agent import SupportChatbot
from fake_model import FakeModel
from tools import SpokewellTools


class SilentModel:
    """A model that never has an answer."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot(
        "Spokewell Assistant", "Be friendly.", SpokewellTools(db_file), model
    )


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_repair", {"ticket_id": "R200"}),
            {"text": "Repair R200 is in progress."},
        ]
    )

    bot = make_bot(tmp_path, model)
    bot.respond("What is the status of repair R200?")

    assert bot.history[1]["content"] == (
        "Repair R200 is in_progress. Expected pickup date: 2026-12-28."
    )


def test_made_up_pickup_date_never_reaches_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_pickup_change",
                {"ticket_id": "R200", "new_date": "2026-12-30"},
            ),
            {"text": "What is your requested pickup date?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please change the pickup date for repair R200.")

    assert database.waiting_requests(bot.tools.db_file) == []
