import sqlite3
import secrets
import string
from pathlib import Path
from datetime import date

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "hotel.db"

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_number TEXT UNIQUE NOT NULL,
            room_type TEXT NOT NULL,
            nightly_rate REAL NOT NULL,
            capacity INTEGER NOT NULL,
            active INTEGER NOT NULL DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reference TEXT UNIQUE NOT NULL,
            room_id INTEGER NOT NULL,
            guest_name TEXT NOT NULL,
            guest_email TEXT NOT NULL,
            guest_count INTEGER NOT NULL,
            checkin TEXT NOT NULL,
            checkout TEXT NOT NULL,
            total_amount REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'CONFIRMED',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(room_id) REFERENCES rooms(id)
        );
        """)
        count = conn.execute("SELECT COUNT(*) FROM rooms").fetchone()[0]
        if count == 0:
            inventory = []
            specs = [
                ("Standard", 2000, 2, 5),
                ("Deluxe", 3000, 3, 5),
                ("Premium", 4500, 3, 3),
                ("Suite", 7000, 4, 2),
            ]
            number = 101
            for room_type, rate, capacity, qty in specs:
                for _ in range(qty):
                    inventory.append((str(number), room_type, rate, capacity))
                    number += 1
            conn.executemany(
                "INSERT INTO rooms(room_number, room_type, nightly_rate, capacity) VALUES (?, ?, ?, ?)",
                inventory
            )

def get_rooms():
    with connect() as conn:
        rows = conn.execute("SELECT * FROM rooms WHERE active = 1 ORDER BY id").fetchall()
        return [dict(r) for r in rows]

def search_available_rooms(room_type, checkin, checkout):
    with connect() as conn:
        rows = conn.execute("""
            SELECT r.* FROM rooms r
            WHERE r.active = 1 AND r.room_type = ? AND r.id NOT IN (
                SELECT b.room_id FROM bookings b
                WHERE b.status = 'CONFIRMED'
                AND b.checkin < ? AND b.checkout > ?
            )
            ORDER BY r.room_number
        """, (room_type, checkout.isoformat(), checkin.isoformat())).fetchall()
        return [dict(r) for r in rows]

def create_booking(data):
    alphabet = string.ascii_uppercase + string.digits
    with connect() as conn:
        # Re-check availability inside the write transaction to reduce double-booking risk.
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("""
            SELECT r.* FROM rooms r
            WHERE r.id = ? AND r.id NOT IN (
                SELECT b.room_id FROM bookings b
                WHERE b.status = 'CONFIRMED'
                AND b.checkin < ? AND b.checkout > ?
            )
        """, (data["room_id"], data["checkout"].isoformat(), data["checkin"].isoformat())).fetchone()
        if not row:
            raise RuntimeError("That room was just booked. Please start again and check availability.")
        reference = "HH-" + "".join(secrets.choice(alphabet) for _ in range(7))
        cur = conn.execute("""
            INSERT INTO bookings(reference, room_id, guest_name, guest_email, guest_count,
                                  checkin, checkout, total_amount)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (reference, row["id"], data["guest_name"], data["guest_email"],
              data["guest_count"], data["checkin"].isoformat(),
              data["checkout"].isoformat(), data["total"]))
        return {
            "id": cur.lastrowid, "reference": reference,
            "guest_name": data["guest_name"], "room_type": row["room_type"],
            "room_number": row["room_number"], "guest_count": data["guest_count"],
            "checkin": data["checkin"].isoformat(), "checkout": data["checkout"].isoformat(),
            "total_amount": data["total"]
        }

def find_booking(reference, email):
    with connect() as conn:
        row = conn.execute("""
            SELECT b.*, r.room_number, r.room_type
            FROM bookings b JOIN rooms r ON r.id = b.room_id
            WHERE b.reference = ? AND b.guest_email = ?
        """, (reference, email)).fetchone()
        return dict(row) if row else None

def cancel_booking(booking_id):
    with connect() as conn:
        conn.execute("UPDATE bookings SET status = 'CANCELLED' WHERE id = ? AND status = 'CONFIRMED'", (booking_id,))
