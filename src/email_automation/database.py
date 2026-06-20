from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from contextlib import contextmanager
from collections.abc import Iterator
import base64
import hashlib
import hmac
import json
import os
import sqlite3


SCHEMA = """
create table if not exists users (
    username text primary key,
    salt text not null,
    password_hash text not null,
    created_at text not null
);

create table if not exists schedules (
    id integer primary key autoincrement,
    name text not null,
    command text not null,
    args_json text not null default '[]',
    run_at text not null,
    interval_minutes integer not null default 0,
    enabled integer not null default 1,
    last_run_at text,
    created_at text not null
);
"""


def db_path(root: Path) -> Path:
    path = root / "data" / "app.sqlite3"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def connect(root: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path(root))
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


@contextmanager
def connection(root: Path) -> Iterator[sqlite3.Connection]:
    conn = connect(root)
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
    salt = salt or base64.urlsafe_b64encode(os.urandom(16)).decode("ascii")
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 150_000)
    return salt, base64.urlsafe_b64encode(digest).decode("ascii")


def set_user(root: Path, username: str, password: str) -> None:
    if not username or not password:
        raise ValueError("Username and password are required.")
    salt, password_hash = hash_password(password)
    with connection(root) as conn:
        conn.execute(
            """
            insert into users(username, salt, password_hash, created_at)
            values(?, ?, ?, ?)
            on conflict(username) do update set salt=excluded.salt, password_hash=excluded.password_hash
            """,
            (username, salt, password_hash, now()),
        )


def users_exist(root: Path) -> bool:
    with connection(root) as conn:
        return conn.execute("select 1 from users limit 1").fetchone() is not None


def check_user(root: Path, username: str, password: str) -> bool:
    with connection(root) as conn:
        row = conn.execute("select salt, password_hash from users where username=?", (username,)).fetchone()
    if not row:
        return False
    _, digest = hash_password(password, row["salt"])
    return hmac.compare_digest(digest, row["password_hash"])


def add_schedule(root: Path, name: str, command: str, args: list[str], run_at: str, interval_minutes: int = 0) -> int:
    datetime.fromisoformat(run_at)
    with connection(root) as conn:
        cursor = conn.execute(
            """
            insert into schedules(name, command, args_json, run_at, interval_minutes, created_at)
            values(?, ?, ?, ?, ?, ?)
            """,
            (name, command, json.dumps(args), run_at, interval_minutes, now()),
        )
        return int(cursor.lastrowid)


def list_schedules(root: Path) -> list[dict[str, str]]:
    with connection(root) as conn:
        rows = conn.execute("select * from schedules order by enabled desc, run_at asc").fetchall()
    return [dict(row) for row in rows]


def due_schedules(root: Path) -> list[dict[str, str]]:
    current = now()
    with connection(root) as conn:
        rows = conn.execute(
            "select * from schedules where enabled=1 and run_at <= ? order by run_at asc",
            (current,),
        ).fetchall()
    return [dict(row) for row in rows]


def mark_schedule_run(root: Path, schedule_id: int) -> None:
    with connection(root) as conn:
        row = conn.execute("select run_at, interval_minutes from schedules where id=?", (schedule_id,)).fetchone()
        if not row:
            return
        if int(row["interval_minutes"]) > 0:
            next_run = datetime.fromisoformat(row["run_at"])
            next_run = next_run.replace(tzinfo=next_run.tzinfo or timezone.utc)
            next_run = next_run.timestamp() + int(row["interval_minutes"]) * 60
            run_at = datetime.fromtimestamp(next_run, tz=timezone.utc).isoformat()
            conn.execute("update schedules set run_at=?, last_run_at=? where id=?", (run_at, now(), schedule_id))
        else:
            conn.execute("update schedules set enabled=0, last_run_at=? where id=?", (now(), schedule_id))
