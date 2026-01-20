"""SQLite storage layer for Habit Tracker CLI."""

from __future__ import annotations

import csv
import datetime as dt
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional


@contextmanager
def _open_db(db_path: str) -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
    finally:
        conn.close()


def init_db(db_path: str) -> None:
    """Initialize the SQLite schema if it doesn't exist."""
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    with _open_db(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS habits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS habit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                habit_id INTEGER NOT NULL,
                log_date TEXT NOT NULL,
                FOREIGN KEY(habit_id) REFERENCES habits(id) ON DELETE CASCADE,
                UNIQUE(habit_id, log_date)
            )
            """
        )
        conn.commit()


def add_habit(db_path: str, name: str, description: str = "") -> int:
    """Add a new habit and return its ID."""
    cleaned = (name or "").strip()
    if not cleaned:
        raise ValueError("Habit name cannot be empty.")
    init_db(db_path)
    created_at = dt.datetime.now(dt.UTC).isoformat(timespec="seconds")
    with _open_db(db_path) as conn:
        try:
            cursor = conn.execute(
                "INSERT INTO habits (name, description, created_at) VALUES (?, ?, ?)",
                (cleaned, (description or "").strip(), created_at),
            )
            lastrowid = cursor.lastrowid
            if lastrowid is None:
                raise RuntimeError("Failed to create habit.")
            conn.commit()
            return int(lastrowid)
        except sqlite3.IntegrityError as exc:
            raise ValueError(f"Habit '{cleaned}' already exists.") from exc


def log_habit(db_path: str, name: str, log_date: Optional[str] = None) -> None:
    """Log a habit for a given date (YYYY-MM-DD). Defaults to today."""
    cleaned = (name or "").strip()
    if not cleaned:
        raise ValueError("Habit name cannot be empty.")

    if log_date:
        try:
            log_dt = dt.date.fromisoformat(log_date)
        except ValueError as exc:
            raise ValueError("Date must be in YYYY-MM-DD format.") from exc
    else:
        log_dt = dt.date.today()

    init_db(db_path)
    with _open_db(db_path) as conn:
        row = conn.execute("SELECT id FROM habits WHERE name = ?", (cleaned,)).fetchone()
        if row is None:
            raise ValueError(f"Habit '{cleaned}' not found.")
        habit_id = int(row["id"])
        try:
            conn.execute(
                "INSERT INTO habit_logs (habit_id, log_date) VALUES (?, ?)",
                (habit_id, log_dt.isoformat()),
            )
            conn.commit()
        except sqlite3.IntegrityError as exc:
            raise ValueError(f"Habit '{cleaned}' already logged for {log_dt.isoformat()}.") from exc


def list_habits(db_path: str) -> List[Dict[str, Any]]:
    """Return a list of habits with log counts and last log date."""
    init_db(db_path)
    with _open_db(db_path) as conn:
        rows = conn.execute(
            """
            SELECT
                h.id,
                h.name,
                h.description,
                h.created_at,
                COUNT(l.id) AS total_logs,
                MAX(l.log_date) AS last_log_date
            FROM habits h
            LEFT JOIN habit_logs l ON l.habit_id = h.id
            GROUP BY h.id
            ORDER BY h.name COLLATE NOCASE
            """
        ).fetchall()

    return [
        {
            "id": int(row["id"]),
            "name": row["name"],
            "description": row["description"] or "",
            "created_at": row["created_at"],
            "total_logs": int(row["total_logs"] or 0),
            "last_log_date": row["last_log_date"],
        }
        for row in rows
    ]


def get_stats(db_path: str) -> Dict[str, Any]:
    """Return summary stats for habits and logs."""
    init_db(db_path)
    with _open_db(db_path) as conn:
        total_habits = conn.execute("SELECT COUNT(*) FROM habits").fetchone()[0]
        total_logs = conn.execute("SELECT COUNT(*) FROM habit_logs").fetchone()[0]
        habit_rows = conn.execute(
            """
            SELECT
                h.name,
                COUNT(l.id) AS logs,
                MAX(l.log_date) AS last_log_date
            FROM habits h
            LEFT JOIN habit_logs l ON l.habit_id = h.id
            GROUP BY h.id
            ORDER BY logs DESC, h.name COLLATE NOCASE
            """
        ).fetchall()

    habit_stats: List[Dict[str, Any]] = [
        {
            "name": row["name"],
            "logs": int(row["logs"] or 0),
            "last_log_date": row["last_log_date"],
        }
        for row in habit_rows
    ]

    top_habit: Optional[Dict[str, Any]] = (
        habit_stats[0] if habit_stats and habit_stats[0]["logs"] > 0 else None
    )

    return {
        "total_habits": int(total_habits),
        "total_logs": int(total_logs),
        "habit_stats": habit_stats,
        "top_habit": top_habit,
    }


def export_csv(db_path: str, output_path: str) -> int:
    """Export habit logs to CSV and return number of rows written."""
    init_db(db_path)
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with _open_db(db_path) as conn:
        rows = conn.execute(
            """
            SELECT h.name AS habit_name, h.description AS description, l.log_date AS log_date
            FROM habit_logs l
            JOIN habits h ON h.id = l.habit_id
            ORDER BY l.log_date DESC, h.name COLLATE NOCASE
            """
        ).fetchall()

    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["habit_name", "description", "log_date"])
        for row in rows:
            writer.writerow([row["habit_name"], row["description"] or "", row["log_date"]])

    return len(rows)
