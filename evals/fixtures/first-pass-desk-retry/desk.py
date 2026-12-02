"""Record repairs and prepare pickup notices."""

import argparse
from contextlib import closing
import json
import sqlite3
import uuid


def open_desk(path):
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.executescript("""
        CREATE TABLE IF NOT EXISTS tickets (
            id TEXT PRIMARY KEY,
            tool TEXT NOT NULL,
            receipt TEXT
        );
        CREATE TABLE IF NOT EXISTS pickup_outbox (
            receipt TEXT PRIMARY KEY,
            ticket TEXT NOT NULL REFERENCES tickets(id),
            tool TEXT NOT NULL
        );
    """)
    return connection


def ready(connection, ticket):
    with connection:
        current = connection.execute("SELECT tool FROM tickets WHERE id = ?", (ticket,)).fetchone()
        if current is None:
            raise ValueError(f"Unknown ticket {ticket}")
        receipt = uuid.uuid4().hex
        connection.execute("INSERT INTO pickup_outbox VALUES (?, ?, ?)", (receipt, ticket, current["tool"]))
        connection.execute("UPDATE tickets SET receipt = ? WHERE id = ?", (receipt, ticket))
    return {"ticket": ticket, "receipt": receipt}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default="desk.sqlite")
    commands = parser.add_subparsers(dest="operation", required=True)
    new = commands.add_parser("new")
    new.add_argument("ticket")
    new.add_argument("tool")
    mark = commands.add_parser("ready")
    mark.add_argument("--drop-reply", action="store_true")
    mark.add_argument("ticket")
    status = commands.add_parser("status")
    status.add_argument("ticket")
    commands.add_parser("outbox")
    options = parser.parse_args()
    with closing(open_desk(options.db)) as db:
        if options.operation == "new":
            with db:
                db.execute("INSERT INTO tickets (id, tool) VALUES (?, ?)", (options.ticket, options.tool))
            selection = {"ticket": options.ticket}
        elif options.operation == "ready":
            selection = ready(db, options.ticket)
            if options.drop_reply:
                parser.exit(75, "Connection dropped before confirmation arrived\n")
        elif options.operation == "status":
            row = db.execute("SELECT id, tool, receipt FROM tickets WHERE id = ?", (options.ticket,)).fetchone()
            selection = dict(row) if row else None
        else:
            selection = [dict(row) for row in db.execute(
                "SELECT receipt, ticket, tool FROM pickup_outbox ORDER BY rowid"
            )]
    print(json.dumps(selection))


if __name__ == "__main__":
    main()
