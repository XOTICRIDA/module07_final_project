from __future__ import annotations

import sqlite3
from pathlib import Path


def _connect(db_file: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    return conn


def _connect(db_file: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    return conn


def _connect(db_file: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables(db_file: str | Path, schema_file: str | Path = "schema.sql") -> None:
    sql = Path(schema_file).read_text(encoding="utf-8")
    with _connect(db_file) as conn:
        conn.executescript(sql)


def query_all(db_file: str | Path, sql: str, params: tuple = ()) -> list[dict]:
    with _connect(db_file) as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(row) for row in rows]


def query_one(db_file: str | Path, sql: str, params: tuple = ()) -> dict | None:
    with _connect(db_file) as conn:
        row = conn.execute(sql, params).fetchone()
    return dict(row) if row is not None else None


def change(db_file: str | Path, sql: str, params: tuple = ()) -> int:
    with _connect(db_file) as conn:
        cur = conn.execute(sql, params)
        conn.commit()
        return cur.rowcount


def find_class(db_file: str | Path, class_id: str) -> dict | None:
    return query_one(
        db_file,
        "SELECT * FROM classes WHERE class_id = ?",
        (class_id,),
    )


def find_booking(db_file: str | Path, booking_id: str) -> dict | None:
    return query_one(
        db_file,
        "SELECT * FROM bookings WHERE booking_id = ?",
        (booking_id,),
    )


def add_change_request(db_file: str | Path, booking_id: str, new_class_id: str) -> int:
    with _connect(db_file) as conn:
        cur = conn.execute(
            """
            INSERT INTO change_requests (booking_id, new_class_id, status)
            VALUES (?, ?, 'waiting')
            """,
            (booking_id, new_class_id),
        )
        conn.commit()
        return int(cur.lastrowid)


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


def all_bookings(db_file: str | Path) -> list[dict]:
    return query_all(db_file, "SELECT * FROM bookings ORDER BY booking_id")
