import database


def make_db(tmp_path):
    """Create a fresh database with sample rows for testing."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    """Creating the tables twice should not add duplicate rows."""
    db_file = make_db(tmp_path)
    database.create_tables(db_file)
    assert len(database.all_repairs(db_file)) == 5
    assert len(database.part_names(db_file)) == 5


def test_find_repair_needs_exact_id(tmp_path):
    """A repair lookup requires the exact ticket ID."""
    db_file = make_db(tmp_path)
    assert database.find_repair(db_file, "R2000") is None
    assert database.find_repair(db_file, "r200") is None


def test_sql_in_a_ticket_id_is_just_text(tmp_path):
    """SQL entered as a ticket ID should be treated as plain text."""
    db_file = make_db(tmp_path)
    assert database.find_repair(db_file, "R200'; DROP TABLE repairs;--") is None
    assert len(database.all_repairs(db_file)) == 5


def test_change_requests_get_numbers_and_wait(tmp_path):
    """New change requests receive a number and wait for staff."""
    db_file = make_db(tmp_path)

    number1 = database.add_change_request(db_file, "R200", "2026-12-30")
    number2 = database.add_change_request(db_file, "R200", "2027-01-02")

    assert number1 == 1
    assert number2 == 2

    assert database.find_request(db_file, number1)["status"] == "waiting"
    assert database.find_request(db_file, number2)["status"] == "waiting"

    assert database.find_repair(db_file, "R200")["pickup_date"] == "2026-12-28"


def test_approve_changes_pickup_date_once(tmp_path):
    """Approving a request changes the pickup date only once."""
    db_file = make_db(tmp_path)
    number = database.add_change_request(db_file, "R200", "2026-12-30")

    assert database.approve_request(db_file, number) == "Request 1 approved."

    assert database.find_repair(db_file, "R200")["pickup_date"] == "2026-12-30"

    assert database.approve_request(db_file, number) == "Request 1 is already approved."

    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    """Rejecting a request leaves the original pickup date unchanged."""
    db_file = make_db(tmp_path)
    number = database.add_change_request(db_file, "R200", "2026-12-30")

    assert database.reject_request(db_file, number) == "Request 1 rejected."

    assert database.find_repair(db_file, "R200")["pickup_date"] == "2026-12-28"

    assert database.approve_request(db_file, number) == "Request 1 is already rejected."

    assert database.waiting_requests(db_file) == []


def test_repairs_by_status(tmp_path):
    db_file = make_db(tmp_path)
    report = database.repairs_by_status(db_file)
    assert report == [
        {"status": "completed", "repairs": 1},
        {"status": "in_progress", "repairs": 2},
        {"status": "waiting", "repairs": 2},
    ]


def test_set_part_stock(tmp_path):
    db_file = make_db(tmp_path)
    database.set_part_stock(db_file, "Kickstand", 15)
    assert database.find_part(db_file, "Kickstand")["quantity_in_stock"] == 15


def test_set_part_stock_leaves_other_parts(tmp_path):
    db_file = make_db(tmp_path)
    database.set_part_stock(db_file, "Kickstand", 15)
    assert database.find_part(db_file, "Chain")["quantity_in_stock"] == 10
