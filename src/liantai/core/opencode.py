"""Opencode session discovery and resume command builder."""

from __future__ import annotations

import os
import sqlite3
from dataclasses import dataclass


@dataclass
class OpencodeSession:
    id: str
    title: str
    directory: str
    time_created: int
    archived: bool


def db_path() -> str:
    """Return the opencode SQLite database path for the current user/OS."""

    home = os.path.expanduser("~")
    candidates = [
        os.path.join(home, ".local", "share", "opencode", "opencode.db"),
        os.path.join(home, "Library", "Application Support", "opencode", "opencode.db"),
        os.path.join(home, ".config", "opencode", "opencode.db"),
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    return candidates[0]


def list_sessions(limit: int = 100, include_archived: bool = False) -> list[OpencodeSession]:
    path = db_path()
    if not os.path.isfile(path):
        return []
    sessions: list[OpencodeSession] = []
    try:
        conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        where = "" if include_archived else "WHERE time_archived IS NULL"
        cur.execute(
            f"SELECT id, title, directory, time_created, time_archived "
            f"FROM session {where} ORDER BY time_created DESC LIMIT ?",
            (limit,),
        )
        for row in cur:
            sessions.append(
                OpencodeSession(
                    id=row["id"],
                    title=row["title"] or "(untitled)",
                    directory=row["directory"] or "",
                    time_created=row["time_created"],
                    archived=row["time_archived"] is not None,
                )
            )
        conn.close()
    except sqlite3.Error:
        pass
    return sessions


def find_session(session_id: str) -> OpencodeSession | None:
    for s in list_sessions(limit=1000, include_archived=True):
        if s.id == session_id:
            return s
    return None


def resume_command(session_id: str, no_replay: bool = False) -> str:
    parts = ["opencode", "-s", session_id]
    if no_replay:
        # --no-replay is only valid together with --mini in opencode.
        parts.append("--mini")
        parts.append("--no-replay")
    return " ".join(parts)


__all__ = ["OpencodeSession", "db_path", "list_sessions", "find_session", "resume_command"]
