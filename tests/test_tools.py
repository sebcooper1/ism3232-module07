import database
from tools import SpokewellTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SpokewellTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_lookup_finds_ticket_inside_sentence(tmp_path):
    """The customer can give the repair ticket ID inside a sentence."""
    tools = make_tools(tmp_path)
    history = customer("My repair ticket is R200.")

    result = tools.run(
        "look_up_repair",
        {"ticket_id": "My repair ticket is R200."},
        history,
    )

    assert "R200" in result
    assert "in_progress" in result
    assert "2026-12-28" in result


def test_pickup_change_waits_for_staff(tmp_path):
    """A pickup date change requires staff approval."""
    tools = make_tools(tmp_path)
    history = customer("Change repair R200 to 2026-12-30.")

    result = tools.run(
        "request_pickup_change",
        {"ticket_id": "R200", "new_date": "2026-12-30"},
        history,
    )

    assert "sent to staff" in result
    assert len(database.waiting_requests(tools.db_file)) == 1
    assert database.find_repair(tools.db_file, "R200")["pickup_date"] == "2026-12-28"


def test_unknown_tool_is_refused(tmp_path):
    """An unknown tool should be refused."""
    tools = make_tools(tmp_path)
    result = tools.run("unknown_tool", {}, customer("Hello."))
    assert "no tool named unknown_tool" in result


def test_missing_ticket_id_is_refused(tmp_path):
    """A missing repair ticket ID should be refused."""
    tools = make_tools(tmp_path)
    result = tools.run("look_up_repair", {"ticket_id": ""}, customer("Hello."))
    assert "repair ticket ID is missing" in result


def test_made_up_ticket_id_is_refused(tmp_path):
    """A repair ticket ID not provided by the customer should be refused."""
    tools = make_tools(tmp_path)
    result = tools.run(
        "look_up_repair",
        {"ticket_id": "R201"},
        customer("Where is my repair R200?"),
    )
    assert "has not given that repair ticket ID" in result
