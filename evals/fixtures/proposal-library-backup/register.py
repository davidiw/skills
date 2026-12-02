"""Minimal SQLite register and restore reader."""

import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3


def sample(path):
    connection = sqlite3.connect(path)
    connection.execute("PRAGMA journal_mode = WAL")
    connection.execute("PRAGMA wal_autocheckpoint = 0")
    with connection:
        connection.execute(
            "CREATE TABLE loans (tool TEXT PRIMARY KEY, returned INTEGER NOT NULL)"
        )
        connection.execute("INSERT INTO loans VALUES ('tile-cutter', 0)")
    connection.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    with connection:
        connection.execute("UPDATE loans SET returned = 1 WHERE tool = 'tile-cutter'")
    return connection


def read(path):
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as connection:
        return {
            tool: bool(returned)
            for tool, returned in connection.execute("SELECT tool, returned FROM loans ORDER BY tool")
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    print(json.dumps(read(parser.parse_args().file)))
