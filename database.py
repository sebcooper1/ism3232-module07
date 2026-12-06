# database.py
# Author: Sebastian Cooper

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_order(db_file, order_id):
    """Return one order, or None if there is no order with exactly this ID."""
    return query_one(db_file, "SELECT * FROM orders WHERE order_id = ?", (order_id,))


def find_repair(db_file, ticket_id):
    """Return one repair, or None if there is no repair with exactly this ID."""
    return query_one(
        db_file, "SELECT * FROM repairs WHERE repair_ticket_id = ?", (ticket_id,)
    )


def find_part(db_file, name):
    """Return one part, or None if there is no part with exactly this name."""
    return query_one(db_file, "SELECT * FROM parts WHERE part_name = ?", (name,))


def part_names(db_file):
    """Return a list of every part name in the database."""
    rows = query_all(db_file, "SELECT part_name FROM parts ORDER BY part_name")
    return [row["part_name"] for row in rows]


def all_repairs(db_file):
    """Return a list of every repair in the database."""
    return query_all(db_file, "SELECT * FROM repairs ORDER BY repair_ticket_id")


def add_change_request(db_file, ticket_id, new_value):
    """Add a request to change the pickup date for one repair.

    Args:
        ticket_id: The repair ticket ID, like R200.
        new_value: The requested pickup date.

    Returns:
        The number of the new request.
    """
    return change(
        db_file,
        "INSERT INTO change_requests (ticket_id, new_value) VALUES (?, ?)",
        (ticket_id, new_value),
    )


def find_request(db_file, number):
    """Return one change request, or None if it does not exist."""
    return query_one(
        db_file, "SELECT * FROM change_requests WHERE number = ?", (number,)
    )


def waiting_requests(db_file):
    """Return all change requests waiting for staff, oldest first."""
    return query_all(
        db_file,
        "SELECT * FROM change_requests WHERE status = 'waiting' ORDER BY number",
    )


def approve_request(db_file, number):
    """Approve a waiting request and update the repair's pickup date."""
    request = find_request(db_file, number)

    if request is None:
        return f"There is no request {number}."

    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."

    conn = sqlite3.connect(db_file)

    conn.execute(
        "UPDATE repairs SET pickup_date = ? WHERE repair_ticket_id = ?",
        (request["new_value"], request["ticket_id"]),
    )

    conn.execute(
        "UPDATE change_requests SET status = 'approved' WHERE number = ?",
        (number,),
    )

    conn.commit()
    conn.close()

    return f"Request {number} approved."


def reject_request(db_file, number):
    """Reject one waiting request without changing the pickup date."""
    request = find_request(db_file, number)

    if request is None:
        return f"There is no request {number}."

    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."

    change(
        db_file,
        "UPDATE change_requests SET status = 'rejected' WHERE number = ?",
        (number,),
    )

    return f"Request {number} rejected."


def repairs_by_status(db_file):
    sql = (
        "SELECT status, COUNT(*) AS repairs "
        "FROM repairs GROUP BY status ORDER BY status"
    )
    return query_all(db_file, sql)


def set_part_stock(db_file, name, stock):
    change(
        db_file,
        "UPDATE parts SET quantity_in_stock = ? WHERE part_name = ?",
        (stock, name),
    )


def reset_database(db_file):
    """Delete all three tables and rebuild them from schema.sql."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS parts")
    conn.execute("DROP TABLE IF EXISTS repairs")
    conn.commit()
    conn.close()
    create_tables(db_file)
