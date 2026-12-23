"""Small SQLite persistence layer for the local-first MVP."""

from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path
from typing import Any

DEFAULT_DB = os.getenv("AEROCAREER_DB_PATH", "./data/aerocareer.db")


def connect(db_path: str | None = None) -> sqlite3.Connection:
    path = Path(db_path or DEFAULT_DB)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db(db_path: str | None = None) -> None:
    with connect(db_path) as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS profile (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                full_name TEXT NOT NULL DEFAULT '',
                education TEXT NOT NULL DEFAULT '',
                skills_json TEXT NOT NULL DEFAULT '[]',
                interests_json TEXT NOT NULL DEFAULT '[]',
                preferred_roles_json TEXT NOT NULL DEFAULT '[]'
            );
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company TEXT NOT NULL,
                title TEXT NOT NULL,
                location TEXT NOT NULL DEFAULT '',
                source_url TEXT NOT NULL DEFAULT '',
                description TEXT NOT NULL DEFAULT '',
                requirements_json TEXT NOT NULL DEFAULT '[]',
                status TEXT NOT NULL DEFAULT 'saved',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
        """)


def get_profile(db_path: str | None = None) -> dict[str, Any] | None:
    with connect(db_path) as conn:
        row = conn.execute("SELECT * FROM profile WHERE id = 1").fetchone()
    if row is None:
        return None
    return {
        "full_name": row["full_name"],
        "education": row["education"],
        "skills": json.loads(row["skills_json"]),
        "interests": json.loads(row["interests_json"]),
        "preferred_roles": json.loads(row["preferred_roles_json"]),
    }


def save_profile(profile: dict[str, Any], db_path: str | None = None) -> dict[str, Any]:
    with connect(db_path) as conn:
        conn.execute("""INSERT INTO profile
            (id, full_name, education, skills_json, interests_json, preferred_roles_json)
            VALUES (1, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                full_name=excluded.full_name, education=excluded.education,
                skills_json=excluded.skills_json, interests_json=excluded.interests_json,
                preferred_roles_json=excluded.preferred_roles_json""",
            (profile.get("full_name", ""), profile.get("education", ""),
             json.dumps(profile.get("skills", []), ensure_ascii=False),
             json.dumps(profile.get("interests", []), ensure_ascii=False),
             json.dumps(profile.get("preferred_roles", []), ensure_ascii=False)))
    return profile


def add_job(job: dict[str, Any], db_path: str | None = None) -> dict[str, Any]:
    with connect(db_path) as conn:
        cursor = conn.execute("""INSERT INTO jobs
            (company, title, location, source_url, description, requirements_json)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (job["company"], job["title"], job.get("location", ""),
             job.get("source_url", ""), job.get("description", ""),
             json.dumps(job.get("requirements", []), ensure_ascii=False)))
        job_id = cursor.lastrowid
    return {"id": job_id, **job, "status": "saved"}


def list_jobs(db_path: str | None = None) -> list[dict[str, Any]]:
    with connect(db_path) as conn:
        rows = conn.execute("SELECT * FROM jobs ORDER BY created_at DESC, id DESC").fetchall()
    return [{"id": row["id"], "company": row["company"], "title": row["title"],
             "location": row["location"], "source_url": row["source_url"],
             "description": row["description"],
             "requirements": json.loads(row["requirements_json"]),
             "status": row["status"], "created_at": row["created_at"]} for row in rows]


def get_job(job_id: int, db_path: str | None = None) -> dict[str, Any] | None:
    return next((job for job in list_jobs(db_path) if job["id"] == job_id), None)


def update_job_status(job_id: int, status: str, db_path: str | None = None) -> bool:
    with connect(db_path) as conn:
        cursor = conn.execute("UPDATE jobs SET status = ? WHERE id = ?", (status, job_id))
    return cursor.rowcount > 0
