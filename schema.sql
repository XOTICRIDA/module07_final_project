CREATE TABLE IF NOT EXISTS classes (
    class_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    day TEXT NOT NULL,
    time TEXT NOT NULL,
    spots_left INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS bookings (
    booking_id TEXT PRIMARY KEY,
    member TEXT NOT NULL,
    class_id TEXT NOT NULL,
    status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS change_requests (
    number INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id TEXT NOT NULL,
    new_class_id TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'waiting'
);

INSERT OR IGNORE INTO classes (class_id, name, day, time, spots_left) VALUES
    ('C10', 'Spin', 'Monday', '6:00 pm', 4),
    ('C11', 'Yoga', 'Wednesday', '7:00 am', 0),
    ('C12', 'Pilates', 'Tuesday', '5:30 pm', 6),
    ('C13', 'HIIT', 'Thursday', '6:30 pm', 3),
    ('C14', 'Strength', 'Friday', '8:00 am', 5);

INSERT OR IGNORE INTO bookings (booking_id, member, class_id, status) VALUES
    ('K500', 'Sam Ortiz', 'C10', 'booked'),
    ('K501', 'Ava Kim', 'C11', 'booked'),
    ('K502', 'Jordan Patel', 'C12', 'booked'),
    ('K503', 'Maya Lin', 'C13', 'cancelled'),
    ('K504', 'Noah Brooks', 'C14', 'booked');

    def find_request(db_file: str | Path, number: int) -> dict | None:
    return query_one(
        db_file,
        "SELECT * FROM change_requests WHERE number = ?",
        (number,),
    )


def waiting_requests(db_file: str | Path) -> list[dict]:
    return query_all(
        db_file,
        "SELECT * FROM change_requests WHERE status = 'waiting' ORDER BY number",
    )


def approve_request(db_file: str | Path, number: int) -> bool:
    req = find_request(db_file, number)
    if req is None or req["status"] != "waiting":
        return False

    with _connect(db_file) as conn:
        conn.execute(
            "UPDATE bookings SET class_id = ? WHERE booking_id = ?",
            (req["new_class_id"], req["booking_id"]),
        )
        conn.execute(
            "UPDATE change_requests SET status = 'approved' WHERE number = ?",
            (number,),
        )
        conn.commit()
    return True


def reject_request(db_file: str | Path, number: int) -> bool:
    req = find_request(db_file, number)
    if req is None or req["status"] != "waiting":
        return False

    updated = change(
        db_file,
        "UPDATE change_requests SET status = 'rejected' WHERE number = ?",
        (number,),
    )
    return updated > 0