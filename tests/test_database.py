from __future__ import annotations

import sqlite3
from pathlib import Path

import database
from database import (
    add_change_request,
    all_bookings,
    approve_request,
    create_tables,
    find_booking,
    find_request,
    reject_request,
    waiting_requests,
)

SAMPLE_SCHEMA = """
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
    ('C11', 'Strength', 'Monday', '7:00 pm', 6);

INSERT OR IGNORE INTO bookings (booking_id, member, class_id, status) VALUES
    ('K500', 'Sam Ortiz', 'C10', 'booked'),
    ('K501', 'Jordan Lee', 'C11', 'booked');
"""


def make_db(tmp_path: Path) -> Path:
    schema_path = tmp_path / "schema.sql"
    schema_path.write_text(SAMPLE_SCHEMA, encoding="utf-8")
    db_path = tmp_path / "northline.db"
    create_tables(db_path, schema_path)
    return db_path


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path: Path) -> None:
    db_path = make_db(tmp_path)
    create_tables(db_path, tmp_path / "schema.sql")

    rows = all_bookings(db_path)
    assert len(rows) == 2
    assert [r["booking_id"] for r in rows] == ["K500", "K501"]


def test_find_booking_requires_exact_id(tmp_path: Path) -> None:
    db_path = make_db(tmp_path)

    assert find_booking(db_path, "K500") == {
        "booking_id": "K500",
        "member": "Sam Ortiz",
        "class_id": "C10",
        "status": "booked",
    }
    assert find_booking(db_path, "k500") is None
    assert find_booking(db_path, "K50%") is None


def test_sql_text_in_booking_id_is_treated_as_literal(tmp_path: Path) -> None:
    db_path = make_db(tmp_path)

    assert find_booking(db_path, "K500' OR '1'='1") is None
    assert len(all_bookings(db_path)) == 2


def test_change_requests_assign_numbers_and_start_waiting(tmp_path: Path) -> None:
    db_path = make_db(tmp_path)

    first = add_change_request(db_path, "K501", "C10")
    second = add_change_request(db_path, "K500", "C11")

    assert first == 1
    assert second == 2
    assert find_request(db_path, first)["status"] == "waiting"
    assert [r["number"] for r in waiting_requests(db_path)] == [1, 2]


def test_approve_updates_once_and_reject_blocks_later_approval(tmp_path: Path) -> None:
    db_path = make_db(tmp_path)

    approved_num = add_change_request(db_path, "K501", "C10")
    assert approve_request(db_path, approved_num) is True
    assert find_booking(db_path, "K501")["class_id"] == "C10"
    assert find_request(db_path, approved_num)["status"] == "approved"

    with sqlite3.connect(db_path) as conn:
        conn.execute("UPDATE bookings SET class_id = 'C11' WHERE booking_id = 'K501'")
        conn.commit()
    assert approve_request(db_path, approved_num) is False
    assert find_booking(db_path, "K501")["class_id"] == "C11"

    rejected_num = add_change_request(db_path, "K500", "C11")
    assert reject_request(db_path, rejected_num) is True
    assert find_booking(db_path, "K500")["class_id"] == "C10"
    assert find_request(db_path, rejected_num)["status"] == "rejected"
    assert approve_request(db_path, rejected_num) is False
    assert find_booking(db_path, "K500")["class_id"] == "C10"


def test_status_report_counts_bookings(tmp_path: Path) -> None:
    db_file = make_db(tmp_path)
    report = database.status_report(db_file)
    assert report == [{"status": "booked", "bookings": 2}]


def test_restock_updates_spots_left(tmp_path: Path) -> None:
    db_file = make_db(tmp_path)
    database.restock(db_file, "Spin", 15)

    with sqlite3.connect(db_file) as conn:
        spots = conn.execute(
            "SELECT spots_left FROM classes WHERE name = ?", ("Spin",)
        ).fetchone()[0]
    assert spots == 15
