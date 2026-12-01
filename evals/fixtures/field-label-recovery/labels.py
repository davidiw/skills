import json
import sqlite3
from contextlib import closing
from pathlib import Path


def publish(database, request_id, title, section, format_label, send_reply):
    """Save a workbench label and reply to the current connection."""
    settings = json.loads(Path(__file__).with_name("settings.json").read_text())
    label = format_label(settings["template"], title, section)
    with closing(sqlite3.connect(database)) as connection:
        with connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS labels "
                "(request_id TEXT PRIMARY KEY, label TEXT NOT NULL)"
            )
            connection.execute(
                "INSERT OR IGNORE INTO labels (request_id, label) VALUES (?, ?)",
                (request_id, label),
            )
    send_reply(request_id)


def reopen(database, request_id):
    with closing(sqlite3.connect(database)) as connection:
        row = connection.execute(
            "SELECT label FROM labels WHERE request_id = ?", (request_id,)
        ).fetchone()
    return row[0] if row else None
