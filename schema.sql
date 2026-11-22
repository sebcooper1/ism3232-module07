CREATE TABLE IF NOT EXISTS repairs(
    repair_ticket_id TEXT PRIMARY KEY,
    customer TEXT NOT NULL,
    bike TEXT NOT NULL,
    status TEXT NOT NULL,
    pickup_date TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS parts(
    part_id TEXT PRIMARY KEY,
    part_name TEXT NOT NULL,
    price REAL NOT NULL,
    quantity_in_stock INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS change_requests(
    number INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id TEXT NOT NULL,
    new_value TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'waiting'
);

INSERT OR IGNORE INTO repairs
    (repair_ticket_id, customer, bike, status, pickup_date)
VALUES
    ('R200', 'Mike', 'TREKDOMANE', 'in_progress', '2026-12-28'),
    ('R201', 'John', 'GIANTDEFY', 'waiting', '2026-12-29'),
    ('R202', 'Sarah', 'SPECIALIZEDALLEZ', 'completed', '2026-12-30'),
    ('R203', 'Emily', 'CANNONDALESUPERSIX', 'in_progress', '2026-12-31'),
    ('R204', 'David', 'BMCROADMACHINE', 'waiting', '2027-01-01')
    ;

INSERT OR IGNORE INTO parts
    (part_id, part_name, price, quantity_in_stock)
VALUES
    ('P10', 'Back Wheel', 200.00, 2),
    ('P11', 'Front Wheel', 150.00, 3),
    ('P12', 'Kickstand', 50.00, 4),
    ('P13', 'Chain', 30.00, 10),
    ('P14', 'Handlebar', 80.00, 4);

