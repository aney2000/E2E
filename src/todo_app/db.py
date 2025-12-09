# src/todo_app/db.py
from __future__ import annotations
import sqlite3
from dataclasses import dataclass
from typing import List, Optional
import datetime
import os


@dataclass
class Task:
    id: Optional[int]
    title: str
    description: Optional[str]
    completed: bool
    created_at: str


def _connect(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, detect_types=sqlite3.PARSE_DECLTYPES)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str) -> None:
    """Creează fișierul DB și tabela tasks dacă nu există."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    with _connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                completed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def create_task(db_path: str, title: str, description: Optional[str] = None) -> Task:
    created_at = datetime.datetime.utcnow().isoformat()
    with _connect(db_path) as conn:
        cur = conn.execute(
            "INSERT INTO tasks (title, description, completed, created_at) VALUES (?, ?, ?, ?)",
            (title, description, 0, created_at),
        )
        task_id = cur.lastrowid
    return get_task(db_path, task_id)


def get_task(db_path: str, task_id: int) -> Task:
    with _connect(db_path) as conn:
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        if row is None:
            raise KeyError(f"Task {task_id} not found")
        return Task(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            completed=bool(row["completed"]),
            created_at=row["created_at"],
        )


def get_tasks(db_path: str, include_completed: bool = True) -> List[Task]:
    query = "SELECT * FROM tasks"
    params: tuple = ()
    if not include_completed:
        query += " WHERE completed = 0"
    query += " ORDER BY id DESC"
    with _connect(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
        return [
            Task(
                id=r["id"],
                title=r["title"],
                description=r["description"],
                completed=bool(r["completed"]),
                created_at=r["created_at"],
            )
            for r in rows
        ]


def update_task(
    db_path: str,
    task_id: int,
    title: Optional[str] = None,
    description: Optional[str] = None,
    completed: Optional[bool] = None,
) -> Task:
    # Construim dinamically query-ul
    fields = []
    values: List = []
    if title is not None:
        fields.append("title = ?")
        values.append(title)
    if description is not None:
        fields.append("description = ?")
        values.append(description)
    if completed is not None:
        fields.append("completed = ?")
        values.append(1 if completed else 0)
    if not fields:
        return get_task(db_path, task_id)
    values.append(task_id)
    sql = "UPDATE tasks SET " + ", ".join(fields) + " WHERE id = ?"
    with _connect(db_path) as conn:
        cur = conn.execute(sql, tuple(values))
        if cur.rowcount == 0:
            raise KeyError(f"Task {task_id} not found")
    return get_task(db_path, task_id)


def delete_task(db_path: str, task_id: int) -> None:
    with _connect(db_path) as conn:
        cur = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        if cur.rowcount == 0:
            raise KeyError(f"Task {task_id} not found")
