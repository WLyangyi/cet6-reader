from __future__ import annotations

import json
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "cet6.db"
_LOCK = threading.Lock()

SCHEMA = """
CREATE TABLE IF NOT EXISTS article_progress (
    article_id TEXT PRIMARY KEY,
    last_sentence_id TEXT,
    viewed_count INTEGER NOT NULL DEFAULT 0,
    viewed_ids TEXT NOT NULL DEFAULT '[]',
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS article_scores (
    article_id TEXT PRIMARY KEY,
    best_correct INTEGER NOT NULL DEFAULT 0,
    best_total INTEGER NOT NULL DEFAULT 10,
    attempts INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS vocab_state (
    term_key TEXT PRIMARY KEY,
    starred INTEGER NOT NULL DEFAULT 0,
    mastered INTEGER NOT NULL DEFAULT 0,
    seen_count INTEGER NOT NULL DEFAULT 0,
    correct_count INTEGER NOT NULL DEFAULT 0,
    last_seen_at TEXT
);

CREATE TABLE IF NOT EXISTS review_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    term_key TEXT NOT NULL,
    result INTEGER NOT NULL,
    reviewed_at TEXT NOT NULL
);
"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    return conn


def init_db() -> None:
    conn = connect()
    try:
        with _LOCK:
            conn.executescript(SCHEMA)
            conn.commit()
    finally:
        conn.close()


def _vocab_row(row: sqlite3.Row) -> dict[str, Any]:
    data = dict(row)
    data["starred"] = bool(data.get("starred"))
    data["mastered"] = bool(data.get("mastered"))
    return data


def get_progress(article_id: str) -> dict[str, Any]:
    conn = connect()
    try:
        row = conn.execute(
            "SELECT article_id, last_sentence_id, viewed_count, viewed_ids, updated_at "
            "FROM article_progress WHERE article_id = ?",
            (article_id,),
        ).fetchone()
        if row is None:
            return {
                "article_id": article_id,
                "last_sentence_id": None,
                "viewed_count": 0,
                "viewed_ids": [],
                "updated_at": None,
            }
        data = dict(row)
        try:
            data["viewed_ids"] = json.loads(data.get("viewed_ids") or "[]")
        except json.JSONDecodeError:
            data["viewed_ids"] = []
        return data
    finally:
        conn.close()


def save_progress(
    article_id: str,
    last_sentence_id: str | None,
    viewed_count: int,
    viewed_ids: list[str] | None = None,
) -> dict[str, Any]:
    now = _now()
    count = max(0, int(viewed_count))
    ids = json.dumps(viewed_ids or [], ensure_ascii=False)
    conn = connect()
    try:
        with _LOCK:
            conn.execute(
                """
                INSERT INTO article_progress(article_id, last_sentence_id, viewed_count, viewed_ids, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(article_id) DO UPDATE SET
                    last_sentence_id = excluded.last_sentence_id,
                    viewed_count = excluded.viewed_count,
                    viewed_ids = excluded.viewed_ids,
                    updated_at = excluded.updated_at
                """,
                (article_id, last_sentence_id, count, ids, now),
            )
            conn.commit()
            row = conn.execute(
                "SELECT article_id, last_sentence_id, viewed_count, viewed_ids, updated_at "
                "FROM article_progress WHERE article_id = ?",
                (article_id,),
            ).fetchone()
            data = dict(row)
            try:
                data["viewed_ids"] = json.loads(data.get("viewed_ids") or "[]")
            except json.JSONDecodeError:
                data["viewed_ids"] = []
            return data
    finally:
        conn.close()


def get_score(article_id: str) -> dict[str, Any]:
    conn = connect()
    try:
        row = conn.execute(
            "SELECT article_id, best_correct, best_total, attempts, updated_at "
            "FROM article_scores WHERE article_id = ?",
            (article_id,),
        ).fetchone()
        if row is None:
            return {
                "article_id": article_id,
                "best_correct": 0,
                "best_total": 10,
                "attempts": 0,
                "updated_at": None,
            }
        return dict(row)
    finally:
        conn.close()


def get_scores() -> dict[str, dict[str, Any]]:
    conn = connect()
    try:
        rows = conn.execute(
            "SELECT article_id, best_correct, best_total, attempts, updated_at FROM article_scores"
        ).fetchall()
        return {row["article_id"]: dict(row) for row in rows}
    finally:
        conn.close()


def save_score(article_id: str, correct: int, total: int) -> dict[str, Any]:
    correct = max(0, int(correct))
    total = max(1, int(total))
    now = _now()
    conn = connect()
    try:
        with _LOCK:
            row = conn.execute(
                "SELECT best_correct, best_total, attempts FROM article_scores WHERE article_id = ?",
                (article_id,),
            ).fetchone()
            if row is None:
                conn.execute(
                    "INSERT INTO article_scores(article_id, best_correct, best_total, attempts, updated_at) "
                    "VALUES (?, ?, ?, 1, ?)",
                    (article_id, correct, total, now),
                )
            else:
                better = correct * row["best_total"] > row["best_correct"] * total
                conn.execute(
                    "UPDATE article_scores SET best_correct = ?, best_total = ?, attempts = ?, updated_at = ? "
                    "WHERE article_id = ?",
                    (
                        correct if better else row["best_correct"],
                        total if better else row["best_total"],
                        row["attempts"] + 1,
                        now,
                        article_id,
                    ),
                )
            conn.commit()
            saved = conn.execute(
                "SELECT article_id, best_correct, best_total, attempts, updated_at "
                "FROM article_scores WHERE article_id = ?",
                (article_id,),
            ).fetchone()
            return dict(saved)
    finally:
        conn.close()


def get_vocab_states() -> dict[str, dict[str, Any]]:
    conn = connect()
    try:
        rows = conn.execute("SELECT * FROM vocab_state").fetchall()
        return {row["term_key"]: _vocab_row(row) for row in rows}
    finally:
        conn.close()


def get_vocab_state(term_key: str) -> dict[str, Any]:
    state = get_vocab_states().get(term_key)
    if state:
        return state
    return {
        "term_key": term_key,
        "starred": False,
        "mastered": False,
        "seen_count": 0,
        "correct_count": 0,
        "last_seen_at": None,
    }


def set_vocab_state(
    term_key: str,
    starred: bool | None = None,
    mastered: bool | None = None,
) -> dict[str, Any]:
    conn = connect()
    try:
        with _LOCK:
            row = conn.execute("SELECT * FROM vocab_state WHERE term_key = ?", (term_key,)).fetchone()
            if row is None:
                starred_value = 1 if starred else 0
                mastered_value = 1 if mastered else 0
                conn.execute(
                    "INSERT INTO vocab_state(term_key, starred, mastered, seen_count, correct_count, last_seen_at) "
                    "VALUES (?, ?, ?, 0, 0, NULL)",
                    (term_key, starred_value, mastered_value),
                )
            else:
                starred_value = row["starred"] if starred is None else (1 if starred else 0)
                mastered_value = row["mastered"] if mastered is None else (1 if mastered else 0)
                conn.execute(
                    "UPDATE vocab_state SET starred = ?, mastered = ? WHERE term_key = ?",
                    (starred_value, mastered_value, term_key),
                )
            conn.commit()
            saved = conn.execute("SELECT * FROM vocab_state WHERE term_key = ?", (term_key,)).fetchone()
            return _vocab_row(saved)
    finally:
        conn.close()


def record_review(term_key: str, result: bool) -> dict[str, Any]:
    now = _now()
    correct_value = 1 if result else 0
    conn = connect()
    try:
        with _LOCK:
            conn.execute(
                """
                INSERT INTO vocab_state(term_key, starred, mastered, seen_count, correct_count, last_seen_at)
                VALUES (?, 0, 0, 1, ?, ?)
                ON CONFLICT(term_key) DO UPDATE SET
                    seen_count = vocab_state.seen_count + 1,
                    correct_count = vocab_state.correct_count + excluded.correct_count,
                    last_seen_at = excluded.last_seen_at
                """,
                (term_key, correct_value, now),
            )
            conn.execute(
                "INSERT INTO review_log(term_key, result, reviewed_at) VALUES (?, ?, ?)",
                (term_key, correct_value, now),
            )
            conn.commit()
            saved = conn.execute("SELECT * FROM vocab_state WHERE term_key = ?", (term_key,)).fetchone()
            return _vocab_row(saved)
    finally:
        conn.close()


def export_state() -> dict[str, Any]:
    conn = connect()
    try:
        return {
            "progress": [dict(row) for row in conn.execute("SELECT * FROM article_progress").fetchall()],
            "scores": [dict(row) for row in conn.execute("SELECT * FROM article_scores").fetchall()],
            "vocab_state": [dict(row) for row in conn.execute("SELECT * FROM vocab_state").fetchall()],
            "review_log": [dict(row) for row in conn.execute("SELECT * FROM review_log").fetchall()],
        }
    finally:
        conn.close()


def import_state(state: dict[str, Any]) -> None:
    conn = connect()
    try:
        with _LOCK:
            conn.execute("DELETE FROM article_progress")
            conn.execute("DELETE FROM article_scores")
            conn.execute("DELETE FROM vocab_state")
            conn.execute("DELETE FROM review_log")

            for row in state.get("progress", []):
                raw_ids = row.get("viewed_ids") or []
                if isinstance(raw_ids, list):
                    raw_ids = json.dumps(raw_ids, ensure_ascii=False)
                conn.execute(
                    "INSERT INTO article_progress(article_id, last_sentence_id, viewed_count, viewed_ids, updated_at) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (
                        row.get("article_id"),
                        row.get("last_sentence_id"),
                        int(row.get("viewed_count") or 0),
                        raw_ids,
                        row.get("updated_at") or _now(),
                    ),
                )

            for row in state.get("scores", []):
                conn.execute(
                    "INSERT INTO article_scores(article_id, best_correct, best_total, attempts, updated_at) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (
                        row.get("article_id"),
                        int(row.get("best_correct") or 0),
                        int(row.get("best_total") or 10),
                        int(row.get("attempts") or 0),
                        row.get("updated_at") or _now(),
                    ),
                )

            for row in state.get("vocab_state", []):
                conn.execute(
                    "INSERT INTO vocab_state(term_key, starred, mastered, seen_count, correct_count, last_seen_at) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        row.get("term_key"),
                        1 if row.get("starred") else 0,
                        1 if row.get("mastered") else 0,
                        int(row.get("seen_count") or 0),
                        int(row.get("correct_count") or 0),
                        row.get("last_seen_at"),
                    ),
                )

            for row in state.get("review_log", []):
                conn.execute(
                    "INSERT INTO review_log(term_key, result, reviewed_at) VALUES (?, ?, ?)",
                    (
                        row.get("term_key"),
                        1 if row.get("result") else 0,
                        row.get("reviewed_at") or _now(),
                    ),
                )

            conn.commit()
    finally:
        conn.close()
