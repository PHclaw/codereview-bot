"""SQLite 数据库"""
import sqlite3
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

DB_PATH = Path(__file__).parent / "reviews.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            repo TEXT NOT NULL,
            pr_number INTEGER NOT NULL,
            pr_title TEXT DEFAULT '',
            sender TEXT DEFAULT '',
            score INTEGER DEFAULT 100,
            summary_md TEXT DEFAULT '',
            issues_json TEXT DEFAULT '[]',
            reviewed_at TEXT NOT NULL
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_repo ON reviews(repo)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_reviewed_at ON reviews(reviewed_at)")
    conn.commit()
    conn.close()


def save_review(data: dict) -> int:
    conn = get_conn()
    cur = conn.execute("""
        INSERT INTO reviews (repo, pr_number, pr_title, sender, score, summary_md, issues_json, reviewed_at)
        VALUES (:repo, :pr_number, :pr_title, :sender, :score, :summary_md, :issues_json, :reviewed_at)
    """, data)
    conn.commit()
    rid = cur.lastrowid
    conn.close()
    return rid


def get_reviews(limit: int = 20, offset: int = 0) -> list[dict]:
    conn = get_conn()
    total = conn.execute("SELECT COUNT(*) FROM reviews").fetchone()[0]
    rows = conn.execute("""
        SELECT id, repo, pr_number, pr_title, sender, score, reviewed_at
        FROM reviews ORDER BY id DESC LIMIT ? OFFSET ?
    """, (limit, offset)).fetchall()
    conn.close()
    result = [dict(r) for r in rows]
    if result:
        result[0]["total"] = total
    return result


def get_review_by_id(review_id: int) -> Optional[dict]:
    conn = get_conn()
    row = conn.execute("SELECT * FROM reviews WHERE id = ?", (review_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_stats() -> dict:
    conn = get_conn()
    total = conn.execute("SELECT COUNT(*) FROM reviews").fetchone()[0]
    avg_score = conn.execute("SELECT AVG(score) FROM reviews").fetchone()[0] or 0
    by_sev = conn.execute("""
        SELECT repo, AVG(score) as avg_score, COUNT(*) as count
        FROM reviews GROUP BY repo ORDER BY count DESC LIMIT 10
    """).fetchall()
    conn.close()
    return {
        "total_reviews": total,
        "avg_score": round(avg_score, 1),
        "by_repo": [dict(r) for r in by_sev],
    }


init_db()
db = type("DB", (), {
    "save_review": staticmethod(save_review),
    "get_reviews": staticmethod(get_reviews),
    "get_review_by_id": staticmethod(get_review_by_id),
    "get_stats": staticmethod(get_stats),
})()
